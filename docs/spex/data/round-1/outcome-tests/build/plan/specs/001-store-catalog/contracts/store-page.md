# Contract: the store page

The page a visitor sees, and the photos it shows. Interface `store-page` (ui) of
`requirements.yaml`. The base address is `http://localhost:3000`, or the port of the
`PORT` setting (see `start.md`).

## GET /

- Status `200`, `Content-Type: text/html; charset=utf-8`.
- No sign-in, no cookie and no query string needed.
- The HTML the server sends holds every product: the page needs no script to show them
  (D8). A request that reads the HTML reads what a visitor sees.

### What the HTML holds

```html
<html lang="en">
  <head><title>Kettlebird</title></head>
  <body>
    <h1>Kettlebird</h1>

    <section data-group="Green">
      <h2>Green</h2>

      <article data-product="Gunpowder">
        <img src="/photos/…" alt="Gunpowder">
        <h3>Gunpowder</h3>
        <p data-text>…the short text…</p>
        <p data-price>149 CZK</p>
        <p data-stock>In stock</p>
      </article>

      <article data-product="Sencha">…</article>
    </section>

    <section data-group="Black">…</section>
    <section data-group="Oolong">…</section>
    <section data-group="Herbal">…</section>
    <section data-group="Teapots and cups">…</section>
  </body>
</html>
```

- One `<h1>`, with the text `Kettlebird`.
- One `<section data-group="…">` for each group, in this order: `Green`, `Black`,
  `Oolong`, `Herbal`, `Teapots and cups`. Its `<h2>` holds the same name.
- In a section, one `<article data-product="…">` for each product of that group, in
  A-to-Z order of the product name. `data-product` holds the name, exactly as the seed
  gives it (`Da Hong Pao`, `Cast-iron teapot`).
- In an article, these 5 parts, each once:
  - `<img src="…" alt="…">`: `alt` is the product name; `src` is a path on the store
    itself that starts with `/photos/`, never an address on another site.
  - `<h3>`: the product name.
  - `<p data-text>`: the short text.
  - `<p data-price>`: the price, a whole number of koruna, one space, `CZK`, with no
    mark between the thousands: `109 CZK`, `1290 CZK` (D16).
  - `<p data-stock>`: `In stock` for a stock of 1 or more, `Out of stock` for a stock
    of 0. Never a count (D4).
- Other markup (style, layout, more classes) is free, as long as these parts hold.

## GET /photos/…

- For the `src` of each photo on the page: status `200`, a `Content-Type` that starts
  with `image/`, and a body of 1 byte or more.

## Any other address

- Status `404` (D19). Before 002 there is no basket address, and there is no page of its
  own for one product.
