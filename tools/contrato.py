"""Descarga el contrato y el validador del repo del motor en una versión fija y los ejecuta.

El repo A no tiene copia propia del validador: así el agente no puede cambiar qué se acepta.
Uso: python tools/contrato.py   (o el comando fmw-validate)
"""
import subprocess, sys, urllib.request
from pathlib import Path

REPO_B = "lucad-28/fmw-ingesta"
VERSION = "contrato-v1"
ARCHIVOS = ["validate.py", "fuente.v1.schema.json", "trigger.v1.schema.json"]
RAIZ = Path(__file__).resolve().parents[1]
CACHE = RAIZ / ".fmw-cache" / VERSION


def descargar():
    CACHE.mkdir(parents=True, exist_ok=True)
    for a in ARCHIVOS:
        destino = CACHE / a
        if not destino.exists():
            url = f"https://raw.githubusercontent.com/{REPO_B}/{VERSION}/contrato/{a}"
            with urllib.request.urlopen(url, timeout=30) as r:
                destino.write_bytes(r.read())
    return CACHE / "validate.py"


if __name__ == "__main__":
    sys.exit(subprocess.call([sys.executable, str(descargar()), str(RAIZ)]))
