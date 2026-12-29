/* Das fertige Netz zum Benutzen: Striche in ein Bild mit 28 x 28 Punkten umrechnen, das Bild durch das Netz schicken
   und ausrechnen, welche Punkte für oder gegen eine Ziffer sprechen. Gelernt hat es vorher in training/trainieren.py. */
(() => {
    'use strict';
    const SEITE = 28, INNEN = 20, FEIN = 8, DICKE = 2.4;   // wie in training/striche.py
    const GROESSEN = [784, 128, 64, 10];

    /* Gewichte aus der Datei holen: Jede ganze Zahl von -127 bis 127 mal dem Maßstab der Schicht */
    function entpacke(stand) {
        return stand.schichten.map(s => {
            const roh = atob(s.g), g = new Float32Array(roh.length);
            for (let i = 0; i < roh.length; i++) g[i] = (roh.charCodeAt(i) << 24 >> 24) * s.mass;
            return { g, b: Float32Array.from(s.b) };
        });
    }

    /* Schickt ein Bild durch das Netz. Zurück kommt, was in jeder Schicht herauskommt: [Bild, 128, 64, 10] */
    function vorwaerts(netz, bild) {
        const schichten = [bild];
        netz.forEach(({ g, b }, n) => {
            const davor = schichten[n], breite = b.length, raus = Float32Array.from(b);
            for (let i = 0; i < davor.length; i++) {
                if (davor[i] === 0) continue;
                for (let j = 0, platz = i * breite; j < breite; j++) raus[j] += davor[i] * g[platz + j];
            }
            if (n < netz.length - 1) for (let j = 0; j < breite; j++) if (raus[j] < 0) raus[j] = 0;   // ReLU
            schichten.push(raus);
        });
        return schichten;
    }

    /* Softmax: macht aus den zehn Ausgängen Wahrscheinlichkeiten */
    function wahrscheinlich(ausgang) {
        const hoechster = Math.max(...ausgang), e = Array.from(ausgang, a => Math.exp(a - hoechster)), summe = e.reduce((a, b) => a + b);
        return e.map(a => a / summe);
    }

    /* Was spricht für diese Ziffer? Rechnet dafür von hinten nach vorne, genau wie beim Lernen. Zurück kommt für jede
       Schicht, wie stark jedes Neuron die Ziffer nach oben zieht (plus) oder nach unten (minus), verglichen mit dem
       Schnitt aller zehn. Mal das, was im Neuron ankommt, ist das sein Beitrag. */
    function gruende(netz, schichten, ziffer) {
        const zuege = [];
        zuege[netz.length] = Float32Array.from({ length: 10 }, (_, i) => (i === ziffer) - .1);
        for (let n = netz.length - 1; n >= 0; n--) {
            const { g, b } = netz[n], davor = schichten[n], zug = zuege[n + 1], neu = new Float32Array(davor.length);
            for (let i = 0; i < davor.length; i++) {
                if (davor[i] === 0) continue;
                let s = 0;
                for (let j = 0, platz = i * b.length; j < b.length; j++) s += g[platz + j] * zug[j];
                neu[i] = s;
            }
            zuege[n] = neu;
        }
        return zuege;
    }

    /* Striche ([[x, y], …], …) zu einem Bild: auf 20 x 20 bringen, malen und den Schwerpunkt in die Mitte schieben.
       Dadurch ist es egal, wie groß und wo man malt. */
    let stift;
    function rastern(striche) {
        const alle = striche.flat();
        if (!alle.length) return null;
        const xs = alle.map(p => p[0]), ys = alle.map(p => p[1]);
        const [l, r, o, u] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
        const mass = (INNEN - DICKE) / Math.max(r - l, u - o, 1e-6);
        if (!stift) {
            const flaeche = document.createElement('canvas');
            flaeche.width = flaeche.height = SEITE * FEIN;
            stift = flaeche.getContext('2d', { willReadFrequently: true });
        }
        const male = (mx, my) => {
            const c = stift;
            c.fillStyle = '#000';
            c.fillRect(0, 0, SEITE * FEIN, SEITE * FEIN);
            c.strokeStyle = '#fff';
            c.lineWidth = DICKE * FEIN;
            c.lineCap = c.lineJoin = 'round';
            for (const s of striche) {
                c.beginPath();
                s.forEach(([x, y], i) => {
                    const px = ((x - (l + r) / 2) * mass + mx) * FEIN, py = ((y - (o + u) / 2) * mass + my) * FEIN;
                    if (i) c.lineTo(px, py); else c.moveTo(px, py);
                    if (s.length === 1) c.lineTo(px + .01, py);
                });
                c.stroke();
            }
            const fein = c.getImageData(0, 0, SEITE * FEIN, SEITE * FEIN).data, bild = new Float32Array(SEITE * SEITE);
            for (let y = 0; y < SEITE * FEIN; y++) for (let x = 0; x < SEITE * FEIN; x++)
                bild[(y >> 3) * SEITE + (x >> 3)] += fein[(y * SEITE * FEIN + x) * 4];
            return bild.map(b => b / (255 * FEIN * FEIN));
        };
        const erst = male(SEITE / 2, SEITE / 2);
        let summe = 0, sx = 0, sy = 0;
        erst.forEach((b, i) => { summe += b; sx += b * (i % SEITE + .5); sy += b * (Math.floor(i / SEITE) + .5); });
        return male(SEITE - sx / summe, SEITE - sy / summe);
    }

    window.NETZ = { SEITE, GROESSEN, entpacke, vorwaerts, wahrscheinlich, gruende, rastern };
})();
