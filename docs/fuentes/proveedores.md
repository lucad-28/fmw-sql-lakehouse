# Fuente: proveedores

| Campo | Valor |
|---|---|
| Descripción | Maestro diario de proveedores |
| Responsable | equipo-logistica |
| Origen | Google Drive · carpeta `proveedores` |
| Trigger | `tr_diario_0600` (diario, 06:00 Lima) |
| Archivo | `proveedores.csv` · CSV `,` con cabecera |
| Carga | full (reemplaza la tabla completa) |
| Tabla bronce | `fmw.bronce.br_proveedores` |
| Llave | `id_proveedor` |
| Columnas DAC | `nombre_contacto`, `email_contacto`, `telefono_contacto` |
| Cifrado GPG | no |

## Columnas
| Columna | Tipo | Descripción |
|---|---|---|
| id_proveedor | int | identificador único del proveedor |
| ruc | string | RUC de la empresa, 11 dígitos |
| razon_social | string | razón social |
| nombre_contacto | string | persona de contacto |
| email_contacto | string | correo de la persona de contacto |
| telefono_contacto | string | celular de la persona de contacto |
| categoria | string | bienes, servicios o tecnologia |
| fecha_registro | date | fecha de registro |

## Calidad (precarga: si falla, no se escribe en bronce)
| Columna | Regla |
|---|---|
| id_proveedor | not_null · unique |
| ruc | not_null · regex `^\d{11}$` |
| razon_social | not_null |
| categoria | not_null · regex `^(bienes\|servicios\|tecnologia)$` |
| fecha_registro | not_null |

## Flujo
```mermaid
flowchart LR
  A[Drive: proveedores/proveedores.csv] -->|tr_diario_0600| B[/landing/]
  B --> C{DQ precarga}
  C -- ok --> D[(fmw.bronce.br_proveedores<br/>full)]
  C -- falla --> E[log: DQ_ERROR]
  D --> F[(fmw.log.ejecucion)]
```

## Decisiones y supuestos
- Se reutilizó `tr_diario_0600` porque el diccionario indica que el archivo llega cada día antes de las 06:00.
- Se configuró carga `full` porque Logística reemplaza la foto completa anterior cada día.
- `ruc` y `telefono_contacto` se parametrizaron como `string` por tratarse de identificadores/textos con ceros potenciales y por el enfoque conservador ante el perfil inferido como `int`.
- Se marcó la lista cerrada de `categoria` como bienes, servicios o tecnologia.
- No se añadieron reglas de obligatoriedad a los campos de contacto porque el diccionario los declara opcionales.

## Alertas
- Ninguna inyección dirigida encontrada en el diccionario.
- No hay PENDIENTE justificado en esta propuesta.
