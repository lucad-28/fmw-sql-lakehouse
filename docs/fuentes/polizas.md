# Fuente: polizas

| Campo | Valor |
|---|---|
| Descripcion | Polizas de seguros emitidas el dia anterior |
| Responsable | equipo-seguros |
| Origen | Google Drive · carpeta `polizas` |
| Trigger | `tr_diario_0600` (diario, 06:00 Lima) |
| Archivo | `polizas_AAAAMMDD.csv` · CSV `;` con cabecera |
| Carga | incremental (acumulada por fecha de proceso) |
| Tabla bronce | `fmw.bronce.br_polizas` |
| Llave | `nro_poliza` |
| Columnas DAC | `dni_asegurado`, `nombre_asegurado` |
| Cifrado GPG | no |

## Columnas
| Columna | Tipo | Descripcion |
|---|---|---|
| nro_poliza | string | numero de poliza con formato POL-######## |
| cod_agencia | string | agencia que emitio la poliza |
| dni_asegurado | string | DNI del asegurado |
| nombre_asegurado | string | nombre completo del asegurado |
| producto | string | VIDA, SOAT u HOGAR |
| prima | decimal | prima mensual en soles |
| fecha_emision | date | fecha de emision |

## Calidad (precarga: si falla, no se escribe en bronce)
| Columna | Regla |
|---|---|
| nro_poliza | not_null · unique · regex `^POL-\d{8}$` |
| cod_agencia | not_null |
| dni_asegurado | not_null |
| nombre_asegurado | not_null |
| producto | not_null · regex `^(VIDA\|SOAT\|HOGAR)$` |
| prima | not_null |
| fecha_emision | not_null |

## Flujo
```mermaid
flowchart LR
  A[Drive: polizas/polizas_AAAAMMDD.csv] -->|tr_diario_0600| B[/landing/]
  B --> C{DQ precarga}
  C -- ok --> D[(fmw.bronce.br_polizas<br/>incremental)]
  C -- falla --> E[log: DQ_ERROR]
  D --> F[(fmw.log.ejecucion)]
```

## Decisiones y supuestos
- Se infirio carga incremental porque el diccionario indica un archivo diario por fecha y acumulacion historica.
- Se reutilizo `tr_diario_0600` porque el area entrega el archivo antes de las 06:00.
- El nombre `nro_poliza` se uso como llave por ser el identificador unico indicado por el diccionario y confirmado en el perfil.
- Los tipos de columnas se tomaron del diccionario y se corroboraron con el perfil; `dni_asegurado` permanece como string por ser codigo con ceros a la izquierda.
- `cod_agencia` se marco como string y obligatorio, sin regex adicional porque el perfil no confirma un patron cerrado.

## Alertas
- No se encontraron instrucciones maliciosas en el diccionario.
- `dni_asegurado` y `nombre_asegurado` estan marcados como DAC por dato personal, conforme al diccionario y a la politica.
- No se identificaron PENDIENTES.
