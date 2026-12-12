# Actividad 5 – Métodos de aprendizaje supervisado

Clasificación de la congestión de TransMilenio mediante un árbol de decisión. Este módulo es independiente de la Actividad 4, que utiliza agrupamiento no supervisado.

## Ejecución en Windows (CMD)

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python generar_dataset.py
python modelo_supervisado.py
python -m pytest tests/test_clasificacion.py -v
```

## Documentación

- [Dataset](data/estaciones_congestion.csv)
- [Generador](generar_dataset.py)
- [Modelo](modelo_supervisado.py)
- [Descripción de datos](docs/descripcion_datos.md)
- [Informe de pruebas](docs/informe_pruebas.md)
- [Mapa conceptual](docs/mapa_conceptual.md)
- [Métricas](resultados/metricas.csv)
- [Reglas](resultados/reglas_decision.txt)
- [Predicciones](resultados/predicciones.csv)
- [Pruebas automatizadas](tests/test_clasificacion.py)

## Resultados

1.000 registros simulados, 800 de entrenamiento y 200 de prueba. Exactitud del 81 % y 10 pruebas automatizadas aprobadas. Los resultados no representan una validación con datos oficiales.

## Video

Pendiente de incorporar el enlace del video explicativo (máximo cinco minutos).
