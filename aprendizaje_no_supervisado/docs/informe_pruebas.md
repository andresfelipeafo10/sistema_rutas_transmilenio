# Informe de pruebas

Se ejecutó `python -m pytest aprendizaje_no_supervisado/tests/test_clustering.py -v` desde la raíz del repositorio. Entorno: Python 3.14.0, Pytest 9.2.0, Windows. Resultado: 10 pruebas aprobadas en 1,14 segundos.

| ID | Prueba | Resultado |
|---|---|---|
| P01 | Existencia del dataset | Aprobada |
| P02 | Cantidad de 60 estaciones | Aprobada |
| P03 | Estructura de columnas | Aprobada |
| P04 | Ausencia de valores nulos | Aprobada |
| P05 | Valores numéricos positivos | Aprobada |
| P06 | Identificadores únicos | Aprobada |
| P07 | Integridad del agrupamiento | Aprobada |
| P08 | Seis grupos obtenidos | Aprobada |
| P09 | Coeficiente de silueta esperado | Aprobada |
| P10 | Existencia de cinco archivos de resultados | Aprobada |

En la primera ejecución, las pruebas fallaron porque el archivo estaba en la carpeta tests de la raíz. Se trasladó a aprendizaje_no_supervisado/tests y se ejecutó con la ruta correcta. Las pruebas verifican los archivos y los resultados de la muestra actual; no demuestran validez operativa en estaciones reales.
