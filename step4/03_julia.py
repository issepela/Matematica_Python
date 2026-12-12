"""
GLI INSIEMI DI JULIA: FISSO c, CAMBIO IL PUNTO DI PARTENZA
=======================================================================

L'IDEA (spiegata semplice):
Fissiamo un numero complesso c e consideriamo la formula

    z(nuovo) = z * z + c

Ogni PIXEL dell'immagine e' un diverso punto di partenza z0. Per ognuno:

    1) applichiamo la formula tante volte;
    2) contiamo dopo quanti passi il punto "scappa" lontano (fuga);
    3) coloriamo il pixel in base a quel numero di passi.

I punti che NON scappano entro il numero massimo di passi sono neri.
Questi punti neri formano il JULIA PIENO; il suo bordo e' l'INSIEME DI JULIA,
spesso una figura frattale.

Quando consideriamo che un punto e' "scappato"? Quando abs(z) supera
max(2, |c|): da li' in poi la distanza continua a crescere (la
disuguaglianza e' stretta).

COSA PROVARE
    1) c = 0: i punti neri formano un disco (la formula e' z -> z*z).
    2) c = -1: compare una figura chiamata "basilica".
    3) c = 1: quasi tutto fugge; resta una specie di polvere di punti.
    4) Fai zoom su un bordo con la lente della barra in alto: il programma
       RICALCOLA la zona visibile e compaiono nuovi dettagli. Confronta
       50, 200 e 500 iterazioni. "Vista iniziale" riporta tutto com'era.
    5) SFIDA: aggiungi un clic per scegliere z0 e disegnare la sua traiettoria
       (guarda come fa 05_mandelbrot_e_julia.py per i clic).

ESPLORA IL CODICE
    - dove si fissa c?                       -> funzione calcola_julia
    - dove ogni pixel diventa uno z0?        -> griglia_complessa(...)
    - dove si ripete la formula?             -> tempo_di_fuga(...), in utilita_frattali.py

COMANDI
    cursori Re c, Im c -> il numero c
    cursore iterazioni -> quanti passi al massimo (di piu' = piu' dettagli, piu' lento)
    pulsanti           -> alcuni valori di c da provare
    Vista iniziale     -> torna alla zona di partenza
    lente / mano       -> zoom e spostamento (l'immagine si ricalcola)

Il risultato e' un'APPROSSIMAZIONE: un punto che non scappa entro il numero
di passi scelto non e' sicuramente nell'insieme.

NOTA TECNICA: usa "numpy" e "matplotlib" e il file utilita_frattali.py (nella
stessa cartella). Si esegue come un normale script:

    .\\.venv\\Scripts\\python.exe step4_preview\\03_julia.py
"""

import matplotlib.pyplot as plt
from matplotlib.widgets import Button, Slider

from utilita_frattali import VistaFrattale, colore_di_fuga, griglia_complessa, tempo_di_fuga

# ---------------------------------------------------------------
# 1) PARAMETRI INIZIALI
# ---------------------------------------------------------------
C_INIZIALE = -1 + 0j
ITERAZIONI_INIZIALI = 100
VISTA_INIZIALE = (-2.0, 2.0, -1.5, 1.5)    # x_min, x_max, y_min, y_max
RISOLUZIONE = 500                          # pixel in orizzontale

# ---------------------------------------------------------------
# 2) FINESTRA E COMANDI
# ---------------------------------------------------------------
figura = plt.figure(figsize=(10, 8))
figura.suptitle("Insieme di Julia", fontsize=13)

assi = figura.add_axes((0.08, 0.30, 0.84, 0.60))
assi.set_xlabel("parte reale di z0")
assi.set_ylabel("parte immaginaria di z0")

cursore_re_c = Slider(figura.add_axes((0.15, 0.20, 0.55, 0.025)), "Re c", -2.0, 2.0,
                      valinit=C_INIZIALE.real, valstep=0.001)
cursore_im_c = Slider(figura.add_axes((0.15, 0.15, 0.55, 0.025)), "Im c", -2.0, 2.0,
                      valinit=C_INIZIALE.imag, valstep=0.001)
cursore_iterazioni = Slider(figura.add_axes((0.15, 0.10, 0.55, 0.025)), "iterazioni", 20, 1000,
                            valinit=ITERAZIONI_INIZIALI, valstep=10)

pulsanti = {}
for posizione, (nome, valore_c) in enumerate([("c = 0", 0j), ("c = -1", -1 + 0j),
                                              ("c = 1", 1 + 0j), ("c = i", 1j)]):
    pulsanti[nome] = (Button(figura.add_axes((0.76, 0.205 - 0.05 * posizione, 0.14, 0.04)), nome),
                      valore_c)
pulsante_vista = Button(figura.add_axes((0.76, 0.005, 0.14, 0.04)), "Vista iniziale")


# ---------------------------------------------------------------
# 3) IL CALCOLO: c fisso, un diverso z0 per ogni pixel
# ---------------------------------------------------------------
def calcola_julia(x_min, x_max, y_min, y_max, larghezza, altezza):
    c = complex(cursore_re_c.val, cursore_im_c.val)
    n_max = int(cursore_iterazioni.val)
    z0 = griglia_complessa(x_min, x_max, y_min, y_max, larghezza, altezza)
    passi = tempo_di_fuga(z0, c, n_max, soglia=max(2.0, abs(c)))
    return colore_di_fuga(passi, n_max)


colori = plt.get_cmap("turbo").copy()
colori.set_bad("black")          # i punti che non fuggono sono neri

vista = VistaFrattale(assi, calcola_julia, VISTA_INIZIALE, risoluzione=RISOLUZIONE,
                      stile=dict(cmap=colori, vmin=0, vmax=1))


# ---------------------------------------------------------------
# 4) COSA SUCCEDE QUANDO TOCCHI UN COMANDO
# ---------------------------------------------------------------
def aggiorna_titolo(valore=None):
    assi.set_title(f"Julia per c = {cursore_re_c.val:.3f}{cursore_im_c.val:+.3f}i "
                   f"({int(cursore_iterazioni.val)} iterazioni)")


def cambia_parametri(valore=None):
    aggiorna_titolo()
    vista.ricalcola_differito()


def scegli_c(valore_c):
    cursore_re_c.set_val(valore_c.real)
    cursore_im_c.set_val(valore_c.imag)


for cursore in (cursore_re_c, cursore_im_c, cursore_iterazioni):
    cursore.on_changed(cambia_parametri)
for pulsante, valore_c in pulsanti.values():
    pulsante.on_clicked(lambda evento, v=valore_c: scegli_c(v))
pulsante_vista.on_clicked(vista.vista_iniziale)

aggiorna_titolo()
plt.show()
