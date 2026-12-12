
from pathlib import Path
import pandas as pd
from sklearn.metrics import accuracy_score

BASE = Path(__file__).resolve().parents[1]
DATASET = BASE / "data" / "estaciones_congestion.csv"
RESULTADOS = BASE / "resultados"


def test_archivo_dataset():
    assert DATASET.is_file()


def test_cantidad_registros():
    df = pd.read_csv(DATASET)
    assert len(df) == 1000


def test_columnas_dataset():
    df = pd.read_csv(DATASET)
    columnas = [
        "pasajeros_diarios",
        "rutas_disponibles",
        "tiempo_espera_min",
        "conexiones",
        "hora_pico",
        "nivel_congestion"
    ]
    assert all(c in df.columns for c in columnas)


def test_datos_sin_nulos():
    df = pd.read_csv(DATASET)
    assert not df.isnull().any().any()


def test_valores_positivos():
    df = pd.read_csv(DATASET)
    columnas = [
        "pasajeros_diarios",
        "rutas_disponibles",
        "tiempo_espera_min",
        "conexiones"
    ]
    assert (df[columnas] >= 0).all().all()


def test_categorias_congestion():
    df = pd.read_csv(DATASET)
    assert set(df["nivel_congestion"]) == {
        "Baja", "Media", "Alta"
    }


def test_hora_pico():
    df = pd.read_csv(DATASET)
    assert df["hora_pico"].isin([0, 1]).all()


def test_cantidad_predicciones():
    df = pd.read_csv(RESULTADOS / "predicciones.csv")
    assert len(df) == 200


def test_predicciones_sin_nulos():
    df = pd.read_csv(RESULTADOS / "predicciones.csv")
    assert not df.isnull().any().any()


def test_archivos_resultados():
    archivos = [
        "arbol_decision.png",
        "importancia_variables.png",
        "matriz_confusion.png",
        "metricas.csv",
        "predicciones.csv",
        "reglas_decision.txt"
    ]

    for archivo in archivos:
        ruta = RESULTADOS / archivo
        assert ruta.is_file()
        assert ruta.stat().st_size > 0
