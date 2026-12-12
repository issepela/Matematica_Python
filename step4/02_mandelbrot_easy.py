import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize

# Parametri
width, height = 500, 500
max_iter = 100
x_min, x_max = -2.0, 1.0
y_min, y_max = -1.2, 1.2

x = np.linspace(x_min, x_max, width)
print(x)
y = np.linspace(y_min, y_max, height)
M = np.zeros((height, width), dtype=int)
for i in range(height):
    for j in range(width):
        c = x[j] + 1j * y[i] # punto complesso corrispondente al pixel (i, j)
        z = 0                # valore iniziale di z per l'iterazione del Mandelbrot
        count = 0
        while abs(z) <= 2 and count < max_iter:
            z = z*z + c
            count += 1
        M[i, j] = count if count < max_iter else 0
    


# possibili_cmap = 'turbo', 'tab20', 'viridis', 'cool', 'plasma', 'magma', 'inferno', 'cividis'
# manual_colorlist definisce i colori personalizzati per la mappa dei colori
# manual_colorlist = ['black', 'white', 'red', 'green', 'blue', 'yellow', 'cyan', 'magenta', 'orange','lime']
# plt.imshow(M, cmap=plt.cm.colors.ListedColormap(manual_colorlist), extent=(x_min, x_max, y_min, y_max))

# Visualizzazione
plt.figure(figsize=(10, 7))
plt.imshow(M, cmap='turbo', extent=(x_min, x_max, y_min, y_max))
plt.colorbar(label="Iterazioni")
plt.title("Insieme di Mandelbrot")
plt.xlabel("Re")
plt.ylabel("Im")
plt.show()