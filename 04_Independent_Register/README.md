# 04 — Registro de vigencia y custodia

Correspondencia: `OOE_Project_Control/04_Independent_Register/` en OneDrive.

Esta carpeta contiene referencias a los registros de vigencia y custodia. Para OOE, Felipe puede mantener y verificar ambos registros como operador único. OneDrive conserva los originales, las ubicaciones privadas y los datos del expediente.

## Información por referencia

- Identificador de la entrada externa y del gate relacionado.
- Ubicación del registro original y responsable que lo mantiene.
- Fecha y versión de la entrada.
- Entregable o SHA completo del commit relacionado.
- Referencias de autorización y revisión asociadas.
- Estado de verificación de la entrada y referencia a su historial.

## Comprobaciones para GATE-001

1. Identificar el registro designado y quién puede escribir. Conservar sus versiones previas. Asentar el nombre y revisión del archivo vigente, su SHA-256 y la fecha. Referenciar una versión exacta de OneDrive o un commit de GitHub cuando el contenido sea apto para publicación. Comparar el archivo evaluado con la referencia y documentar el resultado.
2. Antes de reservar custodia, buscar el identificador del expediente en el registro designado. Si ya figura activo, rechazar la segunda reserva. Si se reemplaza una custodia, registrar primero su cierre y luego la nueva. Conservar ambos asientos y comprobar al final que queda una sola custodia activa.
3. En una prueba con un expediente ficticio, intentar una segunda reserva y registrar el resultado. Para evaluar el piloto, comprobar también la entrada del expediente que se propone evaluar.

Usar la [plantilla de referencia](PLANTILLA.md) para relacionar cada entrada con su gate.

OneDrive contiene `OOE-SIM-WP01-001_CUSTODY_RESERVATION_TEST_ONLY.md` y `OOE-SIM-WP01-001_OP04_ANCHOR_COMPARISON_TEST_ONLY.md`. Las copias revisadas documentan una reserva provisional y una comparación retrospectiva dentro del ejercicio. La simulación se realizó con el protocolo histórico. Al cierre de GATE-000, OneDrive mostró únicamente acceso de propietario en ambos archivos. Véase el [inventario observado](../ONEDRIVE_INVENTARIO.md).

## Seguimiento de GATE-001

El 1 de diciembre de 2026 (21:49 PST) se volvió a consultar el listado y los permisos de OneDrive en solo lectura. El registro contenía los mismos dos archivos `TEST_ONLY`, con tamaños y huellas `quickXorHash` iguales a los del inventario. OneDrive mostró únicamente a Felipe Tobar como propietario de la carpeta y de ambos archivos.

C-04 sigue pendiente. La próxima comprobación es fijar la referencia vigente, cotejar la revisión y el SHA-256 y registrar el resultado. El piloto sigue en espera. [Evidencia pendiente de GATE-001](../01_Project_Execution/GATE-001-validacion-wp01.md#evidencia-para-el-piloto)

[Volver al mapa del repositorio](../README.md)
