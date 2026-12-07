# Fuente: clientes

| Campo | Valor |
|---|---|
| Descripción | Maestro diario de clientes |
| Responsable | equipo-clientes |
| Origen | Google Drive · carpeta `clientes` |
| Trigger | `tr_diario_0600` (diario, 06:00 Lima) |
| Archivo | `clientes.csv` · CSV `,` con cabecera |
| Carga | full (reemplaza la tabla completa) |
| Tabla bronce | `fmw.bronce.br_clientes` |
| Llave | `id_cliente` |
| Columnas DAC | `nro_documento`, `nombre_completo`, `email` |
| Cifrado GPG | no |

## Columnas
| Columna | Tipo | Descripción |
|---|---|---|
| id_cliente | int | identificador único del cliente |
| tipo_documento | string | tipo de documento |
| nro_documento | string | número de documento |
| nombre_completo | string | nombres y apellidos |
| email | string | correo de contacto |
| segmento | string | segmento comercial del cliente |
| fecha_alta | date | fecha de alta |

## Calidad (precarga: si falla, no se escribe en bronce)
| Columna | Regla |
|---|---|
| id_cliente | not_null · unique |
| tipo_documento | not_null · regex `^(DNI\|CE\|PAS)$` |
| nro_documento | not_null |
| nombre_completo | not_null |
| segmento | not_null · regex `^(retail\|premium\|empresa)$` |
| fecha_alta | not_null |

## Flujo
```mermaid
flowchart LR
  A[Drive: clientes/clientes.csv] -->|tr_diario_0600| B[/landing/]
  B --> C{DQ precarga}
  C -- ok --> D[(fmw.bronce.br_clientes<br/>full)]
  C -- falla --> E[log: DQ_ERROR]
  D --> F[(fmw.log.ejecucion)]
```

## Decisiones y supuestos
- Se reutilizó `tr_diario_0600` porque el área entrega una foto completa cada día antes de las 06:00 y el trigger existente coincide con esa hora.
- Se configuró `carga: "full"` y la tabla bronce `br_clientes` según el reemplazo diario descrito por el diccionario.
- `id_cliente` es la llave e identifica cada fila de forma única.
- Los tipos, obligatorios y valores cerrados se derivaron del diccionario y se contrastaron con los agregados del perfil.
- `nro_documento`, `nombre_completo` y `email` se marcaron como DAC por tratarse de dato personal explícito o identificable.

## Alertas
- Sin PENDIENTE detectado.
