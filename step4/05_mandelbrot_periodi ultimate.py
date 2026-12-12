"""
MANDELBROT COLORATO SECONDO IL PERIODO
=======================================================================

L'IDEA (spiegata semplice):
Nella normale immagine di Mandelbrot i colori mostrano QUANTO CI METTE a
scappare un punto che sta FUORI. Tutto cio' che non scappa e' nero e non
sappiamo altro. Qui facciamo il contrario: guardiamo DENTRO.

Per ogni valore di c il programma:

    1) parte da z0 = 0 e applica z = z*z + c molte volte, senza guardare
       (aspetta che la successione si assesti: il "transitorio");
    2) si ferma su un valore z* e continua a calcolare;
    3) controlla se, dopo p passi, torna (quasi) esattamente in z*, e poi
       ancora dopo 2p e 3p passi. Prova p = 1, 2, 3... in ordine e prende
       il PIU' PICCOLO p che funziona: e' il periodo stimato;
    4) controlla che il ciclo sia ATTRATTIVO: il modulo del prodotto dei
       fattori 2*z lungo il ciclo deve essere minore di 1. Se e' vicino a 1,
       o maggiore, il punto resta "non classificato".

I colori:

    periodo 1, 2, 3, ... -> un colore per ciascun periodo (vedi la legenda)
    fuggito              -> blu scuro: la traiettoria e' scappata (abs(z) > 2)
    non classificato     -> grigio: nessun periodo trovato fra 1 e il massimo

ATTENZIONE: il risultato e' una STIMA con una tolleranza, non una
dimostrazione. Un punto non classificato:

    - puo' avere un periodo piu' grande del massimo scelto;
    - puo' non essersi ancora assestato (vicino ai bordi ci vogliono molti passi);
    - puo' stare sul bordo, o comportarsi in modo irregolare.

NON chiamarlo automaticamente caotico, e non pensare che appartenga a
Mandelbrot solo perche' non e' ancora scappato. Esempio: c = -2 da'
0 -> -2 -> 2 -> 2 -> ... ; e' limitato, ma finisce in un punto fisso
repulsivo, quindi e' "non classificato".

PROVE (clicca vicino a questi valori di c, sull'asse reale)
    c = 0           -> periodo 1
    c = -1          -> periodo 2
    c = -1.3125     -> periodo 4
    c = -1.375625   -> periodo 8
    c = -1.752225   -> periodo 3 (la finestra di periodo 3 che avevamo
                       trovato nel diagramma di biforcazione)
Confrontale con la tabella dei raddoppi e con il diagramma dello Step 3.

COSA PROVARE
    1) Trova le regioni di periodo 1, 2 e 4. Il cursore r del file 05 le
       attraversa sull'asse reale.
    2) Cerca una regione di periodo 3 e altre regioni che non sono raddoppi
       (5, 6, 7...). Usa lo zoom e la legenda.
    3) Cambia il periodo massimo e le iterazioni: quali punti passano da
       "non classificato" a un colore? Perche' il risultato vicino ai
       bordi puo' cambiare?

COMANDI
    cursore iterazioni   -> passi di transitorio prima di guardare il ciclo
    cursore periodo max  -> periodo massimo cercato (da 2 a 24)
    clic sulla mappa     -> mostra il periodo e i grafici della successione
    Vista iniziale       -> torna alla zona di partenza
    lente / mano         -> zoom e spostamento (l'immagine si ricalcola)

I grafici a destra mostrano le parti reale e immaginaria di z nel tempo, la
distanza abs(z) dall'origine e la traiettoria nel piano complesso. Partono da
z0 = 0 e si fermano al numero di iterazioni scelto oppure al primo valore con
abs(z) > 2, segnato dalla linea tratteggiata nel grafico della distanza.

NOTA TECNICA: usa "numpy" e "matplotlib" e il file utilita_frattali.py (nella
stessa cartella). Si esegue come un normale script:

    .\\.venv\\Scripts\\python.exe "step4_preview\\05_mandelbrot_periodi copy.py"
"""

import colorsys

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from matplotlib.widgets import Button, Slider

from utilita_frattali import VistaFrattale, clic_normale, griglia_complessa, tempo_di_fuga

# ---------------------------------------------------------------
# 1) PARAMETRI INIZIALI
# ---------------------------------------------------------------
ITERAZIONI_INIZIALI = 50
PERIODO_MAX_INIZIALE = 10
VISTA_INIZIALE = (-2.5, 1.0, -1.25, 1.25)
RISOLUZIONE = 450

RIPETIZIONI = 3                    # quante volte il ciclo deve ripetersi per crederci
TOLLERANZA = 1e-6                  # quanto vicini devono tornare i valori
LOG_MOLTIPLICATORE_MAX = np.log(0.99)   # ciclo attrattivo: moltiplicatore sotto 0.99

FUGGITO = 0                        # valori scritti nell'immagine
NON_CLASSIFICATO = -1              # (un periodo p vale p)


# ---------------------------------------------------------------
# 2) IL CALCOLO: il periodo stimato per ogni c
# ---------------------------------------------------------------
def classifica(c, n_transitorio, periodo_max):
    """Per ogni c: FUGGITO, NON_CLASSIFICATO oppure il periodo stimato (1, 2, 3...)."""
    passi, indici, z_finale, parametri = tempo_di_fuga(0, c, n_transitorio, soglia=2.0,
                                                       restituisci_stato=True)
    esito = np.full(c.size, NON_CLASSIFICATO)
    esito[np.isfinite(passi.ravel())] = FUGGITO

    # ora, solo per i punti non fuggiti, seguiamo ancora un po' la successione
    # e guardiamo se ritorna al punto di riferimento z_finale
    punto_di_riferimento = z_finale
    z = z_finale.copy()
    n_passi = periodo_max * RIPETIZIONI
    ritorni = np.zeros((n_passi, z.size), dtype=bool)          # al passo s siamo tornati?
    log_moltiplicatore = np.zeros((periodo_max, z.size))      # log di |prodotto di 2*z|
    somma = np.zeros(z.size)

    with np.errstate(all="ignore"):
        for s in range(n_passi):
            if s < periodo_max:
                somma = somma + np.log(np.abs(2 * z))
                log_moltiplicatore[s] = somma
            z = z * z + parametri
            ritorni[s] = np.abs(z - punto_di_riferimento) < TOLLERANZA

    periodo = np.zeros(z.size, dtype=int)
    deciso = np.zeros(z.size, dtype=bool)
    for p in range(1, periodo_max + 1):
        torna = np.ones(z.size, dtype=bool)
        for k in range(1, RIPETIZIONI + 1):
            torna &= ritorni[k * p - 1]          # tornati dopo p, 2p, 3p passi
        nuovi = torna & ~deciso                  # il piu' piccolo p che funziona
        deciso |= nuovi
        attrattivo = log_moltiplicatore[p - 1] < LOG_MOLTIPLICATORE_MAX
        periodo[nuovi & attrattivo] = p

    esito[indici[periodo > 0]] = periodo[periodo > 0]
    return esito.reshape(c.shape)


def colori_per_periodi(periodo_max):
    """Lista di colori: non classificato, fuggito, periodo 1, 2, ..., periodo_max."""
    colori = [(0.62, 0.62, 0.62), (0.04, 0.04, 0.18)]
    # colori ben distinti per i primi periodi; niente grigi, che si confonderebbero
    # con "non classificato"
    scuri = [c for i, c in enumerate(plt.get_cmap("tab10").colors) if i != 7]
    chiari = [c for i, c in enumerate(plt.get_cmap("tab20").colors) if i % 2 == 1 and i != 15]
    tavolozza = scuri + chiari
    for p in range(1, periodo_max + 1):
        if p <= len(tavolozza):
            colori.append(tavolozza[p - 1])
        else:                                            # periodi molto alti: tinte nuove
            colori.append(colorsys.hsv_to_rgb((p * 0.381966) % 1.0, 0.85, 0.95))
    return colori


# ---------------------------------------------------------------
# 3) FINESTRA E COMANDI
# ---------------------------------------------------------------
figura = plt.figure(figsize=(14, 10))
figura.suptitle("Mandelbrot colorato secondo il periodo", fontsize=13)

assi = figura.add_axes((0.06, 0.43, 0.50, 0.47))
assi.set_xlabel("parte reale di c")
assi.set_ylabel("parte immaginaria di c")

assi_z = figura.add_axes((0.65, 0.70, 0.32, 0.19))
assi_z.set_title("Successione di z")
assi_z.set_xlabel("iterazione n")
assi_z.set_ylabel("componenti di z")
linea_reale, = assi_z.plot([], [], label="parte reale")
linea_immaginaria, = assi_z.plot([], [], label="parte immaginaria")
assi_z.legend(fontsize=8, loc="upper right")
assi_z.grid(True, alpha=0.3)

assi_distanza = figura.add_axes((0.65, 0.43, 0.32, 0.19))
assi_distanza.set_title("Distanza dall'origine")
assi_distanza.set_xlabel("iterazione n")
assi_distanza.set_ylabel("abs(z)")
linea_distanza, = assi_distanza.plot([], [], color="tab:purple")
assi_distanza.axhline(2, color="tab:red", linestyle="--", linewidth=1)
assi_distanza.grid(True, alpha=0.3)

assi_piano = figura.add_axes((0.65, 0.16, 0.32, 0.19))
assi_piano.set_title("Traiettoria nel piano complesso")
assi_piano.set_xlabel("parte reale di z")
assi_piano.set_ylabel("parte immaginaria di z")
assi_piano.set_aspect("equal", adjustable="datalim")
assi_piano.grid(True, alpha=0.3)
linea_traiettoria, = assi_piano.plot([], [], marker="o", markersize=3, linewidth=1)

assi_legenda = figura.add_axes((0.06, 0.19, 0.50, 0.18))
assi_legenda.axis("off")

cursore_iterazioni = Slider(figura.add_axes((0.15, 0.14, 0.32, 0.025)), "iterazioni", 100, 2000,
                            valinit=ITERAZIONI_INIZIALI, valstep=50)
cursore_periodo = Slider(figura.add_axes((0.15, 0.09, 0.32, 0.025)), "periodo max", 2, 24,
                         valinit=PERIODO_MAX_INIZIALE, valstep=1)
pulsante_vista = Button(figura.add_axes((0.15, 0.02, 0.14, 0.045)), "Vista iniziale")
testo = figura.text(0.06, 0.39, "Clicca un punto della mappa per studiare la sua successione.",
                    fontsize=10, family="monospace")
punto_selezionato, = assi.plot([], [], marker="x", color="white", markersize=8,
                               markeredgewidth=2, linestyle="none", zorder=5)
c_selezionato = None


def calcola_periodi(x_min, x_max, y_min, y_max, larghezza, altezza):
    c = griglia_complessa(x_min, x_max, y_min, y_max, larghezza, altezza)
    return classifica(c, int(cursore_iterazioni.val), int(cursore_periodo.val))


def stile_per(periodo_max):
    """Colori e limiti perche' ogni valore intero (da -1 a periodo_max) abbia un suo colore."""
    return dict(cmap=ListedColormap(colori_per_periodi(periodo_max)),
                vmin=NON_CLASSIFICATO - 0.5, vmax=periodo_max + 0.5)


def applica_stile(immagine):
    stile = stile_per(int(cursore_periodo.val))
    immagine.set_cmap(stile["cmap"])
    immagine.set_clim(stile["vmin"], stile["vmax"])


def disegna_legenda(periodo_max):
    colori = colori_per_periodi(periodo_max)
    voci = [Patch(facecolor=colori[1], label="fuggito"),
            Patch(facecolor=colori[0], label="non classificato")]
    voci += [Patch(facecolor=colori[p + 1], label=f"periodo {p}") for p in range(1, periodo_max + 1)]
    assi_legenda.clear()
    assi_legenda.axis("off")
    assi_legenda.legend(handles=voci, loc="upper left", ncol=4,
                        fontsize=8, title="Legenda")


vista = VistaFrattale(assi, calcola_periodi, VISTA_INIZIALE, risoluzione=RISOLUZIONE,
                      stile=stile_per(PERIODO_MAX_INIZIALE), dopo_calcolo=applica_stile)
disegna_legenda(PERIODO_MAX_INIZIALE)


# ---------------------------------------------------------------
# 4) COSA SUCCEDE QUANDO TOCCHI UN COMANDO
# ---------------------------------------------------------------
def aggiorna_titolo():
    assi.set_title(f"{int(cursore_iterazioni.val)} iterazioni, periodo massimo "
                   f"{int(cursore_periodo.val)}")


def cambia_parametri(valore=None):
    aggiorna_titolo()
    disegna_legenda(int(cursore_periodo.val))
    if c_selezionato is not None:
        aggiorna_punto(c_selezionato)
    vista.ricalcola_differito()


def successione(c, n_passi):
    """Valori da z0=0 fino al numero di passi scelto o alla fuga."""
    valori = [0j]
    for _ in range(n_passi):
        z = valori[-1] * valori[-1] + c
        valori.append(z)
        if abs(z) > 2:
            break
    return np.array(valori)


def aggiorna_punto(c):
    esito = int(classifica(np.array([c]), int(cursore_iterazioni.val),
                           int(cursore_periodo.val))[0])
    if esito == FUGGITO:
        giudizio = "fuggito (abs(z) supera 2)"
    elif esito == NON_CLASSIFICATO:
        giudizio = "non classificato (non e' detto che sia caotico)"
    else:
        giudizio = f"periodo stimato: {esito}"
    testo.set_text(f"c = {c.real:.6f}{c.imag:+.6f}i    {giudizio}")
    punto_selezionato.set_data([c.real], [c.imag])

    valori = successione(c, int(cursore_iterazioni.val))
    passi = np.arange(len(valori))
    linea_reale.set_data(passi, valori.real)
    linea_immaginaria.set_data(passi, valori.imag)
    linea_distanza.set_data(passi, np.abs(valori))
    linea_traiettoria.set_data(valori.real, valori.imag)
    for asse in (assi_z, assi_distanza, assi_piano):
        asse.relim()
        asse.autoscale_view()
    figura.canvas.draw_idle()


def da_clic(evento):
    global c_selezionato
    if not clic_normale(evento, assi):
        return
    c_selezionato = complex(evento.xdata, evento.ydata)
    aggiorna_punto(c_selezionato)


cursore_iterazioni.on_changed(cambia_parametri)
cursore_periodo.on_changed(cambia_parametri)
figura.canvas.mpl_connect("button_press_event", da_clic)
pulsante_vista.on_clicked(vista.vista_iniziale)

aggiorna_titolo()
plt.show()
