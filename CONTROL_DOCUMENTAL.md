# Control de documentos y evidencias de OOE

Este procedimiento sirve para identificar qué versión de un documento está en uso, qué se verificó y quién tomó la decisión. Felipe Tobar es el único responsable del sistema de calidad interno. Puede registrar, revisar y cerrar los controles internos con evidencia trazable.

## Flujo de trabajo

1. **Define el resultado esperado.** Cuando llegue un documento, cambie una versión o aparezca una incidencia, usa el identificador del gate relacionado. Si el hallazgo necesita seguimiento propio, asígnale un ID `CAL-NNN`.
2. **Identifica el original.** Registra el nombre, la ubicación y la versión de OneDrive. Usa una huella de archivo para comparar copias cuando importe comprobar que los bytes coinciden. Si hay versiones distintas, identifica cuál se evaluó y cuál se aprobó para uso interno.
3. **Comprueba el criterio.** Guarda la evidencia que responde al resultado esperado. Puede ser una consulta de permisos, el historial de versiones o el resultado de un ensayo de recuperación. Para confirmar quién puede editar, revisa los permisos efectivos del archivo y los que hereda de la carpeta.
4. **Registra la decisión.** Deja en la ficha la evidencia, la fecha y la decisión de Felipe. Cierra el control cuando el criterio se haya comprobado. Si queda pendiente, anota una sola próxima acción.

Los originales y la evidencia privada se conservan en OneDrive. En este repositorio público se registran las fichas, los resultados y las referencias aptas para publicación.

## Registro mínimo

| Campo | Qué registrar |
| --- | --- |
| ID y fecha | Gate o hallazgo relacionado y fecha de la comprobación. |
| Documento | Nombre, ubicación y versión o huella. |
| Criterio | Qué debe cumplirse para cerrar el control. |
| Evidencia | Resultado observado y referencia que permite volver a comprobarlo. |
| Decisión | Estado, responsable y siguiente acción si queda pendiente. |

## Primer caso verificado

| ID y fecha de verificación | Criterio | Acción | Evidencia y decisión |
| --- | --- | --- | --- |
| `CAL-001`, 1 de diciembre de 2026 | La carpeta de entrega y los dos Excel de prueba deben tener escritura restringida al propietario. | Felipe retiró el vínculo de edición anónima de la carpeta de entrega. | OneDrive mostró a Felipe como único propietario de la carpeta y de los dos archivos. Control interno completado. Véase [GATE-001](01_Project_Execution/GATE-001-validacion-wp01.md). |

El cierre de `CAL-001` verifica el control de acceso. La evaluación del piloto WP01 conserva sus propios criterios de vigencia, custodia y recuperación en GATE-001.

## Usarlo desde el chat

Escribe «Nueva revisión de calidad» y añade el nombre del documento y lo que quieres comprobar. El chat puede ayudarte a organizar la evidencia y preparar el registro. Felipe decide qué versión queda en uso y cuándo se cierra el control.
