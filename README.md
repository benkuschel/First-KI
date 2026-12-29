# Zahlen-KI

Man malt eine Zahl, und ein kleines neuronales Netz liest sie. Dabei sieht man, was im Netz passiert. Mit dem Regler unten dreht man das Netz auf einen früheren Lernstand zurück.

Zum Ansehen `web/index.html` im Browser öffnen, es muss nichts installiert werden. Die Seite ist auf Englisch, weil sie in die Bewerbungsseite soll. „Digit Reader“ ist ein Arbeitstitel.

## Wie es funktioniert

1. **Bild vorbereiten:** Was man malt, wird auf 28 × 28 Punkte verkleinert und in die Mitte geschoben. Dadurch ist es egal, wie groß und wo man malt.
2. **Durch das Netz schicken:** 784 Punkte → 128 Neuronen → 64 Neuronen → 10 Ausgänge, einer für jede Ziffer. Jedes Neuron zählt zusammen, was von vorne kommt, jede Verbindung hat dabei ein eigenes Gewicht. Kommt weniger als null heraus, bleibt es still (ReLU).
3. **Raten:** Der Ausgang mit dem höchsten Wert ist die Antwort. Softmax macht aus den zehn Werten Wahrscheinlichkeiten.
4. **Lernen:** Am Anfang sind alle Gewichte zufällig. Das Netz rät, vergleicht mit der richtigen Antwort und rechnet von hinten nach vorne aus, welches Gewicht wie viel zum Fehler beigetragen hat (Backpropagation). Dann wird jedes Gewicht ein kleines Stück in die bessere Richtung geschoben (Adam). Das passiert nach jeweils 128 Bildern.
5. **Blau und Rot auf der Seite:** Die gleiche Rechnung von hinten nach vorne zeigt, welche Punkte für die Ziffer sprechen und welche dagegen.
6. **Ein Neuron antippen:** Eins der 128 zeigt links seine Schablone, also das Gewicht für jeden der 784 Punkte. Ein Strich auf Blau schaltet es eher an, auf Rot eher aus. Eins der 64 färbt die 128 Neuronen davor ein, das ist seine Schablone: Auf blaue hört es, rote schalten es aus. Mit dem Regler sieht man, wie aus Rauschen eine Schablone wird.

**Womit es übt:** 55.000 handgeschriebene Zahlen von MNIST und 50.000, die `striche.py` selbst malt. MNIST kommt aus den USA und kennt die deutsche 1 und 7 kaum. Beim Selbstmalen zählt die Abwechslung: Die erste Fassung kannte nur Neunen mit großem rundem Kopf und hielt eine 9 mit kleinem Bogen für eine 3. Jetzt wird jede Zahl anders gewürfelt, zum Beispiel mit kleinem, großem oder offenem Bogen.

Zum Trainieren gibt es keine fertige KI-Bibliothek, nur NumPy zum Rechnen mit Tabellen. Auf der Webseite rechnet reines JavaScript, es wird nichts verschickt.

## Was wo steht

| Datei | Inhalt |
|---|---|
| `training/trainieren.py` | das Netz und wie es lernt |
| `training/striche.py` | malt zusätzliche Übungszahlen in vielen Handschriften, auch mit deutscher 1 und 7 |
| `training/pruefen.py` | prüft das fertige Netz mit krakeligen Zahlen, die beim Üben nicht vorkommen |
| `training/daten/` | die Übungsbilder MNIST, nicht im Repo |
| `web/index.html`, `web/css/style.css` | Aufbau und Aussehen der Seite |
| `web/js/netz.js` | benutzt das fertige Netz: Bild vorbereiten, durchrechnen, Gründe ausrechnen |
| `web/js/seite.js` | Malen, Darstellung, Regler, Beispiele |
| `web/js/stand-0.js` bis `stand-6.js` | die gelernten Gewichte zu sieben Zeitpunkten, schreibt `trainieren.py` |

## Neu trainieren

1. Die vier Dateien von MNIST nach `training/daten/` legen: `train-images-idx3-ubyte.gz`, `train-labels-idx1-ubyte.gz`, `t10k-images-idx3-ubyte.gz`, `t10k-labels-idx1-ubyte.gz` von `https://ossci-datasets.s3.amazonaws.com/mnist/`.
2. In `training/` das Skript starten: `python trainieren.py`. Es braucht NumPy und Pillow und dauert ein paar Minuten.
3. Mit `python pruefen.py` nachsehen, ob krakelige Zahlen richtig gelesen werden.

Größe des Netzes, Zahl der Durchgänge und Tempo stehen oben in der Datei.

## Fremde Bestandteile

- Übungsbilder: MNIST von Yann LeCun, Corinna Cortes und Christopher Burges
- Schriften Source Serif 4 und Source Sans 3 von Adobe, SIL Open Font License (`web/schriften/`)
