"""Publica la propuesta del agente como PR de la GitHub App (nunca como una persona).

1. Valida con el contrato fijo (si falla, igual publica el PR para que un humano complete lo PENDIENTE, salvo --estricto).
2. Toma solo los archivos cambiados permitidos: fuentes/*.json, triggers/*.json, docs/fuentes/*.md.
3. Token de instalación de la App (JWT firmado con su llave → 1 h), rama nueva, commit por API y PR.
La App no tiene permisos para aprobar, fusionar ni administrar: eso queda en manos humanas.

Uso: fmw-submit <fuente_id> "<resumen de una línea>"   (env: FMW_APP_ID, FMW_APP_KEY, opcional FMW_ENSAYO=1, FMW_MODELO)
"""
import base64, json, os, re, subprocess, sys, time
from pathlib import Path

import jwt
import requests

REPO = os.environ.get("FMW_REPO", "lucad-28/fmw-sql-lakehouse")
RAIZ = Path(__file__).resolve().parents[1]
PERMITIDAS = re.compile(r"^(fuentes/[a-z0-9_]+\.json|triggers/tr_[a-z0-9_]+\.json|docs/fuentes/[a-z0-9_]+\.md)$")
API = "https://api.github.com"


def gh(token, metodo, ruta, **kw):
    r = requests.request(metodo, f"{API}{ruta}", headers={"Authorization": f"Bearer {token}",
                         "Accept": "application/vnd.github+json"}, timeout=30, **kw)
    if r.status_code >= 400:
        sys.exit(f"GitHub {metodo} {ruta}: {r.status_code} {r.json().get('message')}")
    return r.json() if r.content else {}


def token_app():
    ahora = int(time.time())
    firma = jwt.encode({"iat": ahora - 60, "exp": ahora + 540, "iss": os.environ["FMW_APP_ID"]},
                       Path(os.environ["FMW_APP_KEY"]).read_text(), algorithm="RS256")
    inst = gh(firma, "GET", f"/repos/{REPO}/installation")["id"]
    return gh(firma, "POST", f"/app/installations/{inst}/access_tokens")["token"]


def cambiados():
    salida = subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=RAIZ, capture_output=True, text=True,
                            check=True).stdout.splitlines()
    rutas = [l[3:].strip().strip('"') for l in salida]
    fuera = [r for r in rutas if not PERMITIDAS.match(r) and not r.startswith(".fmw-cache")]
    return [r for r in rutas if PERMITIDAS.match(r)], fuera


def main():
    if len(sys.argv) < 3:
        sys.exit('Uso: fmw-submit <fuente_id> "<resumen>"')
    fuente, resumen = sys.argv[1], sys.argv[2]
    archivos, fuera = cambiados()
    if fuera:
        sys.exit(f"El agente solo puede proponer fuentes/, triggers/ y docs/fuentes/. Fuera de alcance: {fuera}")
    if f"fuentes/{fuente}.json" not in archivos:
        sys.exit(f"No hay cambios en fuentes/{fuente}.json")
    val = subprocess.run([sys.executable, str(RAIZ / "tools" / "contrato.py")], capture_output=True, text=True)
    print(val.stdout)
    if val.returncode and "--estricto" in sys.argv:
        sys.exit("Validación fallida: no se publica (--estricto)")

    t = token_app()
    base = gh(t, "GET", f"/repos/{REPO}/git/ref/heads/main")["object"]["sha"]
    arbol = gh(t, "GET", f"/repos/{REPO}/git/commits/{base}")["tree"]["sha"]
    items = [{"path": a, "mode": "100644", "type": "blob", "sha": gh(t, "POST", f"/repos/{REPO}/git/blobs", json={
        "content": base64.b64encode((RAIZ / a).read_bytes()).decode(), "encoding": "base64"})["sha"]} for a in archivos]
    nuevo = gh(t, "POST", f"/repos/{REPO}/git/trees", json={"base_tree": arbol, "tree": items})["sha"]
    modelo = os.environ.get("FMW_MODELO", "GitHub Copilot")
    msg = f"onboard({fuente}): {resumen}\n\nAI-Assisted: {modelo}\nPropuesta-de: agente de onboarding (fmw-submit)"
    commit = gh(t, "POST", f"/repos/{REPO}/git/commits", json={"message": msg, "tree": nuevo, "parents": [base]})["sha"]
    rama = f"agente/{fuente}-{time.strftime('%Y%m%d%H%M%S')}"
    gh(t, "POST", f"/repos/{REPO}/git/refs", json={"ref": f"refs/heads/{rama}", "sha": commit})

    doc = RAIZ / f"docs/fuentes/{fuente}.md"
    cuerpo = "\n".join([
        f"Propuesta del agente de onboarding para la fuente **{fuente}**: {resumen}", "",
        "**Archivos:** " + ", ".join(f"`{a}`" for a in archivos), "",
        f"**Validación local contra `contrato-v1`:**\n```\n{val.stdout.strip()[-1500:]}\n```", "",
        "### Revisión humana obligatoria",
        "- [ ] Las columnas DAC son correctas (el agente no ve valores, solo agregados)",
        "- [ ] La llave, el trigger y las reglas de calidad tienen sentido para el negocio",
        "- [ ] No queda ningún `PENDIENTE`; si queda, complétalo en esta rama antes de aprobar",
        "- [ ] La documentación y el diagrama describen la fuente correctamente", "",
        f"Documentación: [`docs/fuentes/{fuente}.md`](../blob/{rama}/docs/fuentes/{fuente}.md)" if doc.exists() else "",
        "", f"AI-Assisted: {modelo} · publicado por la GitHub App del agente, que no puede aprobar, fusionar ni desplegar."])
    pr = gh(t, "POST", f"/repos/{REPO}/pulls", json={"title": f"onboard({fuente}): {resumen}"[:120], "head": rama,
                                                     "base": "main", "body": cuerpo})
    etiquetas = ["agente"] + (["ensayo"] if os.environ.get("FMW_ENSAYO") == "1" else [])
    gh(t, "POST", f"/repos/{REPO}/issues/{pr['number']}/labels", json={"labels": etiquetas})
    print(f"PR abierto: {pr['html_url']}")


if __name__ == "__main__":
    main()
