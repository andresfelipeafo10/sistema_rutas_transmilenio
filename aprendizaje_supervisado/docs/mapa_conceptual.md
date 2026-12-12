# Mapa conceptual – Árboles y reglas de decisión

Síntesis conceptual aplicada al proyecto, basada en el tema indicado para el capítulo 17; no es una transcripción del capítulo.

```mermaid
graph TD
 A[Aprendizaje supervisado] --> B[Datos etiquetados]
 A --> C[Árbol de decisión]
 C --> D[Nodos y condiciones]
 D --> E[División por variables]
 E --> F[Hojas: clases]
 C --> G[Impureza Gini]
 C --> H[Reglas de decisión]
 H --> I[Si condición entonces clase]
 B --> J[Entrenamiento y prueba]
 J --> K[Evaluación]
 K --> L[Matriz de confusión y métricas]
 C --> M[Control de complejidad]
 M --> N[Reducir sobreajuste]
 F --> O[Congestión baja media alta]
```

Referencia indicada en la actividad: Palma Méndez, J. T. (2008). Inteligencia artificial: métodos, técnicas y aplicaciones. McGraw-Hill España. Capítulo 17.
