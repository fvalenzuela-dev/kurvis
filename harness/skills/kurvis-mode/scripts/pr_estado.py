#!/usr/bin/env python3
"""Estado de tus PR de GitHub y MR de GitLab, y de quién es el turno. Solo lee; usa `gh` y `glab`.

  pr_estado.py                    tus PR y MR abiertos y los que esperan tu revisión
  pr_estado.py 58 [--repo o/r]    un PR o MR del repo actual (también acepta su URL)
  pr_estado.py 58 --esperar       espera mientras lo único pendiente sea la CI
  pr_estado.py 58 --vigilar       avisa y termina cuando hay algo nuevo: comentarios, CI fallando, fusión
  --json                          salida para procesar

Servidor de GitLab: el del remoto del repo, KURVIS_GITLAB_HOST o el configurado en `glab`.

Salida: 0 consulta correcta, 1 error, 2 se acabó el tiempo de espera.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote, urlencode

CAMPOS = """
number title url state isDraft mergeable mergeStateStatus reviewDecision headRefName
repository { nameWithOwner }
comments { totalCount } reviews { totalCount }
reviewThreads(first: 100) { pageInfo { hasNextPage } nodes { isResolved } }
commits(last: 1) { nodes { commit { statusCheckRollup { state
  contexts(first: 100) { nodes { __typename
    ... on CheckRun { name conclusion }
    ... on StatusContext { context state } } } } } } }
"""
FALLAS = {"FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "ACTION_REQUIRED", "STARTUP_FAILURE"}


class ErrorForja(Exception):
    pass


def ejecutar(*args):
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=90)
    except FileNotFoundError:
        raise ErrorForja("no está instalado `{}`".format(args[0]))
    except subprocess.TimeoutExpired:
        raise ErrorForja("`{}` no respondió a tiempo".format(args[0]))
    if r.returncode:
        raise ErrorForja(" ".join(r.stderr.split()) or "falló " + args[0])
    return r.stdout


def gh(*args):
    return ejecutar("gh", *args)


def host_gitlab():
    return os.environ.get("KURVIS_GITLAB_HOST") or ejecutar("glab", "config", "get", "host", "--global").strip() or "gitlab.com"


def gitlab(host, ruta, **parametros):
    if parametros:
        ruta += "?" + urlencode(parametros)
    return json.loads(ejecutar("glab", "api", "--hostname", host, ruta))


def leer_remoto(url):
    """URL de un remoto git -> (servidor, dueño/repo), o None."""
    m = re.match(r"(?:\w+://)?(?:[^@/]+@)?([^:/]+)(?::\d+(?=/))?[:/](.+?)(?:\.git)?/?$", url.strip())
    return (m[1], m[2]) if m else None


def remoto(repo="."):
    r = subprocess.run(["git", "-C", str(repo), "remote", "get-url", "origin"], capture_output=True, text=True)
    return leer_remoto(r.stdout) if r.returncode == 0 else None


def graphql(consulta, **variables):
    args = ["api", "graphql", "-f", "query=" + consulta]
    for k, v in variables.items():
        args += ["-F" if isinstance(v, int) else "-f", "{}={}".format(k, v)]
    return json.loads(gh(*args))["data"]


def evaluar(pr):
    """Traduce un PR a {turno, motivos}. Turnos: tuyo, ci, otros, listo, terminado."""
    if pr["state"] != "OPEN":
        return {"turno": "terminado", "motivos": ["fusionado" if pr["state"] == "MERGED" else "cerrado sin fusionar"]}
    tuyo, ci, otros = [], [], []
    if pr["mergeable"] == "CONFLICTING":
        tuyo.append("conflicto con la rama base")
    elif pr["mergeable"] == "UNKNOWN":
        ci.append("GitHub aún calcula si se puede fusionar")
    hilos = pr["reviewThreads"]
    abiertos = sum(not h["isResolved"] for h in hilos["nodes"])
    if abiertos:
        tuyo.append("{} hilo(s) sin resolver".format(abiertos))
    if hilos["pageInfo"]["hasNextPage"]:
        tuyo.append("más de 100 hilos: revisa el resto en GitHub")
    if pr["reviewDecision"] == "CHANGES_REQUESTED":
        tuyo.append("pidieron cambios")
    nodos = pr["commits"]["nodes"]
    rollup = nodos[0]["commit"]["statusCheckRollup"] if nodos else None
    if rollup and rollup["state"] in ("FAILURE", "ERROR"):
        malos = [c.get("name") or c.get("context") for c in rollup["contexts"]["nodes"]
                 if (c.get("conclusion") or c.get("state")) in FALLAS]
        tuyo.append("CI fallando: " + (", ".join(malos) or "ver detalle en GitHub"))
    elif rollup and rollup["state"] in ("PENDING", "EXPECTED"):
        ci.append("CI corriendo")
    if pr["mergeStateStatus"] == "BEHIND":
        tuyo.append("rama desactualizada respecto de la base")
    if pr["isDraft"]:
        tuyo.append("es borrador")
    if pr["reviewDecision"] == "REVIEW_REQUIRED":
        otros.append("falta aprobación")
    if pr["mergeStateStatus"] == "BLOCKED" and not (tuyo or ci or otros):
        otros.append("bloqueado por una regla del repositorio")
    motivos = tuyo + ci + otros
    turno = "tuyo" if tuyo else "ci" if ci else "otros" if otros else "listo"
    if turno == "listo":
        motivos = ["se puede fusionar" if rollup else "se puede fusionar (sin CI configurada)"]
    return {"turno": turno, "motivos": motivos}


def evaluar_mr(mr, hilos):
    """Como `evaluar`, para un MR. `hilos` es la cantidad sin resolver, o None si no se pudo leer."""
    if mr["state"] != "opened":
        return {"turno": "terminado", "motivos": ["fusionado" if mr["state"] == "merged" else "cerrado sin fusionar"]}
    tuyo, ci, otros = [], [], []
    detalle = mr.get("detailed_merge_status")
    if mr.get("has_conflicts") or detalle == "conflict":
        tuyo.append("conflicto con la rama base")
    if hilos:
        tuyo.append("{} hilo(s) sin resolver".format(hilos))
    elif hilos is None:
        tuyo.append("no pude leer los comentarios: revísalos en GitLab")
    if detalle == "requested_changes":
        tuyo.append("pidieron cambios")
    pipeline = (mr.get("head_pipeline") or {}).get("status")
    if pipeline in ("failed", "canceled"):
        tuyo.append("pipeline {}: {}".format("fallando" if pipeline == "failed" else "cancelado", mr["head_pipeline"]["web_url"]))
    elif pipeline == "manual":
        tuyo.append("pipeline espera un paso manual")
    elif pipeline and pipeline not in ("success", "skipped"):
        ci.append("pipeline corriendo")
    if detalle == "need_rebase":
        tuyo.append("rama desactualizada respecto de la base")
    if mr.get("draft"):
        tuyo.append("es borrador")
    if detalle in ("checking", "unchecked", "preparing", "approvals_syncing"):
        ci.append("GitLab aún calcula si se puede fusionar")
    elif detalle == "not_approved":
        otros.append("falta aprobación")
    elif detalle != "mergeable" and not (tuyo or ci):
        otros.append("GitLab no permite fusionar todavía: {}".format(detalle))
    turno = "tuyo" if tuyo else "ci" if ci else "otros" if otros else "listo"
    motivos = tuyo + ci + otros or ["se puede fusionar" + ("" if pipeline else " (sin pipeline)")]
    return {"turno": turno, "motivos": motivos}


def novedad(base, fila):
    """Por qué dejar de vigilar, o None. Que la CI empiece o pase bien no es novedad."""
    if fila["turno"] in ("tuyo", "terminado"):
        return "; ".join(fila["motivos"])
    if fila["actividad"] != base["actividad"]:
        return "cambiaron los comentarios o las revisiones"
    if "ci" not in (base["turno"], fila["turno"]) and fila["turno"] != base["turno"]:
        return "el turno pasó de {} a {}".format(base["turno"], fila["turno"])
    return None


def contar_hilos(host, base):
    total, pagina = 0, 1
    while True:
        try:
            lote = gitlab(host, base + "/discussions", per_page=100, page=pagina)
        except ErrorForja:
            return None
        total += sum(any(n.get("resolvable") and not n.get("resolved") for n in d["notes"]) for d in lote)
        if len(lote) < 100:
            return total
        pagina += 1


def un_mr(host, proyecto, numero, rol="pedido"):
    base = "projects/{}/merge_requests/{}".format(quote(str(proyecto), safe=""), numero)
    mr = gitlab(host, base)
    hilos = contar_hilos(host, base) if mr["state"] == "opened" else 0
    return dict(evaluar_mr(mr, hilos), rol=rol, repo=mr["references"]["full"].rsplit("!", 1)[0], numero=numero,
                titulo=mr["title"], url=mr["web_url"], rama=mr["source_branch"], actividad=mr.get("user_notes_count", 0))


def todos_mr():
    host = host_gitlab()
    yo = gitlab(host, "user")["username"]
    pedidos = []
    for rol, filtro in (("autor", {"author_username": yo}), ("revisor", {"reviewer_username": yo})):
        lista = gitlab(host, "merge_requests", scope="all", state="opened", order_by="updated_at", per_page=50, **filtro)
        if len(lista) == 50:
            print("aviso: puede haber más de 50 MR como " + rol, file=sys.stderr)
        pedidos += [(host, m["project_id"], m["iid"], rol) for m in lista]
    with ThreadPoolExecutor(6) as grupo:
        return list(grupo.map(lambda p: un_mr(*p), pedidos))


def resumen(pr, rol):
    return dict(evaluar(pr), rol=rol, repo=pr["repository"]["nameWithOwner"], numero=pr["number"],
                titulo=pr["title"], url=pr["url"], rama=pr["headRefName"],
                actividad=pr["comments"]["totalCount"] + pr["reviews"]["totalCount"])


def uno(repo, numero):
    dueno, nombre = repo.split("/")
    q = "query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){pullRequest(number:$n){%s}}}" % CAMPOS
    return resumen(graphql(q, o=dueno, r=nombre, n=numero)["repository"]["pullRequest"], "pedido")


def todos():
    q = "query($q:String!){search(type:ISSUE,first:50,query:$q){issueCount nodes{... on PullRequest{%s}}}}" % CAMPOS
    filas = []
    for rol, filtro in (("autor", "author:@me"), ("revisor", "review-requested:@me")):
        s = graphql(q, q="is:pr is:open archived:false sort:updated-desc " + filtro)["search"]
        filas += [resumen(p, rol) for p in s["nodes"]]
        if s["issueCount"] > len(s["nodes"]):
            print("aviso: {} PR como {}, se muestran {}".format(s["issueCount"], rol, len(s["nodes"])), file=sys.stderr)
    return filas


def mostrar(filas, como_json):
    if como_json:
        print(json.dumps(filas, ensure_ascii=False, indent=2))
    elif not filas:
        print("Sin PR ni MR abiertos, tuyos o por revisar, en lo consultado.")
    else:
        orden = ["tuyo", "listo", "ci", "otros", "terminado"]
        for f in sorted(filas, key=lambda f: (f["rol"] != "revisor", orden.index(f["turno"]))):
            turno = "te piden revisión" if f["rol"] == "revisor" else "turno: " + f["turno"]
            print("[{}] {}{}{} {}\n    {}\n    {}".format(
                turno, f["repo"], "!" if "/-/merge_requests/" in f["url"] else "#", f["numero"], f["titulo"], "; ".join(f["motivos"]), f["url"]))
    sys.stdout.flush()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pr", nargs="?")
    p.add_argument("--repo", help="dueño/repo; por defecto, el de la carpeta actual")
    modo = p.add_mutually_exclusive_group()
    modo.add_argument("--esperar", action="store_true")
    modo.add_argument("--vigilar", action="store_true")
    p.add_argument("--intervalo", type=int, default=60, help="segundos entre consultas")
    p.add_argument("--maximo", type=int, help="segundos de espera total; por defecto, 30 minutos, u 8 horas con --vigilar")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    if a.pr is None:
        if a.esperar or a.vigilar:
            p.error("--esperar y --vigilar necesitan un PR")
        filas, fallas = [], 0
        for nombre, consulta in (("GitHub", todos), ("GitLab", todos_mr)):
            try:
                filas += consulta()
            except ErrorForja as e:
                fallas += 1
                print("aviso: {} quedó sin consultar: {}".format(nombre, e), file=sys.stderr)
        if fallas == 2:
            return 1
        mostrar(filas, a.json)
        return 0
    m = re.match(r"https?://([^/]+)/(.+?)/(?:pull|-/merge_requests)/(\d+)", a.pr)
    if m:
        host, repo, numero = m[1], m[2], int(m[3])
    elif re.match(r"[#!]?\d+$", a.pr):
        numero = int(a.pr.lstrip("#!"))
        host, repo = remoto() or ("github.com", None)
        repo = a.repo or repo
        if not repo:
            p.error("fuera de un repo, usa --repo o la URL")
    else:
        p.error("PR o MR no reconocido: " + a.pr)
    es_gitlab = "/-/merge_requests/" in a.pr or host != "github.com"
    maximo = a.maximo if a.maximo is not None else 28800 if a.vigilar else 1800
    limite, errores, base = time.monotonic() + maximo, 0, None
    while True:
        try:
            fila, errores = (un_mr(host, repo, numero) if es_gitlab else uno(repo, numero)), 0
        except ErrorForja:
            errores += 1
            if not (a.esperar or a.vigilar) or errores >= (30 if base else 5):
                raise
            fila = None
        if fila and a.vigilar:
            base = base or fila
            aviso = novedad(base, fila)
            if aviso:
                print("novedad: " + aviso)
                mostrar([fila], a.json)
                return 0
            if base["turno"] == "ci":
                base = dict(base, turno=fila["turno"])
        elif fila and (not a.esperar or fila["turno"] != "ci"):
            mostrar([fila], a.json)
            return 0
        if time.monotonic() + a.intervalo > limite:
            if fila:
                mostrar([fila], a.json)
            print("se acabó el tiempo de espera", file=sys.stderr)
            return 2
        time.sleep(a.intervalo)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ErrorForja as e:
        print("error: {}".format(e), file=sys.stderr)
        sys.exit(1)
