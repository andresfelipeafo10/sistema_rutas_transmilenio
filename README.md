# Sistema de búsqueda de rutas para TransMilenio

**Actividad:** aplicación de lógica, reglas y búsqueda heurística en Python  
**Programa:** Ingeniería en Análisis de Datos  
**Modalidad:** trabajo individual

## 1. ¿Qué hace este proyecto?

Este programa recibe una estación de origen y otra de destino. Luego revisa las estaciones y conexiones guardadas en una base de conocimiento y busca un recorrido con el menor costo estimado.

Para realizar la búsqueda utiliza el algoritmo A* (A estrella). El costo tiene en cuenta el tiempo de cada tramo y una penalización de cinco minutos por cada transbordo.

Este es un **prototipo académico**. La red incluida en `data/demo_network.json` tiene diez estaciones y conexiones creadas para practicar y probar el algoritmo. Aunque utiliza nombres conocidos de Bogotá, **las conexiones y los tiempos son ilustrativos y no representan una ruta oficial**.

## 2. ¿Qué necesito para ejecutarlo?

- Python 3.10 o superior.
- Visual Studio Code (recomendado, pero no obligatorio).
- No es necesario instalar librerías externas para la demostración.

Comprueba Python desde la terminal:

```bash
python --version
```

En Windows también puedes probar:

```bash
py --version
```

## 3. Ejecutar el programa

Abre en Visual Studio Code la carpeta `sistema_rutas_transmilenio`. Después abre **Terminal > Nueva terminal** y ejecuta:

```bash
python main.py --origin "Portal Norte" --destination "Calle 26"
```

El programa debe mostrar el recorrido, el tiempo estimado, los transbordos y el costo total.

También puedes iniciar el programa sin escribir las estaciones en el comando:

```bash
python main.py
```

En ese caso, el programa preguntará el origen y el destino.

En Windows se pueden utilizar los archivos `run_demo.bat` y `run_tests.bat` para iniciar la demostración o las pruebas con doble clic.

## 4. Ejecutar las pruebas

Desde la carpeta principal del proyecto escribe:

```bash
python -m unittest discover -s tests -v
```

La versión incluida contiene ocho pruebas automáticas. Estas revisan rutas con transbordos, estaciones desconocidas o cerradas, ausencia de conexión, origen igual al destino, lectura de un GTFS pequeño de prueba y selección del camino con menor costo.

## 5. ¿Cómo se representa el conocimiento?

La información principal está guardada en `data/demo_network.json`.

Cada estación tiene un identificador y un nombre. Cada conexión indica la estación de salida, la estación de llegada, el servicio y el tiempo de ejemplo.

El archivo `src/sistema_rutas/knowledge_base.py` organiza esos datos y aplica las reglas:

1. El origen y el destino deben existir.
2. No se puede utilizar una estación marcada como cerrada.
3. Solo se permiten conexiones registradas.
4. Para cambiar de servicio, la estación debe permitir el transbordo.

Estas reglas ayudan a descartar movimientos que no cumplen las condiciones definidas.

## 6. ¿Cómo trabaja A*?

A* compara el costo que lleva el recorrido con una estimación del costo que falta para llegar al destino. Se expresa así:

`f(n) = g(n) + h(n)`

- `g(n)`: costo acumulado hasta el punto actual. Suma el tiempo de los tramos y la penalización por transbordos.
- `h(n)`: estimación del costo que falta. El programa utiliza la distancia en línea recta entre estaciones y una velocidad límite alta para no sobreestimar el tiempo restante. Si faltan coordenadas, la estimación es cero.

El algoritmo explora primero los caminos con menor valor estimado y conserva el recorrido de menor costo encontrado.

## 7. Archivos del proyecto

- `main.py`: inicia el programa y muestra el resultado.
- `data/demo_network.json`: contiene la red pequeña de demostración.
- `src/sistema_rutas/knowledge_base.py`: organiza la base de conocimiento y las reglas.
- `src/sistema_rutas/a_star.py`: contiene el algoritmo A*.
- `src/sistema_rutas/gtfs_loader.py`: lector complementario para archivos GTFS.
- `tests/test_routes.py`: contiene las ocho pruebas automáticas.
- `docs/informe_pruebas.pdf`: presenta los casos de prueba y las evidencias.
- `evidencias/`: guarda capturas de las ejecuciones realizadas.
- `Documento_entrega_sistema_rutas.pdf`: informe principal.
- `guion_video.md`: guía para preparar el video.
- `INSTRUCCIONES_GIT.md`: pasos para publicar el proyecto.

## 8. Sobre el archivo GTFS

El módulo `gtfs_loader.py` es complementario; **no se necesita para ejecutar la demostración básica**. Se incluye como una posibilidad para trabajar con datos de transporte en formato GTFS.

La prueba automática de ese módulo utiliza un archivo ZIP pequeño creado para la prueba. No se ha comprobado el funcionamiento con el archivo oficial completo de TransMilenio. El lector construye conexiones a partir de los horarios entre paradas consecutivas, pero no filtra por fecha u hora, no calcula esperas ni consulta cierres en tiempo real. Por eso no debe presentarse como un planificador de viajes en tiempo real.

Como referencia para una futura mejora, TransMilenio publica conjuntos de datos GTFS estáticos y, desde noviembre de 2026, información bajo GTFS Realtime. Estas fuentes no se han integrado ni validado en la demostración incluida.

## 9. Fuentes consultadas

- Benítez, R. (2014). *Inteligencia artificial avanzada*. Editorial UOC.
- Datos Abiertos Bogotá. (s. f.). *Especificación GTFS (General Transport Feed Specification) - SITP*. https://datosabiertos.bogota.gov.co/dataset/especificacion-gtfs-general-transport-feed-specification-sitp
- TransMilenio S. A. (2026, 3 de noviembre). *Datos abiertos en tiempo real: TransMilenio conecta la operación del sistema con la tecnología de la ciudad*. https://www.transmilenio.gov.co/comunicaciones/noticias-de-transmilenio/especiales-transmilenio/datos-abiertos-tiempo-real-transmilenio-conecta-operacion-sistema-tecnologia-ciudad

## 10. Antes de entregar

- Ejecuta el programa en tu computador y conserva una captura.
- Ejecuta las pruebas y conserva la salida real de la terminal.
- Publica el proyecto en GitHub o GitLab.
- Si el repositorio es privado, agrega al tutor como colaborador.
- Graba el video individual de máximo cinco minutos.
- Completa en el PDF los enlaces reales del repositorio y del video.

**Importante:** no inventes resultados ni registros de Git. Los commits deben corresponder a cambios que realmente hayas realizado.
