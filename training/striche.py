"""Malt Zahlen aus Strichen, jede ein bisschen anders.

Die Übungsbilder von MNIST kommen aus den USA. Dort ist die 1 meistens nur ein Strich und die 7 hat keinen
Querstrich. Damit das Netz auch die deutsche 1 und 7 kennt, kommen diese gemalten Zahlen beim Üben dazu.

`rastern` macht aus Strichen ein Bild mit 28 x 28 Punkten. Genau so macht es auch die Webseite (web/js/netz.js)."""
import numpy as np
from PIL import Image, ImageDraw

SEITE = 28      # so groß ist ein Bild für das Netz
INNEN = 20      # so groß ist die Zahl darin, der Rest ist Rand. Das ist bei MNIST auch so
FEIN = 8        # zum Malen wird das Bild achtmal so groß angelegt und dann verkleinert, das gibt weiche Kanten


def rund(punkte, je=8):
    """Weiche Kurve durch die Punkte (Catmull-Rom)."""
    p = np.array([punkte[0], *punkte, punkte[-1]], float)
    t = np.linspace(0, 1, je, endpoint=False)[:, None]
    teile = [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3)
             for a, b, c, d in zip(p, p[1:], p[2:], p[3:])]
    return np.vstack([*teile, p[-2:-1]])


def vorlage(ziffer, zufall):
    """Die Striche einer Zahl. x geht von 0 (links) bis 1 (rechts), y von 0 (oben) bis 1 (unten)."""
    w = lambda anteil: zufall.random() < anteil
    if ziffer == 0:
        return [('rund', [(.5, 0), (.12, .2), (.02, .55), (.25, .95), (.6, .98), (.95, .6), (.85, .15), (.45, 0)])]
    if ziffer == 1:
        if w(.12):
            return [('eckig', [(.5, 0), (.5, 1)])]
        # die deutsche 1: erst schräg nach oben, dann gerade herunter
        weit = zufall.uniform(.15, .6)
        s = [('eckig', [(.6 - weit, zufall.uniform(.18, .5)), (.6, 0), (.6, 1)])]
        return s + [('eckig', [(.3, 1), (.9, 1)])] if w(.2) else s
    if ziffer == 2:
        if w(.35):
            return [('rund', [(.1, .22), (.45, 0), (.85, .22), (.6, .62), (.2, .93), (.12, .8), (.4, .82), (.95, .98)])]
        return [('rund', [(.08, .25), (.4, 0), (.85, .2), (.65, .6), (.08, 1)]), ('eckig', [(.08, 1), (.95, 1)])]
    if ziffer == 3:
        if w(.15):
            return [('eckig', [(.1, 0), (.85, 0), (.45, .42)]), ('rund', [(.45, .42), (.9, .65), (.6, .98), (.08, .9)])]
        return [('rund', [(.12, .12), (.5, 0), (.85, .2), (.42, .46)]), ('rund', [(.42, .46), (.92, .7), (.55, 1), (.06, .88)])]
    if ziffer == 4:
        if w(.5):
            return [('eckig', [(.35, 0), (.05, .62), (.95, .62)]), ('eckig', [(.68, .3), (.66, 1)])]
        return [('eckig', [(.7, 1), (.7, 0), (.05, .66), (.98, .66)])]
    if ziffer == 5:
        return [('eckig', [(.88, 0), (.25, 0), (.2, .45)]), ('rund', [(.2, .45), (.6, .36), (.92, .66), (.6, .98), (.08, .92)])]
    if ziffer == 6:
        return [('rund', [(.75, 0), (.3, .28), (.08, .7), (.4, 1), (.88, .8), (.6, .52), (.14, .7)])]
    if ziffer == 7:
        s = [('eckig', [(.06, 0), (.92, 0), (zufall.uniform(.25, .55), 1)])]
        # die deutsche 7 hat einen Querstrich
        return s + [('eckig', [(.3, .5), (.9, .48)])] if w(.65) else s
    if ziffer == 8:
        return [('rund', [(.8, .12), (.45, 0), (.15, .22), (.5, .47), (.92, .76), (.5, 1), (.08, .78), (.5, .47), (.85, .22), (.7, .06)])]
    ende = [(.84, .6), (.76, 1)] if w(.5) else [(.86, .65), (.6, .98), (.15, .92)]
    return [('rund', [(.85, .25), (.5, 0), (.12, .22), (.4, .52), (.84, .28), *ende])]


def gemalt(ziffer, zufall):
    """Eine gemalte Zahl: die Vorlage, verwackelt, gedreht und schief gezogen."""
    breit = zufall.uniform(.4, .95)
    winkel, schief = np.radians(zufall.uniform(-14, 14)), zufall.uniform(-.3, .2)
    drehen = np.array([[np.cos(winkel), np.sin(winkel)], [-np.sin(winkel), np.cos(winkel)]])
    striche = []
    for art, punkte in vorlage(ziffer, zufall):
        p = np.array(punkte, float) + zufall.normal(0, .03, (len(punkte), 2))
        p = rund(p) if art == 'rund' else p
        p = (p - .5) * [breit, 1]
        p[:, 0] += schief * p[:, 1]
        striche.append(p @ drehen)
    return rastern(striche, zufall.uniform(1.6, 3.3))


def rastern(striche, dicke):
    """Striche zu einem Bild: auf 20 x 20 bringen, malen und den Schwerpunkt in die Mitte schieben."""
    alle = np.vstack(striche)
    links_oben, groesse = alle.min(0), np.ptp(alle, 0).max()
    mass = (INNEN - dicke) / max(groesse, 1e-6)
    mitte = links_oben + np.ptp(alle, 0) / 2
    striche = [(s - mitte) * mass for s in striche]
    bild = male(striche, dicke, (SEITE / 2, SEITE / 2))
    summe = bild.sum()
    y, x = np.mgrid[:SEITE, :SEITE] + .5
    dx, dy = SEITE / 2 - (bild * x).sum() / summe, SEITE / 2 - (bild * y).sum() / summe
    return male(striche, dicke, (SEITE / 2 + dx, SEITE / 2 + dy))


def male(striche, dicke, mitte):
    b = Image.new('L', (SEITE * FEIN, SEITE * FEIN))
    stift, r = ImageDraw.Draw(b), dicke * FEIN / 2
    for s in striche:
        p = [((x + mitte[0]) * FEIN, (y + mitte[1]) * FEIN) for x, y in s]
        stift.line(p, fill=255, width=round(dicke * FEIN), joint='curve')
        for x, y in (p[0], p[-1]):
            stift.ellipse((x - r, y - r, x + r, y + r), fill=255)
    fein = np.asarray(b, np.float32) / 255
    return fein.reshape(SEITE, FEIN, SEITE, FEIN).mean((1, 3))
