# OOE — Fase cero por gates

Proyecto organizado en desarrollos cortos. Cada gate debe definir su objetivo, producir un entregable y registrar la evidencia necesaria para evaluar su cierre.

Empieza por el [sistema de gestión de calidad](SISTEMA_CALIDAD.md) para conocer el alcance, las responsabilidades y cómo retomar el trabajo. El [procedimiento de control documental](CONTROL_DOCUMENTAL.md) contiene los campos y el registro de controles.

## Estructura del proyecto

```text
OOE-Fase-cero-por-Gates-/
├── README.md
├── AUDITORIA.md
├── CONTROL_DOCUMENTAL.md
├── ONEDRIVE_INVENTARIO.md
├── SISTEMA_CALIDAD.md
├── 01_Project_Execution/
│   ├── README.md
│   ├── PLANTILLA.md
│   ├── GATE-000-auditoria-inicial.md
│   └── GATE-001-validacion-wp01.md
├── 02_Authorization_Evidence/
│   ├── README.md
│   └── PLANTILLA.md
├── 03_Reviewer_Custody/
│   ├── README.md
│   └── PLANTILLA.md
├── 04_Independent_Register/
│   ├── README.md
│   └── PLANTILLA.md
├── 05_Recovery_Quarantine/
│   ├── README.md
│   └── PLANTILLA.md
├── scripts/
│   ├── auditar_documentacion.py
│   └── ensayar_recuperacion_wp01.py
└── tests/
    ├── test_auditar_documentacion.py
    └── test_ensayar_recuperacion_wp01.py
```

## Correspondencia con OneDrive

El 1 de diciembre de 2026 se inspeccionó en solo lectura la raíz `OOE_Project_Control/`. La correspondencia nominal de las cinco carpetas está confirmada, pero Git no es un espejo de OneDrive:

| Carpeta en OneDrive | Estado externo observado | Carpeta documental en Git |
| --- | --- | --- |
| `01_Project_Execution/` | Vacía. | [01_Project_Execution](01_Project_Execution/README.md): objetivos, entregables y criterios por gate. |
| `02_Authorization_Evidence/` | Vacía. | [02_Authorization_Evidence](02_Authorization_Evidence/README.md): referencias a autorizaciones. |
| `03_Reviewer_Custody/` | Vacía. | [03_Reviewer_Custody](03_Reviewer_Custody/README.md): referencias de revisión y custodia. |
| `04_Independent_Register/` | Dos Markdown `TEST_ONLY`. | [04_Independent_Register](04_Independent_Register/README.md): referencias de vigencia y custodia bajo la regla de operador único. |
| `05_Recovery_Quarantine/` | Un Markdown `TEST_ONLY`. | [05_Recovery_Quarantine](05_Recovery_Quarantine/README.md): incidencias de recuperación y cuarentena. |

La raíz externa contiene además `06_Recovery_Backup_2026-11-30/`, vacía en la observación y fuera del mapa vigente. El [inventario de OneDrive](ONEDRIVE_INVENTARIO.md) registra nombres, tamaños, fechas, huellas, versiones, permisos, límites y pendientes sin copiar ni modificar los originales.

Se revisó el contenido de las tres copias aportadas por el usuario. Sus tamaños y huellas `quickXorHash` coinciden con los metadatos de OneDrive. Tras el retiro del vínculo de edición anónima, la comprobación de cierre mostró únicamente acceso de propietario en la raíz, 04, 05 y los tres archivos auditados.

## Flujo de trabajo por gate

1. Asignar al gate un identificador único y registrar su objetivo, alcance y criterios de aceptación en `01_Project_Execution/`.
2. Desarrollar el entregable y registrar el SHA completo del commit que se revisará.
3. Relacionar las autorizaciones y evidencias disponibles mediante el mismo identificador en `02_Authorization_Evidence/`.
4. Referenciar la revisión y los registros de custodia en `03_Reviewer_Custody/`.
5. Referenciar la entrada externa correspondiente en `04_Independent_Register/`. Si hay una incidencia, documentar su seguimiento en `05_Recovery_Quarantine/`.
6. Registrar el resultado de cada criterio de aceptación y las referencias que justifican el cierre. Si falta una autorización o evidencia requerida, mantener el gate pendiente.

Usar referencias con identificador, ubicación y versión o fecha permite relacionar los documentos sin copiar todos los originales. El SHA de un commit identifica la versión de un registro. Para vincularlo al archivo evaluado, cotejar la revisión y el SHA-256 del archivo y registrar el resultado.

## Estado actual

Las cinco carpetas de Git disponen de guías y plantillas. El [GATE-000 — Auditoría inicial](01_Project_Execution/GATE-000-auditoria-inicial.md) se cerró el 1 de diciembre de 2026 para el alcance documental interno unipersonal. C-04 registra el contraste del inventario y el contenido. C-05 documenta la autorización interna, la custodia de los originales y los permisos efectivos de escritura. Los archivos de 04 y 05 documentan una simulación.

[GATE-001 — Validación interna de WP01](01_Project_Execution/GATE-001-validacion-wp01.md) está en revisión. Pasaron la lectura de G0 y la recuperación local del libro ficticio. La ficha registra las condiciones pendientes para evaluar un piloto.

Para retomar el trabajo en el chat de OOE, escribe «siguiente». El [sistema de gestión de calidad](SISTEMA_CALIDAD.md#cómo-retomar-el-trabajo) indica cómo se elige la próxima tarea.

La [auditoría del repositorio](AUDITORIA.md) distingue las correcciones locales de las comprobaciones externas pendientes.

## Desarrollo y comprobaciones

El proyecto contiene documentación y comprobadores que usan la biblioteca estándar de Python 3.9 o posterior. El [flujo Calidad documental](.github/workflows/calidad-documental.yml) ejecuta el comprobador y las pruebas en propuestas dirigidas a `main` y en cambios integrados en esa rama. El resultado aparece en las comprobaciones del PR y en [GitHub Actions](https://github.com/tobarfeli-cpu/OOE-Fase-cero-por-Gates-/actions/workflows/calidad-documental.yml).

Desde la raíz del repositorio:

```sh
python3 scripts/auditar_documentacion.py
python3 -B -m unittest discover -s tests -v
git status --short
git diff --check
git fsck --full
```

El [comprobador documental](scripts/auditar_documentacion.py) comprueba los documentos requeridos, los destinos de enlaces Markdown locales en formato `[texto](ruta)`, los ID de gates, sus estados y las casillas pendientes en gates cerrados. También señala las filas con un ID CAL repetido en el registro de controles. Devuelve un código distinto de cero si detecta errores y puede ejecutarse desde cualquier directorio.

No comprueba anclas, enlaces Markdown por referencia, URLs remotas ni la veracidad de las evidencias. Tampoco repite la inspección externa registrada en el inventario ni verifica el contenido o los permisos actuales de OneDrive.

La [suite de pruebas](tests/test_auditar_documentacion.py) comprueba casos válidos y errores de documentos, enlaces, gates y ejecución por consola. Usa directorios temporales y no modifica los documentos reales ni se conecta a OneDrive. `-B` evita generar archivos de caché durante las pruebas.

La [ficha de GATE-001](01_Project_Execution/GATE-001-validacion-wp01.md#repetir-el-ensayo-local) incluye el comando para repetir la recuperación local con el Excel ficticio verificado.
