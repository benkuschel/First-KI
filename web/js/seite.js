/* Malen, das Netz fragen und zeigen, was darin passiert. Gerechnet wird in js/netz.js. */
(() => {
    'use strict';
    const { SEITE, entpacke, vorwaerts, wahrscheinlich, gruende, rastern } = window.NETZ;
    const id = n => document.getElementById(n);
    const ruhig = matchMedia('(prefers-reduced-motion: reduce)');
    const TINTE = '#10212f', LEISE = '#536170', LINIE = '#b3bfc8', DAFUER = [10, 85, 156], DAGEGEN = [184, 58, 40];
    const farbe = ([r, g, b], a) => `rgb(${r} ${g} ${b} / ${a.toFixed(3)})`;
    if (window.top !== window) document.body.classList.add('eingebettet');

    let striche = [], netz = entpacke(window.STAENDE[6]), schichten = null, gewaehlt = null, beispiel = false;

    /* Ausgänge: zehn Knöpfe, einer für jede Ziffer ---------------------------- */

    const ausgaenge = Array.from({ length: 10 }, (_, z) => {
        const knopf = document.createElement('button'), balken = document.createElement('i'), zahl = document.createElement('b');
        knopf.type = 'button';
        zahl.textContent = z;
        knopf.append(zahl, balken);
        knopf.addEventListener('click', () => { if (schichten) { gewaehlt = z; zeige(); } });
        const li = document.createElement('li');
        li.append(knopf);
        id('ausgang').append(li);
        return { knopf, balken };
    });

    /* Das Blatt ---------------------------------------------------------------
       Die Striche liegen als Punkte von 0 bis 1 vor, damit sie zu jeder Größe passen. */

    const blatt = id('blatt'), netzbild = id('netzbild');
    function groesse(flaeche) {
        const breit = flaeche.clientWidth, hoch = flaeche.clientHeight, fein = Math.min(devicePixelRatio || 1, 2);
        if (flaeche.width !== Math.round(breit * fein) || flaeche.height !== Math.round(hoch * fein)) {
            flaeche.width = Math.round(breit * fein);
            flaeche.height = Math.round(hoch * fein);
        }
        const c = flaeche.getContext('2d');
        c.setTransform(fein, 0, 0, fein, 0, 0);
        c.clearRect(0, 0, breit, hoch);
        return [c, breit, hoch];
    }
    function maleBlatt() {
        const [c, breit] = groesse(blatt);
        blatt.parentElement.classList.toggle('leer', !striche.length);
        c.strokeStyle = TINTE;
        c.lineWidth = breit * .06;
        c.lineCap = c.lineJoin = 'round';
        for (const s of striche) {
            c.beginPath();
            s.forEach(([x, y], i) => { if (i) c.lineTo(x * breit, y * breit); else c.moveTo(x * breit, y * breit); });
            if (s.length === 1) c.lineTo(s[0][0] * breit + .01, s[0][1] * breit);
            c.stroke();
        }
    }

    let wartet = 0;
    const gleich = () => { wartet ||= requestAnimationFrame(() => { wartet = 0; maleBlatt(); frage(); }); };
    const punkt = e => { const r = blatt.getBoundingClientRect(); return [(e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height]; };
    let malt = null;
    blatt.addEventListener('pointerdown', e => {
        if (e.button || malt !== null) return;
        malt = e.pointerId;
        blatt.setPointerCapture(malt);
        if (beispiel) leeren();
        striche.push([punkt(e)]);
        gleich();
    });
    blatt.addEventListener('pointermove', e => {
        if (e.pointerId !== malt) return;
        const alle = e.getCoalescedEvents ? e.getCoalescedEvents() : [];
        striche.at(-1).push(...(alle.length ? alle : [e]).map(punkt));
        gleich();
    });
    for (const art of ['pointerup', 'pointercancel']) blatt.addEventListener(art, e => {
        if (e.pointerId !== malt) return;
        malt = null;
        sage();
    });

    let zeichnet = 0;   // zählt hoch, wenn ein Beispiel abgebrochen wird
    function leeren() {
        zeichnet++;
        beispiel = false;
        striche = [];
        gleich();
    }
    id('leer').addEventListener('click', leeren);

    /* Das Netz fragen --------------------------------------------------------- */

    function frage() {
        const alle = striche.flat(), weit = i => Math.max(...alle.map(p => p[i])) - Math.min(...alle.map(p => p[i]));
        const reicht = alle.length > 1 && Math.max(weit(0), weit(1)) > .06;   // ein Punkt ist noch keine Zahl
        schichten = reicht ? vorwaerts(netz, rastern(striche)) : null;
        gewaehlt = null;
        zeige();
    }

    const ein = z => (z === 8 ? 'an ' : 'a ') + z;
    let antwort = '';
    function zeige() {
        const p = schichten ? wahrscheinlich(schichten[3]) : Array(10).fill(0);
        const folge = p.map((_, z) => z).sort((a, b) => p[b] - p[a]), [erste, zweite] = folge, sicher = p[erste] >= .6;
        const z = gewaehlt ?? erste;
        ausgaenge.forEach(({ knopf, balken }, i) => {
            balken.style.transform = `scaleX(${p[i]})`;
            knopf.setAttribute('aria-label', `${i}: ${Math.round(p[i] * 100)}%`);
            knopf.setAttribute('aria-pressed', !!schichten && i === z);
            knopf.disabled = !schichten;
            knopf.classList.toggle('erste', !!schichten && i === erste);
        });
        id('ziffer').textContent = schichten ? erste : '';
        id('ziffer').classList.toggle('unsicher', !sicher);
        antwort = !schichten ? 'Draw a digit from 0 to 9.'
            : sicher ? `${Math.min(99, Math.round(p[erste] * 100))}% sure`
            : `Not sure. It could also be ${ein(zweite)}.`;
        id('sicher').textContent = antwort;
        id('erklaerung').textContent = schichten ? `Blue parts speak for ${ein(z)}, red parts against it. Tap another digit to compare.` : '';
        stelleDar(z);
    }
    // Zum Vorlesen erst, wenn der Strich fertig ist
    const sage = () => requestAnimationFrame(() => requestAnimationFrame(() => {
        id('ansage').textContent = schichten ? `${id('ziffer').textContent}, ${antwort}` : '';
    }));

    /* Das Innere zeichnen ------------------------------------------------------- */

    const leer = [784, 128, 64].map(n => new Float32Array(n));
    let zeigt = leer.map(a => a.slice()), ziel = leer, linien = [], farben = leer[0], laeuft = 0;

    // Die stärksten Verbindungen zwischen zwei Schichten, gemessen daran, wie viel sie zur gewählten Ziffer beitragen
    function staerkste(n, zuege, zahl) {
        const { g, b } = netz[n], davor = schichten[n], danach = schichten[n + 1], zug = zuege[n + 1], alle = [];
        for (let i = 0; i < davor.length; i++) {
            if (davor[i] === 0) continue;
            for (let j = 0; j < b.length; j++) {
                const beitrag = davor[i] * g[i * b.length + j] * zug[j];
                if (beitrag !== 0 && (n === 2 || danach[j] > 0)) alle.push([i, j, beitrag]);
            }
        }
        return alle.sort((x, y) => Math.abs(y[2]) - Math.abs(x[2])).slice(0, zahl);
    }

    function stelleDar(z) {
        if (schichten) {
            const zuege = gruende(netz, schichten, z);
            linien = [staerkste(0, zuege, 90), staerkste(1, zuege, 90), staerkste(2, zuege, 50)];
            farben = weich(schichten[0].map((b, i) => b * zuege[0][i]));
            const hoechste = [1, Math.max(...schichten[1]), Math.max(...schichten[2])];
            ziel = [0, 1, 2].map(n => schichten[n].map(w => w / (hoechste[n] || 1)));
        } else {
            linien = [];
            farben = leer[0];
            ziel = leer;
        }
        if (ruhig.matches) zeigt = ziel.map(a => a.slice());
        laeuft ||= requestAnimationFrame(bild);
    }
    // Einzelne Punkte schwanken stark, deshalb zählen die Nachbarn mit
    function weich(werte) {
        return werte.map((_, i) => {
            const x = i % SEITE, y = (i - x) / SEITE;
            let summe = 0, menge = 0;
            for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
                if (x + dx < 0 || x + dx >= SEITE || y + dy < 0 || y + dy >= SEITE) continue;
                const teil = (dx ? 1 : 2) * (dy ? 1 : 2);
                summe += teil * werte[i + dy * SEITE + dx];
                menge += teil;
            }
            return summe / menge;
        });
    }

    function bild() {
        laeuft = 0;
        let bewegt = false;
        ziel.forEach((soll, n) => soll.forEach((s, i) => {
            const weg = s - zeigt[n][i];
            if (Math.abs(weg) > .01) { zeigt[n][i] += weg * .3; bewegt = true; } else zeigt[n][i] = s;
        }));
        maleNetz();
        if (bewegt) laeuft = requestAnimationFrame(bild);
    }

    function maleNetz() {
        const [c, breit, hoch] = groesse(netzbild), schrift = parseFloat(getComputedStyle(netzbild).fontSize);
        const h = hoch - schrift * 1.7, feld = Math.min(h / 16, breit / 34, 26), bildseite = Math.min(h, breit * .4, feld * 16);
        const luecke = (breit - bildseite - feld * 12) / 3, oben = (h - feld * 16) / 2;
        const spalten = [
            { x: 0, y: (h - bildseite) / 2, je: SEITE, feld: bildseite / SEITE },
            { x: bildseite + luecke, y: oben, je: 8, feld },
            { x: bildseite + luecke * 2 + feld * 8, y: oben, je: 4, feld },
        ];
        const mitte = (n, i) => { const s = spalten[n]; return [s.x + (i % s.je + .5) * s.feld, s.y + (Math.floor(i / s.je) + .5) * s.feld]; };

        c.lineWidth = 1;
        linien.forEach((liste, n) => {
            const staerkster = Math.abs(liste[0]?.[2] || 1);
            for (const [i, j, beitrag] of liste) {
                const [x1, y1] = mitte(n, i), [x2, y2] = n < 2 ? mitte(n + 1, j) : [breit, (j + .5) * h / 10];
                c.strokeStyle = farbe(beitrag > 0 ? DAFUER : DAGEGEN, .08 + .6 * Math.abs(beitrag) / staerkster);
                c.beginPath();
                c.moveTo(x1, y1);
                c.bezierCurveTo((x1 + x2) / 2, y1, (x1 + x2) / 2, y2, x2, y2);
                c.stroke();
            }
        });

        // Was das Netz sieht, eingefärbt nach dafür und dagegen
        const { x, y, feld: f } = spalten[0], stark = [...farben].map(Math.abs).sort((a, b) => b - a)[12] || 1;
        c.fillStyle = '#fff';
        c.fillRect(x, y, bildseite, bildseite);
        zeigt[0].forEach((w, i) => {
            if (w < .02) return;
            const anteil = Math.max(-1, Math.min(1, farben[i] / stark)), ton = anteil > 0 ? DAFUER : DAGEGEN, a = Math.min(1, Math.abs(anteil) * 1.3);
            const grau = [186, 196, 204];
            c.fillStyle = farbe(ton.map((t, k) => Math.round(grau[k] + (t - grau[k]) * a)), Math.min(1, w));
            c.fillRect(x + i % SEITE * f, y + Math.floor(i / SEITE) * f, f + .3, f + .3);
        });
        c.strokeStyle = LINIE;
        c.strokeRect(x + .5, y + .5, bildseite - 1, bildseite - 1);

        // Die Neuronen: je dunkler, desto stärker springen sie an
        for (const n of [1, 2]) zeigt[n].forEach((w, i) => {
            const s = spalten[n], px = s.x + i % s.je * s.feld + 1, py = s.y + Math.floor(i / s.je) * s.feld + 1, g = s.feld - 2;
            c.fillStyle = '#fff';
            c.fillRect(px, py, g, g);
            c.fillStyle = farbe([16, 33, 47], Math.min(1, w));
            c.fillRect(px, py, g, g);
            c.strokeRect(px + .5, py + .5, g - 1, g - 1);
        });

        c.fillStyle = LEISE;
        c.font = `${schrift}px "Source Sans", system-ui, sans-serif`;
        c.textBaseline = 'alphabetic';
        const text = (t, n, seite) => { c.textAlign = seite; c.fillText(t, spalten[n].x + (seite === 'left' ? 0 : spalten[n].je * spalten[n].feld / 2), hoch - schrift * .3); };
        text('What it sees', 0, 'left');
        text('128 neurons', 1, 'center');
        text('64 neurons', 2, 'center');
    }

    /* Der Regler: ein früherer Lernstand ------------------------------------------- */

    function lade(n) {
        if (window.STAENDE[n]) return Promise.resolve();
        return new Promise((gut, schlecht) => document.head.append(Object.assign(document.createElement('script'), { src: `js/stand-${n}.js`, onload: gut, onerror: schlecht })));
    }
    const zahl = n => n >= 1e6 ? (n / 1e6).toFixed(1) + ' million' : n.toLocaleString('en');
    async function lernstand() {
        const n = +id('stand').value;
        try { await lade(n); } catch { id('stand-text').textContent = 'This step could not be loaded.'; return; }
        if (n !== +id('stand').value) return;   // inzwischen steht der Regler woanders
        const { gesehen, richtig } = window.STAENDE[n];
        netz = entpacke(window.STAENDE[n]);
        const text = gesehen ? `After ${zahl(gesehen)} tries it reads ${(richtig * 100).toFixed(1)}% of new digits correctly.`
            : `Before the training it only guesses: ${(richtig * 100).toFixed(1)}% correct.`;
        id('stand-text').textContent = text;
        id('stand').setAttribute('aria-valuetext', text);
        const vorher = gewaehlt;
        frage();
        if (vorher !== null && schichten) { gewaehlt = vorher; zeige(); }
    }
    id('stand').addEventListener('input', lernstand);

    /* Beispiele -------------------------------------------------------------------- */

    const o = 'rund', k = 'eckig';
    const VORLAGEN = [
        [[o, .5, 0, .12, .2, .02, .55, .25, .95, .6, .98, .95, .6, .85, .15, .45, 0]],
        [[k, .1, .35, .6, 0, .6, 1]],
        [[o, .08, .25, .4, 0, .85, .2, .65, .6, .08, 1], [k, .08, 1, .95, 1]],
        [[o, .12, .12, .5, 0, .85, .2, .42, .46], [o, .42, .46, .92, .7, .55, 1, .06, .88]],
        [[k, .35, 0, .05, .62, .95, .62], [k, .68, .3, .66, 1]],
        [[k, .25, 0, .2, .45], [o, .2, .45, .6, .36, .92, .66, .6, .98, .08, .92], [k, .25, 0, .88, 0]],
        [[o, .75, 0, .3, .28, .08, .7, .4, 1, .88, .8, .6, .52, .14, .7]],
        [[k, .06, 0, .92, 0, .4, 1], [k, .25, .5, .85, .48]],
        [[o, .8, .12, .45, 0, .15, .22, .5, .47, .92, .76, .5, 1, .08, .78, .5, .47, .85, .22, .7, .06]],
        [[o, .85, .25, .5, 0, .12, .22, .4, .52, .84, .28, .84, .6, .76, 1]],
    ];
    function strich([art, ...zahlen]) {
        const p = [];
        for (let i = 0; i < zahlen.length; i += 2) p.push([zahlen[i], zahlen[i + 1]]);
        const raus = [], q = [p[0], ...p, p.at(-1)];
        for (let i = 1; i < q.length - 2; i++) for (let t = 0; t < 1; t += .1) {
            raus.push([0, 1].map(a => {
                const [w, x, y, z] = [q[i - 1][a], q[i][a], q[i + 1][a], q[i + 2][a]];
                return art === k ? x + (y - x) * t : .5 * (2 * x + (y - w) * t + (2 * w - 5 * x + 4 * y - z) * t * t + (3 * x - w - 3 * y + z) * t ** 3);
            }));
        }
        return [...raus, p.at(-1)];
    }
    let letzte = -1;
    async function zeichneVor(z) {
        leeren();
        const meins = zeichnet, breit = .4 + Math.random() * .14, dreh = (Math.random() - .5) * .2;
        beispiel = true;
        letzte = z;
        for (const s of VORLAGEN[z].map(strich)) {
            const punkte = s.map(([x, y]) => { const a = (x - .5) * breit, b = (y - .5) * .66; return [.5 + a - b * dreh, .5 + b + a * dreh]; });
            striche.push([]);
            const ziel = striche.at(-1);
            for (const p of punkte) {
                ziel.push(p);
                if (ruhig.matches) continue;
                gleich();
                await new Promise(r => setTimeout(r, 16));
                if (meins !== zeichnet) return;
            }
        }
        gleich();
        sage();
    }
    id('beispiel').addEventListener('click', () => {
        let z;
        do z = Math.floor(Math.random() * 10); while (z === letzte);
        zeichneVor(z);
    });

    new ResizeObserver(() => { maleBlatt(); laeuft ||= requestAnimationFrame(bild); }).observe(netzbild);
    if (document.fonts) document.fonts.ready.then(() => { laeuft ||= requestAnimationFrame(bild); });
    lernstand();
    zeichneVor(4);
})();
