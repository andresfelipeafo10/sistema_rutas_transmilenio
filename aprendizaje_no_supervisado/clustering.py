
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

# Ubicacion de los archivos
base = Path(__file__).resolve().parent
resultados = base / "resultados"
resultados.mkdir(exist_ok=True)

# Cargar el conjunto de datos
df = pd.read_csv(
    base / "data" / "estaciones_transmilenio.csv"
)

# Seleccionar las variables numericas
variables = [
    "pasajeros_diarios",
    "rutas_disponibles",
    "tiempo_espera_min",
    "conexiones"
]

X = df[variables]

# Estandarizar los datos
escalador = StandardScaler()
X_escalado = escalador.fit_transform(X)

# Evaluar diferentes cantidades de grupos
inercias = []
siluetas = []
valores_k = list(range(2, 11))

for k in valores_k:
    modelo = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    etiquetas = modelo.fit_predict(X_escalado)

    inercias.append(modelo.inertia_)
    siluetas.append(
        silhouette_score(X_escalado, etiquetas)
    )

# Seleccionar el mejor numero de grupos
mejor_k = valores_k[siluetas.index(max(siluetas))]

# Entrenar el modelo definitivo
modelo_final = KMeans(
    n_clusters=mejor_k,
    random_state=42,
    n_init=10
)

df["grupo"] = modelo_final.fit_predict(X_escalado)

# Mostrar los resultados
print("Total de estaciones:", len(df))
print("Numero de grupos:", mejor_k)
print("Coeficiente de silueta:", round(max(siluetas), 4))

print("\nEstaciones por grupo:")
print(df["grupo"].value_counts().sort_index())

resumen = df.groupby("grupo")[variables].mean()

print("\nCaracteristicas promedio por grupo:")
print(resumen.round(2).to_string())

# Guardar los resultados
df.to_csv(
    resultados / "estaciones_agrupadas.csv",
    index=False,
    encoding="utf-8-sig"
)

resumen.round(2).to_csv(
    resultados / "resumen_grupos.csv"
)

# Grafica del metodo del codo
plt.figure(figsize=(8, 5))
plt.plot(valores_k, inercias, marker="o")
plt.title("Metodo del codo")
plt.xlabel("Numero de grupos")
plt.ylabel("Inercia")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(resultados / "metodo_codo.png", dpi=200)
plt.close()

# Grafica del coeficiente de silueta
plt.figure(figsize=(8, 5))
plt.plot(valores_k, siluetas, marker="o")
plt.title("Evaluacion del coeficiente de silueta")
plt.xlabel("Numero de grupos")
plt.ylabel("Coeficiente de silueta")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(resultados / "silueta.png", dpi=200)
plt.close()

# Visualizacion de los grupos
plt.figure(figsize=(9, 6))

for grupo in sorted(df["grupo"].unique()):
    datos = df[df["grupo"] == grupo]

    plt.scatter(
        datos["pasajeros_diarios"],
        datos["rutas_disponibles"],
        label=f"Grupo {grupo}",
        s=65
    )

plt.title("Agrupamiento de estaciones simuladas")
plt.xlabel("Pasajeros diarios")
plt.ylabel("Rutas disponibles")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(resultados / "agrupamiento.png", dpi=200)
plt.close()

print("\nProceso finalizado correctamente.")
print("Resultados guardados en:", resultados)
