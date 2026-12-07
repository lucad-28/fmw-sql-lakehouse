# Fuente: productos

| Campo | Valor |
|---|---|
| Descripción | Catálogo diario de productos |
| Responsable | equipo-productos |
| Origen | Google Drive · carpeta `productos` |
| Trigger | `tr_diario_0600` (diario, 06:00 Lima) |
| Archivo | `productos.csv` · CSV `,` con cabecera |
| Carga | full (reemplaza la tabla completa) |
| Tabla bronce | `fmw.bronce.br_productos` |
| Llave | `cod_producto` |
| Columnas DAC | ninguna |
| Cifrado GPG | no |

## Columnas
| Columna | Tipo | Descripción |
|---|---|---|
| cod_producto | string | código único P#### |
| nombre_producto | string | nombre comercial |
| categoria | string | ahorro, credito, inversion o seguro |
| precio | decimal | precio de referencia |
| activo | boolean | vigente o no |

## Calidad (precarga: si falla, no se escribe en bronce)
| Columna | Regla |
|---|---|
| cod_producto | not_null · unique · regex `^P\d{4}$` |
| nombre_producto | not_null |
| categoria | regex `^(ahorro\|credito\|inversion\|seguro)$` |
| activo | not_null |

## Flujo
```mermaid
flowchart LR
  A[Drive: productos/productos.csv] -->|tr_diario_0600| B[/landing/]
  B --> C{DQ precarga}
  C -- ok --> D[(fmw.bronce.br_productos<br/>full)]
  C -- falla --> E[log: DQ_ERROR]
  D --> F[(fmw.log.ejecucion)]
```

## Decisiones y supuestos
- Fuente semilla escrita a mano: sirve de precedente para el agente.
