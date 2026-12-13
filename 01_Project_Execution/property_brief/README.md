# G1 Property Brief · candidato hacia OOE IPD V4

Esta revisión conserva la definición técnica de Property Brief DRAFT08 contenida en DRAFT09 TEST_ONLY. La mejora de presentación usa tablas, gráficos, imágenes y emojis cuando ayudan a documentar el contenido, sin reducir requisitos, fuentes, cálculos, limitaciones ni pendientes. Felipe Tobar conserva la decisión de avance. El informe presenta evidencia y pendientes del W05 designado del expediente.

La instrucción de Felipe del 10 de diciembre de 2026 queda desarrollada en [Presentación y preparación de pendientes](PRESENTACION_Y_PENDIENTES.md): ChatGPT investiga primero y solicita la intervención necesaria un ítem por vez, con enlace, instrucciones detalladas y texto copiable.

## Generación

Desde la raíz del repositorio, con Python 3.10 o posterior:

```bash
python -m pip install -r 01_Project_Execution/property_brief/requirements.txt
python scripts/property_brief.py /ruta/privada/W05.xlsx /ruta/privada/Property_Brief.docx
```

Por defecto, la ficha de chat y del panel muestra el primer pendiente activo según prioridad e ID. Si Felipe difiere expresamente ese ítem, registrar esa indicación y seleccionar el siguiente pendiente activo que pueda avanzar. Por ejemplo, si `PB-02` sigue activo:

```bash
python scripts/property_brief.py /ruta/privada/W05.xlsx /ruta/privada/Property_Brief_REV01.docx --pending-id PB-02
```

La llamada Python equivalente admite `generate(w05, output, pending_id='PB-02')`; `pending_id=None` conserva la selección por defecto. La opción solo selecciona la ficha presentada: no cambia prioridades, estados, historial, W05 ni decisiones de Gate. El Word conserva todos los pendientes activos. Un ID inexistente o que ya no está activo se rechaza. La constancia de haber diferido el ítem se conserva durante el trabajo del expediente; el generador no la escribe por seleccionar otro ID.

El generador lee el W05 y produce el Word, el Markdown para presentar en chat, un panel HTML local y un TSV para el Architectural Design Brief. El Word conserva el inventario completo de pendientes activos, y el W05 conserva sus registros e historial. El chat y el panel guían la atención de un ítem por vez; el panel permite consultar el inventario en un bloque desplegable. Abrir el HTML junto al Word. Sus controles permiten copiar datos o textos preparados; el inicio de una investigación ya autorizada no depende de que Felipe pulse un botón. Antes de entregar el Markdown, sustituir sus rutas relativas por los enlaces de los archivos entregados. Conservar la evidencia, el libro y las salidas del expediente en la carpeta privada autorizada.

El Word usa emojis a color en portada, resumen, etapas, capítulos, imágenes de evidencia, requisitos, fuentes y pendientes. Los estados también se identifican por escrito. Los emojis se incrustan en el Word para que se conserven al renderizarlo como PDF. Las tablas y gráficos mantienen datos, unidades, procedencia y limitaciones; un gráfico de ensayo no sustituye la evidencia del expediente.

## Campos del W05

Los encabezados del código son el esquema de entrada. Las secciones de G1 se alimentan así:

- **PB Issue**. Dos columnas sin encabezado, clave y valor. Expediente, fecha, revisión, idioma EN, jurisdicción, dirección, alcance, resumen y estado G1.
- **PB Narrative**. Encabezado y hallazgo. Usar los nombres de capítulos de la plantilla, con fuentes, contactos, CO/TCO, riesgos e historial donde corresponda.
- **PB Figures**. Imagen PNG o JPEG dentro de la carpeta privada del W05. Usar `ENVELOPE`, `PLANS` o `MAPS` según el bloque. Incluir título, evidencia o fuente, revisión, unidades, escala, condición y enlace si existe. Incluir imágenes de las evidencias y del desarrollo siempre que estén disponibles y pertenezcan al expediente. Usar lámina anotada con geometría sustentada para la envolvente verde, con linderos, retiros, BSL, servidumbres y condición preliminar o verificada. Usar filas adicionales para ampliaciones. Si falta una imagen, dejar Image vacío y vincular un pendiente abierto.
- **PB Measures**. Opcional. Etiqueta, porcentaje, evidencia, revisión, unidades y limitación. Incluir solo porcentajes medidos sobre una base común que sumen 100.
- **PB Codes y Design Requirements**. Registrar disposiciones por sistema, emitir su ID estable y documentar jurisdicción, fuente, aplicabilidad, ubicación y control AR/P. Mantener el vínculo Property Brief → Design Requirements Register → Architectural Design Brief → revisión del plano.
- **PB Pending y PB History**. Registrar cada pendiente por ID, prioridad 1–3, estado, motivo, evidencia, coordinador, acción y enlace. Agregar una fila al historial con ID, revisión y estado por cambio. Mantener el pasado y verificar cierres con evidencia.
- **PB Actions**. Opcional para libros existentes. Columnas `ID, Mode, Limitation, Copy text`. Usar `Research` cuando ChatGPT pueda avanzar con fuentes autorizadas. Usar `External` cuando haga falta acceso, evidencia de campo, una solicitud formal o una intervención profesional. Para presentar una intervención de Felipe, registrar una limitación explícita, un texto copiable explícito y la ruta oficial en `PB Pending.Link`, además de la guía vigente descrita a continuación. Una etiqueta `External` por sí sola no acredita el intento previo. Si aún no hay ruta o datos suficientes, conservar la investigación como trabajo de ChatGPT. El modo describe el próximo paso, sin cambiar el estado del pendiente.
- **PB Guidance**. Hoja opcional del mismo W05, con columnas exactas `ID, Revision, Checked on, Sources checked, Attempt, Result, Steps, Return evidence`. Mantener una fila vigente por ID de pendiente. `Revision` debe coincidir con la revisión de ese registro en PB Pending; `Checked on` usa fecha ISO `AAAA-MM-DD` y debe corresponder al día de generación o a una fecha anterior. Registrar las fuentes o archivos revisados, la búsqueda o comprobación realizada y el resultado realmente observado. `Steps` contiene al menos dos líneas no vacías de instrucciones específicas, separadas por saltos de línea dentro de la celda. `Return evidence` indica el dato o archivo concreto que Felipe debe aportar. Conservar los intentos y revisiones anteriores en el historial y las evidencias del expediente.

La guía vigente y completa, el enlace y el texto copiable permiten presentar la intervención cuando la ruta es `External`. Una guía ausente, incompleta o de otra revisión no impide producir un borrador; mantiene el ítem en investigación de ChatGPT y evita presentar una solicitud incompleta a Felipe. La generación no realiza búsquedas ni escribe estas hojas: muestra lo registrado y comprueba su estructura. ChatGPT debe verificar las fuentes y el resultado antes de registrarlos.

## Instrucciones para el chat de OOE

1. Lee el W05 y la última constancia del expediente. Identifica etapa, revisión y fuentes. Revisa tanto los pendientes registrados como la cobertura de los capítulos y apéndices requeridos. Usa emoji y texto: 🔎 investigación, 📎 evidencia, ⚠️ pendiente y ✅ verificado solo cuando el registro lo respalde.
2. Intenta resolver cada pendiente con los documentos disponibles y las fuentes oficiales autorizadas antes de pedir ayuda. Registra fecha, fuentes consultadas, consulta, resultado y evidencia. La ruta `Research` inicia trabajo de ChatGPT dentro del alcance; no exige una confirmación adicional de Felipe.
3. Cuando el intento no resuelva el dato o se confirme una barrera de acceso o intervención, muestra **un solo ítem**: qué falta, por qué importa, qué se revisó y cuál fue el límite. Presenta una barra con el enlace pertinente, pasos detallados y una burbuja con los datos exactos para copiar. Solicita un único dato o archivo de retorno. El [protocolo completo](PRESENTACION_Y_PENDIENTES.md) define el contenido de esa ficha.
4. Espera la respuesta o evidencia antes de pedir el siguiente ítem. Si Felipe indica «siguiente» y el anterior no se ha resuelto, consérvalo abierto, registra que se difiere y su efecto, y continúa por la siguiente acción autorizada. Usa `--pending-id` para presentar el siguiente pendiente activo sin repetir el primero diferido ni alterar su prioridad o estado. Conserva el inventario completo en el Word y en el W05.
5. Verifica el resultado recibido, prepara su incorporación al expediente y conserva el historial de revisión. Mantén G1 según la decisión documentada de Felipe y las aprobaciones profesionales según el alcance. No envíes solicitudes externas sin autorización.

El enlace debe corresponder a una fuente o procedimiento realmente localizado por ChatGPT; el generador valida su formato, no su vigencia ni su contenido. Si no se conoce una ruta oficial verificable, declarar la limitación y continuar buscando una alternativa; nunca inventar la URL ni instrucciones de una pantalla no observada.

El contador de PB Pending representa **pendientes registrados**. Cero registros abiertos no demuestra que todos los requisitos estén cubiertos. Antes de entregar el Property Brief, ChatGPT coteja el contenido con la definición DRAFT08 conservada en DRAFT09, identifica la cobertura y declara sus limitaciones. Antes de presentarlo como completo, cada contenido aplicable debe tener su dato/evidencia o un N/A fundamentado. Una omisión se registra como pendiente en el mismo W05. El generador no sustituye esta revisión por requisito.

La revisión de integración de V4 queda sujeta a verificar la aplicación en un W05 operativo y documentar la decisión de Felipe.

## Validaciones del traspaso

La primera fila de **Design Requirements** es el encabezado. Las primeras nueve columnas conservan este orden: `DR ID`, tema, aplicabilidad, fuente o decisión, instrucción de diseño, verificación prevista, controles, responsable y evidencia de aceptación. Se admiten columnas adicionales después de estas. Las filas totalmente vacías se omiten; una fila poblada debe tener ID y al menos nueve columnas.

- Los DR ID deben ser únicos. Se eliminan espacios exteriores para cotejarlos y cualquier duplicado detiene la generación con el ID y las dos filas que deben conciliarse.
- Toda referencia DR no vacía en PB Codes debe existir, incluso cuando la instrucción esté vacía. La instrucción, verificación y controles deben coincidir entre ambos registros también en ese caso. La fuente del DR debe contener el ID CODE completo: `CODE-01` no coincide con `CODE-010`. Se admiten varias referencias completas separadas por espacios, comas, punto y coma o barras.
- Una evidencia de aceptación no aportada se exporta como campo vacío, nunca como el texto `None`. El borrador puede generarse con ese vacío; la ausencia sigue pendiente de documentar y verificar en el W05. No se inventa evidencia ni se modifica un estado de cierre o G1.
- El traspaso TSV se prepara y valida antes de guardar las salidas. Los controles AR/P y la instrucción y verificación mantienen sus comprobaciones de correspondencia.

## Emisión y conservación de salidas

Usar una ruta con extensión `.docx` y un nombre de revisión nuevo para conservar el historial. El generador prepara DOCX, TSV, HTML y Markdown completos en una carpeta temporal dentro del directorio de salida. Solo después publica los cuatro archivos con sus nombres definitivos. Los enlaces conservan esos nombres.

Si una escritura o publicación produce un error capturado, se retiran los archivos nuevos y se restauran las salidas anteriores que ya se hubieran sustituido. Las salidas existentes se respaldan antes de publicar y se conservan sus permisos. Si la restauración también falla, se conserva la carpeta temporal con los respaldos y el error indica dónde recuperarlos. Este mecanismo no garantiza una transacción indivisible entre cuatro archivos frente a una interrupción abrupta del proceso o del sistema; ejecutar una generación a la vez por destino.

Se rechazan destinos que sean enlaces o directorios, y los que coincidan con el W05 o la plantilla, incluidos enlaces físicos. El W05 se abre solo para lectura y se cierra también cuando falla una validación. La generación no registra decisiones de Gate.

## Pruebas de regresión

Con las dependencias declaradas instaladas, ejecutar desde la raíz:

```bash
python -B -m unittest discover -s tests -v
```

Las pruebas del Property Brief usan datos TEST_ONLY y la plantilla del repositorio. Cubren los cuatro defectos de integridad, los rechazos existentes, la salida completa y la recuperación frente a fallos de escritura/publicación. También comprueban conservación de campos y orden al presentar tablas, selección de un ítem, guía vigente antes de pedir ayuda, burbujas copiables y el conteo de pendientes sin certificar cobertura. La CI instala las mismas dependencias antes de ejecutarlas. La [verificación de esta revisión](VALIDACION_PRESENTACION.md) documenta resultados y límites; la interacción real del portapapeles sigue requiriendo una comprobación en navegador.
