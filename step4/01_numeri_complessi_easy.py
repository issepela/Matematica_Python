"""
NUMERI COMPLESSI: UN PUNTO NEL PIANO e la FORMULA z*z + c
=======================================================================

L'IDEA (spiegata semplice):
Un numero complesso e' un punto del piano:

    z = a + bi        a = parte reale (orizzontale), b = parte immaginaria (verticale)

In Python la "i" si scrive "j": 1 + 2j e' il punto (1, 2).

Qui prendiamo la formula:

    z(nuovo) = z * z + c

e la applichiamo tante volte, partendo da un punto z0. Ci sono due ingredienti:
"""

import numpy as np
import matplotlib.pyplot as plt


#1 test python calcoli numeri complessi, somma, moltiplicazione, elevamento a potenza per mostrare rotazione ed estensione nel piano, calcolo distanza dall'origine

#2 test applicazione formula z*z + c

# ---------------------------------------------------------------
# 1) PARAMETRI INIZIALI
# ---------------------------------------------------------------
z0 = 0.5 + 0.5j
c = -0.4 + 0.2j
N_PASSI = 2
assi_limite = 5

sequenza_punti = [z0]
sequenza_distanza = [abs(z0)]
z = z0
for _ in range(N_PASSI):
    z = z * z + c
    sequenza_punti.append(z)
    sequenza_distanza.append(abs(z))

print(sequenza_punti)    
fig = plt.figure()
#in add_axes rectangle [left, bottom, width, height] relative to figure size
assi_piano = fig.add_axes([0.1, 0.3, 0.4, 0.6])
assi_piano.set_title("Il piano complesso")
assi_piano.set_xlabel("parte reale")
assi_piano.set_ylabel("parte immaginaria")
assi_piano.axhline(0, color='black', linewidth=0.5)
assi_piano.axvline(0, color='black', linewidth=0.5)
assi_piano.grid(True, alpha=0.3)
assi_piano.plot([p.real for p in sequenza_punti], [p.imag for p in sequenza_punti], marker="o", color="tab:blue", markersize=5, linewidth=1)
assi_piano.set_xlim(-assi_limite, assi_limite)
assi_piano.set_ylim(-assi_limite, assi_limite)
#add labels for each point in the complex plane
for i, p in enumerate(sequenza_punti):
    assi_piano.text(p.real, p.imag, f"z{i}", fontsize=8, ha='right')

assi_piano2 = fig.add_axes([0.55, 0.3, 0.4, 0.6])
assi_piano2.set_title("Distanza dall'origine")
assi_piano2.set_xlabel("passo")
assi_piano2.set_ylabel("abs(z)")
assi_piano2.grid(True, alpha=0.3)
assi_piano2.set_ylim(0, max(sequenza_distanza)*1.1)
assi_piano2.plot(range(len(sequenza_distanza)), sequenza_distanza, marker="o", color="tab:orange")
plt.show()

