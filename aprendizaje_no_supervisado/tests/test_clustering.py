
from pathlib import Path
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

BASE = Path(__file__).resolve().parents[1]

DATA = BASE / "data" / "estaciones_transmilenio.csv"
RESULTADOS = BASE / "resultados"

VARIABLES = [
    "pasajeros_diarios",
    "rutas_disponibles",
    "tiempo_espera_min",
    "conexiones"
]


def test_archivo_dataset():
    assert DATA.exists()


def test_cantidad_estaciones():
    df = pd.read_csv(DATA)
    assert len(df) == 60


def test_columnas_dataset():
    df = pd.read_csv(DATA)
    columnas = ["estacion", "troncal"] + VARIABLES
    assert list(df.columns) == columnas


def test_datos_sin_nulos():
    df = pd.read_csv(DATA)
    assert df.isnull().sum().sum() == 0


def test_valores_positivos():
    df = pd.read_csv(DATA)
    assert (df[VARIABLES] > 0).all().all()


def test_estaciones_unicas():
    df = pd.read_csv(DATA)
    assert df["estacion"].is_unique


def test_agrupamiento_completo():
    df = pd.read_csv(
        RESULTADOS / "estaciones_agrupadas.csv"
    )
    original = pd.read_csv(DATA)
    assert len(df) == 60
    assert df["grupo"].notna().all()
    pd.testing.assert_frame_equal(
        df.drop(columns="grupo"), original
    )


def test_numero_grupos():
    df = pd.read_csv(
        RESULTADOS / "estaciones_agrupadas.csv"
    )
    assert df["grupo"].nunique() == 6


def test_coeficiente_silueta():
    df = pd.read_csv(
        RESULTADOS / "estaciones_agrupadas.csv"
    )
    X = StandardScaler().fit_transform(df[VARIABLES])
    resultado = silhouette_score(X, df["grupo"])
    assert abs(resultado - 0.2706) < 0.0001


def test_archivos_resultados():
    archivos = [
        "agrupamiento.png",
        "metodo_codo.png",
        "silueta.png",
        "estaciones_agrupadas.csv",
        "resumen_grupos.csv"
    ]

    for archivo in archivos:
        ruta = RESULTADOS / archivo
        assert ruta.is_file()
        assert ruta.stat().st_size > 0
