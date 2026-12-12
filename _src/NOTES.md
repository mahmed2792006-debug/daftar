# دفتر — source

Live: https://mahmed2792006-debug.github.io/daftar/
Repo: https://github.com/mahmed2792006-debug/daftar (GitHub Pages, main / root)

## Adding a product
One entry in `content.json` -> `products`, then rebuild and deploy:

1. Add the product object (copy the existing one as a template): `id`, `section`,
   `name`, `card_name`, `short`, `price`, `format`, `age`, `cover`, `cover_src`
   (the file in /downloads to shrink), `samples`, `lead`, `bullets`, `contents`,
   `for`, `faq`, `page_title`, `page_desc`, `wa_key`.
2. Add a WhatsApp link for it in `links.json` (generate with `tools links whatsapp`)
   and point `wa_key` at that key.
3. `python3 build.py` then `./deploy.sh <github-token> "Add <product>"`.

A new section is one entry in `content.json` -> `sections` (id, name, icon, blurb,
desc, page_desc). Sections with no products render an empty state and are set to
noindex until their first product exists.

## Order channel
`content.json` -> `shop.telegram_username`. While it holds the placeholder, the
order button falls back to WhatsApp. Fill in the real @username, rebuild, deploy.

## Do not remove
`google12424bf3b3751910.html` is the Search Console verification file for the
github.io property. build.py regenerates it from `shop.gsc_html_file`.

## Search Console
Property: https://mahmed2792006-debug.github.io/daftar/ (URL prefix, verified by
HTML file). Sitemap: /sitemap.xml.
