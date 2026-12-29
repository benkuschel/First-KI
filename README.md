# First KI

A small neural network, trained from scratch, that recognizes handwritten digits from 0 to 9. You draw a digit in the browser and see what happens inside the network while it reads it. ("KI" is German for AI.)

To try it, open `web/index.html` in a browser. Nothing has to be installed and nothing is sent anywhere. The comments in the code are in German.

## How it works

1. **Prepare the drawing:** It is scaled down to 28 × 28 pixels and centred, so size and position do not matter.
2. **Pass it through the network:** 784 pixels → 128 neurons → 64 neurons → 10 outputs, one for each digit. Every neuron adds up what comes in, and every connection has its own weight. If the sum is below zero, the neuron stays silent (ReLU).
3. **Guess:** The output with the highest value is the answer. Softmax turns the ten values into probabilities.
4. **Learn:** At the start all weights are random. The network guesses, compares the guess with the right answer and works out from back to front how much each weight contributed to the error (backpropagation). Then every weight moves a small step in the better direction (Adam). This happens after every 128 digits.

It practises with 55,000 handwritten digits from MNIST and 50,000 that `striche.py` draws itself. MNIST comes from the USA and hardly contains the German 1 and 7. Variety matters here: the first version only knew nines with a big round head and read a 9 with a small loop as a 3. Now every digit is drawn differently, with small, large or open loops.

The finished network reads 98.9% of the 10,000 MNIST test digits correctly, which it has never seen during training.

## What the page shows

- **Blue and red pixels:** what speaks for the digit and what speaks against it.
- **Tap one of the 128 neurons:** its template, which is its weight for each of the 784 pixels. A stroke on blue tends to turn it on, a stroke on red tends to turn it off.
- **Tap one of the 64 neurons:** which of the 128 it listens to.
- **The slider:** the network at seven moments of its training, from random guessing to the finished version.

The training uses no AI library, only NumPy for calculating with tables. The page runs on plain JavaScript.

## Files

| File | Content |
|---|---|
| `training/trainieren.py` | the network and how it learns |
| `training/striche.py` | draws additional practice digits in many handwritings |
| `training/pruefen.py` | tests the finished network with scribbled digits that are not used for training |
| `training/daten/` | the MNIST images, not part of this repository |
| `web/index.html`, `web/css/style.css` | structure and look of the page |
| `web/js/netz.js` | uses the finished network: prepares the drawing, calculates the answer and the reasons |
| `web/js/seite.js` | drawing, display, slider, examples |
| `web/js/stand-0.js` to `stand-6.js` | the learned weights at seven moments, written by `trainieren.py` |

## Training it again

1. Put the four MNIST files into `training/daten/`: `train-images-idx3-ubyte.gz`, `train-labels-idx1-ubyte.gz`, `t10k-images-idx3-ubyte.gz`, `t10k-labels-idx1-ubyte.gz` from `https://ossci-datasets.s3.amazonaws.com/mnist/`.
2. Run `python trainieren.py` in `training/`. It needs NumPy and Pillow and takes a few minutes.
3. Run `python pruefen.py` to see whether scribbled digits are read correctly.

The number of rounds and the learning rate are at the top of `trainieren.py`. The size of the network is there too, but `web/js/netz.js` and `web/js/seite.js` have to be changed along with it.

## Credits

- Training images: MNIST by Yann LeCun, Corinna Cortes and Christopher Burges
- Fonts Source Serif 4 and Source Sans 3 by Adobe, SIL Open Font License (`web/schriften/`)
