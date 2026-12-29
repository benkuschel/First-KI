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
    """Die Striche einer Zahl. x geht von 0 (links) bis 1 (rechts), y von 0 (oben) bis 1 (unten).

    Jede Zahl wird anders gewürfelt: mal mit großem und mal mit kleinem Bogen, mal offen und mal geschlossen."""
    w = lambda anteil: zufall.random() < anteil
    u = zufall.uniform
    if ziffer == 0:
        # einmal herum, manchmal bleibt eine Lücke und manchmal geht der Strich über den Anfang hinaus
        winkel = np.radians(np.linspace(0, u(325, 410), 10) + u(-140, -50))
        return [('rund', np.stack([.5 + .5 * np.cos(winkel) * (1 if w(.5) else -1), .5 + .5 * np.sin(winkel)], 1))]
    if ziffer == 1:
        if w(.15):
            return [('eckig', [(.5, 0), (.5, 1)])]
        # die deutsche 1: erst schräg nach oben, dann gerade herunter. Je weiter der Haken, desto steiler, sonst wird es eine 7
        weit = u(.12, .65)
        s = [('eckig', [(.6 - weit, u(max(.2, .6 * weit), .6)), (.6, 0), (.6 + u(-.08, .08), 1)])]
        return s + [('eckig', [(u(.15, .4), 1), (u(.8, 1.05), 1)])] if w(.2) else s
    if ziffer == 2:
        bauch, knick = u(.7, .95), u(.08, .3)
        oben = [(u(0, .2), u(.12, .35)), (u(.35, .55), 0), (bauch, u(.15, .32)), (u(.5, .72), u(.5, .68))]
        if w(.35):
            return [('rund', [*oben, (knick, .95), (knick - .06, u(.78, .88)), (.42, u(.8, .9)), (.95, u(.9, 1))])]
        if w(.3):
            return [('rund', [*oben, (knick, .97), (.5, u(.93, 1)), (.95, u(.88, 1))])]
        return [('rund', [*oben, (knick, 1)]), ('eckig', [(knick, 1), (u(.8, 1.05), u(.93, 1.03))])]
    if ziffer == 3:
        mitte, hoch = (u(.25, .6), u(.38, .54)), u(.72, .95)
        unten = [mitte, (u(.8, .98), u(.62, .78)), (u(.45, .65), 1), (u(-.05, .2), u(.82, .97))]
        if w(.25):
            return [('eckig', [(u(.05, .2), 0), (hoch, u(-.03, .04)), mitte]), ('rund', unten)]
        oben = [(u(.02, .22), u(.06, .22)), (u(.4, .55), 0), (hoch, u(.15, .27)), mitte]
        return [('rund', [*oben, *unten[1:]])] if w(.4) else [('rund', oben), ('rund', unten)]
    if ziffer == 4:
        quer, stiel = u(.48, .72), u(.58, .82)
        if w(.6):
            links = u(0, .2)
            return [('eckig', [(links + u(0, .4), 0), (links, quer), (u(.85, 1.05), quer + u(-.06, .04))]),
                    ('eckig', [(stiel, u(0, .42)), (stiel + u(-.08, .04), 1)])]
        return [('eckig', [(stiel, 1), (stiel, 0), (u(0, .15), quer), (u(.85, 1.05), quer)])]
    if ziffer == 5:
        ecke, bauch = (u(.1, .28), u(.36, .52)), u(.8, .98)
        unten = [ecke, (u(.45, .62), u(.32, .46)), (bauch, u(.58, .74)), (u(.45, .65), 1), (u(-.05, .18), u(.82, .98))]
        oben = (u(.18, .36), u(-.02, .05))
        if w(.4):       # der Strich oben kommt extra und sitzt nicht immer genau
            return [('eckig', [oben, ecke]), ('rund', unten), ('eckig', [(oben[0] + u(-.06, .1), u(-.05, .05)), (u(.75, 1.05), u(-.06, .05))])]
        return [('eckig', [(u(.7, 1), u(-.04, .05)), oben, ecke]), ('rund', unten)]
    if ziffer == 6:
        hoch, breit, links = u(.3, .6), u(.45, .9), u(0, .12)
        rechts, mitte = links + breit, links + breit / 2
        return [('rund', [(u(links + .1, .95), 0), (links + u(.02, .2), u(.25, .4)), (links, 1 - hoch * .55), (mitte, 1),
                          (rechts, 1 - hoch * u(.4, .6)), (mitte + u(-.05, .1), 1 - hoch), (links + u(0, .12), 1 - hoch * u(.3, .6))])]
    if ziffer == 7:
        rechts, fuss = (u(.8, 1), u(-.05, .05)), (u(.2, .7), 1)
        haken = [(u(0, .1), u(.1, .22))] if w(.25) else []
        s = [('eckig', [*haken, (.06, u(-.03, .08)), rechts])]
        s += [('rund', [rechts, (u(.5, .75), u(.38, .55)), fuss])] if w(.5) else [('eckig', [rechts, fuss])]
        # die deutsche 7 hat einen Querstrich
        hoehe = u(.4, .62)
        return s + [('eckig', [(u(.15, .4), hoehe + u(-.03, .05)), (u(.75, 1), hoehe)])] if w(.6) else s
    if ziffer == 8:
        taille, oben, unten = u(.38, .54), u(.2, .42), u(.3, .5)
        if w(.3):       # zwei Kreise übereinander, oft nicht ganz zu
            kreis = lambda y0, y1, r: [(.5 + r * np.sin(a), (y0 + y1) / 2 - (y1 - y0) / 2 * np.cos(a))
                                       for a in np.linspace(u(-.3, .3), 2 * np.pi + u(-.4, .3), 9)]
            return [('rund', kreis(0, taille + u(0, .05), oben)), ('rund', kreis(taille, 1, unten))]
        lauf = [(.5, 0), (.5 - oben, taille * .5), (.5, taille), (.5 + unten, (1 + taille) / 2), (.5, 1),
                (.5 - unten, (1 + taille) / 2), (.5, taille), (.5 + oben, taille * .5)]
        if w(.25):      # in der Mitte angefangen statt oben
            lauf = lauf[2:] + lauf[:2]
            return [('rund', [*lauf, (.5 + u(-.08, .08), taille + u(-.06, .06))])]
        return [('rund', [(.5 + oben * u(.2, .9), u(.02, .12)), *lauf, (.5 + u(-.1, .25), u(-.02, .1))])]
    # die 9: der Bogen oben kann groß oder ganz klein sein, der Strich danach gerade oder weit nach links gezogen
    hoch, breit, rechts = u(.28, .62), u(.3, .85), u(.7, .9)
    links, mitte = rechts - breit, rechts - breit / 2
    weit = rechts + u(0, .28)
    haken = [(weit, u(.52, .72)), (weit - u(.15, .35), u(.8, .95)), (u(-.15, .4), u(.88, 1))]
    if w(.25):          # oben offen. Mit geradem Strich wäre das eine 4, deshalb immer mit Haken
        return [('rund', [(links, u(-.03, .1)), (links + breit * u(0, .15), hoch * u(.5, .7)), (mitte, hoch), (rechts - breit * .05, hoch * u(.6, .85)),
                          (rechts, u(-.05, .06)), ((rechts + weit) / 2, hoch * u(.8, 1)), *haken])]
    ende = haken if w(.55) else [(rechts + u(-.06, .06), .6), (rechts + u(-.35, .06), 1)]
    return [('rund', [(rechts - breit * u(0, .15), hoch * u(.15, .45)), (mitte, 0), (links, hoch * u(.4, .6)), (mitte + u(-.05, .05), hoch),
                      (rechts, hoch * u(.3, .6)), *ende])]


def gemalt(ziffer, zufall):
    """Eine gemalte Zahl: die Vorlage, verwackelt, gestreckt, verbogen, gedreht und schief gezogen."""
    u = zufall.uniform
    # 6, 7 und 9 nicht zu schmal, sonst sehen sie aus wie eine 1
    breit, oben_breit, streck = u(.6 if ziffer in (6, 7, 9) else .35, 1.1), u(-.25, .25), u(.78, 1.3)
    winkel, schief = np.radians(np.clip(zufall.normal(0, 8), -20, 20)), u(-.35, .2)
    drehen = np.array([[np.cos(winkel), np.sin(winkel)], [-np.sin(winkel), np.cos(winkel)]])
    welle, lage, stark = u(2, 5, (2, 2)), u(0, 2 * np.pi, 2), u(0, .035)
    zittern = u(0, .008)
    striche = []
    for art, punkte in vorlage(ziffer, zufall):
        p = np.array(punkte, float) + zufall.normal(0, .025, (len(punkte), 2))
        p = rund(p) if art == 'rund' else np.vstack([np.linspace(a, b, 8, endpoint=False) for a, b in zip(p, p[1:])] + [p[-1:]])
        p[:, 1] = np.sign(p[:, 1]) * np.abs(p[:, 1]) ** streck                  # obere Hälfte größer oder kleiner
        p = p + stark * np.sin(p @ welle + lage) + zufall.normal(0, zittern, p.shape)    # verbogen und verwackelt
        p = p - .5
        p[:, 0] *= breit * (1 + oben_breit * p[:, 1])
        p[:, 0] += schief * p[:, 1]
        striche.append(p @ drehen)
    return rastern(striche, u(1.6, 2.8 if ziffer in (6, 8, 9) else 3.3))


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
