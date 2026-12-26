"""python3 -m unittest discover -s <esta carpeta>"""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import auditar_worktrees as aw
import pr_estado
from pr_estado import evaluar, evaluar_mr, leer_remoto


def pr(rollup="SUCCESS", hilos=(), **cambios):
    base = dict(state="OPEN", isDraft=False, mergeable="MERGEABLE", mergeStateStatus="CLEAN", reviewDecision=None,
                reviewThreads={"pageInfo": {"hasNextPage": False}, "nodes": [{"isResolved": r} for r in hilos]},
                commits={"nodes": [{"commit": {"statusCheckRollup": rollup and {
                    "state": rollup, "contexts": {"nodes": [{"name": "build", "conclusion": rollup}]}}}}]})
    return dict(base, **cambios)


class Turnos(unittest.TestCase):
    def test_turnos(self):
        casos = [
            (pr(), "listo"), (pr(rollup=None), "listo"), (pr(state="MERGED"), "terminado"),
            (pr(mergeable="CONFLICTING"), "tuyo"), (pr(hilos=[True, False]), "tuyo"), (pr(hilos=[True]), "listo"),
            (pr(rollup="FAILURE"), "tuyo"), (pr(rollup="PENDING"), "ci"), (pr(mergeable="UNKNOWN"), "ci"),
            (pr(rollup="PENDING", hilos=[False]), "tuyo"), (pr(isDraft=True), "tuyo"),
            (pr(reviewDecision="REVIEW_REQUIRED", mergeStateStatus="BLOCKED"), "otros"),
            (pr(mergeStateStatus="BLOCKED"), "otros"), (pr(reviewDecision="CHANGES_REQUESTED"), "tuyo"),
        ]
        for i, (entrada, turno) in enumerate(casos):
            with self.subTest(i):
                self.assertEqual(evaluar(entrada)["turno"], turno)

    def test_nombra_el_check(self):
        self.assertIn("build", evaluar(pr(rollup="FAILURE"))["motivos"][0])


def mr(pipeline="success", **cambios):
    base = dict(state="opened", draft=False, has_conflicts=False, detailed_merge_status="mergeable",
                head_pipeline=pipeline and {"status": pipeline, "web_url": "u"})
    return dict(base, **cambios)


class TurnosMr(unittest.TestCase):
    def test_turnos(self):
        casos = [
            (mr(), 0, "listo"), (mr(None), 0, "listo"), (mr(state="merged"), 0, "terminado"),
            (mr(), 2, "tuyo"), (mr(), None, "tuyo"), (mr("failed"), 0, "tuyo"), (mr("manual"), 0, "tuyo"),
            (mr("running", detailed_merge_status="ci_still_running"), 0, "ci"),
            (mr(detailed_merge_status="checking"), 0, "ci"), (mr(detailed_merge_status="not_approved"), 0, "otros"),
            (mr(detailed_merge_status="jira_association_missing"), 0, "otros"),
            (mr(detailed_merge_status="need_rebase"), 0, "tuyo"), (mr(has_conflicts=True), 0, "tuyo"),
            (mr(draft=True, detailed_merge_status="draft_status"), 0, "tuyo"),
        ]
        for i, (entrada, hilos, turno) in enumerate(casos):
            with self.subTest(i):
                self.assertEqual(evaluar_mr(entrada, hilos)["turno"], turno)

    def test_remotos(self):
        for url, esperado in {
            "git@github.com:a/b.git": ("github.com", "a/b"),
            "https://gitlab.com/g/sub/p.git": ("gitlab.com", "g/sub/p"),
            "ssh://git@git.empresa.cl:2222/g/p.git": ("git.empresa.cl", "g/p"),
            "https://u:t@git.empresa.cl/g/p": ("git.empresa.cl", "g/p"),
        }.items():
            with self.subTest(url):
                self.assertEqual(leer_remoto(url), esperado)


class Vigilar(unittest.TestCase):
    def vigilar(self, *estados):
        """Devuelve (código de salida, consultas hechas, salida)."""
        filas = [e if isinstance(e, Exception) else dict(turno=e[0], actividad=e[1], motivos=["m"], rol="pedido",
                 repo="o/r", numero=1, titulo="t", url="u") for e in estados]
        with mock.patch.object(pr_estado, "uno", side_effect=filas) as uno, mock.patch("time.sleep"), \
                mock.patch("sys.argv", ["x", "https://github.com/o/r/pull/1", "--vigilar"]), \
                mock.patch("builtins.print") as salida:
            return pr_estado.main(), uno.call_count, str(salida.call_args_list)

    def test_avisa_solo_con_novedades(self):
        falla = pr_estado.ErrorForja("sin red")
        casos = [
            ([("listo", 0), ("listo", 0), ("listo", 1)], 3), ([("tuyo", 0)], 1),
            ([("listo", 0), ("tuyo", 0)], 2), ([("listo", 0), ("terminado", 0)], 2),
            ([("otros", 0), ("listo", 0)], 2), ([("ci", 0), ("listo", 0), ("ci", 0), ("listo", 0), ("tuyo", 0)], 5),
            ([("ci", 0), ("otros", 0), ("ci", 0), ("listo", 0)], 4),
            ([("listo", 0)] + [falla] * 10 + [("listo", 1)], 12),
        ]
        for estados, consultas in casos:
            with self.subTest(estados):
                codigo, hechas, salida = self.vigilar(*estados)
                self.assertEqual((codigo, hechas), (0, consultas))
                self.assertIn("novedad", salida)


class Version(unittest.TestCase):
    def test_coincide_con_el_changelog(self):
        plugin = Path(__file__).resolve().parents[3]
        version = json.loads((plugin / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]
        cambios = (plugin.parent / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertEqual(version, re.search(r"^## (\S+)", cambios, re.M)[1])


class Worktrees(unittest.TestCase):
    def test_clasificacion(self):
        with tempfile.TemporaryDirectory() as t:
            t = os.path.realpath(t)
            repo = os.path.join(t, "repo")

            def g(*a, en=repo):
                subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=en, check=True, capture_output=True)

            os.mkdir(repo)
            g("init", "-b", "main")
            with open(os.path.join(repo, ".gitignore"), "w") as f:
                f.write(".env\n")
            g("add", ".")
            g("commit", "-m", "a")
            for n in ("limpio", "editado", "commit", "entorno", "con espacio"):
                g("worktree", "add", "-b", n.replace(" ", "-"), os.path.join(t, n))
            for n, archivo in (("editado", ".gitignore"), ("entorno", ".env")):
                with open(os.path.join(t, n, archivo), "a") as f:
                    f.write("x\n")
            g("commit", "--allow-empty", "-m", "b", en=os.path.join(t, "commit"))
            filas = {os.path.basename(d["worktree"]): d for d in aw.listar(repo)}

            def grupo(n, prs=()):
                return aw.clasificar(filas[n], repo, "main", list(prs))[0]

            self.assertEqual({n: grupo(n) for n in filas if n != "repo"}, {
                "limpio": "seguro", "con espacio": "seguro", "editado": "conservar",
                "commit": "verificar", "entorno": "seguro"})
            p = dict(number=1, headRefName="commit", state="MERGED", headRefOid=filas["commit"]["HEAD"])
            self.assertEqual(grupo("commit", [p]), "seguro")
            self.assertEqual(grupo("commit", [dict(p, headRefOid="otro")]), "verificar")
            self.assertEqual(grupo("commit", [dict(p, state="OPEN")]), "conservar")

            g("worktree", "add", "--detach", os.path.join(t, "suelto"))
            g("commit", "--allow-empty", "-m", "c", en=os.path.join(t, "suelto"))
            for n in ("suelto", "limpio"):
                shutil.rmtree(os.path.join(t, n))
            filas.update({os.path.basename(d["worktree"]): d for d in aw.listar(repo)})
            self.assertEqual(grupo("suelto"), "verificar")
            self.assertEqual(grupo("limpio"), "seguro")


if __name__ == "__main__":
    unittest.main()
