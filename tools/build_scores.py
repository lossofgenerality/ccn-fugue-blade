#!/usr/bin/env python3
"""Engrave Bach's Art of Fugue (BWV 1080) from the public-domain Mutopia LilyPond sources
(after the Bach-Gesellschaft edition, Breitkopf & Haertel 1885) into SVG pages, and turn each
piece's MIDI into a small note list the app plays with Fugue Composer's recorded instruments.

Run: python3 tools/build_scores.py   (needs lilypond 2.24 and the mido package)
(c) Computational Classnotes - CC BY-NC-SA 4.0 (this script). The music and its engraving are public domain.
"""
import json, re, subprocess, sys, shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import mido

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sources" / "art-of-fugue-ly"
OUT = ROOT / "scores"

# Bach-Gesellschaft numbering, as in the Mutopia sources. (folder, file to engrave, midi files, title, note)
PIECES = [
    ("I", "Contrapunctus I", "Simple fugue on the main subject, in its original form."),
    ("II", "Contrapunctus II", "Simple fugue; the subject in dotted rhythm."),
    ("III", "Contrapunctus III", "Simple fugue on the subject inverted."),
    ("IV", "Contrapunctus IV", "Simple fugue on the inverted subject, with long episodes."),
    ("V", "Contrapunctus V", "Counter-fugue: the subject and its inversion answer each other."),
    ("VI", "Contrapunctus VI, a 4 in Stylo Francese", "Counter-fugue with the subject in diminution, in French overture style."),
    ("VII", "Contrapunctus VII, a 4 per Augmentationem et Diminutionem", "Counter-fugue in augmentation and diminution."),
    ("VIII", "Contrapunctus VIII, a 3", "Triple fugue for three voices."),
    ("IX", "Contrapunctus IX, a 4 alla Duodecima", "Double fugue in invertible counterpoint at the twelfth."),
    ("X", "Contrapunctus X, a 4 alla Decima", "Double fugue in invertible counterpoint at the tenth."),
    ("XI", "Contrapunctus XI, a 4", "Triple fugue on the subjects of Contrapunctus VIII, inverted."),
    ("XII", "Canon alla Ottava", "Canon at the octave."),
    ("XIII", "Canon alla Duodecima in Contrapunto alla Quinta", "Canon at the twelfth."),
    ("XIV", "Canon alla Decima in Contrapunto alla Terza", "Canon at the tenth."),
    ("XV", "Canon per Augmentationem in Contrario Motu", "Canon in augmentation and contrary motion."),
    ("XVI", "Contrapunctus XIII, a 3 (rectus and inversus)", "Mirror fugue for three voices: the whole piece, then the whole piece upside down."),
    ("XVII", "Fuga a 2 Clav. (rectus and inversus)", "Bach's arrangement of the three-voice mirror fugue for two keyboards, with a free fourth voice added."),
    ("XVIII", "Contrapunctus XII, a 4 (rectus and inversus)", "Mirror fugue for four voices, in 3/2."),
    ("XIX", "Fuga a 3 Soggetti (Contrapunctus XIV)", "The unfinished triple fugue; the third subject spells B-A-C-H. It breaks off at bar 239."),
]
MIRRORS = {"XVI", "XVII", "XVIII"}


def lily(cwd, src, out):
    r = subprocess.run(["lilypond", "-dbackend=svg", "-dno-point-and-click", "-o", str(out), src],
                       cwd=cwd, capture_output=True, text=True, timeout=900)
    return r.returncode, r.stderr[-400:]


def engrave(num):
    d = "contrapunctus" + num
    tmp = OUT / "_tmp" / num
    tmp.mkdir(parents=True, exist_ok=True)
    if num in MIRRORS:
        cwd = SRC / d / (d + "-lys")
        lily(cwd, "score.ly", tmp / "score")
        lily(cwd, "rectus.ly", tmp / "rectus")
        lily(cwd, "inversus.ly", tmp / "inversus")
        midis = [tmp / "rectus.midi", tmp / "inversus.midi"]
        svgs = sorted(tmp.glob("score*.svg"), key=page_no)
    else:
        f = next(SRC.joinpath(d).rglob(d + ".ly"))
        lily(f.parent, f.name, tmp / "p")
        midis = [tmp / "p.midi"]
        svgs = sorted(tmp.glob("p*.svg"), key=page_no)
    return num, svgs, midis


def page_no(p):
    m = re.search(r"-(\d+)\.svg$", p.name)
    return int(m.group(1)) if m else 0


def notes_from_midi(paths):
    """[[start_s, dur_s, midi, voice], ...] with voices numbered by track; mirror pieces play rectus then inversus."""
    out, offset, voices = [], 0.0, 0
    for path in paths:
        mf = mido.MidiFile(str(path))
        merged = mido.merge_tracks(mf.tracks)
        # map each track's notes to a voice: walk tracks separately with the shared tempo map
        tempo_map, t = [], 0
        for msg in merged:
            t += msg.time
            if msg.type == "set_tempo":
                tempo_map.append((t, msg.tempo))
        if not tempo_map or tempo_map[0][0] > 0:
            tempo_map.insert(0, (0, 500000))

        def sec(tick):
            s, last_t, last_tempo = 0.0, 0, tempo_map[0][1]
            for tt, tempo in tempo_map:
                if tt > tick:
                    break
                s += (tt - last_t) * last_tempo / mf.ticks_per_beat / 1e6
                last_t, last_tempo = tt, tempo
            return s + (tick - last_t) * last_tempo / mf.ticks_per_beat / 1e6

        end, v = 0.0, 0
        for tr in mf.tracks:
            t, on, had = 0, {}, False
            for msg in tr:
                t += msg.time
                if msg.type == "note_on" and msg.velocity > 0:
                    on.setdefault(msg.note, []).append(t)
                elif msg.type in ("note_off", "note_on") and msg.note in on and on[msg.note]:
                    t0 = on[msg.note].pop(0)
                    s0, s1 = sec(t0), sec(t)
                    out.append([round(offset + s0, 3), round(s1 - s0, 3), msg.note, voices + v])
                    end, had = max(end, s1), True
            if had:
                v += 1
        voices += v
        offset += end + 2.0
    out.sort()
    return out, voices


def main():
    if OUT.joinpath("_tmp").exists():
        shutil.rmtree(OUT / "_tmp")
    with ThreadPoolExecutor(6) as ex:
        results = list(ex.map(engrave, [p[0] for p in PIECES]))
    catalogue = []
    for (num, title, note), (_, svgs, midis) in zip(PIECES, results):
        dest = OUT / num
        if dest.exists():
            shutil.rmtree(dest)
        dest.mkdir(parents=True)
        pages = []
        for i, s in enumerate(svgs, 1):
            name = f"page-{i}.svg"
            shutil.copy(s, dest / name)
            pages.append(name)
        notes, voices = notes_from_midi([m for m in midis if m.exists()])
        (dest / "notes.json").write_text(json.dumps({"voices": voices, "notes": notes}, separators=(",", ":")))
        for m in midis:
            if m.exists():
                shutil.copy(m, dest / (m.stem if num in MIRRORS else "piece") .__add__(".mid"))
        dur = max((n[0] + n[1] for n in notes), default=0)
        catalogue.append({"id": num, "title": title, "note": note, "pages": len(pages),
                          "voices": voices, "seconds": round(dur), "notes": len(notes)})
        print(f"{num:6} {len(pages):2} pages  {voices} voices  {len(notes):5} notes  {dur/60:4.1f} min", file=sys.stderr)
    (OUT / "catalogue.json").write_text(json.dumps(catalogue, ensure_ascii=False, indent=1))
    shutil.rmtree(OUT / "_tmp")


if __name__ == "__main__":
    main()
