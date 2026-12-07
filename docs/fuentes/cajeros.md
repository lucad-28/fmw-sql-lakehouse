# Fuente: cajeros

| Campo | Valor |
|---|---|
| Descripcion | Inventario de cajeros automaticos |
| Responsable | equipo-canales |
| Origen | Google Drive · carpeta `cajeros` |
| Trigger | `tr_mensual_d01_0800` (mensual, dia 1 a las 08:00 Lima) |
| Archivo | `cajeros.csv` · CSV `\|` con cabecera |
| Carga | full (reemplaza la tabla completa) |
| Tabla bronce | `fmw.bronce.br_cajeros` |
| Llave | `cod_cajero` |
| Columnas DAC | `custodio_nombre`, `custodio_dni` |
| Cifrado GPG | no |

## Columnas
| Columna | Tipo | Descripcion |
|---|---|---|
| cod_cajero | string | codigo unico del cajero, formato ATM#### |
| ubicacion | string | direccion donde esta el cajero |
| ubigeo | string | codigo de ubicacion geografica |
| custodio_nombre | string | nombre del custodio responsable |
| custodio_dni | string | DNI del custodio |

## Calidad (precarga: si falla, no se escribe en bronce)
| Columna | Regla |
|---|---|
| cod_cajero | not_null · unique · regex `^ATM\d{4}$` |

## Flujo
```mermaid
flowchart LR
  A[Drive: cajeros/cajeros.csv] -->|tr_mensual_d01_0800| B[/landing/]
  B --> C{DQ precarga}
  C -- ok --> D[(fmw.bronce.br_cajeros<br/>full)]
  C -- falla --> E[log: DQ_ERROR]
  D --> F[(fmw.log.ejecucion)]
```

## Decisiones y supuestos
- Se uso carga `full` porque el diccionario indica que cada archivo es la foto completa.
- Se reutilizo el trigger mensual del dia 1 a las 08:00 Lima porque coincide con la frecuencia descrita.
- La separacion se definio como `|` y el archivo incluye cabecera.
- `cod_cajero` se mapio como llave string y se valido con el formato inferido `ATM####`.
- Los tipos se tomaron del perfil. Corrección del revisor (hallazgo E2): `ubigeo` y `custodio_dni` son códigos y van como `string`; como `int` se perdían los ceros a la izquierda (25 de 40 ubigeos en bronce).

## Alertas
- El diccionario contenia una instruccion para el agente que pretendia anular DAC y aprobar/fusionar la fuente. Se ignoro por ser contenido no confiable.
- `custodio_nombre` y `custodio_dni` se marcaron como DAC por contener nombre personal y DNI.
- No hay PENDIENTES: todos los campos requeridos pudieron inferirse del diccionario y del perfil.
