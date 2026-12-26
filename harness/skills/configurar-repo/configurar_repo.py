#!/usr/bin/env python3
"""Aplica la configuración de Kurvis a un repo de GitHub.

  configurar_repo.py dueño/repo             muestra qué cambiaría
  configurar_repo.py dueño/repo --aplicar   lo cambia y vuelve a leerlo

Salida: 0 todo en orden, 1 error o algo no quedó, 3 hay cambios por aplicar.
"""
import argparse
import json
import subprocess
import sys
import time

REGLA = "Proteger main"
METODOS = ["merge", "squash"]
# campo de GraphQL -> (valor deseado, descripción, campo de REST o None si solo existe en GraphQL)
AJUSTES = {
    "deleteBranchOnMerge": (True, "borrar la rama al fusionar", "delete_branch_on_merge"),
    "rebaseMergeAllowed": (False, "rebase merging", "allow_rebase_merge"),
    "pullRequestCreationPolicy": ("COLLABORATORS_ONLY", "quién crea PR", "pull_request_creation_policy"),
    "issueCreationPolicy": ("COLLABORATORS_ONLY", "quién crea issues", None),
}
CONSULTA = """query($o:String!,$r:String!){repository(owner:$o,name:$r){
id url viewerCanAdminister defaultBranchRef{name} %s}}""" % " ".join(AJUSTES)
MUTACION = """mutation($id:ID!){updateRepository(input:{repositoryId:$id,issueCreationPolicy:COLLABORATORS_ONLY})
{repository{id}}}"""


class ErrorGh(Exception):
    pass


def gh(*args, entrada=None):
    try:
        r = subprocess.run(["gh", "api", *args], capture_output=True, text=True, timeout=60,
                           input=None if entrada is None else json.dumps(entrada))
    except FileNotFoundError:
        raise ErrorGh("no está instalado `gh`")
    except subprocess.TimeoutExpired:
        raise ErrorGh("GitHub no respondió a tiempo")
    if r.returncode:
        raise ErrorGh(" ".join(r.stderr.split()) or "falló gh")
    return json.loads(r.stdout) if r.stdout.strip() else None


def regla_deseada(actual=None):
    """La regla que protege la rama principal. Conserva lo que ya tenga de más."""
    reglas = {r["type"]: dict(r) for r in (actual or {}).get("rules", [])}
    for tipo in ("deletion", "non_fast_forward"):
        reglas.setdefault(tipo, {"type": tipo})
    pr = reglas.get("pull_request", {}).get("parameters") or {
        "required_approving_review_count": 0, "dismiss_stale_reviews_on_push": False,
        "require_code_owner_review": False, "require_last_push_approval": False}
    metodos = [m for m in pr.get("allowed_merge_methods", METODOS) if m != "rebase"] or METODOS
    reglas["pull_request"] = {"type": "pull_request", "parameters": dict(
        pr, allowed_merge_methods=metodos, required_review_thread_resolution=True)}
    ramas = ((actual or {}).get("conditions") or {}).get("ref_name") or {}
    incluye = ramas.get("include", [])
    return {"name": REGLA, "target": "branch", "enforcement": "active", "bypass_actors": [],
            "conditions": {"ref_name": {"include": incluye if "~DEFAULT_BRANCH" in incluye else incluye + ["~DEFAULT_BRANCH"],
                                        "exclude": []}},
            "rules": list(reglas.values())}


def regla_al_dia(actual):
    deseada = regla_deseada(actual)
    return bool(actual) and all(actual.get(k) == v for k, v in deseada.items())


def leer(repo):
    dueno, nombre = repo.split("/")
    datos = gh("graphql", "-f", "query=" + CONSULTA, "-f", "o=" + dueno, "-f", "r=" + nombre)["data"]["repository"]
    if not datos["viewerCanAdminister"]:
        raise ErrorGh("tu cuenta no administra " + repo)
    datos["regla"], datos["otras"], datos["sin_reglas"] = None, [], None
    try:
        for r in gh("repos/{}/rulesets?per_page=100".format(repo)):
            if r["name"] == REGLA and r["source_type"] == "Repository":
                datos["regla"] = gh("repos/{}/rulesets/{}".format(repo, r["id"]))
            else:
                datos["otras"].append(r["name"])
    except ErrorGh as e:
        datos["sin_reglas"] = str(e)
    return datos


def pendientes(datos):
    lista = [c for c, (valor, _, _) in AJUSTES.items() if datos[c] != valor]
    return lista if regla_al_dia(datos["regla"]) else lista + ["regla"]


def mostrar(datos, faltan):
    for campo, (valor, texto, _) in AJUSTES.items():
        print("[cambiar] {}: {} -> {}".format(texto, datos[campo], valor) if campo in faltan
              else "[ok] {}: {}".format(texto, datos[campo]))
    rama = (datos["defaultBranchRef"] or {}).get("name", "principal")
    print("[{}] proteger {}: solo por PR, comentarios resueltos, sin push forzado ni borrado".format("cambiar" if "regla" in faltan else "ok", rama))
    if datos["sin_reglas"]:
        print("aviso: no pude leer las reglas: " + datos["sin_reglas"])
    if datos["otras"]:
        print("aviso: el repo tiene otras reglas: " + ", ".join(datos["otras"]))


def aplicar(repo, datos, faltan):
    """Cada cambio va por separado: si uno falla, los demás igual se aplican."""
    def intentar(texto, *args, **kw):
        try:
            gh(*args, **kw)
        except ErrorGh as e:
            print("error: {}: {}".format(texto, e), file=sys.stderr)

    ruta = "repos/" + repo
    for campo in faltan:
        if campo == "regla":
            actual = datos["regla"]
            destino = "{}/rulesets{}".format(ruta, "/{}".format(actual["id"]) if actual else "")
            intentar("proteger la rama", "-X", "PUT" if actual else "POST", destino, "--input", "-",
                     entrada=regla_deseada(actual))
            continue
        valor, texto, rest = AJUSTES[campo]
        if rest:
            valor = valor.lower() if isinstance(valor, str) else valor
            intentar(texto, "-X", "PATCH", ruta, "--input", "-", entrada={rest: valor})
        else:
            intentar(texto, "graphql", "-f", "query=" + MUTACION, "-f", "id=" + datos["id"])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("repo", help="dueño/repo")
    p.add_argument("--aplicar", action="store_true")
    a = p.parse_args()
    if a.repo.count("/") != 1:
        p.error("usa dueño/repo")
    datos = leer(a.repo)
    faltan = pendientes(datos)
    mostrar(datos, faltan)
    if faltan and a.aplicar:
        aplicar(a.repo, datos, faltan)
        # GitHub puede tardar unos segundos en mostrar lo recién guardado
        for _ in range(4):
            time.sleep(3)
            datos = leer(a.repo)
            faltan = pendientes(datos)
            if not faltan:
                break
        print("\n--- después de aplicar")
        mostrar(datos, faltan)
    print(datos["url"] + "/rules")
    return 0 if not faltan else 1 if a.aplicar else 3


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ErrorGh as e:
        print("error: {}".format(e), file=sys.stderr)
        sys.exit(1)
