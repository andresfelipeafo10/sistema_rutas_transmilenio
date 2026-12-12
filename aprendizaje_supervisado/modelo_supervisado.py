
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, plot_tree, export_text
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

# Rutas del proyecto
BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
RESULTADOS = BASE / "resultados"

RESULTADOS.mkdir(exist_ok=True)

# 1. Cargar el dataset
df = pd.read_csv(DATA / "estaciones_congestion.csv")

# 2. Seleccionar variables predictoras
variables = [
    "pasajeros_diarios",
    "rutas_disponibles",
    "tiempo_espera_min",
    "conexiones",
    "hora_pico"
]

X = df[variables]
y = df["nivel_congestion"]

# 3. Dividir los datos
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 4. Crear el modelo
modelo = DecisionTreeClassifier(
    criterion="gini",
    max_depth=5,
    min_samples_leaf=10,
    random_state=42
)

# 5. Entrenar el modelo
modelo.fit(X_train, y_train)

# 6. Realizar predicciones
y_pred = modelo.predict(X_test)

# 7. Evaluar el modelo
metricas = {
    "exactitud": accuracy_score(y_test, y_pred),
    "precision": precision_score(
        y_test, y_pred, average="weighted", zero_division=0
    ),
    "recall": recall_score(
        y_test, y_pred, average="weighted", zero_division=0
    ),
    "f1_score": f1_score(
        y_test, y_pred, average="weighted", zero_division=0
    )
}

pd.DataFrame([metricas]).to_csv(
    RESULTADOS / "metricas.csv",
    index=False
)

# 8. Guardar las predicciones
predicciones = X_test.copy()
predicciones["congestion_real_simulada"] = y_test
predicciones["congestion_predicha"] = y_pred

predicciones.to_csv(
    RESULTADOS / "predicciones.csv",
    index=False
)

# 9. Graficar el arbol de decision
plt.figure(figsize=(24, 12))

plot_tree(
    modelo,
    feature_names=variables,
    class_names=list(modelo.classes_),
    filled=True,
    rounded=True,
    fontsize=8
)

plt.title("Arbol de decision - Congestion de TransMilenio")
plt.tight_layout()
plt.savefig(
    RESULTADOS / "arbol_decision.png",
    dpi=180
)
plt.close()

# 10. Matriz de confusion
categorias = ["Baja", "Media", "Alta"]

matriz = confusion_matrix(
    y_test,
    y_pred,
    labels=categorias
)

plt.figure(figsize=(8, 6))

sns.heatmap(
    matriz,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=categorias,
    yticklabels=categorias
)

plt.title("Matriz de confusion")
plt.xlabel("Categoria predicha")
plt.ylabel("Categoria real simulada")
plt.tight_layout()
plt.savefig(
    RESULTADOS / "matriz_confusion.png",
    dpi=150
)
plt.close()

# 11. Importancia de las variables
importancia = pd.Series(
    modelo.feature_importances_,
    index=variables
).sort_values()

plt.figure(figsize=(10, 6))
importancia.plot(kind="barh")
plt.title("Importancia de las variables")
plt.xlabel("Importancia relativa")
plt.tight_layout()
plt.savefig(
    RESULTADOS / "importancia_variables.png",
    dpi=150
)
plt.close()

# 12. Exportar las reglas de decision
reglas = export_text(
    modelo,
    feature_names=variables
)

(RESULTADOS / "reglas_decision.txt").write_text(
    reglas,
    encoding="utf-8"
)

# 13. Mostrar resultados
print("Total de registros:", len(df))
print("Datos de entrenamiento:", len(X_train))
print("Datos de prueba:", len(X_test))

print("\nRESULTADOS DEL MODELO")

for nombre, valor in metricas.items():
    print(f"{nombre}: {valor:.4f}")

print("\nINFORME DE CLASIFICACION")
print(classification_report(
    y_test,
    y_pred,
    zero_division=0
))

print("\nREGLAS DE DECISION")
print(reglas)

print("\nProceso finalizado correctamente.")
print("Resultados guardados en:", RESULTADOS)
