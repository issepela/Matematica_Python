import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

# Parametri
width, height = 300, 300
transitorio = 200          # passi iniziali: aspettiamo che la successione si assesti
max_periodo = 10           # periodo massimo che cerchiamo
tolleranza = 1e-5          # quanto vicino deve tornare z per dire "e' tornato"
x_min, x_max = -2.0, 0.6
y_min, y_max = -1.2, 1.2

NON_CLASSIFICATO = -1     # (un periodo p vale p)

x = np.linspace(x_min, x_max, width)
y = np.linspace(y_min, y_max, height)
M = np.zeros((height, width), dtype=int)

for i in range(height):
    for j in range(width):
        M[i, j] = NON_CLASSIFICATO
        c = x[j] + 1j * y[i]   # punto complesso corrispondente al pixel (i, j)
        z = 0

        # 1) transitorio: calcoliamo senza guardare. Se scappa, e' fuggito
        count = 0
        while abs(z) <= 2 and count < transitorio:
            z = z*z + c
            count += 1
        if abs(z) > 2:
            M[i, j] = 0
            continue

        # 2) ci ricordiamo z, poi cerchiamo dopo quanti passi ci ritorna
        z_riferimento = z
        for periodo in range(1, max_periodo + 1):
            z = z*z + c
            if abs(z - z_riferimento) < tolleranza:
                M[i, j] = periodo       # il primo ritorno e' il periodo
                break
        # Se non abbiamo trovato un periodo, rimane NON_CLASSIFICATO

# Colori: non classificato, fuggito, periodo 1, 2, ..., max_periodo
colori = ['gray', 'black'] + list(plt.get_cmap('tab10').colors[:max_periodo])

# Visualizzazione
plt.figure(figsize=(10, 7))
plt.imshow(M, cmap=ListedColormap(colori), vmin=-1.5, vmax=max_periodo + 0.5,
           extent=(x_min, x_max, y_min, y_max))
legenda = [Patch(facecolor=colori[0], label="non classificato"),
           Patch(facecolor=colori[1], label="fuggito")]
legenda += [Patch(facecolor=colori[p + 1], label=f"periodo {p}") for p in range(1, max_periodo + 1)]
plt.legend(handles=legenda, loc='center left', bbox_to_anchor=(1.01, 0.5))
plt.title("Mandelbrot colorato secondo il periodo")
plt.xlabel("Re")
plt.ylabel("Im")
plt.tight_layout()
plt.show()
