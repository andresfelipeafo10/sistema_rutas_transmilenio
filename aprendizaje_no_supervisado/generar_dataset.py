
from pathlib import Path
import pandas as pd
import numpy as np

rng = np.random.default_rng(42)

troncales = [
    "Caracas",
    "Autonorte",
    "Calle 80",
    "Américas",
    "Suba",
    "NQS"
]

datos = []

for i in range(60):
    datos.append({
        "estacion": f"Estacion_{i + 1:02d}",
        "troncal": rng.choice(troncales),
        "pasajeros_diarios": int(rng.integers(1000, 30001)),
        "rutas_disponibles": int(rng.integers(2, 25)),
        "tiempo_espera_min": round(rng.uniform(3, 15), 2),
        "conexiones": int(rng.integers(1, 10))
    })

df = pd.DataFrame(datos)

ruta = Path(__file__).resolve().parent / "data"
ruta.mkdir(exist_ok=True)

df.to_csv(
    ruta / "estaciones_transmilenio.csv",
    index=False,
    encoding="utf-8-sig"
)

print("Dataset simulado generado correctamente")
print("Total de estaciones:", len(df))
print(df.head(10).to_string(index=False))

