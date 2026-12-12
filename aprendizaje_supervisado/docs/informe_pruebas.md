# Informe de pruebas

Actividad 5 – Métodos de aprendizaje supervisado

## Validación automatizada

Comando ejecutado desde la carpeta del módulo:

```cmd
python -m pytest tests/test_clasificacion.py -v
```

Python 3.14.0, Pytest 9.2.0. Resultado observado: 10 pruebas aprobadas en 1,19 segundos.

| Prueba | Resultado |
|---|---|
| Existencia del dataset | Aprobada |
| Cantidad de registros | Aprobada |
| Columnas requeridas | Aprobada |
| Ausencia de nulos | Aprobada |
| Valores no negativos | Aprobada |
| Categorías de congestión | Aprobada |
| Indicador de hora pico | Aprobada |
| Cantidad de predicciones | Aprobada |
| Predicciones sin nulos | Aprobada |
| Archivos de resultados | Aprobada |

![Pruebas](evidencias/pruebas_aprobadas.webp)

## Evaluación del modelo

| Indicador | Resultado |
|---|---:|
| Exactitud | 81,00 % |
| Precisión | 81,02 % |
| Recall | 81,00 % |
| F1-score | 80,98 % |

![Métricas](evidencias/metricas.webp)

| Real / Predicha | Baja | Media | Alta |
|---|---:|---:|---:|
| Baja | 36 | 11 | 0 |
| Media | 8 | 79 | 10 |
| Alta | 0 | 9 | 47 |

162 aciertos y 38 errores de 200 observaciones. No hubo confusiones directas entre las categorías extremas.

![Matriz](evidencias/matriz_confusion.webp)

![Árbol](evidencias/arbol_decision.webp)

![Importancia](evidencias/importancia_variables.webp)

Los pasajeros diarios y el tiempo de espera presentan la mayor importancia relativa. Las pruebas automatizadas comprueban integridad y generación de archivos, no garantizan rendimiento en datos reales ni sustituyen una evaluación independiente. El método de promediado de las métricas debe confirmarse en el código fuente.
