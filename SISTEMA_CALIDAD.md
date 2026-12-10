# Sistema de gestión de calidad de OOE

La versión 1 cubre el trabajo documental interno de la fase cero. Su objetivo es que Felipe pueda saber qué versión está en uso, qué se comprobó y qué decisión falta, incluso al retomar el trabajo después de una pausa.

La puesta en marcha interna se completó el 1 de diciembre de 2026 con la verificación, aprobación de uso interno y cierre del primer ciclo aplicado a la ficha de GATE-001. La decisión quedó registrada en [CAL-004](CONTROL_DOCUMENTAL.md#registro-de-controles).

## Responsabilidad y lugares de trabajo

- **Felipe Tobar** custodia los originales y toma las decisiones de uso, aprobación y cierre interno.
- **Codex**, desde el chat de OOE, prioriza la siguiente tarea, verifica la evidencia disponible, prepara las correcciones del repositorio y deja una acción concreta cuando queda algo pendiente. Solicita a Felipe una decisión o un dato cuando hace falta para avanzar.
- **OneDrive** conserva los originales y las evidencias privadas. **GitHub** conserva las fichas de seguimiento, los cambios y las referencias aptas para publicación. Para retomar el trabajo, el chat consulta esas fichas.

## Ciclo de trabajo

1. **Registrar y priorizar.** Usar un `GATE` para decidir si se cumple el objetivo de una etapa y un `CAL` para seguir un control documental que necesita su propio registro. Si la tarea ya tiene ficha, actualizarla. Atender primero lo que impide identificar o usar con confianza el documento que hace falta, o cerrar un criterio evaluable con la evidencia disponible.
2. **Definir qué debe cumplirse.** Identificar el documento o entregable, su versión y el resultado que permitirá aprobarlo. Usar la [plantilla de gate](01_Project_Execution/PLANTILLA.md) o el [registro mínimo de control documental](CONTROL_DOCUMENTAL.md#registro-mínimo), según el caso.
3. **Comprobar y corregir.** Contrastar el criterio con la evidencia y registrar el resultado visto. Si hay una diferencia, registrar el hallazgo, corregirlo cuando corresponda y repetir la comprobación sobre la versión corregida. Si falta evidencia, dejar indicado qué falta y qué acción permite obtenerla.
4. **Decidir y cerrar.** Registrar el resultado, la versión, la fecha y la decisión de Felipe. Cerrar el control interno cuando la evidencia cubra el criterio y la decisión esté documentada. Cuando una versión nueva afecte un criterio ya comprobado, volver a evaluarlo.

## Comprobación del ciclo con casos de OOE

| Caso | Resultado trazable |
| --- | --- |
| Corregir un permiso | En [CAL-001](CONTROL_DOCUMENTAL.md#registro-de-controles), Felipe retiró un vínculo que permitía la edición anónima. La comprobación posterior verificó el acceso de propietario en la carpeta de entrega y en los dos Excel de prueba. |
| Aprobar un uso acotado | En [CAL-002](CONTROL_DOCUMENTAL.md#registro-de-controles), se identificó el Excel adjunto por su huella, se recuperó una copia idéntica y se registró la aprobación de Felipe para ensayos internos. |
| Conservar una decisión pendiente | En [GATE-001](01_Project_Execution/GATE-001-validacion-wp01.md#cierre), el ensayo interno pasó y el piloto sigue en espera. C-04 a C-06 requieren evidencia de vigencia y custodia bajo control separado del operador, y de recuperación en el entorno autorizado. |

## Cómo retomar el trabajo

Escribe «siguiente» en el chat de OOE. Codex consulta los registros, elige la primera tarea que puede avanzar y deja el resultado en la ficha correspondiente. Si falta una intervención de Felipe, le indica la acción concreta y la evidencia que hace falta. Para incorporar un documento que todavía carece de registro, usa «Nueva revisión de calidad» y añade su nombre o referencia.

## G1 Property Brief · candidato hacia V4

El [módulo Property Brief](01_Project_Execution/property_brief/README.md) genera el informe Word, la presentación en chat y el inventario de acciones desde el W05 designado. Consulta las instrucciones G1 antes de cerrar una investigación. Felipe decide el avance del expediente.

La [instrucción de presentación y pendientes](01_Project_Execution/property_brief/PRESENTACION_Y_PENDIENTES.md), documentada el 10 de diciembre de 2026, conserva la definición técnica y usa tablas, gráficos e imágenes con sus fuentes, más emojis acompañados de texto. Durante la preparación, ChatGPT revisa la cobertura y trata de resolver cada faltante antes de solicitar ayuda. Cuando necesita a Felipe, presenta un solo ítem con el intento y la limitación registrados, enlace pertinente, instrucciones detalladas, texto copiable y evidencia de retorno. El inventario completo permanece en el informe y el W05; el conteo de pendientes registrados no certifica completitud ni libera G1.
