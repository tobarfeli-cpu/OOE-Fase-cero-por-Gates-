# 04 — Referencias al registro independiente

Correspondencia: `OOE_Project_Control/04_Independent_Register/` en OneDrive.

Esta carpeta contiene referencias al registro externo. La copia de un registro dentro del mismo repositorio no acredita su independencia.

## Información por referencia

- Identificador de la entrada externa y del gate relacionado.
- Ubicación del registro original y responsable que lo mantiene.
- Fecha y versión de la entrada.
- Entregable o SHA completo del commit relacionado.
- Referencias de autorización y revisión asociadas.
- Estado de verificación de la entrada y de los controles de independencia.

Queda pendiente identificar el registro original y comprobar quién puede modificarlo, cómo se conserva su historial y qué separación existe respecto de la ejecución y la revisión. Una carpeta separada en OneDrive tampoco demuestra esa separación por sí sola.

Usar la [plantilla de referencia](PLANTILLA.md) para relacionar cada entrada externa con su gate.

OneDrive contiene `OOE-SIM-WP01-001_CUSTODY_RESERVATION_TEST_ONLY.md` y `OOE-SIM-WP01-001_OP04_ANCHOR_COMPARISON_TEST_ONLY.md`. Las copias revisadas documentan una reserva provisional y una comparación retrospectiva dentro del ejercicio. El ancla bajo control independiente queda pendiente en la simulación. Al cierre de GATE-000, OneDrive mostró únicamente acceso de propietario en ambos archivos. Véase el [inventario observado](../ONEDRIVE_INVENTARIO.md).

## Seguimiento de GATE-001

El 1 de diciembre de 2026 (21:49 PST) se volvió a consultar el listado y los permisos de OneDrive en solo lectura. El registro contenía los mismos dos archivos `TEST_ONLY`, con tamaños y huellas `quickXorHash` iguales a los del inventario. OneDrive mostró únicamente a Felipe Tobar como propietario de la carpeta y de ambos archivos.

C-04 sigue pendiente. La próxima comprobación es contrastar la revisión, la huella y los permisos de una referencia de versión bajo control separado del operador, cuando esté disponible. El piloto sigue en espera. [Evidencia pendiente de GATE-001](../01_Project_Execution/GATE-001-validacion-wp01.md#evidencia-para-el-piloto)

[Volver al mapa del repositorio](../README.md)
