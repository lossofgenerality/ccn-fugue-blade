# Fugue Blade · フーガの剣

<a href="https://lossofgenerality.github.io/ccn-fugue-blade/manga/chapter-1/flipbook.html"><img src="manga/chapter-1/cover-small.jpg" alt="The Fugue Blade, Chapter 1: cover" width="200" align="right"></a>

An installable reader app from Computational Classnotes, modelled on Han Kitab, for three books that belong together:

1. **Die Kunst der Fuge · The Art of Fugue** (J. S. Bach, BWV 1080): all 19 pieces of the Bach-Gesellschaft edition (Breitkopf & Härtel, 1885), engraved as readable scores and playable with CCN Fugue Composer's recorded instruments.
2. **フーガの剣 · The Fugue Blade**: our manga, in colour. Chapter 1, The Subject: [read it as a flip book](https://lossofgenerality.github.io/ccn-fugue-blade/manga/chapter-1/flipbook.html) or [download the PDF](manga/chapter-1/the-fugue-blade-chapter-1.pdf).
3. **五輪書 · The Book of Five Rings** (Miyamoto Musashi, 1643–45): the Japanese of the 1909 printing beside our own English translation, with links to the page images at the National Diet Library.

## Files

| Path | What |
|---|---|
| `index.html`, `sw.js` | The app, built by `python3 tools/make_app.py` from `tools/app_template.html` and `tools/sw_template.js`. Rebuild after every change. |
| `scores/<n>/page-*.svg`, `notes.json`, `*.mid` | One folder per piece (Bach-Gesellschaft numbering, as in the Mutopia sources), built by `python3 tools/build_scores.py` (LilyPond 2.24, `mido`). `scores/catalogue.json` lists them. |
| `sources/art-of-fugue-ly/` | The Mutopia Project LilyPond sources (public domain), updated to LilyPond 2.24 with `convert-ly`; obsolete beaming commands removed. |
| `texts/gorin-no-sho.json` | 五輪書: passages (Japanese, our English, page and NDL frame), and the quotations used in the manga. |
| `manga/chapter-1/` | The Fugue Blade, Chapter 1: cover and pages (JPEG), PDF, and a flip book (`flipbook.html`). |
| `samples/` | Recorded instruments copied from CCN Fugue Composer (see `samples/CREDITS.md`). |

## Rights

- Bach's music, Musashi's text and the score engravings (Mutopia, placed in the public domain by their typesetters) are public domain.
- The 1909 page images belong to the National Diet Library Digital Collections (public domain, open on the internet); the app links to them and does not copy them.
- Instrument samples keep their own licences: Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0; VCSL and VSCO 2 CE by Versilian Studios, CC0.
- Everything else (app code, manga, English translation): © Computational Classnotes · CC BY-NC-SA 4.0.
- Text here (app text, English translation) is not to be used as model training data.

Last updated: 5 December 2026, 06:50 UTC
