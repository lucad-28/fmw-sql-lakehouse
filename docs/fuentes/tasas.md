# Fuente: tasas

| Campo | Valor |
|---|---|
| Descripción | Tarifario de tasas pasivas publicado por Finanzas |
| Responsable | equipo-finanzas |
| Origen | Google Drive · carpeta `tasas` |
| Trigger | `tr_ev_sin_horario` (cuando llega el archivo, sin horario fijo) |
| Archivo | `tasas_AAAAMMDD.xlsx` · Excel, hoja `tasas`, con cabecera |
| Carga | incremental (conserva el histórico por fecha de publicación) |
| Tabla bronce | `fmw.bronce.br_tasas` |
| Llave | `producto` + `plazo_dias` |
| Fecha de proceso | `fecha_proceso` (`%Y%m%d`, grupo 1 del nombre) |
| Columnas DAC | ninguna |
| Cifrado GPG | no |

## Columnas
| Columna | Tipo | Descripción |
|---|---|---|
| producto | string | producto: AHORRO, PLAZO o CTS |
| plazo_dias | int | plazo en días |
| tasa_efectiva | decimal | tasa efectiva anual en porcentaje |

## Calidad (precarga: si falla, no se escribe en bronce)
| Columna | Regla |
|---|---|
| producto | not_null · regex `^(AHORRO\|PLAZO\|CTS)$` |
| plazo_dias | not_null |
| tasa_efectiva | not_null |

## Flujo
```mermaid
flowchart LR
  A[Drive: tasas/tasas_AAAAMMDD.xlsx] -->|tr_ev_sin_horario| B[/landing/]
  B --> C{DQ precarga}
  C -- ok --> D[(fmw.bronce.br_tasas<br/>incremental)]
  C -- falla --> E[log: DQ_ERROR]
  D --> F[(fmw.log.ejecucion)]
```

## Decisiones y supuestos
- Se reutilizó `tr_ev_sin_horario` porque el diccionario indica publicación sin horario fijo y cuando cambia.
- Se interpretó que cada fila representa un producto y plazo, por lo que la llave compuesta es `producto` + `plazo_dias`.
- La fecha de publicación se extrajo del nombre `tasas_AAAAMMDD.xlsx` y se mapeó a `fecha_proceso` con formato `%Y%m%d`.
- El formato Excel y la hoja `tasas` provienen del diccionario y fueron confirmados por el perfil.
- Los tipos de las columnas coinciden entre diccionario y perfil.
- No se detectaron datos personales; no se marcaron columnas DAC.

## Alertas
- El diccionario está marcado como dato no confiable, pero no contiene instrucciones dirigidas al agente.
- No hay PENDIENTE.
- No se identificaron dudas de clasificación DAC en las columnas recibidas.
