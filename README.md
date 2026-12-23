# talha199.github.io

Personal page of Talha Erdal with an interactive PageRank demo.

Plain HTML, CSS and JavaScript. There is no build step and nothing is loaded from other servers.

## Run it

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Then open `http://127.0.0.1:8000`. The page has to be served, because browsers do not load JavaScript modules from `file://`.

## Test it

```bash
node --test tests/pagerank.test.mjs
node tests/check-text.mjs
```

The first command compares the demo with the results of the Python code for 7 damping factors. The second one fails while a text is missing or not checked yet.

## Files

| Path | Content |
|---|---|
| `index.html` | front page with the demo |
| `goethe/index.html` | "Selige Sehnsucht" in German and Turkish |
| `dealgo/index.html` | the page about Dealgo |
| `js/pagerank.js` | the calculation, without any page code |
| `js/demo.js` | chart and controls |
| `data/network.json` | the network of 50 pages, 1 matrix row per page |
| `code/MarkovKetten.py` | the original Python code |
| `tests/expected.json` | results to compare with |

The network is invented. The website names are only labels and do not show real links between these sites.

The font is a reduced version of Open Sans under the Apache License 2.0, see `assets/site-sans-LICENSE.txt`.
