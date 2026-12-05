#!/usr/bin/env python3
"""Build index.html and sw.js from tools/app_template.html and the data files.
Run after any change: python3 tools/make_app.py
(c) Computational Classnotes - CC BY-NC-SA 4.0"""
import hashlib, json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
cat = json.loads((ROOT / "scores/catalogue.json").read_text())
gorin = json.loads((ROOT / "texts/gorin-no-sho.json").read_text())
updated = datetime.now(timezone.utc).strftime("%-d %B %Y, %H:%M UTC")
html = (ROOT / "tools/app_template.html").read_text()
html = (html.replace("__CATALOGUE__", json.dumps(cat, ensure_ascii=False))
            .replace("__GORIN__", json.dumps(gorin, ensure_ascii=False))
            .replace("__UPDATED__", updated))
h = hashlib.sha256(html.encode()).hexdigest()[:10]
html = html.replace("__RELEASE__", "fugueblade-" + h)   # the page knows its own release, for the Update button
(ROOT / "index.html").write_text(html)
sw = (ROOT / "tools/sw_template.js").read_text().replace("__VERSION__", "fugueblade-" + h)
(ROOT / "sw.js").write_text(sw)
print("built index.html and sw.js", h, updated)
