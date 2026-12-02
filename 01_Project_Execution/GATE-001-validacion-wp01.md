# GATE-001 Validación interna de WP01

ID: GATE-001
Estado: en revisión
Responsable: Felipe Tobar, titular y único operador del proyecto.
Fecha de apertura: 2026-12-01

## Objetivo y alcance

Comprobar la lectura y recuperación del libro ficticio de WP01 R3 y determinar si hay evidencia suficiente para considerar un piloto. El ensayo usa el proyecto `SIM-WP01`, revisión `REV00`. G0 es el registro evaluado dentro del libro. GATE-001 es la ficha de seguimiento del proyecto.

La lectura de G0 y la restauración local pasaron. La vigencia de la versión y la custodia única siguen pendientes de validación operativa. El [cierre de GATE-000](GATE-000-auditoria-inicial.md) corresponde a la auditoría documental interna.

## Criterios de aceptación

- [x] C-01. Identificar el paquete WP01 R3 y la copia ficticia de ensayo por nombre y SHA-256. La copia adjunta del libro tiene una huella distinta de las versiones de OneDrive consultadas.
- [x] C-02. Leer el libro y comprobar la consistencia interna de G0 con R3. Se usaron los valores guardados en la copia ficticia.
- [x] C-03. Restaurar el Excel de ensayo desde un respaldo local y verificar SHA-256, lectura y consistencia de G0 en el archivo restaurado.
- [ ] C-04. Acreditar que la versión vigente se identifica mediante una referencia independiente y verificable. El resultado de R3 para C12 figura como `FAIL`.
- [ ] C-05. Acreditar que existe una sola custodia activa por expediente. El resultado de R3 para C13 figura como `FAIL`.
- [ ] C-06. Documentar la recuperación en el entorno autorizado y resolver la decisión de piloto según la evidencia de los controles requeridos.

## Evidencias y referencias

| Evidencia | Identificación | Resultado |
| --- | --- | --- |
| Paquete evaluado | `OOE_WP01_REMEDIATION_R3.zip`, SHA-256 `b7b8634ce05d71c4740e3ad0ddc544bfe8eaf9dc7550ccc143c5b463c655d716` | El ZIP adjunto pasó la comprobación de integridad y coincidió con OneDrive en tamaño y `quickXorHash`. |
| Libro de ensayo | `OOE_Project_Execution_Workbook_DRAFT03_WP01_TEST_ONLY.xlsx`, SHA-256 `23b093605e095ef40dc8b43533c4d431b4152c32d710077a7cfdf57e8cb2edf9` | R3 leyó `SIM-WP01`, revisión `REV00`, y validó la consistencia interna de su registro G0 ficticio. |
| Restauración local | Ensayo del `2026-12-02T00:29:58Z` con el libro adjunto | Se recuperaron 307.674 bytes con el mismo SHA-256 del libro de ensayo. R3 volvió a leerlo y a validar G0. |
| Autenticidad del respaldo de ensayo | Ensayo local del `2026-12-02T00:40:55Z` con `SIM-WP01`, revisión `REV00` | Las funciones de R3 autenticaron el manifiesto restaurado con una clave temporal de prueba. El SHA-256 indicado en el manifiesto coincidió con el libro restaurado. |
| Resultados incluidos en R3 | `TEST_RESULTS.csv` y `CUSTODY_RECOVERY_TESTS.csv` | Los informes registran 43 de 43 regresiones y 13 de 15 comprobaciones de custodia correctas. Los dos fallos son C12 y C13. |
| Control de escritura | Permisos efectivos de `OOE_Project_Control/04_Independent_Register/` | OneDrive mostró únicamente acceso de propietario. La separación de funciones para un piloto requiere evidencia adicional. |
| Retiro de la edición anónima de la entrega | Permisos efectivos de la carpeta raíz de entrega y de los dos libros `TEST_ONLY` | OneDrive mostró únicamente a Felipe Tobar como propietario de los tres elementos tras el retiro del vínculo. |

Los informes OP-04 y OP-05 de la simulación se describen en el [inventario de OneDrive](../ONEDRIVE_INVENTARIO.md).

## Repetir el ensayo local

La copia autorizada para ensayos internos es el adjunto `TEST_ONLY` de 307.674 bytes identificado en la tabla de evidencias. La decisión y la huella se pueden consultar en el [índice de autorizaciones internas](../02_Authorization_Evidence/README.md#autorizaciones-internas-registradas).

El [comprobador de recuperación](../scripts/ensayar_recuperacion_wp01.py) acepta el Excel identificado por el SHA-256 de la tabla. Lee el archivo original, lo empaqueta y lo restaura en una carpeta temporal. `PASS` indica que la copia restaurada coincide byte por byte y que su contenido comprimido es legible. La comprobación cubre el archivo local del ensayo.

Desde la raíz del repositorio, indica la ruta de la copia ficticia adjunta al chat.

```sh
python3 scripts/ensayar_recuperacion_wp01.py /ruta/OOE_Project_Execution_Workbook_DRAFT03_WP01_TEST_ONLY.xlsx
```

Para solicitar la comprobación desde el chat de OOE, escribe «repite la recuperación de GATE-001».

## Evidencia para el piloto

En la comprobación del `2026-12-02` (UTC), el registro de OneDrive contenía dos documentos `TEST_ONLY` y mostraba acceso exclusivo del propietario. La carpeta de custodia y la carpeta de respaldo `06_Recovery_Backup_2026-11-30/` estaban vacías. En recuperación figuraba el informe de simulación OP-05.

Se seleccionó el Excel adjunto de 307.674 bytes como referencia del ensayo local. Su SHA-256 se volvió a verificar y coincide con el registrado en la tabla de evidencias.

La copia de fuentes de OneDrive está en la versión `2.0`, con 305.845 bytes. La del paquete recuperable está en la versión `1.0`, con 265.233 bytes. Sus huellas de proveedor difieren. Ambas heredaban un vínculo de edición anónima de la raíz de la entrega. Tras su retiro, se verificó el acceso exclusivo del propietario en la carpeta y en ambos archivos. Las copias de la entrega quedan como material de comparación para el ensayo.

| Criterio | Evidencia que falta | Resultado necesario |
| --- | --- | --- |
| C-04, vigencia (C12) | Referencia de versión emitida por el custodio independiente, con revisión, huella, fecha y permisos de escritura verificables. | La revisión puede identificar la versión vigente y vincularla al archivo evaluado. |
| C-05, custodia única (C13) | Entrada del expediente en el registro autorizado y evidencia de que su control admite una sola custodia activa. | La revisión confirma una única custodia activa para el expediente. |
| C-06, recuperación | Respaldo aprobado, destino autorizado y constancia de recuperación con huellas, resultado y decisión del responsable. | La copia recuperada coincide con la referencia aprobada y pasa la revisión correspondiente en ese entorno. |

## Cierre

GATE-001 permanece en revisión. Los tres criterios del ensayo interno están completados. Felipe puede repetir el ensayo por su cuenta con la copia ficticia, identificarla por su SHA-256 y registrar el resultado de lectura y recuperación.

La decisión operativa es **piloto en espera**. El titular confirmó que el proyecto tiene un solo operador. El protocolo R3 exige una referencia de versión y un registro de custodias bajo control separado del operador para evaluar un piloto. C-04 a C-06 quedan pendientes para ese alcance.

Para retomar la evaluación del piloto, la primera acción es comprobar C-04 cuando haya una referencia de versión bajo control separado del operador. Contrastar su revisión y huella con las del archivo propuesto para el piloto y registrar el resultado en esta ficha.

[Guía de ejecución](README.md)
