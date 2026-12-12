"""
LA MAPPA LOGISTICA: IL DIAGRAMMA DI BIFORCAZIONE
=======================================================================

L'IDEA (spiegata semplice):
Nei file precedenti abbiamo visto che, per ogni tasso di crescita r,
la popolazione dopo tanti anni:

    - si stabilizza su UN valore,
    - oppure oscilla fra 2, 4, 8... valori,
    - oppure non si ripete mai (caos).

Adesso mettiamo TUTTE le risposte in un unico disegno:

    orizzontale -> il tasso di crescita r
    verticale   -> i valori che la popolazione tocca "alla fine"

Per ogni r il programma:

    1) parte da una popolazione qualsiasi;
    2) applica la formula 1000 volte, senza disegnare niente (aspetta che
       la popolazione si assesti, il "transitorio");
    3) applica la formula ancora 100 volte e disegna un puntino ogni volta.

Per farlo per 1500 valori di r in un attimo usiamo NumPy, che calcola
tutti gli r insieme come se fossero una lista unica.

Il disegno ottenuto si chiama DIAGRAMMA DI BIFORCAZIONE:

    r < 1        -> la popolazione si estingue
    1 < r < 3    -> un solo valore, che cresce con r
    r = 3        -> PRIMA BIFORCAZIONE: la linea si spezza in due
    r = 3.449... -> ogni ramo si spezza ancora: 4 valori
    ...          -> raddoppi sempre piu' ravvicinati (8, 16, 32...)
    r = 3.57...  -> comincia il CAOS
    r = 3.83...  -> nel mezzo del caos, una "finestra" con un ciclo di 3 valori!

COSA PROVARE
    1) Guarda il diagramma intero e trova le biforcazioni.
    2) Con i due cursori (o i pulsanti) ingrandisci una zona: la forma
       si RIPETE a scale sempre piu' piccole (e' un frattale).
    3) Ingrandisci la finestra del ciclo di 3 valori (r fra 3.82 e 3.86).

COMANDI
    cursore r min / r max -> l'intervallo di r da disegnare
    Tutto                 -> da 0 a 4
    Caos                  -> da 3.4 a 4
    Finestra di 3         -> da 3.82 a 3.86

NOTA TECNICA: usa "numpy" e "matplotlib". Si esegue come un normale script:

    .\\.venv\\Scripts\\python.exe step3_preview\\05_diagramma_biforcazione.py
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Button, Slider

# ---------------------------------------------------------------
# 1) PARAMETRI
# ---------------------------------------------------------------
N_VALORI_R = 1500             # quanti valori di r proviamo
ANNI_DI_ASSESTAMENTO = 1000   # anni "buttati via" (il transitorio)
PUNTI_PER_R = 100             # anni che disegniamo per ogni r
X_INIZIALE = 0.3              # la popolazione iniziale (non conta!)


# ---------------------------------------------------------------
# 2) IL CALCOLO: tutti gli r insieme grazie a NumPy
# ---------------------------------------------------------------
def calcola_diagramma(r_min, r_max):
    r = np.linspace(r_min, r_max, N_VALORI_R)
    x = np.full(N_VALORI_R, X_INIZIALE)

    for _ in range(ANNI_DI_ASSESTAMENTO):
        x = r * x * (1 - x)           # la solita formula, per tutti gli r insieme

    punti_r = []
    punti_x = []
    for _ in range(PUNTI_PER_R):
        x = r * x * (1 - x)
        punti_r.append(r)
        punti_x.append(x)

    return np.concatenate(punti_r), np.concatenate(punti_x)


# ---------------------------------------------------------------
# 3) FINESTRA
# ---------------------------------------------------------------
figura = plt.figure(figsize=(11, 7))
figura.suptitle("Diagramma di biforcazione della mappa logistica", fontsize=13)

assi = figura.add_axes((0.08, 0.28, 0.88, 0.62))
assi.set_xlabel("Tasso di crescita r")
assi.set_ylabel("Popolazione finale")
assi.grid(True, alpha=0.3)

puntini, = assi.plot([], [], linestyle="", marker=".", markersize=1, color="black", alpha=0.4)

cursore_min = Slider(figura.add_axes((0.15, 0.16, 0.45, 0.03)), "r min", 0.0, 3.99,
                     valinit=0.0, valstep=0.001)
cursore_max = Slider(figura.add_axes((0.15, 0.09, 0.45, 0.03)), "r max", 0.01, 4.0,
                     valinit=4.0, valstep=0.001)



# ---------------------------------------------------------------
# 4) DISEGNA IL DIAGRAMMA PER L'INTERVALLO SCELTO
# ---------------------------------------------------------------
def disegna(valore=None):
    r_min, r_max = cursore_min.val, cursore_max.val
    if r_min >= r_max:
        return   # intervallo senza senso: aspettiamo che l'altro cursore si sistemi

    punti_r, punti_x = calcola_diagramma(r_min, r_max)
    puntini.set_data(punti_r, punti_x)
    assi.set_xlim(r_min, r_max)
    assi.set_ylim(max(punti_x.min() - 0.02, -0.02), min(punti_x.max() + 0.02, 1.02))
    figura.canvas.draw_idle()


def vai_a(r_min, r_max):
    # se ci spostiamo in avanti dobbiamo alzare prima il massimo
    if r_min > cursore_max.val:
        cursore_max.set_val(r_max)
        cursore_min.set_val(r_min)
    else:
        cursore_min.set_val(r_min)
        cursore_max.set_val(r_max)


cursore_min.on_changed(disegna)
cursore_max.on_changed(disegna)


disegna()
plt.show()
