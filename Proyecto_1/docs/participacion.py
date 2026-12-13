#!/usr/bin/env python3
"""Informe de participación (issue #39), armado con los datos de GitHub.

Uso (desde cualquier carpeta del repositorio, con `gh` instalado y autenticado):

    python docs/participacion.py                       escribe docs/informe_participacion.md
    python docs/participacion.py --guardar-datos       además guarda docs/participacion_datos.json
    python docs/participacion.py --datos ARCHIVO.json  usa datos guardados, sin conectarse a GitHub
    python docs/participacion.py --contar-abiertos     cuenta también los issues que siguen abiertos

Cómo se reparte el porcentaje (todo se puede cambiar en la sección CONFIGURACIÓN):
  - Cada issue entregado vale su peso (1 pequeño, 2 mediano, 3 grande). Se acredita a quien abrió el
    PR que lo cerró; si no tuvo PR, a quien tenía el issue asignado.
  - Cada PR ajeno que una persona revisó vale PESO_REVISION (se cuenta una vez por PR).
  - Un PR integrado que no cerró ningún issue vale PESO_PR_SIN_ISSUE (si resolvió un issue sin enlazarlo,
    se indica en PR_DE_ISSUE y deja de contar aparte).
  - El porcentaje de cada persona es su parte de los puntos totales.
Los pesos son una propuesta: el equipo debe revisarlos antes de entregar el informe.
"""
import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

# ============================================================ CONFIGURACIÓN

GRUPO = "Grupo #3"
TUTOR = "JorgeBa3"
PROYECTO_URL = "https://github.com/users/WeEsquivel/projects/1"

# Usuario de GitHub -> (nombre completo, rol). Si se deja vacío, se usa el usuario y se deduce el rol.
PERSONAS = {
    "sebastian201602929": ("Sebastián Gómez", "Product Owner"),
    "alvarado-angel": ("Ángel Alvarado", "Ingeniero de conocimiento"),
    "CessarFr": ("César Francisco", "Desarrollador de aplicación"),
    "WeEsquivel": ("Wylson Esquivel", "DevOps y QA")
}

# Issues que un PR resolvió pero no los enlazó con "Closes #N": número de issue -> número del PR.
# Se acredita al autor de ese PR y ese PR deja de contar como "PR sin issue".
# Ejemplo: el issue 19 lo resolvió otra persona dentro del PR 53.
PR_DE_ISSUE = {
    19: 53,
}

# Issues que alguien entregó sin ningún PR: número de issue -> usuario de GitHub.
ENTREGADO_POR = {
    # 40: "usuario-github",
}

# Cuentas automáticas que no son integrantes (revisores y bots de GitHub). No reciben porcentaje.
IGNORAR = {"copilot-pull-request-reviewer", "copilot-swe-agent", "copilot", "github-actions", "dependabot"}

PESO_REVISION = 0.25
PESO_PR_SIN_ISSUE = 1.0

# Peso de cada issue (1 pequeño, 2 mediano, 3 grande). Los que no aparecen valen 1.
PESOS = {
    1: 1, 2: 1, 3: 2, 4: 1, 5: 1, 6: 3, 7: 2, 8: 2, 9: 1,
    10: 2, 11: 2, 12: 2, 13: 2, 14: 2, 15: 2, 16: 2, 17: 2, 18: 2, 19: 1, 20: 2,
    21: 3, 22: 3, 23: 3, 24: 2, 25: 3, 26: 2, 27: 2, 28: 2, 29: 3, 30: 3, 31: 2, 32: 2,
    33: 3, 34: 2, 35: 2, 36: 2, 37: 2,
    38: 1, 39: 1, 40: 2, 41: 1,
}

# Quién tenía previsto cada issue en el backlog original.
PLAN = {
    1: "DevOps", 2: "DevOps", 3: "DevOps", 4: "PO", 5: "PO", 6: "Conocimiento", 7: "Conocimiento",
    8: "Aplicación", 9: "Aplicación", 10: "Conocimiento", 11: "Conocimiento", 12: "Conocimiento",
    13: "DevOps", 14: "Conocimiento", 15: "PO", 16: "Conocimiento", 17: "Conocimiento",
    18: "Aplicación", 19: "PO", 20: "DevOps", 21: "Conocimiento", 22: "Conocimiento",
    23: "Aplicación", 24: "Aplicación", 25: "PO", 26: "Aplicación", 27: "PO", 28: "Aplicación",
    29: "Aplicación", 30: "PO", 31: "DevOps", 32: "DevOps", 33: "DevOps", 34: "DevOps", 35: "PO",
    36: "Aplicación", 37: "Conocimiento", 38: "PO", 39: "PO", 40: "PO", 41: "Todos",
}
ROLES = {
    "PO": "Product Owner", "Conocimiento": "Ingeniero(a) de conocimiento",
    "Aplicación": "Desarrollador(a) de aplicación", "DevOps": "DevOps y QA", "Todos": "Todos",
}

AQUI = Path(__file__).resolve().parent
RE_CIERRA = re.compile(r"(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)", re.I)


# ============================================================ datos de GitHub

def gh(*args):
    try:
        resultado = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8")
    except FileNotFoundError:
        sys.exit("No encuentro gh. Instálalo desde https://cli.github.com y corre: gh auth login")
    if resultado.returncode != 0:
        raise RuntimeError(resultado.stderr.strip())
    return json.loads(resultado.stdout)


def cargar_github():
    repo = gh("repo", "view", "--json", "nameWithOwner,url")
    issues = gh("issue", "list", "--state", "all", "--limit", "500", "--json",
                "number,title,state,labels,milestone,assignees,author,closedAt,url")
    campos = "number,title,state,author,mergedAt,url,body,reviews,additions,deletions"
    try:
        prs = gh("pr", "list", "--state", "all", "--limit", "500", "--json", campos + ",closingIssuesReferences")
    except RuntimeError:
        prs = gh("pr", "list", "--state", "all", "--limit", "500", "--json", campos)
    return {"repo": repo, "issues": issues, "prs": prs}


# ============================================================ análisis

def usuario(persona):
    return (persona or {}).get("login")


IGNORADOS_VISTOS = set()


def es_bot(persona):
    quien = str(usuario(persona) or "")
    bot = (not persona or persona.get("is_bot") or quien.endswith("[bot]")
           or quien.startswith("app/") or quien.lower() in IGNORAR)
    if bot and quien:
        IGNORADOS_VISTOS.add(quien)
    return bot


def issues_que_cierra(pr):
    numeros = {r["number"] for r in pr.get("closingIssuesReferences") or []}
    numeros |= {int(n) for n in RE_CIERRA.findall(pr.get("body") or "")}
    return numeros


def redondear(puntos):
    """Porcentajes enteros que suman exactamente 100 (método del mayor residuo)."""
    total = sum(puntos.values())
    if total == 0:
        return {k: 0 for k in puntos}
    exactos = {k: v * 100 / total for k, v in puntos.items()}
    base = {k: int(v) for k, v in exactos.items()}
    faltan = 100 - sum(base.values())
    for k in sorted(exactos, key=lambda k: exactos[k] - base[k], reverse=True)[:faltan]:
        base[k] += 1
    return base


def analizar(datos, contar_abiertos=False):
    issues = {i["number"]: i for i in datos["issues"]}
    prs = {p["number"]: p for p in datos["prs"]}
    integrados = sorted((p for p in prs.values() if p.get("mergedAt")), key=lambda p: p["mergedAt"])

    cierre = {}
    for pr in integrados:
        for n in issues_que_cierra(pr):
            if n in issues and n not in cierre:
                cierre[n] = pr

    for n, numero_pr in PR_DE_ISSUE.items():
        if n in issues and numero_pr in prs:
            cierre[n] = prs[numero_pr]

    personas = set()
    for pr in prs.values():
        if not es_bot(pr.get("author")):
            personas.add(usuario(pr["author"]))
        for r in pr.get("reviews") or []:
            if not es_bot(r.get("author")):
                personas.add(usuario(r["author"]))
    for i in issues.values():
        for a in i.get("assignees") or []:
            if not es_bot(a):
                personas.add(usuario(a))
    personas |= set(ENTREGADO_POR.values())
    personas.discard(None)

    entregas = defaultdict(list)
    compartidos, sin_entregar = [], []
    for n, issue in sorted(issues.items()):
        peso = PESOS.get(n, 1)
        if n in ENTREGADO_POR:
            quien, via = ENTREGADO_POR[n], "indicado a mano"
        elif n in cierre and not es_bot(cierre[n]["author"]):
            quien, via = usuario(cierre[n]["author"]), f"PR #{cierre[n]['number']}"
            if PR_DE_ISSUE.get(n) == cierre[n]["number"]:
                via += " (indicado a mano)"
        elif issue["state"] == "CLOSED" or contar_abiertos:
            asignados = [usuario(a) for a in issue.get("assignees") or [] if not es_bot(a)]
            quien, via = (asignados[0] if asignados else None), "asignación del issue"
        else:
            quien, via = None, ""
        ficha = {"numero": n, "titulo": issue["title"], "peso": peso, "via": via, "url": issue["url"],
                 "abierto": issue["state"] != "CLOSED"}
        if PLAN.get(n) == "Todos":
            compartidos.append(ficha)
        elif quien is None:
            sin_entregar.append(ficha)
        else:
            entregas[quien].append(ficha)
            personas.add(quien)

    cubiertos = {pr["number"] for pr in cierre.values()}
    sin_issue = defaultdict(list)
    for pr in integrados:
        if pr["number"] in cubiertos:
            continue
        if not (issues_que_cierra(pr) & set(issues)) and not es_bot(pr.get("author")):
            sin_issue[usuario(pr["author"])].append(pr)

    revisiones = defaultdict(dict)
    for pr in prs.values():
        for r in pr.get("reviews") or []:
            quien = usuario(r.get("author"))
            if quien and not es_bot(r.get("author")) and quien != usuario(pr.get("author")):
                revisiones[quien][pr["number"]] = pr

    puntos = {}
    for p in sorted(personas):
        puntos[p] = (
            sum(f["peso"] for f in entregas[p])
            + (sum(f["peso"] for f in compartidos) / len(personas) if personas else 0)
            + PESO_PR_SIN_ISSUE * len(sin_issue[p])
            + PESO_REVISION * len(revisiones[p])
        )

    roles = {}
    for p in sorted(personas):
        if p in PERSONAS:
            roles[p] = PERSONAS[p][1]
            continue
        conteo = defaultdict(int)
        for f in entregas[p]:
            if PLAN.get(f["numero"]) not in (None, "Todos"):
                conteo[ROLES[PLAN[f["numero"]]]] += 1
        roles[p] = max(conteo, key=conteo.get) if conteo else "(sin rol deducido)"

    return {
        "personas": sorted(personas), "roles": roles, "entregas": entregas, "compartidos": compartidos,
        "sin_issue": sin_issue, "revisiones": revisiones, "sin_entregar": sin_entregar,
        "puntos": puntos, "porcentajes": redondear(puntos), "issues": issues, "cierre": cierre,
    }


# ============================================================ informe

def nombre(p):
    return PERSONAS[p][0] if p in PERSONAS else p


def numero_de(x):
    return f"{x:g}"


def generar(datos, r, contar_abiertos):
    repo, url = datos["repo"]["nameWithOwner"], datos["repo"]["url"]
    L = []
    w = L.append

    w("# Informe de participación: Logic Detective, Diagnóstico y Farmacia\n")
    w("| | |\n|---|---|")
    w(f"| **Grupo** | {GRUPO} |")
    w(f"| **Repositorio** | [{repo}]({url}) |")
    if PROYECTO_URL:
        w(f"| **Tablero (GitHub Project)** | [{PROYECTO_URL}]({PROYECTO_URL}) |")
    w(f"| **Milestones** | [{url}/milestones]({url}/milestones) |")
    w(f"| **Tutor** | {TUTOR} |")
    w(f"| **Fecha de corte** | {date.today().strftime('%d/%m/%Y')} |")
    w("")
    w("> Este informe se generó con `docs/participacion.py` a partir de los issues, los pull requests y las "
      "revisiones del repositorio. Cada actividad tiene un enlace que se puede comprobar.\n")

    w("## 1. Resumen\n")
    w("| Integrante | Rol | Issues entregados | PRs sin issue | PRs ajenos revisados | Puntos | Participación |")
    w("|---|---|---:|---:|---:|---:|---:|")
    for p in r["personas"]:
        w(f"| {nombre(p)} (@{p}) | {r['roles'][p]} | {len(r['entregas'][p])} | {len(r['sin_issue'][p])} | "
          f"{len(r['revisiones'][p])} | {numero_de(round(r['puntos'][p], 1))} | **{r['porcentajes'][p]} %** |")
    w(f"| **Total** | | | | | **{numero_de(round(sum(r['puntos'].values()), 1))}** | **{sum(r['porcentajes'].values())} %** |")
    w("")
    w("`[COMPLETAR]` Dos o tres frases de valoración general del trabajo del grupo.\n")

    w("## 2. Cómo se calculó la participación\n")
    w("El porcentaje es la parte de los puntos totales que reunió cada integrante:\n")
    w("- **Issues entregados.** Cada issue vale su peso: 1 (pequeño), 2 (mediano) o 3 (grande). Se acredita a quien abrió el PR "
      "que lo cerró; si no hubo PR, a quien lo tenía asignado. Los pesos están en el anexo.")
    w(f"- **Revisiones.** Cada PR de otra persona que alguien revisó vale {numero_de(PESO_REVISION)} puntos, una sola vez por PR.")
    w(f"- **PRs sin issue.** Un PR integrado que no cerró ningún issue vale {numero_de(PESO_PR_SIN_ISSUE)} punto.")
    if r["compartidos"]:
        w("- **Trabajo de todos.** " + ", ".join(f"#{f['numero']}" for f in r["compartidos"])
          + ": se reparte a partes iguales entre los integrantes.")
    w("")
    w("No se miden horas ni líneas de código: son fáciles de inflar y no reflejan el esfuerzo de pensar, revisar o coordinar. "
      "Los pesos son una propuesta que el equipo revisó (ver el apartado 6).\n")

    w("## 3. Actividades por integrante\n")
    for p in r["personas"]:
        w(f"### {nombre(p)} (@{p}): {r['roles'][p]}, {r['porcentajes'][p]} %\n")
        w("**Issues entregados**\n")
        if r["entregas"][p]:
            w("| Issue | Título | Peso | Cómo se entregó |\n|---|---|---:|---|")
            for f in r["entregas"][p]:
                abierto = " (sigue abierto)" if f["abierto"] else ""
                via = f["via"]
                if via.startswith("PR #"):
                    numero_pr, _, resto = via[4:].partition(" ")
                    via = f"[PR #{numero_pr}]({url}/pull/{numero_pr})" + (f" {resto}" if resto else "")
                w(f"| [#{f['numero']}]({f['url']}) | {f['titulo']}{abierto} | {f['peso']} | {via} |")
        else:
            w("Ninguno.")
        w("")
        if r["sin_issue"][p]:
            w("**PRs integrados sin issue**\n")
            for pr in r["sin_issue"][p]:
                w(f"- [#{pr['number']}]({pr['url']}) {pr['title']}")
            w("")
        w("**Revisiones de PRs de otras personas**\n")
        if r["revisiones"][p]:
            for n in sorted(r["revisiones"][p]):
                pr = r["revisiones"][p][n]
                estados = sorted({x["state"] for x in pr["reviews"] if usuario(x.get("author")) == p})
                w(f"- [#{n}]({pr['url']}) {pr['title']} ({', '.join(e.lower() for e in estados)})")
        else:
            w("Ninguna.")
        w("")

    w("## 4. Diferencias con el plan original\n")
    cambios = []
    for p in r["personas"]:
        for f in r["entregas"][p]:
            previsto = PLAN.get(f["numero"])
            if previsto and ROLES[previsto] != r["roles"][p]:
                cambios.append(f"- El issue [#{f['numero']}]({f['url']}) estaba previsto para **{ROLES[previsto]}** y lo entregó "
                               f"**{nombre(p)}** ({r['roles'][p]}), {f['via']}.")
    extras = [r["issues"][n] for n in sorted(r["issues"]) if n not in PLAN]
    if cambios:
        w("\n".join(cambios) + "\n")
    if extras:
        w("**Issues que no estaban en el backlog original:**\n")
        for i in extras:
            entregado = next((nombre(p) for p in r["personas"] for f in r["entregas"][p] if f["numero"] == i["number"]), "sin entregar")
            w(f"- [#{i['number']}]({i['url']}) {i['title']}, entregado por {entregado}.")
        w("")
    if not cambios and not extras:
        w("No hubo cambios respecto al plan original.\n")
    w("`[COMPLETAR]` Explica brevemente por qué hubo estos cambios.\n")

    if r["sin_entregar"]:
        w("**Issues del backlog que no figuran como entregados:**\n")
        for f in r["sin_entregar"]:
            w(f"- [#{f['numero']}]({f['url']}) {f['titulo']}")
        w("")

    w("## 5. Anexo: todos los issues\n")
    w("| Issue | Título | Milestone | Previsto | Entregado por | Peso | Estado |")
    w("|---|---|---|---|---|---:|---|")
    entrega_de = {f["numero"]: p for p in r["personas"] for f in r["entregas"][p]}
    for n in sorted(r["issues"]):
        i = r["issues"][n]
        previsto = ROLES[PLAN[n]] if n in PLAN else "(adicional)"
        quien = "Todos" if PLAN.get(n) == "Todos" else nombre(entrega_de[n]) if n in entrega_de else "—"
        milestone = (i.get("milestone") or {}).get("title", "—")
        estado = "Cerrado" if i["state"] == "CLOSED" else "Abierto"
        w(f"| [#{n}]({i['url']}) | {i['title']} | {milestone} | {previsto} | {quien} | {PESOS.get(n, 1)} | {estado} |")
    w("")

    w("## 6. Revisión del equipo\n")
    w("Cada integrante confirma que leyó este informe y que refleja su participación.\n")
    w("| Integrante | Confirma | Fecha |\n|---|---|---|")
    for p in r["personas"]:
        w(f"| {nombre(p)} | `[ ]` | |")
    w("")
    return "\n".join(L)


# ============================================================ principal

def main():
    ap = argparse.ArgumentParser(description="Genera el informe de participación a partir de GitHub.")
    ap.add_argument("--datos", help="archivo JSON guardado antes (no usa gh)")
    ap.add_argument("--guardar-datos", action="store_true", help="guarda los datos de GitHub como evidencia")
    ap.add_argument("--contar-abiertos", action="store_true", help="cuenta también los issues abiertos con responsable")
    ap.add_argument("--salida", default=str(AQUI / "informe_participacion.md"))
    a = ap.parse_args()

    if a.datos:
        datos = json.loads(Path(a.datos).read_text(encoding="utf-8"))
    else:
        datos = cargar_github()
        if a.guardar_datos:
            (AQUI / "participacion_datos.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
            print("Datos guardados en docs/participacion_datos.json")

    resultado = analizar(datos, a.contar_abiertos)
    Path(a.salida).write_text(generar(datos, resultado, a.contar_abiertos), encoding="utf-8")
    print(f"Informe escrito en {a.salida}\n")
    for p in resultado["personas"]:
        print(f"  {p:<20} {resultado['porcentajes'][p]:>3} %   ({len(resultado['entregas'][p])} issues, "
              f"{len(resultado['revisiones'][p])} revisiones, {len(resultado['sin_issue'][p])} PRs sin issue)")
    print(f"\n  Total: {sum(resultado['porcentajes'].values())} %")
    if IGNORADOS_VISTOS:
        print("\nCuentas automáticas ignoradas:", ", ".join(sorted(IGNORADOS_VISTOS)))
    if resultado["sin_entregar"]:
        print("\nIssues sin entregar (no cuentan):", ", ".join(f"#{f['numero']}" for f in resultado["sin_entregar"]))
    if not PERSONAS:
        print("\nAviso: completa PERSONAS en el script para que aparezcan los nombres y los roles.")


if __name__ == "__main__":
    main()
