# Movilidad y precipitación en Nueva York
Caso de econometría aplicada con R y Power BI. **Enero de 2023 a octubre de 2026**.

## Una pregunta, dos herramientas

**¿Cómo varían los viajes en metro y bus en días con más precipitación, una vez ajustado el calendario?** En Power BI se exploran la serie y los promedios. En R se estiman relaciones ajustadas y su incertidumbre. Un filtro del tablero no vuelve a correr una regresión.

### Reproducir el modelo

1. Descomprime el ZIP completo y abre la carpeta raíz en RStudio. Desde una terminal con R: `Rscript Codigo/analisis.R .`. Alternativamente, con esa carpeta como directorio de trabajo en RStudio: `source("Codigo/analisis.R"); run_case(".")`. No necesitas paquetes adicionales.
2. Se regeneran `Resultados/base_diaria.csv`, coeficientes, descriptivas, controles y residuos. La base conserva 1.400 fechas consecutivas; no se imputaron observaciones. Las muestras con exclusiones para la sensibilidad conservan el calendario para computar HAC.
3. Verificación opcional: `python -m pip install -r requirements.txt`, luego `python Codigo/verificacion.py`. La comprobación original reproduce seis coeficientes y errores estándar principales. Ejecuta también `python Codigo/auditoria_v3.py` para contrastar los 29 resultados, reconstruir los residuos, calcular la ACF de 1 a 28 rezagos y regenerar las figuras.

### Recorrer Power BI (versión 3)

Descomprime la carpeta completa, abre `PowerBI/MovilidadNY.pbip` y pulsa **Actualizar** si es necesario. Se incluyen cuatro páginas en inglés: Urban Mobility Overview, Weather & Travel Patterns, Econometric Regression y Robustness & Diagnostics. Los datos están embebidos. No es necesario reconectar archivos ni instalar R para visualizar el informe.

- Sin filtros: 1.400 días. En la segunda página, al filtrar High (≥10 mm), deben quedar 142 días.
- En la tercera página, las tres tarjetas deben mostrar −7,62 % para metro, −9,59 % para bus y +2,18 % para el cociente metro/bus. El gráfico forest y la tabla muestran los intervalos de confianza. En la cuarta página revisa las ocho especificaciones y las tres interacciones; la ACF en rezago 1 es aproximadamente 0,431 (metro) y 0,374 (bus).
- Los filtros descriptivos no recalculan las estimaciones de R. Para cambiar el modelo se debe ejecutar el código y reconstruir las tablas embebidas y reemplazar el gráfico forest registrado.
- Se verificaron las referencias, la geometría de los objetos visuales, las tablas embebidas y los 29 contrastes mediante Python. Se comprobó la apertura y visualización de las cuatro páginas en Power BI Desktop, el funcionamiento del filtro de año y la ejecución del modelo econométrico en RStudio con R 4.6.2. Se obtuvieron 29 estimaciones econométricas y los resultados principales coinciden con Power BI a la precisión mostrada. Véase VALIDATION.md., el refresco y el renderizado en Power BI Desktop. Véase `VALIDATION.md`.

### Fuentes y alcance

- [MTA Daily Ridership and Traffic, Beginning 2020](https://data.ny.gov/d/sayj-mze2). Extracción pública de la API: `https://data.ny.gov/resource/sayj-mze2.csv?$limit=30000`. Se conservan los modos exactos Subway y Bus y las fechas del corte. Conteos de viajes del sistema según la fuente, no personas únicas. No se suma la serie SIR: la descripción actual de la fuente indica que el modo Subway incluye Staten Island Railway.
- [NOAA GHCN-Daily, estación de Central Park USW00094728](https://www.ncei.noaa.gov/cdo-web/datasets/GHCND/stations/GHCND%3AUSW00094728/detail). Consulta al servicio Daily Summaries con `dataset=daily-summaries&dataTypes=PRCP,TMAX,TMIN,SNOW&stations=USW00094728&startDate=2023-01-01&endDate=2026-10-31&units=metric&format=csv&includeAttributes=true`. Se conserva la precipitación en mm como la publica NOAA, incluida precipitación sólida en equivalente líquido. El indicador de nieve no sustituye a esa variable.
- [Calendario OPM](https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/): feriados federales nacionales observados. Se generó la lista de fechas con el calendario USFederalHolidayCalendar (pandas) y se incluye la lista exacta. No es un calendario de servicio de la MTA ni de eventos de NYC.
- [Newey y West, estimación HAC](https://www.nber.org/papers/t0055). Núcleo Bartlett con 7 rezagos calendario, ajuste de escala n/(n−k), intervalos asintóticos del 95 %. La tabla incluye sensibilidad con 14 y 28 rezagos.

### Especificación y lectura

- Modelo principal: por modo, log(viajes) ~ categoría de precipitación + efectos fijos de mes-año + día de semana + festivo federal observado + temperatura aproximada media (mínima y máxima / 2) y su cuadrado + indicador de nieve. Se centra temperatura en 15 °C y se reescala por 10.
- Grupo de referencia: <1 mm; nivel intermedio 1 a <10 mm y alto ≥10 mm. Umbrales operativos, no categorías meteorológicas oficiales. Se evalúa 5 mm y 15 mm en sensibilidad. Los umbrales cambian el conjunto de días del contraste: no son la misma estimación.
- 100 × (exp(β) − 1) convierte el coeficiente a diferencia porcentual de la media geométrica condicional. No es una diferencia en puntos porcentuales, un promedio aritmético ni un efecto causal.
- El cociente metro/bus se estima como log(metro)−log(bus) en la misma muestra y con los mismos controles. Así se hace inferencia sobre el contraste preservando la correlación entre modos en cada fecha. No identifica sustitución individual.
- En el modelo con interacciones, cada brecha de fin de semana es la suma del coeficiente principal y la interacción. La interacción por sí sola compara esos contrastes en escala logarítmica. Su intervalo incluye cero en cada modo.
- La comparación sin controles también usa log(viajes). No se confunde con la diferencia entre promedios aritméticos que muestra la primera página del tablero.
- Quedan sin controlar cierres de estaciones y rutas, conciertos, variación meteorológica entre barrios y cambios diarios de operación. Una asociación estable ante las pruebas incluidas no resuelve sesgo por variables omitidas ni predice viajes a futuro.

### Archivos

`Data/` contiene el recorte original de las dos fuentes y las fechas de calendario. `Resultados/` guarda salidas exactas de R. `Codigo/` contiene la estimación y la auditoría. `figures/` contiene gráficos estadísticos generados desde las salidas originales. `LinkedIn_y_demo.md` trae un borrador y un guion, incluyendo una versión de entrevista en inglés B1.
