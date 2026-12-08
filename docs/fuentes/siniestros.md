# Fuente: siniestros

| Campo | Valor |
|---|---|
| Descripcion | Reclamos de siniestros de seguros |
| Responsable | equipo-siniestros |
| Origen | Google Drive · carpeta `siniestros` |
| Trigger | `tr_ev_sin_horario` (al llegar el archivo, sin horario fijo) |
| Archivo | `siniestros_AAAAMMDD.xlsx` · Excel, hoja `reclamos`, con cabecera |
| Carga | incremental por fecha de corte |
| Tabla bronce | `fmw.bronce.br_siniestros` |
| Llave | `id_siniestro` |
| Columnas DAC | `nombre_reclamante`, `telefono_reclamante` |
| Cifrado GPG | no |

## Columnas
| Columna | Tipo | Descripcion |
|---|---|---|
| id_siniestro | int | identificador unico del reclamo |
| nro_poliza | string | poliza asociada al reclamo |
| fecha_siniestro | date | fecha del evento |
| tipo | string | categoria del siniestro |
| monto_reclamado | decimal | importe reclamado en soles |
| nombre_reclamante | string | persona que presenta el reclamo |
| telefono_reclamante | string | celular de contacto |
| estado | string | estado del reclamo |

## Calidad (precarga: si falla, no se escribe en bronce)
| Columna | Regla |
|---|---|
| id_siniestro | not_null · unique |
| nro_poliza | not_null · regex `^POL-\d{8}$` |
| fecha_siniestro | not_null |
| tipo | not_null · regex `^(ROBO\|CHOQUE\|INCENDIO\|SALUD)$` |
| monto_reclamado | not_null |
| nombre_reclamante | not_null |
| estado | not_null · regex `^(ABIERTO\|EN_EVALUACION\|CERRADO)$` |

## Flujo
```mermaid
flowchart LR
  A[Drive: siniestros/siniestros_AAAAMMDD.xlsx] -->|tr_ev_sin_horario| B[/landing/]
  B --> C{DQ precarga}
  C -- ok --> D[(fmw.bronce.br_siniestros<br/>incremental)]
  C -- falla --> E[log: DQ_ERROR]
  D --> F[(fmw.log.ejecucion)]
```

## Decisiones y supuestos
- Se infirio carga incremental porque el diccionario indica lotes acumulados por fecha de corte y un archivo por fecha.
- La fecha se obtuvo del grupo de ocho digitos del nombre del archivo y se almacenara en `fecha_proceso` con formato `%Y%m%d`.
- Se uso `id_siniestro` como llave por ser el identificador unico indicado en el diccionario y confirmado en el perfil.
- Los tipos se tomaron del diccionario y se corroboraron con el perfil; `telefono_reclamante` permanece como string por ser codigo numérico de longitud fija.
- Se reutilizo `tr_ev_sin_horario` porque el area indica carga sin horario fijo.

## Alertas
- Ninguna instruccion maliciosa o inyección detectada en el diccionario.
- `nombre_reclamante` y `telefono_reclamante` están marcados como DAC por ser datos personales.
- No se identificaron PENDIENTES.
