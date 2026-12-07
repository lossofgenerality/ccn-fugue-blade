# The Fugue Blade (フーガの剣) · the manga

© Computational Classnotes · CC BY-NC-SA 4.0 · Last updated 7 December 2026, 02:55 UTC

1. What this is. A manga in bright colour (Dara, 7 December 2026: "we need to go color, bright colors like anything Japanese paint"), read right to left, in which Hikari Noor Hoshino (星野ヌール) of the AI System Programming Laboratory dances a sword kata to fugues from the Fugue Composer, while Mochi and Onigiri make mischief on the growing four-voice life-form. Format after the Pyon manga (lossofgenerality/ccn-pyon, src/manga.html).
2. Files.
2.1. `chapter-1/the-fugue-blade-chapter-1.pdf`: cover, eight pages and back cover; `chapter-1/page-00.jpg` to `page-09.jpg`: each page as JPEG (1280 x 1920; page 00 is the cover, page 09 the back cover; the reader app loads these); `chapter-1/chapter-1.html` with `chapter-1/img/`: the pages as HTML; `chapter-1/flipbook.html`: the chapter as a flip book (read right to left; tap the left half, press ← or swipe for the next page).
2.2. `chapter-1/script.md`: the story, the panel scripts and the Musashi quotations with their sources.
2.3. `pose-prompts.md`: the pose prompts; `art/`: the nine pose drawings as generated (OpenAI image API, gpt-image-2.6-sunburst, edit endpoint with Dara's black-and-white drawing as reference).
2.4. `tools/`: `build.py` lays out and letters the pages; `ink.py` inks a render of the 3D dance model (ccn-fugue-composer, ui/hoshino-dance_v002) into manga tones; `shoot.js` photographs the model in a named pose; `snapall.js` saves each page as an image.
2.5. Hoshino's action panels on pages 1, 5 and 6 (`chapter-1/img/hoshino-kiri-colour.png`, `hoshino-kesa-colour.png`, `hoshino-spin-colour.png`) are renders of the Exponent model posed with the Fugue Blade sword rig (ccn-hoshino-and-colleagues, `projects/fugue-blade-sword-rig`), coloured with `ink_colour.py` (flat cel colours and black outlines; `ink.py` is the earlier black-and-white inker).
2.6. The cover is the nukitsuke drawing coloured by `tools/colour_drawing.py`, which lifts a drawing off its white ground and maps its tones to colour, with separate colour maps in hand-drawn regions (`tools/colour/<drawing>.json`: face, hair, hakama, blade), on red sun rays drawn in CSS. No image service is used. The other drawings are coloured the same way (`chapter-1/img/*-colour.webp`); the black-and-white originals stay in `art/` and `chapter-1/img/`. Model: Exponent by One Cahd; credited in the footer of those pages. The model file is never committed or redistributed; only the rendered images are here.
3. Musashi. The Japanese of 五輪書 is public domain; every English line is our own translation.
4. Readership: adult readers; not a children's comic.
5. Hoshino is always drawn as a visible cyborg (metal temple plate, robotic neck).
