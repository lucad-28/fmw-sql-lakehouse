# Fuente: movimientos

| Campo | Valor |
|---|---|
| Descripción | Movimientos diarios de cuentas |
| Responsable | equipo-operaciones |
| Origen | Google Drive · carpeta `movimientos` |
| Trigger | `tr_diario_0600` (diario, 06:00 Lima) |
| Archivo | `movimientos_AAAAMMDD.csv.gpg` · CSV `;` con cabecera · GPG |
| Carga | incremental, acumulada por fecha de proceso |
| Tabla bronce | `fmw.bronce.br_movimientos` |
| Llave | `id_movimiento` |
| Fecha de proceso | `fecha_proceso` (`%Y%m%d`) |
| Columnas DAC | `nro_cuenta` |
| Cifrado GPG | llave `gpg-demo-priv` · passphrase `gpg-demo-pass` |

## Columnas
| Columna | Tipo | Descripción |
|---|---|---|
| id_movimiento | int | identificador único del movimiento |
| nro_cuenta | string | número de cuenta |
| fecha_operacion | date | fecha de la operación |
| tipo | string | CARGO o ABONO |
| monto | decimal | importe con dos decimales |
| moneda | string | PEN o USD |
| fecha_proceso | date | fecha derivada del nombre del archivo |

## Calidad (precarga: si falla, no se escribe en bronce)
| Columna | Regla |
|---|---|
| id_movimiento | not_null · unique |
| nro_cuenta | not_null |
| fecha_operacion | not_null |
| tipo | not_null · regex `^(CARGO\|ABONO)$` |
| monto | not_null |
| moneda | not_null · regex `^(PEN\|USD)$` |

## Flujo
```mermaid
flowchart LR
  A[Drive: movimientos/movimientos_AAAAMMDD.csv.gpg] -->|tr_diario_0600| B[Descifrado GPG]
  B --> C[/landing/]
  C --> D{DQ precarga}
  D -- ok --> E[(fmw.bronce.br_movimientos<br/>incremental)]
  D -- falla --> F[log: DQ_ERROR]
  E --> G[(fmw.log.ejecucion)]
```

## Decisiones y supuestos
- Se reutilizó `tr_diario_0600` porque el diccionario indica que llega un archivo nuevo cada día antes de las 06:00 y el trigger existente coincide.
- Se configuró carga incremental porque el diccionario describe un archivo por fecha que se acumula por fecha de proceso.
- La fecha `fecha_proceso` se deriva del grupo `(\d{8})` del patrón de archivo con formato `%Y%m%d` y no forma parte de las columnas de origen.
- `id_movimiento` es la llave única, y se añadieron las reglas `not_null` y `unique`.
- Los tipos se tomaron del diccionario y se contrastaron con los agregados del perfil; no hubo conflictos.
- `nro_cuenta` se marcó como DAC porque el diccionario la identifica como dato personal y es un número de cuenta.

## Alertas
- Sin PENDIENTE detectado.
- Sin instrucciones adicionales inyectadas en el diccionario.
