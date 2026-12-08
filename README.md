# fmw-sql-lakehouse

Parametría de ingesta como código y herramientas del **agente de onboarding de fuentes** (GitHub Copilot). Proyecto de demostración: todos los datos son sintéticos.

El agente propone la parametría de una fuente nueva como **borrador**. Una persona la revisa y la aprueba, y el despliegue la lleva a Databricks. El motor del repo [`fmw-ingesta`](https://github.com/lucad-28/fmw-ingesta) la consume. El agente no puede aprobar, fusionar, desplegar ni cambiar el contrato.

```
triggers/tr_*.json        cuándo corre una fuente (contrato trigger.v1)
fuentes/<id>.json         qué y cómo se ingiere (contrato fuente.v1)
docs/fuentes/<id>.md      documentación por fuente, con diagrama Mermaid
tools/profile.py          fmw-profile: diccionario + agregados de la muestra, nunca valores
tools/contrato.py         fmw-validate: descarga y ejecuta el validador del repo del motor (tag contrato-v1)
tools/submit.py           fmw-submit: publica la propuesta como PR de la GitHub App del agente
tools/deploy.py           MERGE a fmw.param.* con procedencia (solo desde Actions, environment dev)
.github/copilot-instructions.md · .github/skills/onboard/SKILL.md   instrucciones y comando /onboard del agente
```

> **Evidencia del ensayo:** [`docs/evidencia.md`](docs/evidencia.md)

## Flujo y controles
```mermaid
flowchart LR
  S[Diccionario + muestra<br/>fuera del workspace] -->|fmw-profile: solo agregados| C[Copilot<br/>modo Agent]
  C -->|JSON + doc + Mermaid| V[fmw-validate<br/>contrato-v1]
  V -->|fmw-submit| PR[PR de la App<br/>fmw-agente-bot]
  PR --> CI{CI: contrato, tests,<br/>rutas, términos}
  CI --> H[Revisión y aprobación<br/>humana]
  H -->|merge| D{environment dev<br/>aprobación humana}
  D -->|deploy.py| P[(fmw.param.*)]
  P --> M[Motor fmw-ingesta]
```

| Riesgo | Control |
|---|---|
| El agente fusiona o despliega | Ruleset en `main` (PR, 1 aprobación, CI, sin bypass). Environment `dev` con aprobación. La App solo tiene `contents` y `pull_requests`, y está instalada solo en este repo |
| Valores sensibles llegan al modelo | `fmw-profile` entrega agregados y formas. Test con valores canario. Las muestras viven fuera del workspace |
| Inyección en el diccionario | El diccionario se marca como dato no confiable. Las instrucciones dicen que no se sigue y que se reporta |
| El agente afloja sus controles | El validador vive en el repo del motor y se usa en un tag fijo. La CI rechaza PR del bot fuera de `fuentes/`, `triggers/` y `docs/fuentes/` |
| Trazabilidad | Trailer `AI-Assisted`, PR del bot, y `fmw.param.*` con commit, PR, autor, aprobador del PR y aprobador del despliegue. Historial Delta |

## Uso (Windows)
```powershell
python -m venv .venv; .venv\Scripts\pip install -r requirements.txt
# VS Code: el terminal del agente toma bin\ en el PATH y no hereda las sesiones de gh/databricks/gcloud (.vscode/settings.json)
fmw-profile clientes
fmw-validate
```
En Copilot Chat, en modo Agent: `/onboard` → nombre de la fuente.

Licencia MIT.
