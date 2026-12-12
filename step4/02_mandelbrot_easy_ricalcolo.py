import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Button

# Parametri
width, height = 500, 500
max_iter = 100
x_min, x_max = -2.0, 1.0
y_min, y_max = -1.2, 1.2


def calcola_mandelbrot(x_min, x_max, y_min, y_max):
    x = np.linspace(x_min, x_max, width)
    y = np.linspace(y_min, y_max, height)
    M = np.zeros((height, width), dtype=int)
    for i in range(height):
        for j in range(width):
            c = x[j] + 1j * y[i]  # punto complesso corrispondente al pixel (i, j)
            z = 0                 # valore iniziale di z per l'iterazione del Mandelbrot
            count = 0
            while abs(z) <= 2 and count < max_iter:
                z = z*z + c
                count += 1
            M[i, j] = count if count < max_iter else 0
    return M


# possibili_cmap = 'turbo', 'viridis', 'cool', 'plasma', 'magma', 'inferno', 'cividis'
# manual_colorlist definisce i colori personalizzati per la mappa dei colori
# manual_colorlist = ['black', 'white', 'red', 'green', 'blue', 'yellow', 'cyan', 'magenta', 'orange','lime']
# plt.imshow(M, cmap=plt.cm.colors.ListedColormap(manual_colorlist), extent=(x_min, x_max, y_min, y_max))

# Visualizzazione
fig, ax = plt.subplots(figsize=(10, 7))
fig.subplots_adjust(bottom=0.15)
M = calcola_mandelbrot(x_min, x_max, y_min, y_max)
img = ax.imshow(M, cmap='turbo', extent=(x_min, x_max, y_min, y_max), origin='lower')
fig.colorbar(img, ax=ax, label="Iterazioni")
ax.set_title("Insieme di Mandelbrot")
ax.set_xlabel("Re")
ax.set_ylabel("Im")


def ricalcola(event):
    # i limiti correnti sono quelli visibili dopo lo zoom
    nx_min, nx_max = ax.get_xlim()
    ny_min, ny_max = ax.get_ylim()
    ax.set_title("Calcolo in corso...")
    fig.canvas.draw_idle()
    fig.canvas.flush_events()
    nuova_M = calcola_mandelbrot(nx_min, nx_max, ny_min, ny_max)
    img.set_data(nuova_M)
    img.set_extent((nx_min, nx_max, ny_min, ny_max))
    img.set_clim(nuova_M.min(), nuova_M.max())
    ax.set_xlim(nx_min, nx_max)
    ax.set_ylim(ny_min, ny_max)
    ax.set_title("Insieme di Mandelbrot")
    fig.canvas.draw_idle()


ax_button = fig.add_axes([0.42, 0.03, 0.16, 0.07])
bottone = Button(ax_button, "Ricalcola")
bottone.on_clicked(ricalcola)

plt.show()