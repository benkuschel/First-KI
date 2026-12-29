"""Trainiert das Netz, das gemalte Zahlen erkennt. Alles selbst gerechnet, nur mit NumPy.

So ist es aufgebaut:

    784 Eingänge (28 x 28 Punkte) -> 128 Neuronen -> 64 Neuronen -> 10 Ausgänge (die Ziffern 0 bis 9)

Aufruf:  python trainieren.py          (dauert ein paar Minuten)
Danach liegen die gelernten Zahlen in ../web/js/stand-0.js bis stand-6.js, einmal für jeden Lernstand."""
import os
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(name, '4')     # nicht den ganzen Rechner belegen
import base64
import gzip
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from striche import gemalt

HIER = Path(__file__).parent
SCHICHTEN = [784, 128, 64, 10]
SELBST_GEMALT = 50_000  # so viele Zahlen aus striche.py kommen zu den 55.000 von MNIST dazu
DURCHGAENGE = 40        # so oft sieht das Netz alle Bilder
PAKET = 128             # nach so vielen Bildern werden die Gewichte angepasst
TEMPO = .002            # wie stark sie angepasst werden, am Ende wird es immer weniger
STAENDE = [0, 1_000, 5_000, 20_000, 60_000, 300_000]    # nach so vielen Bildern wird ein Lernstand gespeichert, dazu das Ende


# Übungsbilder ---------------------------------------------------------------

def lade(name):
    bilder = np.frombuffer(gzip.open(HIER / 'daten' / f'{name}-images-idx3-ubyte.gz').read(), np.uint8, offset=16)
    ziffern = np.frombuffer(gzip.open(HIER / 'daten' / f'{name}-labels-idx1-ubyte.gz').read(), np.uint8, offset=8)
    return bilder.reshape(-1, 784).astype(np.float32) / 255, ziffern.astype(int)


def male_teil(ziffern, zufall):
    return np.array([gemalt(z, zufall) for z in ziffern], np.float32).reshape(-1, 784)


def selbst_gemalt(zahl, zufall):
    """Malt so viele Zahlen, alle Ziffern gleich oft. Vier Programme teilen sich die Arbeit."""
    ziffern = np.arange(zahl) % 10
    with ProcessPoolExecutor(4) as helfer:
        return np.vstack(list(helfer.map(male_teil, np.array_split(ziffern, 8), zufall.spawn(8)))), ziffern


def verzerre(bilder, zufall):
    """Dreht, verschiebt und zieht jedes Bild ein bisschen. So sieht das Netz nie zweimal genau das gleiche."""
    n = len(bilder)
    winkel = np.radians(zufall.uniform(-12, 12, n))
    mx, my = zufall.uniform(.87, 1.15, (2, n))
    schief = zufall.uniform(-.18, .18, n)
    dx, dy = zufall.uniform(-1.6, 1.6, (2, n))
    c, s = np.cos(winkel), np.sin(winkel)
    y, x = (np.mgrid[:28, :28].reshape(2, -1) - 13.5).astype(np.float32)
    # Für jeden Punkt im neuen Bild: wo im alten Bild kommt er her?
    qx = ((c * mx)[:, None] * x + (s * my + schief)[:, None] * y + (13.5 + dx)[:, None])
    qy = ((-s * mx)[:, None] * x + (c * my)[:, None] * y + (13.5 + dy)[:, None])
    x0, y0 = np.floor(qx).astype(int), np.floor(qy).astype(int)
    fx, fy = (qx - x0).astype(np.float32), (qy - y0).astype(np.float32)
    gross = np.zeros((n, 32 * 32), np.float32)      # mit leerem Rand, damit nichts daneben greift
    gross.reshape(n, 32, 32)[:, 2:30, 2:30] = bilder.reshape(n, 28, 28)
    x0, y0 = np.clip(x0 + 2, 0, 30), np.clip(y0 + 2, 0, 30)
    zeile, platz = np.arange(n)[:, None], y0 * 32 + x0
    return ((gross[zeile, platz] * (1 - fx) + gross[zeile, platz + 1] * fx) * (1 - fy)
            + (gross[zeile, platz + 32] * (1 - fx) + gross[zeile, platz + 33] * fx) * fy)


# Das Netz -------------------------------------------------------------------

def neues_netz(zufall):
    """Am Anfang sind alle Gewichte zufällig, das Netz weiß noch nichts."""
    netz = []
    for ein, aus in zip(SCHICHTEN, SCHICHTEN[1:]):
        netz += [zufall.normal(0, np.sqrt(2 / ein), (ein, aus)).astype(np.float32), np.zeros(aus, np.float32)]
    return netz


def vorwaerts(netz, x):
    """Schickt Bilder durch das Netz. Gibt zurück, was in jeder Schicht herauskommt."""
    schichten = [x]
    for i in range(0, len(netz), 2):
        x = x @ netz[i] + netz[i + 1]
        if i < len(netz) - 2:
            x = np.maximum(x, 0)        # ReLU: was unter null ist, zählt nicht
        schichten.append(x)
    return schichten


def wahrscheinlich(ausgang):
    """Softmax: macht aus den zehn Ausgängen Wahrscheinlichkeiten, die zusammen 1 ergeben."""
    e = np.exp(ausgang - ausgang.max(1, keepdims=True))
    return e / e.sum(1, keepdims=True)


def rueckwaerts(netz, schichten, ziffern):
    """Rechnet aus, in welche Richtung jedes Gewicht muss, damit der Fehler kleiner wird (Backpropagation)."""
    ziel = np.full((len(ziffern), 10), .05 / 10, np.float32)    # nie ganz sicher sein, das macht das Netz ehrlicher
    ziel[np.arange(len(ziffern)), ziffern] += .95
    fehler = (wahrscheinlich(schichten[-1]) - ziel) / len(ziffern)
    richtung = [None] * len(netz)
    for i in range(len(netz) - 2, -1, -2):
        davor = schichten[i // 2]
        richtung[i], richtung[i + 1] = davor.T @ fehler, fehler.sum(0)
        if i:
            fehler = (fehler @ netz[i].T) * (davor > 0)
    return richtung


class Adam:
    """Passt die Gewichte an. Merkt sich dabei, wohin es zuletzt ging und wie stark es geschwankt hat."""
    def __init__(self, netz):
        self.m, self.v, self.n = [np.zeros_like(g) for g in netz], [np.zeros_like(g) for g in netz], 0

    def schritt(self, netz, richtung, tempo):
        self.n += 1
        for g, r, m, v in zip(netz, richtung, self.m, self.v):
            m += .1 * (r - m)
            v += .001 * (r * r - v)
            g -= tempo * (m / (1 - .9**self.n)) / (np.sqrt(v / (1 - .999**self.n)) + 1e-8)


def richtig(netz, bilder, ziffern):
    return float((vorwaerts(netz, bilder)[-1].argmax(1) == ziffern).mean())


# Speichern ------------------------------------------------------------------

def speichere(nummer, netz, gesehen, genau):
    """Jedes Gewicht wird auf eine ganze Zahl von -127 bis 127 gerundet. Dann ist die Datei klein, und das Netz
    rechnet praktisch genauso gut. Gibt das gerundete Netz zurück."""
    teile, gerundet = [], []
    for i in range(0, len(netz), 2):
        mass = float(np.abs(netz[i]).max() / 127)
        g = np.round(netz[i] / mass).astype(np.int8)
        teile.append({'mass': mass, 'g': base64.b64encode(g.tobytes()).decode(), 'b': [round(float(b), 5) for b in netz[i + 1]]})
        gerundet += [g.astype(np.float32) * mass, np.array(teile[-1]['b'], np.float32)]
    daten = {'gesehen': gesehen, 'richtig': round(genau(gerundet), 4), 'schichten': teile}
    (HIER / f'../web/js/stand-{nummer}.js').write_text(
        '/* Schreibt training/trainieren.py, nicht von Hand ändern. */\n'
        f'(window.STAENDE = window.STAENDE || [])[{nummer}] = {json.dumps(daten, separators=(",", ":"))};\n', encoding='utf-8')
    return gerundet


def main():
    zufall, anfang = np.random.default_rng(7), time.time()
    bilder, ziffern = lade('train')
    # Die letzten 5000 sieht das Netz beim Üben nie. An ihnen sieht man unterwegs, ob es wirklich lernt
    pruef_b, pruef_z = bilder[-5000:], ziffern[-5000:]
    eigene_b, eigene_z = selbst_gemalt(SELBST_GEMALT, zufall)
    bilder, ziffern = np.vstack([bilder[:-5000], eigene_b]), np.concatenate([ziffern[:-5000], eigene_z])
    test_b, test_z = lade('t10k')
    malt_b, malt_z = selbst_gemalt(2_000, np.random.default_rng(99))
    test = lambda n: richtig(n, test_b, test_z)

    netz, gesehen, stand = neues_netz(zufall), 0, 0
    adam, alle = Adam(netz), DURCHGAENGE * (len(bilder) // PAKET) * PAKET
    for d in range(DURCHGAENGE):
        folge = zufall.permutation(len(bilder))
        for p in range(0, len(bilder) - PAKET + 1, PAKET):
            if stand < len(STAENDE) and gesehen >= STAENDE[stand]:
                speichere(stand, netz, STAENDE[stand], test)
                stand += 1
            platz = folge[p:p + PAKET]
            schichten = vorwaerts(netz, verzerre(bilder[platz], zufall))
            tempo = TEMPO * (.5 + .5 * np.cos(np.pi * gesehen / alle)) + 1e-5
            adam.schritt(netz, rueckwaerts(netz, schichten, ziffern[platz]), tempo)
            gesehen += PAKET
        if d % 5 == 4 or d == 0:
            print(f'Durchgang {d + 1:2}: {richtig(netz, pruef_b, pruef_z):.2%} richtig, nach {time.time() - anfang:.0f} Sekunden', flush=True)
    fertig = speichere(stand, netz, gesehen, test)
    print(f'Test mit 10.000 neuen Bildern: {test(netz):.2%}, gerundet {test(fertig):.2%}')
    print(f'Selbst gemalte Zahlen: {richtig(fertig, malt_b, malt_z):.2%}', '| nur 1:', f'{richtig(fertig, malt_b[malt_z == 1], malt_z[malt_z == 1]):.1%}',
          '| nur 7:', f'{richtig(fertig, malt_b[malt_z == 7], malt_z[malt_z == 7]):.1%}')


if __name__ == '__main__':
    main()
