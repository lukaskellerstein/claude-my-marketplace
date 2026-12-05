# Contract: the start command, and the seed

Interface `start` (cli) of `requirements.yaml`: how the two owners start and stop the
store, where it keeps its data, and the 10 products of its first start.

## Usage

```
npm ci        # one time, after a fresh checkout
npm start     # starts the store; Ctrl+C stops it
```

Run both in the folder of the store, the folder of `package.json` (D17).

## Settings

| Setting     | Default                                        | What it does |
|-------------|------------------------------------------------|--------------|
| `PORT`      | `3000`                                         | The port of the store: `http://localhost:<PORT>/` (D9). |
| `DATA_FILE` | `data/kettlebird.db`, in the folder of the store | The one data file (D18). A relative path is from the folder of the store. |

## What a start does

- No file at `DATA_FILE`: the store makes it, and its folder when that is missing, and
  puts the 10 products of the seed below in it (D6).
- A file at `DATA_FILE`: the store uses it as it is, and does not read the seed (D6).
- Ready: the store page answers at `http://localhost:<PORT>/` within 5 seconds of the
  start.
- The port is in use: the store prints a message that names the port, and exits with
  code `1` (D20). The data file is not changed.

## Stop

- Ctrl+C (the signal `SIGINT`), or `SIGTERM`: the store stops, and closes the data file.
- While the store is stopped, all of its data is in the one data file: no second file
  next to it. A copy of that file is a full backup.
- The data file is out of git (D7): the folder `data/` is in `.gitignore`.

## The seed: the 10 products of the first start

The prices are whole koruna (D13, D14, D15). The price of a tea is for one 100 g pack.

| Group            | Name             | Price    | Stock | Short text |
|------------------|------------------|----------|-------|------------|
| Green            | Sencha           | 189 CZK  | 10    | Steamed green tea from Japan, fresh and grassy, with a sweet finish. A 100 g pack. |
| Green            | Gunpowder        | 149 CZK  | 10    | Green tea from China, rolled into small pellets that open in the cup. Full and a little smoky. A 100 g pack. |
| Black            | Assam            | 159 CZK  | 10    | Strong black tea from India, malty and dark, good with milk. A 100 g pack. |
| Black            | Darjeeling       | 249 CZK  | 10    | Light black tea from the hills of India, with a taste of muscat grapes. A 100 g pack. |
| Oolong           | Tieguanyin       | 229 CZK  | 10    | Rolled oolong from Fujian, China, floral and creamy. A 100 g pack. |
| Oolong           | Da Hong Pao      | 349 CZK  | 0     | Roasted oolong from the Wuyi mountains of China, deep, with a mineral finish. A 100 g pack. |
| Herbal           | Chamomile        | 119 CZK  | 10    | Whole chamomile flowers, mild and calm, with no caffeine. A 100 g pack. |
| Herbal           | Peppermint       | 109 CZK  | 10    | Dried peppermint leaves, cool and bright, with no caffeine. A 100 g pack. |
| Teapots and cups | Cast-iron teapot | 1290 CZK | 10    | A black cast-iron teapot for 0.8 litres, with a steel strainer inside. |
| Teapots and cups | Porcelain cup    | 199 CZK  | 10    | A white porcelain cup for 200 ml, with no handle. |

Each product has one photo, made for this repo and kept in it, not taken from the web
(D5). Its alternative text on the store page is the product name (D11).
