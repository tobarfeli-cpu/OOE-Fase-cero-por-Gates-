# OOE — Fase cero por gates

Proyecto organizado en desarrollos cortos. Cada gate debe definir su objetivo, producir un entregable y registrar la evidencia necesaria para evaluar su cierre.

## Estructura del proyecto

```text
OOE-Fase-cero-por-Gates-/
├── README.md
├── AUDITORIA.md
├── 01_Project_Execution/
│   └── README.md
├── 02_Authorization_Evidence/
│   └── README.md
├── 03_Reviewer_Custody/
│   └── README.md
├── 04_Independent_Register/
│   └── README.md
└── 05_Recovery_Quarantine/
    └── README.md
```

## Correspondencia con OneDrive

La raíz lógica observada en la captura es `OOE_Project_Control/`. Se conservan sus cinco nombres en este repositorio para facilitar la correspondencia:

| Carpeta en OneDrive | Carpeta en el repositorio | Contenido previsto en Git |
| --- | --- | --- |
| `OOE_Project_Control/01_Project_Execution/` | [01_Project_Execution](01_Project_Execution/README.md) | Objetivos, prompts, entregables y criterios de aceptación por gate. |
| `OOE_Project_Control/02_Authorization_Evidence/` | [02_Authorization_Evidence](02_Authorization_Evidence/README.md) | Referencias a autorizaciones y a sus evidencias originales. |
| `OOE_Project_Control/03_Reviewer_Custody/` | [03_Reviewer_Custody](03_Reviewer_Custody/README.md) | Referencias de revisión, responsables y ubicación de registros de custodia. |
| `OOE_Project_Control/04_Independent_Register/` | [04_Independent_Register](04_Independent_Register/README.md) | Referencias a entradas de un registro externo cuya independencia debe verificarse. |
| `OOE_Project_Control/05_Recovery_Quarantine/` | [05_Recovery_Quarantine](05_Recovery_Quarantine/README.md) | Procedimientos y referencias de recuperación y cuarentena. |

La correspondencia es documental. No hay sincronización automática ni acceso a los archivos de OneDrive configurados. El contenido y los permisos de esas carpetas siguen pendientes de revisión.

## Flujo de trabajo propuesto

1. Asignar al gate un identificador único y registrar su objetivo, alcance y criterios de aceptación en `01_Project_Execution/`.
2. Desarrollar el entregable y registrar el SHA completo del commit que se revisará.
3. Relacionar las autorizaciones y evidencias disponibles mediante el mismo identificador en `02_Authorization_Evidence/`.
4. Referenciar la revisión y los registros de custodia en `03_Reviewer_Custody/`.
5. Referenciar la entrada externa correspondiente en `04_Independent_Register/`. Si hay una incidencia, documentar su seguimiento en `05_Recovery_Quarantine/`.
6. Registrar el resultado de cada criterio de aceptación y las referencias que justifican el cierre. Si falta una autorización o evidencia requerida, mantener el gate pendiente.

Usar referencias con identificador, ubicación y versión o fecha permite relacionar los documentos sin copiar todos los originales. Un SHA identifica una versión en Git; por sí solo no acredita autorización, custodia ni independencia.

## Estado actual

Se ha creado la estructura documental inicial. Todavía no se han registrado gates, autorizaciones, revisiones, entradas externas ni incidencias. Los nombres y propósitos se basan en la captura y deben contrastarse con los archivos reales de OneDrive.

La [auditoría del repositorio](AUDITORIA.md) distingue las correcciones locales de las comprobaciones externas pendientes.

## Desarrollo y comprobaciones

El repositorio contiene documentación; actualmente no requiere instalación de dependencias ni arranque de servicios y no dispone de pruebas de aplicación.

Desde la raíz del repositorio:

```sh
git status --short
git diff --check
git fsck --full
```

Revisar también que los enlaces relativos de los documentos apunten a archivos existentes. Estas comprobaciones verifican el repositorio, pero no el contenido ni los permisos de OneDrive.
