"""
UTILITA' COMUNI PER GLI SCRIPT DELLO STEP 4 (non si lancia da solo)
=======================================================================

Qui ci sono i pezzi che servono a piu' programmi, cosi' non vanno copiati
in ogni file:

    griglia_complessa(...)  -> una griglia di numeri complessi, uno per pixel
    tempo_di_fuga(...)      -> per ogni pixel, dopo quanti passi la
                               traiettoria "scappa" lontano
    colore_di_fuga(...)     -> trasforma i passi in numeri fra 0 e 1 (colori)
    VistaFrattale           -> un'immagine che si RICALCOLA quando fai zoom
    clic_normale(...)       -> riconosce un clic "vero" (non zoom o spostamento)

LO ZOOM CHE RICALCOLA
Lo zoom della barra di Matplotlib, da solo, ingrandisce solo i pixel gia'
calcolati. VistaFrattale invece ascolta i cambi di zona visibile (zoom,
spostamento, "indietro", "casa") e, dopo una breve pausa, calcola una
NUOVA griglia solo per la zona visibile. Mentre calcola mostra la scritta
"Calcolo in corso...".

NOTA TECNICA: usa "numpy" e "matplotlib". Gli script lo importano con
"from utilita_frattali import ...": basta tenere i file nella stessa cartella.
"""

import numpy as np

PAUSA_PRIMA_DI_RICALCOLARE_MS = 200


def griglia_complessa(x_min, x_max, y_min, y_max, larghezza, altezza):
    """Un numero complesso per pixel: la parte reale cresce verso destra,
    quella immaginaria verso l'alto (la riga 0 e' quella in basso)."""
    passo_x = (x_max - x_min) / larghezza
    passo_y = (y_max - y_min) / altezza
    parte_reale = x_min + (np.arange(larghezza) + 0.5) * passo_x
    parte_immaginaria = y_min + (np.arange(altezza) + 0.5) * passo_y
    return parte_reale[np.newaxis, :] + 1j * parte_immaginaria[:, np.newaxis]


def formula_quadratica(z, c):
    """La formula di Julia e Mandelbrot: z -> z*z + c."""
    return z * z + c


def distanza_dall_origine(z, c):
    """Quanto e' lontano il punto z dall'origine."""
    return np.abs(z)


def tempo_di_fuga(z0, parametro, n_max, soglia=2.0, formula=formula_quadratica,
                  misura=distanza_dall_origine, restituisci_stato=False):
    """Per ogni punto ripete la formula e conta quanti passi servono prima che
    misura(z, parametro) superi la soglia.

    z0, parametro, soglia: numeri oppure griglie della stessa forma.
    Risultato: una griglia con il numero di passi (0 = fuori subito);
    i punti che NON superano la soglia entro n_max passi valgono NaN.
    Attenzione: "non e' fuggito entro n_max passi" non dimostra che il punto
    appartenga all'insieme: e' solo un'approssimazione.

    Con restituisci_stato=True restituisce anche, per i punti non fuggiti,
    gli indici (nella griglia appiattita), il loro valore dopo n_max passi e
    il parametro corrispondente: serve a chi vuole studiarli meglio.
    """
    forma = np.broadcast(z0, parametro, soglia).shape
    z = np.broadcast_to(z0, forma).astype(complex).ravel()
    p = np.broadcast_to(parametro, forma).astype(complex).ravel()
    s = np.broadcast_to(soglia, forma).astype(float).ravel()

    passi = np.full(z.size, np.nan)
    indici = np.arange(z.size)

    # i punti fuggiti escono dal calcolo, cosi' i valori non diventano enormi
    with np.errstate(all="ignore"):
        for n in range(n_max + 1):
            fuggiti = misura(z, p) > s
            passi[indici[fuggiti]] = n
            restano = ~fuggiti
            indici, z, p, s = indici[restano], z[restano], p[restano], s[restano]
            if indici.size == 0 or n == n_max:
                break
            z = formula(z, p)

    passi = passi.reshape(forma)
    if restituisci_stato:
        return passi, indici, z, p
    return passi


def colore_di_fuga(passi, n_max):
    """Passi -> numero fra 0 e 1 per la mappa dei colori (NaN resta NaN: nero)."""
    return np.sqrt(passi / max(n_max, 1))


def clic_normale(evento, assi):
    """True se e' un clic col tasto sinistro dentro 'assi' e la barra di
    Matplotlib non e' in modalita' zoom o spostamento."""
    if evento.inaxes is not assi or evento.button != 1:
        return False
    barra = evento.canvas.toolbar
    return barra is None or barra.mode == ""


class VistaFrattale:
    """Un'immagine che si ricalcola per la zona visibile.

    assi       -> gli assi dove disegnare
    calcola    -> funzione calcola(x_min, x_max, y_min, y_max, larghezza, altezza)
                  che restituisce una griglia (altezza x larghezza) di valori
    vista      -> (x_min, x_max, y_min, y_max) della vista iniziale
    risoluzione-> quanti pixel in orizzontale
    stile      -> argomenti per imshow (colori, minimo, massimo...)
    dopo_calcolo -> funzione facoltativa chiamata con l'immagine appena calcolata
    """

    def __init__(self, assi, calcola, vista, risoluzione=450, stile=None, dopo_calcolo=None):
        self.assi = assi
        self.figura = assi.figure
        self.calcola = calcola
        self.vista_di_partenza = vista
        self.risoluzione = risoluzione
        self.dopo_calcolo = dopo_calcolo
        self.in_calcolo = False

        self.immagine = assi.imshow(np.zeros((2, 2)), origin="lower", extent=vista,
                                    interpolation="nearest", aspect="equal",
                                    **(stile or {}))
        assi.set_xlim(vista[0], vista[1])
        assi.set_ylim(vista[2], vista[3])

        self.avviso = assi.text(0.5, 0.5, "Calcolo in corso...", transform=assi.transAxes,
                                ha="center", va="center", fontsize=14, color="white",
                                bbox=dict(boxstyle="round", facecolor="black", alpha=0.75),
                                visible=False, zorder=10)

        # il timer fa aspettare un attimo: durante uno zoom o un cursore trascinato
        # arrivano tanti cambi di fila e vogliamo ricalcolare una volta sola
        self.timer = self.figura.canvas.new_timer(interval=PAUSA_PRIMA_DI_RICALCOLARE_MS)
        self.timer.single_shot = True
        self.timer.add_callback(self.ricalcola)

        assi.callbacks.connect("xlim_changed", self.ricalcola_differito)
        assi.callbacks.connect("ylim_changed", self.ricalcola_differito)
        self.ricalcola(mostra_avviso=False)

    def ricalcola_differito(self, *argomenti):
        """Chiede un ricalcolo fra pochissimo (se ne arrivano altri, riparte l'attesa)."""
        if self.in_calcolo:
            return
        self.timer.stop()
        self.timer.start()

    def ricalcola(self, *argomenti, mostra_avviso=True):
        """Calcola una nuova griglia per la zona che si vede adesso."""
        if self.in_calcolo:
            return
        self.in_calcolo = True
        try:
            x_min, x_max = sorted(self.assi.get_xlim())
            y_min, y_max = sorted(self.assi.get_ylim())
            larghezza = self.risoluzione
            altezza = int(np.clip(round(larghezza * (y_max - y_min) / (x_max - x_min)),
                                  50, 2 * larghezza))

            if mostra_avviso:
                self.avviso.set_visible(True)
                self.figura.canvas.draw()
                self.figura.canvas.flush_events()

            valori = self.calcola(x_min, x_max, y_min, y_max, larghezza, altezza)
            self.immagine.set_data(valori)
            self.immagine.set_extent((x_min, x_max, y_min, y_max))
            if self.dopo_calcolo is not None:
                self.dopo_calcolo(self.immagine)

            self.avviso.set_visible(False)
            self.figura.canvas.draw_idle()
        finally:
            self.in_calcolo = False

    def vista_iniziale(self, *argomenti):
        """Torna alla zona di partenza (il ricalcolo parte da solo)."""
        x_min, x_max, y_min, y_max = self.vista_di_partenza
        self.assi.set_xlim(x_min, x_max)
        self.assi.set_ylim(y_min, y_max)
