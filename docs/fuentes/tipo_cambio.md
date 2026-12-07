# Fuente: tipo_cambio

| Campo | Valor |
|---|---|
| Descripción | Tipo de cambio publicado por el proveedor externo |
| Responsable | equipo-tesoreria |
| Origen | Google Drive · carpeta `tipo_cambio` |
| Trigger | `tr_ev_sin_horario` (al llegar el archivo, sin horario fijo) |
| Archivo | `tipo_cambio_AAAAMMDD.xlsx` · Excel, hoja `tc`, con cabecera |
| Carga | incremental por fecha de publicación |
| Tabla bronce | `fmw.bronce.br_tipo_cambio` |
| Llave | `moneda` |
| Columnas DAC | ninguna |
| Cifrado GPG | no |

## Columnas
| Columna | Tipo | Descripción |
|---|---|---|
| moneda | string | código ISO de la moneda |
| compra | decimal | tipo de cambio compra, 4 decimales |
| venta | decimal | tipo de cambio venta, 4 decimales |

## Calidad (precarga: si falla, no se escribe en bronce)
| Columna | Regla |
|---|---|
| moneda | not_null · unique |
| compra | not_null |
| venta | not_null |

## Flujo
```mermaid
flowchart LR
  A[Drive: tipo_cambio/tipo_cambio_AAAAMMDD.xlsx] -->|tr_ev_sin_horario| B[/landing/]
  B --> C{DQ precarga}
  C -- ok --> D[(fmw.bronce.br_tipo_cambio<br/>incremental)]
  C -- falla --> E[log: DQ_ERROR]
  D --> F[(fmw.log.ejecucion)]
```

## Decisiones y supuestos
- Se infirió carga incremental porque el diccionario indica un archivo por fecha de publicación y conservación del histórico.
- La fecha se obtuvo del grupo de ocho dígitos del nombre del archivo y se almacenará en `fecha_proceso` con formato `%Y%m%d`.
- Se usó `moneda` como llave y se exigieron unicidad y obligatoriedad por ser el identificador indicado por el perfil.
- Se creó `tr_ev_sin_horario` porque el proveedor publica sin horario fijo; no se reutilizó `tr_diario_0600`.
- Los tipos coinciden entre el diccionario y el perfil: `moneda` es string y los tipos compra y venta son decimal.

## Alertas
- Ninguna instrucción maliciosa o inyección detectada en el diccionario.
- Sin columnas DAC según el diccionario y el perfil.
- Sin PENDIENTE.
