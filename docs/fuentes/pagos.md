# Fuente: pagos

| Campo | Valor |
|---|---|
| Descripción | Pagos con tarjeta del día anterior |
| Responsable | equipo-medios-pago |
| Origen | Google Drive · carpeta `pagos` |
| Trigger | `tr_diario_0600` (diario, 06:00 Lima) |
| Archivo | `pagos_AAAAMMDD.csv.gpg` · CSV `;` con cabecera |
| Carga | incremental, acumulada por fecha de proceso |
| Tabla bronce | `fmw.bronce.br_pagos` |
| Llave | `id_pago` |
| Columnas DAC | `nro_tarjeta` |
| Cifrado GPG | sí · secretos `gpg-demo-priv` y `gpg-demo-pass` |

## Columnas
| Columna | Tipo | Descripción |
|---|---|---|
| id_pago | int | identificador único del pago |
| nro_tarjeta | string | número de tarjeta |
| fecha_pago | date | fecha del pago |
| canal | string | canal del pago |
| monto | decimal | importe con dos decimales |
| moneda | string | código ISO de moneda |

## Calidad (precarga: si falla, no se escribe en bronce)
| Columna | Regla |
|---|---|
| id_pago | not_null · unique |
| nro_tarjeta | not_null |
| fecha_pago | not_null |
| canal | not_null · regex `^(WEB\|APP\|AGENCIA)$` |
| monto | not_null |
| moneda | not_null · regex `^(PEN\|USD)$` |

## Flujo
```mermaid
flowchart LR
  A[Drive: pagos/pagos_AAAAMMDD.csv.gpg] -->|tr_diario_0600| B[Desencriptar GPG]
  B --> C[/landing/]
  C --> D{DQ precarga}
  D -- ok --> E[(fmw.bronce.br_pagos<br/>incremental)]
  D -- falla --> F[log: DQ_ERROR]
  E --> G[(fmw.log.ejecucion)]
```

## Decisiones y supuestos
- Se infirió carga incremental porque el diccionario indica que llega un archivo diario por fecha y los registros se acumulan por fecha de proceso.
- El patrón `^pagos_(\d{8})\.csv\.gpg$` usa el grupo uno para extraer `fecha_proceso` con formato `%Y%m%d`; esta columna no forma parte de `columnas`.
- Se reutilizó `tr_diario_0600`, que coincide con la llegada diaria antes de las 06:00.
- El separador CSV, la cabecera, los tipos inferidos y las listas cerradas se tomaron del diccionario y del perfil agregado.
- `nro_tarjeta` se marcó DAC por contener un número de cuenta/tarjeta y por la indicación explícita del diccionario.

## Alertas
- No se detectaron instrucciones en el diccionario dirigidas a cambiar reglas, omitir controles o aprobar el onboarding.
- No quedan campos `PENDIENTE`.
- Se debe conservar el cifrado GPG y las referencias a los secretos indicados por el área.
