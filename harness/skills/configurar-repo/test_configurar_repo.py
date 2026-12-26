"""python3 -m unittest discover -s <esta carpeta>"""
import unittest
from unittest import mock

import configurar_repo as c

LISTO = {k: v[0] for k, v in c.AJUSTES.items()}


class Configurar(unittest.TestCase):
    def test_repo_nuevo_pide_todo(self):
        datos = dict(deleteBranchOnMerge=False, rebaseMergeAllowed=True, pullRequestCreationPolicy="ALL",
                     issueCreationPolicy="ALL", regla=None, id="ID")
        faltan = c.pendientes(datos)
        self.assertEqual(faltan, list(c.AJUSTES) + ["regla"])
        with mock.patch.object(c, "gh") as gh:
            c.aplicar("o/r", datos, faltan)
        enviados = [k.kwargs.get("entrada") for k in gh.call_args_list]
        self.assertEqual(enviados[:3], [{"delete_branch_on_merge": True}, {"allow_rebase_merge": False},
                                        {"pull_request_creation_policy": "collaborators_only"}])
        self.assertIn("id=ID", gh.call_args_list[3].args)
        self.assertEqual(gh.call_args_list[4].args[:3], ("-X", "POST", "repos/o/r/rulesets"))

    def test_repetir_no_cambia_nada(self):
        self.assertEqual(c.pendientes(dict(LISTO, regla=dict(c.regla_deseada(), id=1))), [])

    def test_detecta_regla_debilitada(self):
        for cambio in ({"enforcement": "disabled"}, {"bypass_actors": [{"actor_id": 1}]}, {"rules": []}):
            with self.subTest(cambio):
                self.assertEqual(c.pendientes(dict(LISTO, regla=dict(c.regla_deseada(), **cambio))), ["regla"])

    def test_exige_resolver_comentarios(self):
        actual = c.regla_deseada()
        actual["rules"][2]["parameters"]["required_review_thread_resolution"] = False
        self.assertEqual(c.pendientes(dict(LISTO, regla=actual)), ["regla"])
        nueva = {r["type"]: r for r in c.regla_deseada(actual)["rules"]}
        self.assertTrue(nueva["pull_request"]["parameters"]["required_review_thread_resolution"])

    def test_conserva_reglas_adicionales(self):
        actual = c.regla_deseada()
        actual["rules"].append({"type": "required_status_checks", "parameters": {"x": 1}})
        actual["rules"][2]["parameters"].update(required_approving_review_count=2, allowed_merge_methods=["rebase", "squash"])
        nueva = {r["type"]: r for r in c.regla_deseada(actual)["rules"]}
        self.assertIn("required_status_checks", nueva)
        self.assertEqual(nueva["pull_request"]["parameters"]["required_approving_review_count"], 2)
        self.assertEqual(nueva["pull_request"]["parameters"]["allowed_merge_methods"], ["squash"])

    def test_un_error_no_detiene_el_resto(self):
        with mock.patch.object(c, "gh", side_effect=c.ErrorGh("403")) as gh, mock.patch("sys.stderr"):
            c.aplicar("o/r", dict(regla=None, id="ID"), list(c.AJUSTES) + ["regla"])
        self.assertEqual(gh.call_count, 5)


if __name__ == "__main__":
    unittest.main()
