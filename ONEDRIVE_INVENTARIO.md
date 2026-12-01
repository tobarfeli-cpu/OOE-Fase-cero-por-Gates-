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
| `04_Independent_Register/` | 2026-11-30 06:52:49Z | 2 | 3.888 B | Git contiene guía y plantilla. Los dos archivos externos se identifican y revisan abajo. |
| `05_Recovery_Quarantine/` | 2026-11-30 06:52:51Z | 1 | 2.665 B | Git contiene guía y plantilla. El archivo externo se identifica y revisa abajo. |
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

## Contraste de las copias adjuntas

El conector de OneDrive facilitó los metadatos sin extraer el cuerpo de los tres Markdown. Se leyeron las copias adjuntadas por el usuario y se calculó `quickXorHash` sobre sus bytes. Los nombres, tamaños y hashes coincidieron en los tres casos con el listado actualizado de OneDrive. Los SHA-256 de abajo identifican las copias leídas y se calcularon localmente. OneDrive proporcionó `quickXorHash` para la comparación remota.

| Copia | SHA-256 local |
| --- | --- |
| OP-03, reserva de custodia | `80068c6b95110348118c34d3d31afe39a78da97f3076e5f071cceb79ee00a427` |
| OP-04, comparación de anclas | `ef4c544ab70eedd3117d4d10f112d270d293f5b165f4beb6862733fb19f3ce5f` |
| OP-05, recuperación | `0fd53e70d48f76ed240bf5dfa71e6402591f84235bacea5a7d829a9710cb990d` |

## Revisión del contenido

Los tres documentos se refieren al ejercicio `OOE-SIM-WP01-001` y a la reserva `CUST-SIM-WP01-001`. Los informes OP-04 y OP-05 indican que la suite usó el identificador de prueba `SIM-WP01`. La relación con la reserva es documental y la designación de un segundo revisor sigue pendiente de aceptación y permisos según los informes.

| Documento | Hallazgo | Aplicación a GATE-000 |
| --- | --- | --- |
| OP-03 | La reserva provisional señala `03_Reviewer_Custody/` como ubicación reservada y describe `04_Independent_Register/` como registro provisional bajo control del operador. Declara que la reserva no generó un `HEAD` ni una clave. | Explica la ubicación del documento de reserva en el registro provisional. Falta acreditar la custodia operativa y la aceptación independiente. |
| OP-04 | La comparación simulada se hizo retrospectivamente con observaciones de la prueba. El informe registra 13 de 15 comprobaciones correctas en cada ejecución. C12 y C13 fallaron ante la reversión coordinada y la duplicación de custodia, respectivamente. | Identifica dos fallos declarados y deja pendiente un ancla previa bajo control independiente. |
| OP-05 | El informe describe un ensayo de recuperación con datos sintéticos. Registra 7 de 7 comprobaciones correctas en C05–C11 y 13 de 15 en total. C12 y C13 volvieron a fallar. | Documenta un ensayo de recuperación. La aceptación operativa y la liberación formal quedan pendientes según el informe. |

La verificación de esta auditoría abarcó los Markdown y su concordancia con el inventario. La ejecución de la suite de custodia y la integridad de los artefactos citados constan como afirmaciones de los informes.

## Resultado del contraste

- La correspondencia nominal de las cinco carpetas está confirmada.
- Las carpetas 01, 02 y 03 estaban vacías; no aportan originales de ejecución, autorización, revisión o custodia.
- Las carpetas 04 y 05 contienen tres documentos de prueba que se contrastaron con las copias adjuntas.
- OP-03 identifica 03 como ubicación reservada y 04 como registro provisional. El listado actualizado volvió a mostrar 03 vacía.
- Existe una sexta carpeta de respaldo, vacía en la observación, fuera del mapa vigente.
- El permiso de edición anónima heredado impide acreditar independencia, custodia e integridad con la evidencia disponible.

C-04 se completó con este contraste. C-05 sigue pendiente de una autorización aplicable, la aceptación y custodia documentadas y un registro con controles de escritura e independencia verificables.
