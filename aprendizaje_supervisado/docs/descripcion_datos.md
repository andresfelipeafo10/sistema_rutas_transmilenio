# Descripción de los datos

Actividad 5 – Métodos de aprendizaje supervisado

El proyecto utiliza 1.000 registros simulados de condiciones de congestión en TransMilenio. No corresponden a mediciones oficiales. El archivo [estaciones_congestion.csv](../data/estaciones_congestion.csv) se genera mediante [generar_dataset.py](../generar_dataset.py).

| Variable | Descripción |
|---|---|
| pasajeros_diarios | Cantidad diaria de pasajeros simulada |
| rutas_disponibles | Número de rutas |
| tiempo_espera_min | Tiempo de espera en minutos |
| conexiones | Número de conexiones |
| hora_pico | Indicador binario: 0 no, 1 sí |
| nivel_congestion | Etiqueta objetivo: Baja, Media o Alta |

También se observan identificadores de estación y zona en la salida del generador. Las cinco primeras variables de la tabla son las utilizadas por el árbol.

## Distribución

| Categoría | Registros |
|---|---:|
| Baja | 236 |
| Media | 486 |
| Alta | 278 |

Se utilizaron 800 registros para entrenamiento y 200 para evaluación. Los datos sintéticos permiten demostrar el procedimiento, pero no validar su aplicación operativa. Para ello se requerirían datos reales de afluencia, rutas y tiempos de espera, con etiquetas verificadas.
