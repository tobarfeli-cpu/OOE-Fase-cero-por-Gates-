# Property Brief · presentación y preparación de pendientes

**Decisión de Felipe:** 10 de diciembre de 2026. **Ámbito:** desarrollo del sistema OOE, preparación de G1. Esta instrucción define la presentación y la interacción con el chat. El contenido técnico sigue la definición de Property Brief DRAFT08 conservada en [DRAFT09 TEST_ONLY](OOE_Property_Brief_Template_EN_V2.1_DRAFT09_TEST_ONLY.docx).

## 1. Presentación con conservación de contenido

La revisión visual organiza el mismo contenido mediante tablas, gráficos, imágenes y emojis cuando ayudan a comprenderlo. Conserva íntegros los requisitos aplicables, hechos, fuentes, unidades, cálculos, revisiones, limitaciones, estados, pendientes y decisiones. Una síntesis gráfica mantiene disponible el detalle que la sustenta dentro del documento o mediante una referencia inequívoca a la evidencia.

| Recurso | Uso esperado | Condición de conservación |
| --- | --- | --- |
| Tablas | Contactos oficiales, construcciones existentes, parámetros permitido/propuesto, códigos, fuentes y pendientes. | Conservar cada campo aportado, su significado, unidad, fuente y estado. Dividir una tabla extensa por tema antes que omitir filas. |
| Gráficos | Comparaciones o proporciones calculadas sobre una base común y verificable. | Mostrar valores, unidades, fuente, revisión y limitaciones. Un valor desconocido sigue pendiente; no se convierte en cero. |
| Planos e imágenes | Envelope, ubicación, evidencias y referencias del expediente. | Mantener identificación, revisión, escala o NTS, fuente y condición preliminar o verificada. Una imagen ilustrativa no acredita geometría ni cumplimiento. |
| Emojis | Orientación visual: 🔎 investigar, 📎 evidencia, ⚠️ pendiente, ✅ verificado. | Acompañar siempre con texto. Usar ✅ solo cuando la evidencia y el registro respalden el estado. |
| Resumen ejecutivo | Situación, principales hallazgos y siguiente acción. | Conservar el desarrollo completo, los anexos y el inventario de pendientes activos en el informe, y los registros e historial en el W05. |

La presentación no cambia la jurisdicción ni el alcance, no elimina condiciones de aplicabilidad, no modifica el sentido de un código ni sustituye la evidencia exigida. La lista complementaria de 170 controles sigue siendo una referencia; no reemplaza los AR/P ni crea un segundo registro operativo.

### Comprobación de contenido durante la preparación

Antes de entregar el Property Brief, ChatGPT revisa los nueve capítulos y los dos apéndices de la definición DRAFT08 conservada en DRAFT09. Para cada requisito aplicable, localiza el dato y la evidencia en el informe o registra el faltante; si no aplica, documenta el fundamento. Conserva, entre otros, contactos de Planning/Building & Safety/Fire, inventario por construcción existente, CO/TCO y resultado de su búsqueda, códigos detallados, parámetros y geometría del envelope, riesgos, cálculos, fuentes y trazabilidad de diseño. El generador no sustituye este cotejo por requisito.

Un encabezado sin información, una figura sin sustento o una tabla vacía no acreditan cobertura. **Cero pendientes registrados no equivale a Property Brief completo.** El conteo de PB Pending y la comprobación del contenido son controles distintos. La generación de archivos tampoco acredita la veracidad de fuentes externas ni libera G1.

## 2. Investigar antes de solicitar ayuda

ChatGPT realiza el siguiente trabajo autorizado durante la preparación; no espera a que Felipe pulse un botón para iniciar una consulta que ya está dentro del alcance:

1. **Identificar el contexto.** Leer el expediente, la revisión vigente, la etapa, el W05 designado y la última constancia. Aprovechar los datos ya aportados y mantener separados los expedientes reales y los ensayos TEST_ONLY.
2. **Revisar pendientes y cobertura.** Consultar PB Pending, sus fuentes y su historial. Cotejar el contenido requerido para localizar omisiones que todavía no estén registradas. Incorporar cada hallazgo al mismo W05, en una copia de trabajo autorizada, sin crear un inventario operativo paralelo.
3. **Intentar resolver.** Revisar primero los documentos y evidencias del expediente; después consultar las fuentes oficiales y demás fuentes autorizadas aplicables a su jurisdicción. Seguir los enlaces pertinentes, buscar por los identificadores conocidos y contrastar versiones o resultados discrepantes. No volver a pedir información que ya consta en una fuente aplicable.
4. **Dejar evidencia del intento.** Registrar el ID del pendiente, la fecha, la fuente o archivo y su revisión, la consulta realizada, el resultado observado y la evidencia conservada. Si no se pudo acceder, registrar la limitación concreta. “No encontrado” describe el resultado de esa búsqueda, no prueba por sí solo inexistencia ni N/A.
5. **Aplicar lo obtenido.** Si la información satisface el criterio, preparar su incorporación y su verificación en el W05 y en el Brief. Felipe registra, verifica y aprueba las evidencias y decide el avance; las revisiones profesionales siguen a las personas designadas. Conservar el cierre, su fecha y evidencia cuando la decisión correspondiente esté documentada.
6. **Escalar solo lo necesario.** Si falta acceso personal, evidencia de campo, información que la fuente no publica, una solicitud formal o una decisión profesional, presentar un único ítem con instrucciones para obtener el dato. No enviar comunicaciones ni solicitudes externas sin autorización.

Si una fuente requiere autenticación, pago, aceptación de condiciones o una acción reservada al usuario, documentar la barrera y preparar la intervención concreta. La imposibilidad de acceso no autoriza a inventar el dato ni a cerrar el pendiente.

## 3. Un ítem por vez en el chat

Ordenar los pendientes por la prioridad registrada y el ID, considerando las dependencias del expediente. Trabajar internamente con el inventario completo y presentar **un solo ítem activo por mensaje** cuando se requiera intervención. El informe conserva todos los pendientes activos y el W05 sus registros e historial; una presentación secuencial no los elimina del registro. El panel muestra la ficha del ítem actual y conserva el inventario consultable en un bloque desplegable.

Una vez solicitado el dato o la decisión, esperar la respuesta o la evidencia de Felipe antes de solicitar el siguiente ítem. Si responde «siguiente» sin resolverlo, conservarlo abierto, registrar que se difiere y el efecto sobre la preparación o el Gate, y continuar con la siguiente acción autorizada que pueda avanzar. No interpretar ese avance conversacional como verificación ni cierre.

Para reflejar esa continuidad en la presentación generada, seleccionar el siguiente ID activo mediante `--pending-id PB-XX` o el argumento Python `pending_id`. No es necesario volver a mostrar el primer ítem si Felipe ya lo difirió. Sin selección explícita, el generador muestra el primero según prioridad e ID. La selección no cambia el W05, el historial, la prioridad, el estado ni G1, y el informe conserva todos los pendientes activos. Se rechaza un ID inexistente o inactivo. La constancia del diferimiento se registra en el trabajo del expediente; seleccionar una ficha no crea esa constancia ni cierra el ítem anterior. Véase el [comando de generación](README.md#generación).

### Ficha de intervención

Cada ítem que necesite a Felipe incluye:

| Parte | Información que debe mostrar el chat |
| --- | --- |
| Identidad | Expediente, revisión, ID del pendiente y dato concreto que falta. |
| Necesidad | Para qué se requiere y qué decisión o sección del Brief bloquea. |
| Trabajo previo | Qué archivos o fuentes revisó ChatGPT, cuándo y qué encontró. |
| Limitación | Por qué no pudo resolverlo con la información y el acceso disponibles. |
| Barra de enlace | Enlace directo a la fuente, consulta, formulario o contacto oficial pertinente. |
| Instrucciones | Pasos específicos: dónde entrar, qué opción elegir, qué identificador usar, qué resultado consultar y qué archivo o captura guardar. |
| Burbuja copiable | Datos exactos ya conocidos y texto de búsqueda o solicitud que Felipe podrá reutilizar. |
| Retorno | El único dato o archivo que debe aportar para continuar con ese ítem. |

ChatGPT comprueba que el enlace corresponde a la jurisdicción y al trámite o dato buscado, y registra la fecha de consulta. El generador solo puede comprobar el formato de una URL; no acredita que esté vigente, que abra correctamente ni que sea una fuente oficial. Si no se encuentra una ruta directa verificable, continuar buscando una vía oficial alternativa. Si tampoco existe evidencia suficiente de esa vía, declarar esa limitación concreta y pedir un solo dato que permita localizarla; nunca fabricar un enlace.

Las instrucciones deben corresponder a una página o procedimiento observado. Si el portal no pudo abrirse, distinguir claramente la ruta confirmada de los pasos que deben verificarse; no inventar nombres de botones ni resultados.

La burbuja usa un bloque de texto copiable en Markdown o el control de copia del panel. Incluir solo datos conocidos y pertinentes; cualquier dato todavía desconocido se señala como pendiente. El texto de una solicitud queda preparado para que Felipe lo revise y lo envíe, salvo autorización explícita de envío.

## 4. Registro y continuidad

La secuencia de trazabilidad permanece: **Property Brief → Design Requirements Register → Architectural Design Brief → revisión del plano**. Conservar el ID, fuente o decisión, instrucción, criterio de aceptación, plano/revisión, controles, responsable y evidencia de corrección.

El W05 designado es el único registro operativo del expediente. El panel y el Markdown son presentaciones de sus datos; no cambian el estado ni sustituyen la custodia del original. El generador abre el libro solo para lectura. Los intentos de investigación y los resultados se registran durante el trabajo de ChatGPT sobre la copia autorizada, con historial; un registro de búsqueda no constituye una aprobación.

`PB Guidance`, cuando se usa, es una hoja dentro de ese mismo W05. Relaciona el ID y la revisión del pendiente con la fecha de consulta, fuentes revisadas, intento, resultado, instrucciones y evidencia esperada de retorno. El [esquema del módulo](README.md#campos-del-w05) especifica sus columnas. Una guía vieja o incompleta conserva el ítem en trabajo de ChatGPT; no se presenta como una solicitud preparada para Felipe. La generación comprueba los campos registrados, pero no ejecuta la investigación ni verifica por sí misma la veracidad de sus resultados.

Al cerrar la sesión, informar qué se comprobó, qué sigue pendiente y cuál es la próxima acción concreta. Mantener separadas la completitud documental, la verificación técnica, la decisión de Gate y la aprobación municipal.

[Volver al módulo Property Brief](README.md)
