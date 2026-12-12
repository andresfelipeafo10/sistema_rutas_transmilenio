# Descripción de los datos

Se construyó una muestra sintética de 60 estaciones de TransMilenio mediante NumPy y Pandas, con semilla 42. Los nombres de las estaciones son ficticios y las troncales sirven como referencia contextual. No se emplearon mediciones oficiales ni se verificó la disponibilidad de todas las variables en fuentes públicas. La muestra tiene fines académicos.

| Variable | Descripción |
|---|---|
| estacion | Identificador ficticio único |
| troncal | Troncal asignada |
| pasajeros_diarios | Pasajeros simulados: 1000 a 30000 |
| rutas_disponibles | Número de rutas: 2 a 24 |
| tiempo_espera_min | Espera simulada: 3 a 15 minutos |
| conexiones | Número de conexiones: 1 a 9 |

El archivo se encuentra en `data/estaciones_transmilenio.csv`. Las cuatro variables numéricas se estandarizan antes de aplicar K-Means. Los identificadores y troncales no intervienen en el entrenamiento. Los resultados no representan el funcionamiento real del sistema.
