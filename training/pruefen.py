"""Prüft das fertige Netz mit krakeligen Zahlen, so wie man sie mit der Maus malt.

Diese Formen sind von Hand aufgeschrieben und kommen beim Üben nicht vor. Die ersten beiden Neunen hat das Netz
früher für eine 3 gehalten. Aufruf:  python pruefen.py"""
import base64
import json
from pathlib import Path
import numpy as np
from striche import rastern, rund

HIER = Path(__file__).parent
# Ziffer, dann die Striche als Punkte (x, y), beides von 0 bis 1
KRAKEL = [
    (9, [[.46, .22, .41, .23, .385, .33, .378, .395, .41, .41, .45, .4, .46, .33, .447, .25, .5, .36, .54, .45, .573, .56, .49, .65, .39, .715, .27, .74]]),
    (9, [[.314, .22, .322, .27, .35, .34, .385, .4, .42, .41, .455, .395, .462, .33, .463, .218, .475, .3, .505, .36, .525, .42, .532, .5, .53, .58, .45, .65, .39, .685, .33, .73, .18, .782]]),
    (9, [[.6, .3, .5, .2, .35, .25, .33, .4, .45, .47, .58, .4, .62, .28, .64, .5, .6, .7, .48, .8, .34, .76]]),
    (9, [[.62, .25, .42, .2, .3, .35, .4, .5, .6, .42, .63, .25, .55, .55, .42, .85]]),
    (0, [[.55, .2, .35, .25, .25, .5, .35, .75, .6, .78, .75, .5, .68, .27, .5, .17]]),
    (0, [[.4, .2, .3, .45, .38, .8, .52, .75, .6, .45, .5, .2, .36, .24]]),
    (0, [[.6, .3, .4, .22, .2, .45, .35, .7, .65, .72, .82, .5, .7, .28]]),
    (1, [[.4, .4, .48, .3, .56, .18, .55, .5, .56, .82]]),
    (1, [[.3, .5, .45, .35, .6, .15, .58, .85]]),
    (1, [[.52, .2, .5, .5, .47, .85]]),
    (1, [[.4, .3, .5, .2, .5, .8], [.35, .8, .66, .8]]),
    (2, [[.3, .35, .4, .2, .6, .22, .62, .4, .45, .6, .28, .78, .5, .76, .74, .78]]),
    (2, [[.25, .3, .45, .18, .65, .3, .5, .55, .3, .75, .35, .65, .5, .72, .75, .7]]),
    (2, [[.35, .25, .55, .2, .6, .35, .5, .55, .35, .8, .7, .8]]),
    (3, [[.3, .25, .5, .18, .62, .3, .45, .45, .62, .55, .6, .72, .42, .82, .28, .74]]),
    (3, [[.3, .2, .65, .2, .45, .42, .66, .55, .62, .75, .4, .82, .27, .75]]),
    (3, [[.35, .3, .48, .2, .58, .28, .52, .42, .42, .46, .58, .5, .7, .65, .55, .8, .3, .8]]),
    (4, [[.45, .2, .35, .4, .28, .58, .5, .57, .72, .56], [.6, .4, .58, .6, .56, .85]]),
    (4, [[.35, .2, .33, .48, .5, .5, .66, .47], [.65, .2, .64, .5, .62, .85]]),
    (4, [[.6, .85, .6, .5, .62, .18, .45, .4, .25, .62, .5, .62, .78, .6]]),
    (5, [[.65, .2, .4, .2, .37, .45, .55, .42, .67, .58, .58, .78, .3, .78]]),
    (5, [[.4, .22, .36, .48, .52, .44, .66, .55, .62, .75, .45, .82, .3, .75], [.4, .22, .7, .2]]),
    (5, [[.7, .22, .45, .25, .4, .45, .6, .5, .62, .7, .45, .8, .28, .72]]),
    (6, [[.6, .18, .42, .35, .33, .6, .42, .8, .6, .75, .62, .6, .48, .55, .35, .65]]),
    (6, [[.45, .15, .38, .45, .37, .7, .48, .82, .58, .72, .52, .62, .4, .66]]),
    (6, [[.7, .2, .45, .3, .28, .55, .4, .8, .68, .76, .7, .56, .5, .5, .32, .62]]),
    (7, [[.28, .22, .5, .2, .7, .22, .58, .5, .48, .82]]),
    (7, [[.3, .25, .5, .22, .72, .2, .6, .45, .5, .85], [.4, .52, .72, .5]]),
    (7, [[.25, .3, .3, .2, .7, .22, .5, .55, .45, .8], [.35, .55, .65, .52]]),
    (8, [[.6, .25, .45, .18, .36, .3, .5, .45, .64, .62, .52, .8, .36, .7, .48, .5, .62, .32, .58, .22]]),
    (8, [[.5, .45, .35, .35, .45, .18, .6, .25, .52, .45, .35, .6, .4, .8, .62, .78, .66, .6, .5, .46]]),
    (8, [[.52, .2, .4, .28, .48, .42, .6, .3, .52, .2], [.5, .44, .36, .62, .5, .82, .66, .64, .52, .45]]),
]


def lade_netz(nummer=6):
    text = (HIER / f'../web/js/stand-{nummer}.js').read_text(encoding='utf-8')
    daten = json.loads(text[text.index('] = ') + 4:text.rindex(';')])
    netz = []
    for s in daten['schichten']:
        b = np.array(s['b'], np.float32)
        netz += [np.frombuffer(base64.b64decode(s['g']), np.int8).reshape(-1, len(b)).astype(np.float32) * s['mass'], b]
    return netz


def krakel(je=40):
    """Jede Form einmal genau und dann verwackelt, gedreht und gestreckt."""
    zufall, bilder, ziffern, form = np.random.default_rng(5), [], [], []
    for nummer, (ziffer, striche) in enumerate(KRAKEL):
        for i in range(je):
            w, breit = np.radians(zufall.uniform(-10, 10)), zufall.uniform(.8, 1.2)
            m = np.eye(2) if i == 0 else np.array([[np.cos(w) * breit, np.sin(w)], [-np.sin(w) * breit, np.cos(w)]])
            wackeln = 0 if i == 0 else .01
            s = [rund(np.reshape(p, (-1, 2)) + zufall.normal(0, 1, (len(p) // 2, 2)) * wackeln) @ m for p in striche]
            bilder.append(rastern(s, 2.4))
            ziffern.append(ziffer)
            form.append(nummer)
    return np.array(bilder, np.float32).reshape(-1, 784), np.array(ziffern), np.array(form)


if __name__ == '__main__':
    from trainieren import vorwaerts, wahrscheinlich
    bilder, ziffern, form = krakel()
    p = wahrscheinlich(vorwaerts(lade_netz(), bilder)[-1])
    geraten = p.argmax(1)
    print(f'Krakelige Zahlen: {(geraten == ziffern).mean():.1%} richtig')
    falsch = geraten != ziffern
    print(f'Wenn falsch, dann wie sicher im Schnitt: {p[falsch].max(1).mean() if falsch.any() else 0:.0%}')
    for n, (z, _) in enumerate(KRAKEL):
        hier = form == n
        if falsch[hier].any():
            print(f'  Form {n:2}, eine {z}: {(~falsch[hier]).mean():4.0%} richtig, sonst geraten: {sorted(set(geraten[hier & falsch].tolist()))}, genau so: {geraten[hier][0]} ({p[hier][0].max():.0%})')
