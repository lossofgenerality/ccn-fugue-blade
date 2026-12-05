"""Build texts/gorin-no-sho.json from our transcription (texts/gorin-src/*.txt)
and our English (texts/gorin-src/en/*.json). Keeps the 序 (preface) and the
'quoted' list from the existing JSON."""
import json, os, glob, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gorin_chunk import units, BOOKS, SRC
OUT = os.path.join(HERE, "..", "texts", "gorin-no-sho.json")
EN_NAMES = {"chi": "The Earth Scroll", "mizu": "The Water Scroll", "hi": "The Fire Scroll", "kaze": "The Wind Scroll", "ku": "The Void Scroll"}
HEADINGS = {"水の卷", "火の卷", "風之卷", "空の卷"}
frame = lambda p: 97 + (p - 146) // 2
en = {}
for f in glob.glob(os.path.join(SRC, "en", "*.json")):
    en.update(json.load(open(f)))
old = json.load(open(OUT))
books = [b for b in old["books"] if b["id"] == "jo"]
for bid, ja, _ in BOOKS:
    ps = []
    for i, c in enumerate(units(os.path.join(SRC, bid + ".txt"))):
        cid = f"{bid}-{i+1:02d}"
        if c["ja"] in HEADINGS:
            continue
        p = {"frame": frame(c["page"]), "page": c["page"], "ja": c["ja"], "en": en[cid]}
        if c["pageEnd"] != c["page"]:
            p["pageEnd"] = c["pageEnd"]
        ps.append(p)
    books.append({"id": bid, "ja": ja, "en": EN_NAMES[bid], "passages": ps})
# Colophons: from the 正保 date line to the addressee (殿) at the start of the next book.
for bi, b in enumerate(books):
    ps = b["passages"]
    if bi + 1 < len(books) and books[bi + 1]["passages"] and books[bi + 1]["passages"][0]["ja"].endswith("殿") and len(books[bi + 1]["passages"][0]["ja"]) < 8:
        ps.append(books[bi + 1]["passages"].pop(0))
for b in books:
    ps = b["passages"]
    k = next((i for i, p in enumerate(ps) if p["ja"].startswith("正保")), None)
    if k is None:
        continue
    col = ps[k:]
    b["passages"] = ps[:k] + [{"frame": col[0]["frame"], "page": col[0]["page"], **({"pageEnd": col[-1]["page"]} if col[-1]["page"] != col[0]["page"] else {}),
                               "kind": "colophon", "ja": "\n".join(p["ja"] for p in col), "en": "\n".join(p["en"] for p in col)}]
old["books"] = books
old["copyright"] = "Transcription and translation © Computational Classnotes · CC BY-NC-SA 4.0"
old["source"]["label"] = "宮本武蔵遺蹟顕彰会 編『宮本武蔵』金港堂書籍, 1909, 第九章「五輪書」 pp. 146–236"
old["source"]["note"] = ("Musashi's text is in the public domain. We transcribed the Japanese by eye from the 1909 printing "
    "(National Diet Library Digital Collections, open on the internet), keeping its old character forms and punctuation; "
    "the English is our own translation. Our transcription and translation: © Computational Classnotes, CC BY-NC-SA 4.0. "
    "Proofreading against the facsimile continues; each passage links to its page image.")
json.dump(old, open(OUT, "w"), ensure_ascii=False, indent=1)
n = sum(len(b["passages"]) for b in books)
print("books", [(b["id"], len(b["passages"])) for b in books], "passages", n)
