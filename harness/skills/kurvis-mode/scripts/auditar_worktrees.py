#!/usr/bin/env python3
"""Clasifica los worktrees de un repo para saber cuáles se pueden quitar. Nunca borra.

  auditar_worktrees.py [repo] [--base origin/main]

  seguro     limpio y ya integrado
  verificar  podría perderse algo o estar en uso
  conservar  cambios sin commit, PR abierto, bloqueado o en uso ahora
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote

from pr_estado import ErrorForja, gitlab, remoto

DIAS_RECIENTE = 4


def git(ruta, *args):
    r = subprocess.run(["git", "-C", str(ruta), *args], capture_output=True, text=True)
    return r.stdout.rstrip("\n") if r.returncode == 0 else None


def listar(repo):
    filas = []
    for bloque in (git(repo, "worktree", "list", "--porcelain") or "").split("\n\n"):
        d = {}
        for linea in bloque.splitlines():
            clave, _, valor = linea.partition(" ")
            d[clave] = valor
        if "worktree" in d:
            filas.append(d)
    return filas


def prs(repo):
    """PR o MR del repo con los nombres de campo de `gh`, o None si no se pudo consultar."""
    host, proyecto = remoto(repo) or (None, None)
    if host and host != "github.com":
        try:
            mrs, pagina = [], 1
            while pagina <= 5:
                lote = gitlab(host, "projects/{}/merge_requests".format(quote(proyecto, safe="")),
                              state="all", per_page=100, page=pagina)
                mrs += lote
                if len(lote) < 100:
                    break
                pagina += 1
        except ErrorForja:
            return None
        estados = {"opened": "OPEN", "locked": "OPEN", "merged": "MERGED"}
        return [{"number": m["iid"], "state": estados.get(m["state"], "CLOSED"),
                 "headRefName": m["source_branch"], "headRefOid": m["sha"]} for m in mrs]
    try:
        r = subprocess.run(["gh", "pr", "list", "--state", "all", "--limit", "500", "--json",
                            "number,state,headRefName,headRefOid"],
                           cwd=repo, capture_output=True, text=True, timeout=90)
        return json.loads(r.stdout) if r.returncode == 0 else None
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None


def dias_ultimo_chat(ruta):
    carpeta = Path.home() / ".claude/projects" / re.sub(r"[^A-Za-z0-9]", "-", str(ruta))
    tiempos = [f.stat().st_mtime for f in carpeta.glob("*.jsonl")]
    return (time.time() - max(tiempos)) / 86400 if tiempos else None


def clasificar(d, repo, base, lista_prs):
    ruta, head = d["worktree"], d.get("HEAD")
    if "prunable" in d or not os.path.isdir(ruta):
        if "locked" in d:
            return "conservar", ["la carpeta no está, pero el worktree está bloqueado (¿disco externo?)"]
        if "branch" not in d and git(repo, "merge-base", "--is-ancestor", head, base) is None:
            return "verificar", ["la carpeta ya no existe y su commit {} no está en {}: crea una rama antes de podar".format(head[:8], base)]
        return "seguro", ["la carpeta ya no existe: basta `git worktree prune`"]
    conservar, verificar, notas = [], [], []
    if "locked" in d:
        conservar.append("bloqueado")
    if Path.cwd() == Path(ruta) or Path(ruta) in Path.cwd().parents:
        conservar.append("es la carpeta actual")
    estado = git(ruta, "status", "--porcelain", "--ignored")
    if estado is None:
        return "verificar", ["git no pudo leer su estado"]
    lineas = estado.splitlines()
    seguidos = [l for l in lineas if l[:2] not in ("??", "!!")]
    nuevos = [l[3:] for l in lineas if l[:2] == "??"]
    entorno = [l[3:] for l in lineas if l[:2] == "!!" and os.path.basename(l[3:].rstrip("/")).startswith(".env")]
    if seguidos:
        conservar.append("{} archivo(s) con cambios sin commit".format(len(seguidos)))
    if nuevos:
        verificar.append("sin seguimiento: " + ", ".join(nuevos[:3]) + (" y más" if len(nuevos) > 3 else ""))
    if entorno:
        verificar.append("archivos ignorados que se perderían: " + ", ".join(entorno))
    rama = d.get("branch", "").replace("refs/heads/", "", 1)
    de_rama = [p for p in lista_prs or [] if rama and p["headRefName"] == rama]
    for p in de_rama:
        if p["state"] == "OPEN":
            conservar.append("PR #{} abierto".format(p["number"]))
    fusionado = next((p for p in de_rama if p["state"] == "MERGED" and p["headRefOid"] == head), None)
    if git(repo, "merge-base", "--is-ancestor", head, base) is not None:
        notas.append("integrado en " + base)
    elif fusionado:
        notas.append("PR #{} fusionado".format(fusionado["number"]))
    else:
        verificar.append("tiene commits que no constan como integrados")
    chat = dias_ultimo_chat(ruta)
    if chat is not None and chat <= DIAS_RECIENTE:
        verificar.append("conversación de Claude hace {:.0f} día(s)".format(chat))
    grupo = "conservar" if conservar else "verificar" if verificar else "seguro"
    return grupo, conservar + verificar + notas


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("repo", nargs="?", default=".")
    p.add_argument("--base")
    a = p.parse_args()
    filas = listar(a.repo)
    if not filas:
        sys.exit("error: no es un repo git: " + a.repo)
    principal = filas[0]["worktree"]
    candidatas = [a.base] if a.base else [
        git(a.repo, "symbolic-ref", "--short", "refs/remotes/origin/HEAD"), "origin/main", "origin/master", "main", "master"]
    base = next((c for c in candidatas if c and git(a.repo, "rev-parse", "--verify", "--quiet", c + "^{commit}")), None)
    if not base:
        sys.exit("error: no encuentro la rama base; usa --base")
    lista_prs = prs(a.repo)
    print("repo: {}\nbase: {} (según el último fetch)".format(principal, base))
    if lista_prs is None:
        print("aviso: no pude consultar los PR; no asumas que no hay abiertos")
    if len(filas) == 1:
        print("sin worktrees adicionales")
    res = [(*clasificar(d, a.repo, base, lista_prs), d) for d in filas[1:]]
    if lista_prs is None:
        res = [("verificar" if g == "seguro" else g, m + ["PR sin consultar"], d) for g, m, d in res]
    for grupo, motivos, d in sorted(res, key=lambda r: ["seguro", "verificar", "conservar"].index(r[0])):
        rama = d.get("branch", "(sin rama)").replace("refs/heads/", "", 1)
        print("[{}] {}\n    rama: {}\n    {}".format(grupo, d["worktree"], rama, "; ".join(motivos)))


if __name__ == "__main__":
    main()
