# Inventario de OneDrive observado en solo lectura

Fecha de observación: 2026-12-01. Las fechas y horas de elementos se conservan en UTC (`Z`), tal como las informó Microsoft Graph.

## Alcance y método

Se inspeccionó mediante el conector de OneDrive la carpeta `OOE_Project_Control` aportada para esta auditoría. La revisión se limitó a listar elementos y leer metadatos, permisos e historiales de versiones. No se crearon, editaron, movieron, restauraron ni eliminaron elementos externos.

El enlace compartido no se reproduce en el repositorio porque concede edición anónima. La identificación estable de los elementos se conserva en los registros del proveedor; este informe publica solo los datos necesarios para reproducir el contraste documental sin ampliar la exposición del enlace.

## Inventario de la raíz

| Elemento de OneDrive | Creado (UTC) | Hijos observados | Tamaño informado | Comparación con Git |
| --- | --- | ---: | ---: | --- |
| `01_Project_Execution/` | 2026-11-30 06:52:44Z | 0 | 0 B | Git contiene una guía, una plantilla y GATE-000; no es un espejo de la carpeta externa. |
| `02_Authorization_Evidence/` | 2026-11-30 06:52:47Z | 0 | 0 B | Git contiene una guía y una plantilla; no hay autorización externa observada. |
| `03_Reviewer_Custody/` | 2026-11-30 06:52:48Z | 0 | 0 B | Git contiene una guía y una plantilla; no hay registro externo de revisión o custodia observado. |
| `04_Independent_Register/` | 2026-11-30 06:52:49Z | 2 | 3.888 B | Git contiene guía y plantilla, pero todavía no referencia individualmente los dos archivos externos. |
| `05_Recovery_Quarantine/` | 2026-11-30 06:52:51Z | 1 | 2.665 B | Git contiene guía y plantilla, pero todavía no referencia individualmente el archivo externo. |
| `06_Recovery_Backup_2026-11-30/` | 2026-12-01 04:13:30Z | 0 | 0 B | Carpeta adicional fuera de las cinco correspondencias definidas en el repositorio. |

La raíz contiene seis carpetas, no cinco. La sexta estaba vacía en la observación y no se ha incorporado a la estructura normativa de Git porque no se ha determinado su función ni su alcance.

## Archivos observados

| Carpeta | Archivo | Tamaño | Creado y modificado (UTC) | Versiones | `quickXorHash` |
| --- | --- | ---: | --- | --- | --- |
| `04_Independent_Register/` | `OOE-SIM-WP01-001_CUSTODY_RESERVATION_TEST_ONLY.md` | 1.053 B | 2026-11-30 06:57:26Z | Solo `1.0` | `L82RS4KiysIikYjUyuSxoTHkGJQ=` |
| `04_Independent_Register/` | `OOE-SIM-WP01-001_OP04_ANCHOR_COMPARISON_TEST_ONLY.md` | 2.835 B | 2026-11-30 07:03:28Z | Solo `1.0` | `S6SWM1nkW60jKSOUjC/Z/XcP11I=` |
| `05_Recovery_Quarantine/` | `OOE-SIM-WP01-001_OP05_RECOVERY_TEST_ONLY.md` | 2.665 B | 2026-11-30 07:14:27Z | Solo `1.0` | `PBof2ONzw9KAp8gIlavtGRMH3kc=` |

Los nombres identifican expresamente los tres archivos como `TEST_ONLY`. `quickXorHash` es una huella informada por OneDrive para sincronización; no es un hash criptográfico y no acredita por sí sola integridad, autenticidad ni autoría. Que cada archivo muestre únicamente la versión `1.0` tampoco demuestra inmutabilidad ni ausencia de cambios por otros medios.

## Permisos y control

La raíz tiene un enlace de tipo `edit`, alcance `anonymous`, rol de escritura y sin fecha de caducidad. Las cinco carpetas y los tres archivos heredan ese permiso. También se observó una cuenta propietaria única en el OneDrive personal.

Por tanto, cualquier persona que obtenga el enlace puede modificar los elementos mientras el permiso permanezca vigente. La separación por carpetas no establece control de custodia ni independencia, y la ubicación `04_Independent_Register/` no puede considerarse un registro independiente basándose en estos permisos. No se cambió el enlace ni ningún permiso durante la auditoría.

## Límite de la lectura

El conector devolvió nombres, rutas, tamaños, fechas, huellas, versiones y permisos, pero no extrajo el cuerpo de los tres Markdown. La descarga de las copias de solo lectura quedó bloqueada por la política de salida del entorno y el navegador cloud no pudo abrir OneDrive. En consecuencia, no se ha verificado el contenido semántico, las firmas, las personas citadas ni la aplicabilidad de esos archivos a GATE-000.

## Resultado del contraste

- La correspondencia nominal de las cinco carpetas está confirmada.
- Las carpetas 01, 02 y 03 estaban vacías; no aportan originales de ejecución, autorización, revisión o custodia.
- Las carpetas 04 y 05 contienen tres documentos de prueba que el repositorio no inventariaba.
- El nombre `CUSTODY_RESERVATION` dentro de `04_Independent_Register/` exige aclarar su relación con `03_Reviewer_Custody/`; el nombre por sí solo no permite declarar que esté mal ubicado.
- Existe una sexta carpeta de respaldo, vacía en la observación, fuera del mapa vigente.
- El permiso de edición anónima heredado impide acreditar independencia, custodia e integridad con la evidencia disponible.

GATE-000 continúa abierto. Para completar C-04 y C-05 hace falta revisar el contenido de los originales, establecer qué documentos son evidencias autorizadas y aplicables, y aportar controles externos que resuelvan o justifiquen la edición anónima y la ausencia de separación verificable.
