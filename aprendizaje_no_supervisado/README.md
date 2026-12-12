# Aprendizaje no supervisado aplicado a TransMilenio

El proyecto agrupa 60 estaciones simuladas mediante K-Means. Se evalúan entre 2 y 10 grupos con el método del codo y el coeficiente de silueta. Se seleccionaron seis grupos, con silueta de 0,2706.

## Ejecución desde la raíz del repositorio

```cmd
cd aprendizaje_no_supervisado
python -m pip install -r requirements.txt
python generar_dataset.py
python clustering.py
python -m pytest tests/test_clustering.py -v
```

## Archivos

- `data/estaciones_transmilenio.csv`: muestra sintética.
- `generar_dataset.py`: generación reproducible de datos.
- `clustering.py`: entrenamiento, evaluación y gráficas.
- `resultados/`: tablas y gráficas generadas.
- `tests/test_clustering.py`: diez pruebas automatizadas.
- [Descripción de datos](docs/descripcion_datos.md).
- [Informe de pruebas](docs/informe_pruebas.md).

Los datos no son oficiales. La separación de los grupos es débil y las conclusiones son únicamente académicas.
