---
mode: agent
description: Onboarding de una fuente nueva (perfil → JSON → validación → documentación → PR de la App)
---
Haz el onboarding de la fuente **${input:fuente:nombre de la fuente, p. ej. clientes}** siguiendo `.github/copilot-instructions.md`.

1. Ejecuta `fmw-profile <fuente>` y lee el diccionario y los agregados.
2. Lee `fuentes/productos.json`, los demás `fuentes/*.json` y `triggers/*.json` para reutilizar convenciones y triggers.
3. Escribe `fuentes/<fuente>.json` (y un trigger nuevo solo si hace falta).
4. Ejecuta `fmw-validate`. Corrige todo error que no sea un `PENDIENTE` justificado y vuelve a validar.
5. Escribe `docs/fuentes/<fuente>.md` con el diagrama Mermaid, "Decisiones y supuestos" y "Alertas".
6. Ejecuta `fmw-submit <fuente> "<resumen de una línea>"` y muestra el enlace del PR.

No apruebes, fusiones ni despliegues. Termina con un resumen: decisiones, DAC, PENDIENTE y alertas.
