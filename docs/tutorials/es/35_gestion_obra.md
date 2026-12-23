# PyArchInit - Gestion de Obra (Site Management)

## Indice
1. [Introducción](#introducción)
2. [Acceso al módulo](#acceso-al-módulo)
3. [Panel de Obra](#panel-de-obra)
4. [Personal](#personal)
5. [Asistencia](#asistencia)
6. [Equipamiento](#equipamiento)
7. [Presupuesto](#presupuesto)
8. [Mediciones y cálculo DEM](#mediciones-y-cálculo-dem)
9. [Visualización 2D y 3D de las mediciones](#visualización-2d-y-3d-de-las-mediciones)
10. [Exportación PDF y CSV del panel](#exportación-pdf-y-csv-del-panel)
11. [Flujo de trabajo recomendado](#flujo-de-trabajo-recomendado)
12. [Solución de problemas](#solución-de-problemas)
13. [Preguntas frecuentes](#preguntas-frecuentes)

---

## Introducción

El módulo **Gestión de Obra** reúne las herramientas para la parte operativa y administrativa de una excavación: personal, asistencia diaria, equipamiento, presupuesto y mediciones de los volúmenes excavados a partir de dos DEM. Los datos se guardan en la base de datos de PyArchInit (PostgreSQL o SQLite) junto con los de la excavación, y cada registro pertenece a un **sitio**.

<!-- VIDEO: Introducción al módulo Gestión de Obra -->
> **Video tutorial**: [Insertar enlace al vídeo de introducción a la Gestión de Obra]

### Componentes del módulo

El módulo se compone de cinco ventanas:

| Ventana | Descripción | Tabla |
|---------|-------------|-------|
| **Panel de Obra** | Resumen de presupuesto, personal y equipamiento, mediciones, exportación PDF/CSV | `budget_table`, `presenze_table`, `attrezzature_table`, `computo_metrico_table` (lectura e historial) |
| **Personal** | Datos personales y contractuales de las personas de la obra | `personale_table` |
| **Asistencia** | Registro diario de asistencia, vacaciones, enfermedades y horas trabajadas | `presenze_table` |
| **Equipamiento** | Inventario del equipamiento con estado, asignación y mantenimientos | `attrezzature_table` |
| **Presupuesto** | Partidas de gasto por año con importes previstos y efectivos, más una pestaña de análisis | `budget_table` |

### Vocabularios (tesauro)

Las listas desplegables principales de los formularios se rellenan desde el **Tesauro** con los códigos **14.1–14.7**. Una base de datos nueva no tiene entradas: las de ejemplo, en 11 idiomas, están solo en la base de datos de ejemplo `pyarchinit_db.sqlite`, y cada proyecto las usa, las cambia o escribe las suyas. El formulario muestra las del idioma de QGIS y después las que solo existen en otro idioma. Las listas son editables: también se puede escribir un valor a mano.

| Código | Campo | Valores predefinidos (español) |
|--------|-------|--------------------------------|
| **14.1** | Personal › Rol | Director, Responsable de área, Arqueólogo, Técnico, Obrero, Restaurador, Topógrafo, Dibujante, Fotógrafo, Estudiante |
| **14.2** | Personal › Tipo de Contrato | Indefinido, Temporal, Colaboración, Autónomo, Voluntario, Prácticas |
| **14.3** | Asistencia › Tipo de Jornada | Laborable, Vacaciones, Enfermedad, Permiso, Descanso, Desplazamiento |
| **14.4** | Equipamiento › Categoría | Maquinaria, Instrumento topográfico, Equipo fotográfico, Herramienta manual, Equipo de seguridad, Equipo de laboratorio, Vehículo |
| **14.5** | Equipamiento › Estado | En uso, En mantenimiento, Fuera de servicio, Disponible |
| **14.6** | Equipamiento › Propiedad | Propio, Alquiler, Comodato, Préstamo |
| **14.7** | Presupuesto › Categoría | Personal, Materiales, Equipamiento, Logística, Documentación, Laboratorio, Otro |

---

## Acceso al módulo

### Desde la barra de herramientas

El módulo tiene su propia barra de herramientas, **«pyArchInit - Gestione Cantiere»**, con cinco iconos (separados en tres grupos). Los iconos llevan los nombres en español:

1. **Panel de Obra** -- abre el panel de resumen
2. **Personal** -- abre el formulario del personal
3. **Asistencia** -- abre el formulario de asistencia
4. **Equipamiento** -- abre el formulario del equipamiento
5. **Presupuesto** -- abre el formulario del presupuesto

<!-- IMAGE: Barra de herramientas Gestión de Obra con los 5 iconos -->
> **Fig. 1**: Los cinco iconos de la barra «pyArchInit - Gestione Cantiere»

### Desde el menú

Las mismas cinco entradas se encuentran en el menú **Complementos › pyArchInit - Archaeological GIS Tools**.

### Permisos

Con una base de datos **SQLite** el acceso es siempre libre. Con **PostgreSQL**, si existe la tabla de usuarios de pyArchInit (`pyarchinit_users`), las cinco ventanas solo se abren a los usuarios activos con rol **admin** o **responsabile** y al superusuario `postgres`; a los demás les aparece el mensaje **«Acceso Denegado»**. Un usuario que no figura en la tabla, o una base de datos sin esa tabla, tiene acceso libre.

---

## Panel de Obra

El **Panel de Obra** (título de la ventana «pyArchInit - Panel de Obra», controlador: `Cantiere.py`) es el panel de resumen del módulo. No se rellena: lee los datos de los demás formularios.

### Cabecera: Sitio, Año, Actualizar

Arriba, siempre visibles, están:

| Control | Funcionamiento |
|---------|----------------|
| **Sitio** | Lista de los sitios del formulario Sitio. Si en la configuración hay un sitio de trabajo, se selecciona al abrir |
| **Año** | El año en curso y los nueve anteriores. Vale **solo para el presupuesto**: personal, equipamiento e historial de mediciones no dependen del año |
| **Actualizar** | Vuelve a leer los datos de la base de datos |

Al cambiar de sitio o de año, el panel se actualiza solo.

### Las tres pestañas

| Pestaña | Contenido |
|---------|-----------|
| **Resumen** | Arriba el **Resumen de Presupuesto**; debajo, uno junto al otro, los resúmenes de **Personal** y **Equipamiento** |
| **Mediciones** | Elección de los DEM y de los polígonos, **Calcular**, área y volumen, **Guardar**, el recuadro **Análisis de Costes**, los botones **Ver 2D**, **Ver 3D**, **Exportar 2DM + 3D** y la tabla del historial de mediciones |
| **Exportar** | Los botones **Exportar PDF** y **Exportar CSV** |

<!-- IMAGE: Pestañas Resumen / Mediciones / Exportar del Panel de Obra -->
> **Fig. 2**: El Panel de Obra con la cabecera Sitio / Año / Actualizar y las tres pestañas

### Resumen de Presupuesto

Tiene en cuenta las partidas de presupuesto del sitio y del año seleccionados:

- **Previsto**: suma de los importes previstos
- **Gastado**: suma de los importes efectivos
- **Barra de progreso**: porcentaje de lo gastado sobre lo previsto (se detiene en el 100 %; a cero si no hay previsto)
- **Gráfico circular «Presupuesto por Categoría»**: importes **efectivos** agrupados por categoría (Plotly si está disponible, si no matplotlib). Las partidas sin categoría acaban en «Other». Si ninguna partida tiene importe efectivo, el gráfico no se dibuja

<!-- IMAGE: Resumen de presupuesto con barra de progreso y gráfico circular -->
> **Fig. 3**: Resumen de presupuesto con barra de progreso y gráfico por categoría

### Resumen de Personal

Lee el formulario de Asistencia del sitio:

| Indicador | Cómo se calcula |
|-----------|-----------------|
| **Presentes** | Filas con un tipo de jornada trabajada: «Laborable» o «Desplazamiento» (y sus equivalentes en los demás idiomas, además de valores de versiones anteriores como «Ordinaria», «Mezza giornata», «Formazione») |
| **Vacaciones** | Filas con tipo de jornada «Vacaciones» |
| **Baja** | Filas con tipo de jornada «Enfermedad» |
| **Horas Totales** | Suma de horas ordinarias y extra del mes en curso |
| **Coste Total** | Suma de los costes diarios del mes en curso |

La comparación no distingue mayúsculas de minúsculas. «Permiso» y «Descanso» no entran en ningún contador. Atención a dos soluciones de respaldo:

- **Presentes / Vacaciones / Baja** cuentan la asistencia **de hoy**; si hoy no hay ningún registro, cuentan **todos** los registros del sitio.
- **Horas Totales / Coste Total** suman el **mes en curso**; si en el mes no hay nada, suman **todos** los registros del sitio.

<!-- IMAGE: Resumen de personal del panel -->
> **Fig. 4**: Resumen del personal en el Panel de Obra

### Resumen de Equipamiento

| Indicador | Cómo se calcula |
|-----------|-----------------|
| **Total** | Todo el equipamiento del sitio |
| **En Uso** | Estado «En uso» (y los equivalentes en los demás idiomas) |
| **En Mantenimiento** | Estado «En mantenimiento» |
| **Aviso de mantenimiento** | En rojo **«⚠ N mantenimiento vencido!»** si hay equipos con **Próximo Mantenimiento** anterior a hoy; si no, en verde **«Sin vencimientos»** |

Los equipos **dados de baja** («Fuera de servicio», «Dismessa», «Fuori uso») no generan el aviso. Los estados «Fuera de servicio» y «Disponible» no tienen un contador propio: solo entran en **Total**.

<!-- IMAGE: Resumen del equipamiento con aviso de mantenimiento vencido -->
> **Fig. 5**: Resumen del equipamiento con el aviso de los mantenimientos vencidos

### Historial de mediciones

Al final de la pestaña **Mediciones** una tabla enumera las mediciones **guardadas** para el sitio, con las columnas **Fecha**, **Tipo**, **Área (m²)**, **Volumen (m³)** y **Notas**. El cálculo y el guardado se describen en la sección [Mediciones y cálculo DEM](#mediciones-y-cálculo-dem).

---

## Personal

El formulario **Personal** (controlador: `Personale.py`) es el registro de las personas de la obra. Tiene la barra de herramientas DBMS estándar de PyArchInit (navegación, nuevo registro, guardar, eliminar, buscar, ordenar, mostrar todos).

### Campos del formulario

| Sección | Campo | Descripción |
|---------|-------|-------------|
| Cabecera | **Sitio** | Sitio de la obra. **Obligatorio** |
| Datos Personales | **Nombre**, **Apellido** | **Obligatorios** |
| Datos Personales | **Rol** | Lista del tesauro 14.1 |
| Datos Personales | **Cualificación** | Título profesional, texto libre |
| Datos Personales | **NIF** | Junto con el sitio forma la clave única: no puede haber dos personas con el mismo NIF en el mismo sitio |
| Datos Personales | **Correo**, **Teléfono**, **Dirección** | Contactos |
| Datos Personales | **Fecha de Nacimiento** | Calendario |
| Contrato | **Tipo de Contrato** | Lista del tesauro 14.2 |
| Contrato | **Fecha Inicio**, **Fecha Fin** | Periodo del contrato |
| Contrato | **Tarifa Horaria** | Euros por hora; con ella el formulario Asistencia calcula el coste de la jornada |
| Contrato | **Tarifa Diaria** | Euros por día; el formulario Asistencia la usa (÷ 8 horas) si no hay tarifa horaria; aparece en la lista del personal de las exportaciones del Panel |
| Contrato | **IBAN** | Dato administrativo |
| Estado | **Activo** | Casilla: marcada = en servicio. Es solo una información, no filtra los demás formularios |
| Abajo | **Notas** | Texto libre |

Las fechas que no se establecen se quedan en **01/01/2000** y se guardan así. Los importes se escriben con punto decimal; un valor no numérico se descarta.

<!-- IMAGE: Formulario Personal con los campos rellenados -->
> **Fig. 6**: El formulario Personal

---

## Asistencia

El formulario **Asistencia** (controlador: `Presenze.py`) es el registro diario. Cada fila es única por **sitio, persona, fecha y turno**: se admiten dos turnos distintos de la misma persona el mismo día.

### Campos del formulario

| Campo | Descripción |
|-------|-------------|
| **Sitio** | **Obligatorio** |
| **Personal** | Lista con las personas del sitio en la forma «id - Nombre Apellido»; en la base de datos se guarda el número `id_personale` |
| **Fecha** | **Obligatoria**: con la fecha predefinida 01/01/2000 el guardado se bloquea |
| **Hora Entrada**, **Hora Salida** | Formato hh:mm; con las dos rellenadas, el formulario calcula las horas |
| **Horas Ordinarias**, **Horas Extra** | Calculadas a partir de los horarios: hasta 8 horas ordinarias, el resto son horas extra. Las horas extra se pueden corregir a mano (punto decimal) |
| **Tipo de Jornada** | Lista del tesauro 14.3 |
| **Turno** | Texto libre (p. ej. «Mañana», «Tarde») |
| **Área de Trabajo** | Texto libre |
| **Coste Diario** | Euros, calculado con la tarifa de la persona (ver abajo) |
| **Notas** | Texto libre |

Cómo calcula el formulario las horas y el coste:

- Las **horas** se recalculan cuando se **cambia** la Hora Entrada o la Hora Salida y se sale del campo (Intro o Tab). Una salida anterior a la entrada cuenta como turno que cruza la medianoche. El formulario no tiene campo de pausa: cuenta el intervalo entero, así que la pausa se descuenta corrigiendo la hora
- El **coste** es (horas ordinarias + horas extra × 1,25) × **Tarifa Horaria** de la persona (formulario Personal); si la persona solo tiene **Tarifa Diaria**, la tarifa horaria es la diaria ÷ 8. Se recalcula cuando cambian los horarios, cuando se corrigen las horas extra y cuando se elige la persona
- Si la persona no tiene ninguna tarifa, el coste se queda como está
- Recorrer los registros **no** recalcula nada: las horas y el coste guardados, también con versiones anteriores, se mantienen hasta que se cambia un horario, las horas extra o la persona

### Botones rápidos

| Botón | Efecto |
|-------|--------|
| **Registrar Hoy** | Fecha de hoy, **Tipo de Jornada = «Laborable»**, hora de entrada = hora actual, 8 horas ordinarias, 0 horas extra, **Turno = «Mañana»**; si la persona ya está elegida, el coste según su tarifa |
| **Vacaciones** / **Baja Médica** / **Permiso** | Fecha de hoy, el tipo de jornada correspondiente («Vacaciones», «Enfermedad», «Permiso»), horarios vaciados, horas y coste a 0 |

El tipo de jornada se toma del tesauro en el idioma en uso («Laborable» en español, «Working» en inglés, «Arbeitstag» en alemán…); si el tesauro está vacío se usa el mismo valor predefinido. Si se estaba consultando un registro, el botón pasa antes a un **nuevo registro** y solo después lo rellena, así que el registro consultado no cambia; los cuatro botones se comportan igual partiendo de un registro nuevo o de uno consultado. Después hay que guardar el registro con **Guardar**.

### Exportación

- **Exportar PDF**: informe A4 horizontal de los registros actuales (los mostrados tras una búsqueda, o todos), con nombre y apellido en lugar del número de la persona
- **Exportar Excel**: archivo **CSV** o **Excel (.xlsx)** de los registros actuales; la persona aparece como número `id_personale`

<!-- IMAGE: Formulario Asistencia con los botones rápidos -->
> **Fig. 7**: El formulario Asistencia con los botones Registrar Hoy, Vacaciones, Baja Médica, Permiso

---

## Equipamiento

El formulario **Equipamiento** (controlador: `Attrezzature.py`) es el inventario de la obra. Cada equipo es único por **sitio y código de inventario**.

### Campos del formulario

| Sección | Campo | Descripción |
|---------|-------|-------------|
| Cabecera | **Sitio** | **Obligatorio** |
| Identificación | **Código de Inventario** | Junto con el sitio forma la clave única |
| Identificación | **Nombre** | **Obligatorio**, se escribe a mano |
| Identificación | **Categoría** | Lista del tesauro 14.4 |
| Identificación | **Marca**, **Modelo**, **Número de Serie** | Texto libre |
| Propiedad y Costes | **Propiedad** | Lista del tesauro 14.6 |
| Propiedad y Costes | **Fecha de Compra**, **Coste de Compra**, **Coste Alquiler/Día** | Fechas e importes en euros |
| Estado y Asignación | **Estado** | Lista del tesauro 14.5 |
| Estado y Asignación | **Asignado a** | Número identificativo de la persona (id del formulario Personal); solo acepta números, vacío si no está asignado |
| Mantenimiento | **Último Mantenimiento**, **Próximo Mantenimiento** | Calendario |
| Abajo | **Notas** | Texto libre |

### Valores del estado

| Valor | Efecto en el Panel |
|-------|--------------------|
| **En uso** | Contado en «En Uso» |
| **En mantenimiento** | Contado en «En Mantenimiento» |
| **Fuera de servicio** | Considerado dado de baja: ningún aviso de mantenimiento |
| **Disponible** | Solo en el total |

### Aviso de mantenimiento

Al abrir un registro, si el **Próximo Mantenimiento** es **hoy o ya ha pasado**, el formulario muestra el aviso «¡El equipo '…' necesita mantenimiento!», salvo para los equipos fuera de servicio. El Panel, en cambio, cuenta las fechas **anteriores a hoy**.

Atención: un **Próximo Mantenimiento** nunca establecido se queda en el 01/01/2000 y, por lo tanto, resulta vencido. Después de cada intervención, actualizar tanto el último como el próximo mantenimiento.

<!-- IMAGE: Formulario Equipamiento con los campos rellenados -->
> **Fig. 8**: El formulario Equipamiento

---

## Presupuesto

El formulario **Presupuesto** (controlador: `Budget.py`) tiene dos pestañas: **Datos** y **Análisis**.

### Pestaña Datos

| Sección | Campo | Descripción |
|---------|-------|-------------|
| Cabecera | **Sitio** | **Obligatorio** |
| Cabecera | **Año** | **Obligatorio** y numérico |
| Partida de Gasto | **Categoría** | Lista del tesauro 14.7; totales y gráficos agrupan por este valor |
| Partida de Gasto | **Descripción** | Texto libre |
| Partida de Gasto | **Proveedor**, **Número de Factura** | Texto libre |
| Partida de Gasto | **Fecha de Gasto** | Usada por el gráfico mensual del Análisis |
| Partida de Gasto | **Fecha de Registro** | Referencia administrativa |
| Importes | **Importe Previsto**, **Importe Efectivo** | Euros, con punto decimal |
| Abajo | **Notas** | Texto libre |

Varias partidas pueden tener la misma categoría.

### Pestaña Análisis

Se actualiza al abrirla o con **Actualizar Análisis**; el filtro **Año** (vacío = todos los años) restringe las partidas del sitio.

- Cuatro recuadros: **Total Previsto**, **Total Efectivo**, **Desviación** (previsto − efectivo: verde si es positiva, roja si es negativa) y **Uso del Presupuesto** (barra verde hasta el 100 %, roja por encima)
- Tabla por categoría: previsto, efectivo, desviación, porcentaje y estado **Bajo Presupuesto** / **En Presupuesto** / **Sobre Presupuesto**, con fila de totales
- Gráficos **Gasto por Categoría**, **Tendencia Mensual de Gastos** (por mes de la Fecha de Gasto) y **Desviación por Categoría**
- **Exportar PDF Análisis**: PDF del resumen

### Ejemplo de estructura del presupuesto

| Categoría | Descripción | Importe previsto | Importe efectivo |
|-----------|-------------|:----------------:|:----------------:|
| Personal | Honorarios de arqueólogos | 15000.00 | 12350.00 |
| Personal | Salarios de obreros | 8000.00 | 7200.00 |
| Equipamiento | Alquiler de estación total | 3000.00 | 3000.00 |
| Materiales | Lonas de cobertura | 500.00 | 480.00 |
| Logística | Combustible | 2000.00 | 1800.00 |
| Documentación | Bolsas, etiquetas, fichas | 300.00 | 250.00 |

<!-- IMAGE: Pestaña Análisis del formulario Presupuesto -->
> **Fig. 9**: La pestaña Análisis del formulario Presupuesto

---

## Mediciones y cálculo DEM

Las mediciones se hacen en la pestaña **Mediciones** del Panel y comparan **dos DEM** de la misma excavación: uno **antes** y uno **después**.

### Los controles

| Control | Uso |
|---------|-----|
| **DEM previo** | Ráster del terreno antes de la excavación |
| **DEM posterior** | Ráster del terreno después de la excavación |
| **Capa de polígonos** | Opcional: polígono del área de intervención, usado como **máscara de recorte** |
| **Muros / Estructuras** | Opcional: polígonos de muros y estructuras que se **excluyen** del volumen |
| **Calcular** | Ejecuta el cálculo |
| **Área (m²)**, **Volumen (m³)** | Resultados |
| **Guardar** | Guarda el resultado en el historial |

Las listas enumeran las capas ráster y poligonales del proyecto QGIS y se **recargan con cada clic en Calcular**: una capa añadida después de abrir el panel se encuentra enseguida.

### Procedimiento

1. Cargar en QGIS los dos DEM (mismo sistema de referencia)
2. Abrir el **Panel de Obra**, pestaña **Mediciones**
3. Elegir **DEM previo** y **DEM posterior**: deben ser dos rásteres **distintos** (también como archivos en disco); si no, el cálculo se detiene con un aviso
4. Opcional: elegir la **Capa de polígonos** y/o **Muros / Estructuras**
5. Pulsar **Calcular**
6. Leer área y volumen; pulsar **Guardar** para conservarlos en el historial

### Qué calcula

- La diferencia es **DEM pre − DEM post** sobre la cuadrícula del DEM pre: valores **positivos** = terreno retirado (excavación), **negativos** = terreno añadido (relleno)
- **Volumen (m³)**: suma de los valores absolutos de la diferencia por el área del píxel, es decir, el movimiento de tierra total (excavación + relleno)
- **Área (m²)**: superficie de las celdas en las que la diferencia supera **1 cm**

### Polígono de recorte

Con una **Capa de polígonos** elegida, ambos DEM se recortan sobre el polígono **antes** de la diferencia, sobre la misma cuadrícula de píxeles del DEM pre (así los dos recortes quedan alineados). Los DEM recortados se añaden al proyecto. El resultado del recorte (archivos escritos, o el motivo del fallo: SRC distinto, ninguna intersección, archivo ilegible) aparece en la **barra de mensajes de QGIS**.

### Muros y estructuras

Con una capa en **Muros / Estructuras**, las celdas cubiertas por los polígonos de los muros pasan a NODATA en el ráster de diferencia y no entran en el volumen. La barra de mensajes lo confirma (p. ej. `walls masked: muri_trincea_42`).

### Guardado en el historial

El cálculo **no** se guarda solo: lo hace **Guardar**, que registra sitio, nombre «Calcolo aaaa-mm-dd hh:mm», tipo `differenza_dem`, nombres de los DEM y del polígono, área, volumen y fecha. El historial se actualiza enseguida. Las mediciones de tipo `dem_poligono` guardadas con versiones anteriores siguen visibles en el historial, pero esta modalidad ya no se puede elegir: el polígono solo sirve de recorte.

### Análisis de Costes

El recuadro **Análisis de Costes**, debajo de **Guardar**, tiene dos valores que establecer:

- **Coste unitario** (€/m³)
- **Productividad** (m³ al día; el campo muestra «m³/day»)

y tres resultados calculados sobre el volumen actual: **Coste total** (volumen × coste unitario), **Días estimados** (volumen ÷ productividad) y **Coste diario** (coste unitario × productividad). Los dos valores se recuerdan **por sitio** en la configuración de QGIS (`pyArchInit/site_dashboard/costs/<sitio>/…`) y se vuelven a cargar al volver a ese sitio.

### Aplicaciones prácticas

- **Volúmenes de excavación**: comparando los DEM de dos campañas se obtiene el volumen movido
- **Sectores**: con el polígono de recorte el cálculo se limita a una zanja o a un área
- **Estructuras**: con los muros excluidos, el volumen es solo el de la tierra
- **Documentación progresiva**: el historial registra el avance en el tiempo

<!-- IMAGE: Pestaña Mediciones tras un cálculo -->
> **Fig. 10**: La pestaña Mediciones tras un cálculo, con área, volumen y Análisis de Costes

---

## Visualización 2D y 3D de las mediciones

### Qué ocurre al pulsar «Calcular»

1. El ráster de diferencia se guarda como GeoTIFF en `<PYARCHINIT_HOME>/site_dashboard/<nombre del sitio>/`, donde quedan también los recortes, el polígono del área y los archivos 2DM
2. Se añade al proyecto en el grupo **«Panel de Obra - Mediciones»**
3. Recibe una rampa de colores divergente centrada en cero: **rojo** para la excavación (valores positivos), **azul** para el relleno (valores negativos), casi blanco alrededor de cero
4. Las celdas con una variación superior a 1 cm se convierten en una capa poligonal **«Cut area»** (GeoPackage, con el nombre «Cut area - <sitio>»), con relleno rojo semitransparente, en el mismo grupo
5. El mapa se encuadra en la extensión del cálculo
6. Se activan los botones **Ver 2D**, **Ver 3D** y **Exportar 2DM + 3D**

### Ver 2D

Abre la ventana **«Secciones DEM - Mediciones»** (matplotlib):

| Panel | Descripción |
|-------|-------------|
| **Diferencia DEM (previo - posterior)** | Mapa de calor de la diferencia |
| **Distribución desmonte / relleno** | Histograma de las profundidades de excavación y de las alturas de relleno |
| **Sección longitudinal (E-O)** | DEM pre y DEM post a lo largo de una fila, con el volumen excavado relleno entre las dos líneas |
| **Sección transversal (N-S)** | Lo mismo a lo largo de una columna |
| **Fila (0 = norte)** / **Columna (0 = oeste)** | Desplazan las dos secciones sobre el ráster |
| **Guardar PNG** | Guarda la figura completa como imagen |

Si la ventana no se puede abrir, el botón se limita a encuadrar el mapa en el ráster de diferencia.

<!-- IMAGE: Ventana Secciones DEM con mapa de calor, histograma y secciones -->
> **Fig. 11**: La ventana de Ver 2D con mapa de calor, histograma y las dos secciones

### Ver 3D

Abre la **«Vista 3D DEM - Mediciones»** eligiendo el primer motor disponible, en este orden:

1. **PyVista** (VTK)
2. **Plotly** en una vista web (requiere Qt WebEngine)
3. **Vista 3D de QGIS** (`Qgs3DMapCanvas`), con el DEM pre como terreno y la diferencia superpuesta
4. **matplotlib**, que funciona siempre (en los bordes del recorte pueden aparecer picos)

El motor usado, o el motivo por el que se ha descartado uno, aparece en la barra de mensajes de QGIS. En las ventanas PyVista, Plotly y matplotlib hay:

| Control | Descripción |
|---------|-------------|
| **Modo** | **Previo + Posterior**, **Solo diferencia**, **Solo DEM previo** |
| **Exageración Z** | De 0,1 a 20 (predeterminado 2) |
| **Guardar PNG** / **Cerrar** | Guarda la imagen / cierra |

<!-- IMAGE: Vista 3D en modo Previo + Posterior -->
> **Fig. 12**: La vista 3D de las mediciones en modo Previo + Posterior

### Exportar 2DM + 3D

Escribe en disco, en la carpeta del sitio, un archivo **2DM** para el DEM pre y otro para el DEM post (malla regular de cuadriláteros; por encima de unas **15 000 celdas** el DEM se remuestrea, las celdas NODATA se omiten y la malla sigue el recorte). Después abre la vista 3D (PyVista, si no Plotly, si no matplotlib). Los archivos 2DM **no** se cargan en el proyecto QGIS: sirven para programas externos.

---

## Exportación PDF y CSV del panel

Los botones están en la pestaña **Exportar**. Hace falta un sitio seleccionado. El archivo propuesto es `site_dashboard_<sitio>_<año>` en la carpeta de PyArchInit.

### Exportación PDF

Informe A4 con:

- **Portada** con sitio, año y fecha de generación
- **Resumen Presupuesto** del sitio y del año: tabla Categoría / Descripción / Presupuestado / Real / Diferencia con total y gráfico de barras por categoría
- **Personal**: lista de las personas del sitio (Nombre, Apellido, Rol, Contrato, Email, Tarifa Diaria)
- **Inventario de Equipos**: Código, Nombre, Categoría, Marca, Modelo, Estado
- **Mediciones**: todas las mediciones guardadas del sitio, con área y volumen totales
- **Análisis de Costes**: coste unitario y productividad establecidos, y para cada medición volumen, coste, días y coste diario, con los totales
- **Estadísticas**: total de personal, total de equipos, presupuestado, real, variación, número de mediciones, área y volumen totales, excavación y relleno, coste total y días

En las estadísticas, **Excavación** suma los volúmenes de las mediciones `differenza_dem` y **Relleno** los de los demás tipos (los antiguos `dem_poligono`). El PDF usa caracteres Unicode, por lo que muestra correctamente las letras acentuadas, el griego, el árabe, el rumano y el polaco.

### Exportación CSV

- Codificación **UTF-8 con BOM** y separador **`;`**, para que Excel lo abra correctamente
- Secciones: `=== METADATOS ===`, `=== PRESUPUESTO ===`, `=== PERSONAL ===`, `=== EQUIPAMIENTO ===`, `=== MEDICIONES ===`, `=== ANÁLISIS DE COSTES ===`, `=== RESUMEN ===`
- El presupuesto incluye proveedor, factura y fecha; el personal también el teléfono; el equipamiento también la propiedad
- Los encabezados están en el idioma de QGIS (los 11 idiomas)

<!-- IMAGE: PDF exportado desde el panel -->
> **Fig. 13**: Ejemplo de PDF exportado desde el Panel de Obra

---

## Flujo de trabajo recomendado

### Fase inicial (antes de la excavación)

1. **Configurar el sitio** en el formulario Sitio de PyArchInit (si todavía no existe)
2. **Introducir el personal** con rol, contrato y tarifas
3. **Introducir el equipamiento** con estado y fechas de mantenimiento
4. **Definir el presupuesto**: las partidas previstas para la campaña, con el año y el importe previsto

### Fase operativa (durante la excavación)

1. **Registrar la asistencia cada día** (Registrar Hoy, después Guardar)
2. **Actualizar los importes efectivos** del presupuesto a medida que se gasta
3. **Actualizar el estado del equipamiento** y los mantenimientos realizados
4. **Consultar el Panel** para seguir la evolución

### Fase de cierre (fin de la excavación)

1. **Calcular los volúmenes** con las mediciones y guardarlos con **Guardar**
2. **Verificar el presupuesto final** en la pestaña Análisis
3. **Cerrar los contratos**: Fecha Fin y casilla Activo en el formulario Personal
4. **Exportar** el PDF o el CSV del Panel

```
Inicio de campaña       Durante la excavación      Fin de campaña
 +-----------+          +----------------+         +-----------+
 | Personal  |   --->   | Asistencia     |   --->  | Mediciones|
 | Equipam.  |          | (diaria)       |         |           |
 | Presup.   |          | Presupuesto    |         | Presup.   |
 | (previsto)|          | (efectivo)     |         | (final)   |
 +-----------+          +----------------+         +-----------+
                              |
                        Panel de Obra
                        (seguimiento continuo)
```

---

## Solución de problemas

### El panel no muestra datos

- Verificar el **sitio** seleccionado y pulsar **Actualizar**
- Para el presupuesto, verificar también el **año**: el resumen solo considera las partidas de ese año
- En PostgreSQL, si aparece «Acceso Denegado», hace falta el rol admin o responsabile

### «Presentes» se queda en cero

- El tipo de jornada debe ser «Laborable» o «Desplazamiento» (o un equivalente en los demás idiomas); un valor distinto escrito a mano no se cuenta
- «Permiso» y «Descanso» no se cuentan como asistencia

### El gráfico circular del presupuesto está vacío

- El gráfico usa los **importes efectivos**: hace falta al menos una partida del sitio y del año con importe efectivo mayor que cero

### Avisos de mantenimiento inesperados

- Un **Próximo Mantenimiento** nunca establecido se queda en el 01/01/2000 y resulta vencido: establecer la fecha real
- Para un equipo que ya no se usa, poner el estado **Fuera de servicio**

### El cálculo DEM se detiene

- «Select both DEM layers»: elegir los dos DEM
- DEM pre y DEM post son la misma capa o el mismo archivo: elegir dos rásteres distintos
- El recorte no se aplica: leer el motivo en la barra de mensajes de QGIS (SRC distinto del de los DEM, polígono que no toca los rásteres)

### La persona no aparece en la lista Personal de Asistencia

- La lista solo muestra las personas del **sitio** seleccionado en el formulario Asistencia

---

## Preguntas frecuentes

### ¿El módulo funciona tanto con PostgreSQL como con SQLite?

**Sí.** Las tablas y los valores del tesauro los crea la actualización de la base de datos en ambos. En PostgreSQL el acceso puede estar limitado por rol (véase [Acceso al módulo](#acceso-al-módulo)).

### ¿Puedo gestionar varias obras?

**Sí.** Cada registro pertenece a un sitio; el Panel muestra el sitio seleccionado.

### ¿El presupuesto está vinculado a los costes del personal?

No. El presupuesto viene del formulario Presupuesto; el coste del personal, de la suma de los costes diarios de la Asistencia. Para compararlos conviene una partida de presupuesto de la categoría «Personal».

### ¿Se pueden personalizar las categorías del presupuesto?

**Sí.** Se pueden añadir valores al tesauro 14.7 o escribir una categoría a mano. Usar siempre los mismos términos hace legibles los totales y los gráficos.

### ¿Los cálculos de las mediciones se pierden al cerrar QGIS?

Las mediciones guardadas con **Guardar** permanecen en la base de datos; los rásteres y los polígonos quedan en la carpeta `site_dashboard` del sitio. Un cálculo no guardado no aparece en el historial.

### ¿Puedo eliminar una medición del historial?

No desde el Panel. Las mediciones son filas de la tabla `computo_metrico_table` y se pueden eliminar con una consulta SQL.

---

*Documentación PyArchInit - Gestión de Obra*
*Versión: 5.31*
*Última actualización: Diciembre 2026*
