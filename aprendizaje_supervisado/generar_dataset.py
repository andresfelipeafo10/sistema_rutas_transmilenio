from pathlib import Path
import numpy as np
import pandas as pd

# Configuracion del experimento
rng = np.random.default_rng(42)
n = 1000

# Ubicacion del dataset
ruta = Path(__file__).resolve().parent / "data"
ruta.mkdir(exist_ok=True)

# Generacion de datos simulados
df = pd.DataFrame({
    "estacion": rng.choice(
        [f"Estacion_{i:02d}" for i in range(1, 61)], n
    ),
    "troncal": rng.choice([
        "Suba",
        "Calle 80",
        "Caracas",
        "Norte",
        "Americas",
        "NQS"
    ], n),
    "pasajeros_diarios": rng.integers(1000, 30001, n),
    "rutas_disponibles": rng.integers(2, 25, n),
    "tiempo_espera_min": rng.uniform(2, 20, n).round(2),
    "conexiones": rng.integers(1, 11, n),
    "hora_pico": rng.integers(0, 2, n)
})

# Calculo de un indicador simulado de congestion
puntaje = (
    df["pasajeros_diarios"] / 30000 * 40
    + df["tiempo_espera_min"] / 20 * 30
    + df["hora_pico"] * 20
    - df["rutas_disponibles"] / 24 * 15
    + df["conexiones"] / 10 * 10
    + rng.normal(0, 5, n)
)

# Asignacion de etiquetas
df["nivel_congestion"] = np.select(
    [puntaje < 30, puntaje < 55],
    ["Baja", "Media"],
    default="Alta"
)

# Guardar el dataset
archivo = ruta / "estaciones_congestion.csv"

df.to_csv(
    archivo,
    index=False,
    encoding="utf-8-sig"
)

# Mostrar resultados
print("Dataset generado correctamente")
print("Total de registros:", len(df))

print("\nPrimeros 10 registros:")
print(df.head(10).to_string(index=False))

print("\nDistribucion de niveles de congestion:")
print(df["nivel_congestion"].value_counts())

print("\nArchivo guardado en:")
print(archivo)