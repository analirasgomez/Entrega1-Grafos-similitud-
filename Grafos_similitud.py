# 1/10/2025
import networkx as nx
import matplotlib.pyplot as plt
from itertools import combinations

categorias = {
    "Bus linea C1": {"sostenible": False, "Distancia(km)": 20,  "Medio": "carretera", "nº paradas": 36, "Circular": True},
    "Metro linea 6": {"sostenible": True,  "Distancia(km)": 23,  "Medio": "Vías",      "nº paradas": 28, "Circular": True},
    "Avion Madrid-Barcelona": {"sostenible": False, "Distancia(km)": 500, "Medio": "aire",      "nº paradas": 1,  "Circular": False},
}

G = nx.Graph()

# Nodos
for categoria, atributos in categorias.items():
    G.add_node(categoria, **atributos)

# Ponderaciones de similitudes
PESOS = {
    "medio": 3.0,        # mismo medio
    "sostenible": 2.0,   # misma sostenibilidad
    "circular": 1.0,     # ambos circulares o no
    "distancia": 2.0,    # proximidad en km
    "paradas": 1.0,      # proximidad en nº de paradas
}

def similitud_attrs(a: dict, b: dict) -> float:
    peso_total = sum(PESOS.values())
    score = 0.0

    # Categóricos
    medio_a = str(a.get("Medio", "")).lower()
    medio_b = str(b.get("Medio", "")).lower()
    score += PESOS["medio"] * (1.0 if medio_a == medio_b and medio_a != "" else 0.0)
    score += PESOS["sostenible"] * (1.0 if a.get("sostenible") == b.get("sostenible") else 0.0)
    score += PESOS["circular"]   * (1.0 if a.get("Circular")   == b.get("Circular")   else 0.0)

    # Numéricos (escalados a 0–1 con un rango razonable)
    if a.get("Distancia(km)") is not None and b.get("Distancia(km)") is not None:
        rango_dist = 600.0
        diff = abs(float(a["Distancia(km)"]) - float(b["Distancia(km)"]))
        score += PESOS["distancia"] * (1.0 - min(1.0, diff / rango_dist))

    if a.get("nº paradas") is not None and b.get("nº paradas") is not None:
        rango_par = 50.0
        diff = abs(int(a["nº paradas"]) - int(b["nº paradas"]))
        score += PESOS["paradas"] * (1.0 - min(1.0, diff / rango_par))

    return score / peso_total

# Aristas con pesos
for u, v in combinations(G.nodes, 2):
    w = similitud_attrs(G.nodes[u], G.nodes[v])
    G.add_edge(u, v, weight=w)

# Arisras que unen nodos con uniones de mayor similitud encontrados 
aristas_top = {}
for u in G.nodes:
    vecinos = [(v, G[u][v]['weight']) for v in G.nodes if v != u]
    v_max, w_max = max(vecinos, key=lambda x: x[1])
    key = tuple(sorted((u, v_max)))
    # Nos quedamos con el mayor peso si varios nodos eligen la misma arista
    if key not in aristas_top or w_max > aristas_top[key]:
        aristas_top[key] = w_max

# Para inspección rápida
print("Aristas seleccionadas (más similares por nodo):")
for (a, b), w in aristas_top.items():
    print(f"{a} — {b}: {w:.3f}")

# Visualización sólo de esas aristas
pos = nx.spring_layout(G, seed=42)
plt.figure(figsize=(10,6))
nx.draw_networkx_nodes(G, pos)
nx.draw_networkx_labels(G, pos, font_size=10)

# Dibuja únicamente las aristas top
edges_top = list(aristas_top.keys())
pesos_top = [aristas_top[e] for e in edges_top]
nx.draw_networkx_edges(
    G, pos,
    edgelist=edges_top,
    width=[2 + 6*(w - min(pesos_top)) if len(pesos_top) > 1 else 3 for w in pesos_top]
)
nx.draw_networkx_edge_labels(
    G, pos,
    edge_labels={e: f"{aristas_top[e]:.2f}" for e in edges_top},
    font_size=8
)

plt.title("Grafo con conexiones al transporte mas similar siguiendo stributos")
plt.axis("off")
plt.tight_layout()
plt.show()


