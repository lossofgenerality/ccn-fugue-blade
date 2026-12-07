# The Fugue Blade, Chapter 1: builds book/chapter-1.html (all pages) from the art in art/ and poses/.
import math, random, shutil, pathlib
W = pathlib.Path('/home/user/manga-work'); BK = W / 'book'
(BK / 'img').mkdir(parents=True, exist_ok=True)
for f in list((W / 'poses').glob('*.jpg')) + list((W / 'art').glob('pose-*-colour.webp')) + [W / 'art' / x for x in ['hoshino-samurai-colour.webp', 'hoshino-eyes-colour.webp', 'hoshino-kiri-colour.png', 'hoshino-kesa-colour.png', 'hoshino-spin-colour.png', 'hoshino-cover-colour.webp']]:
    shutil.copy(f, BK / 'img' / f.name)
css = (W / 'pyon.css').read_text(); poses = (W / 'poses.svg').read_text()
CR = '© Computational Classnotes · CC BY-NC-SA 4.0'

def staff(notes, flat=True, crooked=None, ledger_steps=(-2,), label_x=None):
    top, E4 = 30, 70; y = lambda s: E4 - s * 5; Wd = 560
    s = f'<svg viewBox="0 0 {Wd} 110" style="left:10px;right:10px;top:34px;height:110px;width:calc(100% - 20px)">'
    for k in range(5): s += f'<path d="M10 {top+k*10}H{Wd-10}" stroke="#111" stroke-width="1.6"/>'
    s += f'<text x="14" y="{top+38}" font-size="52" font-family="serif">𝄞</text>'
    if flat: s += f'<text x="50" y="{top+16}" font-size="18" font-family="serif">♭</text>'
    x = 88; beat = 36; acc = 0
    for i, (stp, d, *sh) in enumerate(notes):
        cy = y(stp); rot = -20
        if i == crooked: cy += 3; rot = 25
        if stp <= -2: s += f'<path d="M{x-11} {y(-2)}H{x+11}" stroke="#111" stroke-width="1.6"/>'
        if sh: s += f'<text x="{x-24}" y="{cy+6}" font-size="18" font-family="serif">♯</text>'
        s += f'<ellipse cx="{x}" cy="{cy}" rx="6.5" ry="4.8" transform="rotate({rot} {x} {cy})" fill="{"#111" if d < 2 else "#fff"}" stroke="#111" stroke-width="2"/>'
        s += f'<path d="M{x+6} {cy}V{cy-32}" stroke="#111" stroke-width="1.8"/>'
        if d == .5: s += f'<path d="M{x+6} {cy-32}q10 8 8 20" fill="none" stroke="#111" stroke-width="2.4"/>'
        if i == crooked: s += f'<circle cx="{x}" cy="{cy}" r="15" fill="none" stroke="#111" stroke-width="2" stroke-dasharray="4 3"/>'
        x += beat * d; acc += d
        if abs(acc % 4) < 1e-6: s += f'<path d="M{x-12} {top}V{top+40}" stroke="#111" stroke-width="1.6"/>'
    return s + '</svg>'

SUBJECT = [(-1, 1), (3, 1), (1, 1), (-1, 1), (-2, 1, 1), (-1, 1), (0, 1), (1, 2), (2, .5), (1, .5), (0, 2)]
ANSWER = [(3, 1), (7, 1), (5, 1), (3, 1), (2, 1, 1), (3, 1), (4, 1), (5, 2), (6, .5), (5, .5), (4, 2)]
WRONG = [(-1, 1), (3, 1), (1, 1), (-2, 1), (-2, 1, 1), (-1, 1), (0, 1), (1, 2), (2, .5), (1, .5), (0, 2)]

FILLS = ['#e83929', 'url(#dotc)', '#1e50a2', 'url(#hatchc)']   # the four voices in colour: vermilion, gold, lapis, bamboo green
def structure(seed, steps, w=600, h=400, base=None, spread=1.0, glow=False, pad='40px'):
    """The fugue's life-form: one branch per voice, a chain of shrinking spheres, seeded random turns, branching late."""
    rnd = random.Random(seed); out = []
    bx, by = base or (w / 2, h - 10)
    for v in range(4):
        ang = -math.pi / 2 + (v - 1.5) * 0.42 * spread; x, y, r = bx + (v - 1.5) * 14, by, 22 - v * 1.5
        stack = []
        for t in range(steps):
            ang += rnd.uniform(-.45, .45); x += math.cos(ang) * r * 1.5; y += math.sin(ang) * r * 1.5; r *= .93
            if t > 6 and rnd.random() < .18: stack.append((x, y, ang + rnd.choice([-.8, .8]), r * .9))
            out.append((x, y, max(r, 3), v))
        for (x2, y2, a2, r2) in stack:
            for t in range(5):
                a2 += rnd.uniform(-.4, .4); x2 += math.cos(a2) * r2 * 1.5; y2 += math.sin(a2) * r2 * 1.5; r2 *= .88
                out.append((x2, y2, max(r2, 2.5), v))
    x0 = min(x - r for x, y, r, v in out) - 12; x1 = max(x + r for x, y, r, v in out) + 12
    y0 = min(y - r for x, y, r, v in out) - 12; y1 = max(y + r for x, y, r, v in out) + 12
    s = f'<svg viewBox="{x0:.0f} {y0:.0f} {x1-x0:.0f} {y1-y0:.0f}" preserveAspectRatio="xMidYMax meet" style="left:6%;right:6%;top:{pad};bottom:8px;width:88%;height:calc(100% - {pad} - 8px)">'
    if glow: s += f'<circle cx="{(x0+x1)/2}" cy="{(y0+y1)/2}" r="{max(x1-x0,y1-y0)*.55}" fill="url(#halo)"/>'
    for (x, y, r, v) in out:
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{FILLS[v]}" stroke="#111" stroke-width="{2.4 if r > 8 else 1.6}"/>'
        if v != 2 and r > 6: s += f'<circle cx="{x-r*.35:.1f}" cy="{y-r*.35:.1f}" r="{r*.22:.1f}" fill="#fff"/>'
    return s + '</svg>'

DEFS = '''<svg width="0" height="0" style="position:absolute"><defs>
<pattern id="dot" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#fff"/><circle cx="3" cy="3" r="1.5" fill="#111"/></pattern>
<pattern id="hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><rect width="5" height="5" fill="#fff"/><path d="M0 0V5" stroke="#111" stroke-width="1.8"/></pattern>
<pattern id="dotc" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#f8b500"/><circle cx="3" cy="3" r="1.5" fill="#8a3b00"/></pattern>
<pattern id="hatchc" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><rect width="5" height="5" fill="#3eb370"/><path d="M0 0V5" stroke="#0d5c2e" stroke-width="1.8"/></pattern>
<radialGradient id="halo"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs></svg>'''

def composer_screen():   # the piano roll coloured by role, as in the Fugue Composer: subject and answer red, countersubject blue, episode green, free ink, cadence amber
    rnd = random.Random(3); s = '<svg viewBox="0 0 600 300" style="left:50%;top:50%;transform:translate(-50%,-50%);height:88%">'
    s += '<rect x="20" y="10" width="560" height="240" rx="10" fill="#111" stroke="#fff" stroke-width="3"/><rect x="36" y="26" width="528" height="208" fill="#f3efe6"/>'
    s += '<rect x="270" y="250" width="60" height="30" fill="#111" stroke="#fff" stroke-width="2"/><rect x="220" y="280" width="160" height="10" rx="3" fill="#111" stroke="#fff" stroke-width="2"/>'
    for v, y0 in enumerate([60, 105, 150, 195]):
        x = x0 = 50 + v * 70
        while x < 540:
            d = rnd.choice([18, 18, 36, 9]); dy = rnd.randint(-14, 14)
            f = '#9a2f2a' if x < x0 + 140 else '#2c4f8f' if x < x0 + 210 else '#a0670f' if x >= 480 else '#3d6b45' if 330 <= x < 400 else '#26231e'
            s += f'<rect x="{x}" y="{y0+dy-5}" width="{min(d - 2, 558 - x)}" height="9" rx="2" fill="{f}"/>'; x += d
    s += '<path d="M300 30V230" stroke="#9a2f2a" stroke-width="2" stroke-dasharray="5 4"/>'
    return s + '</svg>'

# --- helpers in the Pyon manner ---
P = lambda area, cls, html: f'<div class="pn {cls}" style="grid-area:{area}">{html}</div>'
G = lambda tpl, html: f'<div class="grid" style="grid-template:{tpl}">{html}</div>'
def IMG(f, style): return f'<img src="img/{f}" style="{style}" alt="">'
def B(t, pos, cls='tl', sm=''): return f'<div class="bb {cls}" style="{pos}"><span>{t}{f"<small>{sm}</small>" if sm else ""}</span></div>'
def N(t, pos, cls=''): return f'<div class="nar {cls}" style="{pos}">{t}</div>'
def X(jp, en, pos, cls=''): return f'<div class="sfx {cls}" style="{pos}">{jp}{f"<i>{en}</i>" if en else ""}</div>'
def C(pose, w, pos, cls=''): return f'<svg class="cr {cls}" viewBox="0 0 {"440 260" if pose.startswith("both") else "240 240"}" style="width:{w}px;{pos}" aria-hidden="true"><use href="#pose-{pose}"/></svg>'
def Q(jp, en, pos, src='宮本武蔵『五輪書』'): return f'<div class="qt" style="{pos}"><div class="j">{jp}</div><div class="e">{en}</div><div class="s">{src}</div></div>'
def L(t, pos): return f'<div class="lesson" style="{pos}">{t}</div>'
MODEL = ' · Model: Exponent by One Cahd'   # credit on the pages that show the Exponent renders (1, 5, 6)
def PAGE(label, html, n, cls='col', credit=''): return f'<section class="page {cls}" data-label="{label}">{html}<div class="foot"><span>{CR}{credit}</span><b>{n}</b></div></section>'
cover_fit = 'inset:0;width:100%;height:100%;object-fit:cover'
pages = []

# Cover
pages.append(f'''<section class="page cover2" data-label="Cover">{IMG("hoshino-cover-colour.webp", "left:-20px;top:90px;width:680px")}
<div class="ttl">フーガの剣</div><div class="ettl">THE FUGUE BLADE</div>
<div class="vol">第<b>1</b>話 · Chapter 1 · The Subject 主題</div>
<div class="qt cv" style="right:16px;bottom:186px;width:240px"><div class="j">物ごとにつき、拍子ハ有ものなれども</div><div class="e">In all things there is rhythm.</div><div class="s">宮本武蔵『五輪書』地之巻 · Miyamoto Musashi, <i>The Book of Five Rings</i></div></div><div class="obi"><div class="a">一つの主題、四つの声、一振りの剣。</div><div class="b">One subject, four voices, one sword. Hikari Noor Hoshino dances a fugue.</div><div class="b" style="color:#ffc93c;font-size:12px;line-height:1.35;margin-top:5px;max-width:none">星野ヌール · CCN AIシステムプログラミング研究所<br>Hikari Noor Hoshino · CCN AI System Programming Laboratory</div><div class="lic">{CR}</div></div></section>''')

# Page 1: the sample page
pages.append(PAGE('Ch. 1 · 1', G("'b a' 1.3fr 'c c' 150px 'e d' 1.2fr/1fr 1.2fr",
  P('a', 'blk', IMG('hoshino-samurai-colour.webp', 'left:-38px;top:-6px;width:400px') + N('AI System Programming Laboratory.<br>03:00 am<br><b>研究所 · 午前三時</b>', 'right:8px;top:8px;width:150px;font-size:12.5px', 'inv') + '<div class="tag2" style="left:8px;bottom:10px">星野ヌール · HIKARI NOOR HOSHINO<br><span style="font-size:9px;letter-spacing:.06em;font-weight:500">CCN AIシステムプログラミング研究所</span></div>') +
  P('b', '', IMG('hoshino-eyes-colour.webp', 'left:-150px;top:0;width:470px;height:100%;object-fit:cover;object-position:60% 50%') + B('Four bars. One subject.<br>And every voice must answer it.', 'left:6px;bottom:34px;width:178px;padding:14px 16px;font-size:15px', 'tr', '主題は四小節。')) +
  P('c', '', N('The subject 主題 · alto · D minor', 'right:8px;top:6px;font-size:12.5px') + staff(SUBJECT) + X('ボォォン', 'the organ', 'left:10px;top:4px;transform:rotate(-5deg)', 's')) +
  P('d', 'speed', IMG('hoshino-kiri-colour.png', 'left:-30px;top:6px;width:330px') + X('ザンッ', '', 'right:14px;top:30px', 'l v') + X('', 'ZAN!', 'right:12px;top:6px', 's') + N('<b>Kiri-oroshi 切り下ろし</b>: the downward cut, on the first note.', 'left:8px;bottom:8px;right:8px;font-size:12.5px')) +
  P('e', 'dots gr', C('mochi-surprise', 150, 'left:-12px;bottom:-6px') + C('onigiri-think', 130, 'right:-8px;bottom:-6px', 'flipx') + B('Nya! She cuts on the beat!', 'left:4px;top:8px;width:150px;padding:10px 12px;font-size:14px', 'tl', '拍で斬った！') + B('Only the strong beats. Watch for the leaps.', 'right:4px;top:118px;width:138px;padding:10px 12px;font-size:13px', 'tr'))
), '— 1 —', credit=MODEL))

# Page 2: the bow
pages.append(PAGE('Ch. 1 · 2 The bow', G("'a a' 200px 'c b' 1fr 'c d' 170px/1fr 1.1fr",
  P('a', 'blk', composer_screen() + N('The Fugue Composer · four voices<br><b>フーガ作曲機 · 四声</b>', 'right:8px;top:8px;font-size:12.5px', 'inv') + X('ピッ', 'beep', 'left:14px;top:10px', 's')) +
  P('b', '', IMG('pose-2.1-rei-colour.webp', 'left:50%;top:-10px;height:112%;transform:translateX(-50%)') + N('<b>Rei 礼</b>: first, the bow.', 'right:6px;bottom:8px;font-size:13px')) +
  P('c', 'dots', IMG('pose-2.2-tsuka-ni-te-colour.webp', cover_fit + ';object-position:40% 20%') + B('The alto begins. I begin with it.', 'left:6px;bottom:20px;width:160px;padding:12px;font-size:14px', 'tu', 'アルトが始まる。')) +
  P('d', 'tn2', C('mochi-surprise', 130, 'left:50%;bottom:-14px;transform:translateX(-50%)') + X('ピクッ', 'twitch', 'right:10px;top:8px', '') + N('Behind the desk…', 'left:6px;top:8px;font-size:12px'))
), '— 2 —'))

# Page 3: the drawing cut
pages.append(PAGE('Ch. 1 · 3 Nukitsuke', G("'a b' 1.2fr 'a c' 1fr 'd d' 150px/1.35fr 1fr",
  P('a', 'spd', IMG('hoshino-cover-colour.webp', 'left:-60px;top:0;height:100%') + X('シャッ', 'shaa', 'right:8px;bottom:70px', 'xl v') + N('<b>Nukitsuke 抜き付け</b>: the drawing cut.', 'left:8px;bottom:8px;width:200px;font-size:13px')) +
  P('b', 'tn', C('onigiri-sing', 150, 'left:50%;bottom:-8px;transform:translateX(-50%)') + B('And the soprano answers, a fifth higher.', 'left:6px;top:8px;width:170px;padding:10px;font-size:13px', 'tl', 'ソプラノが答える。')) +
  P('c', 'focus', structure(11, 7, spread=.7, pad='46px') + X('ニョキッ', 'sprout', 'left:8px;top:6px', '') + N('Where her foot lands, something grows.', 'right:6px;bottom:8px;width:150px;font-size:12px')) +
  P('d', '', N('The answer 答唱 · soprano · A minor', 'right:8px;top:6px;font-size:12.5px') + staff(ANSWER, flat=False) + X('ボォン', '', 'left:10px;top:4px;transform:rotate(-5deg)', 's'))
), '— 3 —'))

# Page 4: the structure grows
pages.append(PAGE('Ch. 1 · 4 Growth', G("'a a' 1.15fr 'c b' 1fr 'd b' 1fr/1fr 1fr",
  P('a', 'night', structure(5, 14, 600, 330, spread=1.4, glow=True) + N('One branch for each voice.<br><b>声ごとに枝が一本。</b>', 'right:8px;top:8px;font-size:12.5px', 'inv') + X('グン グン', 'grow, grow', 'left:10px;top:10px', 's')) +
  P('b', '', IMG('pose-2.4-jodan-colour.webp', 'left:50%;top:-8px;height:108%;transform:translateX(-50%)') + B('Each voice grows its own branch.', 'left:6px;bottom:24px;width:150px;padding:10px;font-size:13.5px', 'tr', '<b>Jōdan 上段</b>')) +
  P('c', 'tn', C('onigiri-think', 170, 'right:0;bottom:-6px', 'flipx') + B('Every note is a sphere. The long notes are the big ones.', 'left:6px;top:8px;width:150px;padding:10px;font-size:12.5px', 'tr')) +
  P('d', 'spdv', structure(8, 6, 300, 260, spread=.6) + C('mochi-jump', 120, 'left:30px;top:6px') + B('Nya! It’s a staircase!', 'right:6px;top:10px;width:118px;padding:8px;font-size:13px', 'tl'))
), '— 4 —'))

# Page 5: mischief
pages.append(PAGE('Ch. 1 · 5 Mischief', G("'b a' 1fr 'c c' 150px 'e d' 1.1fr/1fr 1.1fr",
  P('a', '', structure(8, 6, 300, 260, spread=.6) + C('mochi-run', 120, 'left:20px;top:30px') + '<svg viewBox="0 0 60 60" style="right:30px;bottom:30px;width:44px"><circle cx="30" cy="30" r="22" fill="url(#dot)" stroke="#111" stroke-width="3"/></svg>' + X('コロコロ', 'roll, roll', 'right:14px;top:10px', 's')) +
  P('b', 'tn2', C('onigiri-surprise', 140, 'left:50%;bottom:-10px;transform:translateX(-50%)') + B('Mochi, no!', 'left:6px;top:8px;width:110px;padding:8px;font-size:14px', 'tr')) +
  P('c', '', N('A wrong note: a C♯ where a D should be.', 'right:8px;top:6px;font-size:12.5px') + staff(WRONG, crooked=3) + X('ブッ', 'bwomp', 'left:12px;top:6px;transform:rotate(-8deg)', 's')) +
  P('d', 'spd', IMG('hoshino-kesa-colour.png', 'left:-30px;top:118px;width:300px') + B('Mochi. That one was not in the score.', 'right:6px;top:8px;width:160px;padding:10px;font-size:13px', 'tl', '楽譜にない音です。') + Q('役に立ぬ事をせざる事', 'Do nothing that is of no use.', 'right:6px;bottom:8px;width:170px')) +
  P('e', 'dots gr', C('mochi-heart', 170, 'left:50%;bottom:-10px;transform:translateX(-50%)') + B('It sounded lonely…', 'left:8px;top:10px;width:140px;padding:8px;font-size:14px', 'tr', 'さみしそうだったの…'))
), '— 5 —', credit=MODEL))

# Page 6: stretto
pages.append(PAGE('Ch. 1 · 6 Stretto', G("'a a' 1.15fr 'c b' 1fr/1.1fr 1fr",
  P('a', 'flash', IMG('hoshino-spin-colour.png', 'left:50%;top:44px;height:88%;transform:translateX(-50%)') + X('ヒュンヒュン', 'whoosh whoosh', 'left:10px;top:10px;transform:rotate(-6deg)', 'l') + N('<b>Stretto</b>: the voices crowd in, one on top of another.<br><b>ストレット</b>', 'right:8px;bottom:8px;width:230px;font-size:12.5px')) +
  P('b', 'blk', IMG('pose-2.6-zanshin-colour.webp', cover_fit + ';object-position:50% 30%') + Q('観の目つよく、見の目よわく', 'See into things strongly; merely look at them lightly.', 'left:6px;bottom:8px;width:190px')) +
  P('c', 'night', structure(5, 18, spread=1.2, glow=True) + X('キラキラ', 'glitter', 'left:8px;top:8px', 's'))
), '— 6 —', credit=MODEL))

# Page 7: the cadence
pages.append(PAGE('Ch. 1 · 7 Cadence', G("'b a' 1.2fr 'd c' 1fr/1fr 1fr",
  P('a', 'speed', IMG('pose-2.5-kiri-oroshi-colour.webp', 'left:50%;top:0;height:100%;transform:translateX(-50%)') + X('ザンッ', 'ZAN!', 'right:8px;top:8px', 'l') + N('The last chord.', 'left:6px;bottom:8px;font-size:12.5px')) +
  P('b', '', IMG('pose-2.7-chiburi-colour.webp', 'left:50%;top:-6px;height:106%;transform:translateX(-52%)') + X('ピッ', 'flick', 'right:8px;top:30px', 's') + N('<b>Chiburi 血振り</b>', 'left:6px;bottom:8px;font-size:12.5px')) +
  P('c', '', IMG('pose-2.8-noto-colour.webp', cover_fit + ';object-position:50% 40%') + N('<b>Nōtō 納刀</b>: the music ends when the blade is home.', 'left:6px;bottom:8px;right:6px;font-size:12px')) +
  P('d', 'night', structure(5, 18, spread=1.2, glow=True) + X('シーン', 'silence', 'left:10px;top:10px', 's') + Q('空なる事におゐても、拍子ハあり', 'Even in emptiness there is rhythm.', 'right:6px;bottom:8px;width:180px'))
), '— 7 —'))

# Page 8: the lesson
pages.append(PAGE('Ch. 1 · 8 The lesson', G("'a b' 1.4fr 'a c' 1fr 'l l' 110px/1.15fr 1fr",
  P('a', '', IMG('pose-2.10-with-creatures-colour.webp', 'left:50%;top:-10px;height:106%;transform:translateX(-50%)') + C('mochi-wave', 120, 'right:0;bottom:6px') + C('onigiri-wave', 110, 'right:100px;bottom:6px', 'flipx')) +
  P('b', 'tn', B('A fugue is one idea, answered by every voice.<br>Tomorrow, you two write the subject.', 'left:8px;top:16px;right:8px;padding:22px 18px;font-size:14px', 'tr', '明日は君たちが主題を書く番。') + Q('千日の稽古を鍛とし、万日の稽古を錬とす', 'A thousand days of practice to forge; ten thousand days to refine.', 'left:10px;right:10px;bottom:10px')) +
  P('c', 'focus', C('both-hop', 250, 'left:50%;bottom:-6px;transform:translateX(-50%)') + X('にゃっ！', 'nya!', 'right:10px;top:8px', 'l')) +
  P('l', 'bare', L('<b>Notes on the form, 1.</b> A fugue begins with a <b>subject</b> in one voice. Another voice gives the <b>answer</b>, a fifth higher. When the voices crowd in together it is a <b>stretto</b>, and the ending is a <b>cadence</b>. <i>Next: Chapter 2 · The Answer 答唱.</i>', 'inset:0'))
), '— 8 —'))

# the back cover (Dara, 7 December 2026, 03:51: "you forgot the last page when the flipbook turns the last page")
pages.append('''<section class="page cover2" data-label="Back cover" style="background:radial-gradient(circle at 320px 360px,#d7261e 0 130px,transparent 132px),repeating-conic-gradient(from 0deg at 320px 360px,#d7261e 0 6.5deg,#fff4e0 6.5deg 15deg)"><div class="ettl" style="font-size:30px">NEXT: CHAPTER 2</div><div class="vol" style="top:72px">第2話 · The Answer 答唱</div><div class="ttl" style="font-size:96px;top:30px">つづく</div><svg class="cr " viewBox="0 0 440 260" style="position:absolute;width:360px;left:50%;top:250px;transform:translateX(-50%);z-index:4" aria-hidden="true"><use href="#pose-both-friends"/></svg><div class="qt cv" style="position:absolute;left:22px;right:22px;top:540px;z-index:5;padding:12px 16px"><div class="e" style="font-size:14px;line-height:1.45">At three in the morning, a four-bar subject in D minor becomes a sword kata. Hoshino cuts on the strong beats, and Mochi and Onigiri learn what a fugue is: one idea, answered by every voice. Tomorrow, the two cats write a subject of their own.</div><div class="j" style="margin-top:6px">午前三時、ニ短調の四小節の主題が剣の型になる。明日は猫たちが主題を書く番。</div></div><div class="obi"><div class="a">次回、第2話「答唱」。</div><div class="b">Chapter 2 · The Answer: Mochi and Onigiri write the subject, and the voices answer.</div><div class="b" style="color:#ffc93c;font-size:12px;line-height:1.35;margin-top:5px;max-width:none">星野ヌール · CCN AIシステムプログラミング研究所<br>Hikari Noor Hoshino · CCN AI System Programming Laboratory</div><div class="lic">© Computational Classnotes · CC BY-NC-SA 4.0</div></div></section>''')

extra = '''html,body{overflow:visible;height:auto;background:#1a1a1a}
#book{display:flex;flex-direction:column;align-items:center;gap:28px;padding:20px 0}
#book .page{position:relative;inset:auto;width:640px;height:960px;transform:none}
.page.bw{background:#fdfcf8}.bw .grid>.pn{background:#fff}.bw .grid>.pn.blk{background:#111}.bw .grid>.pn.night{background:#111}
.bw .nar{background:#fff}.bw .nar.inv{background:#111}.bw .sfx{color:#fff}.bw .grid>.pn.focus{background:#fff}
.pn img{position:absolute;display:block}.pn svg{position:absolute}
.gr .cr,.bw .cr{filter:grayscale(1) contrast(1.15)}
.speed::before{content:'';position:absolute;inset:0;z-index:0;background:repeating-conic-gradient(from 0deg at 62% 40%,#111 0 1.1deg,transparent 1.1deg 4.5deg);-webkit-mask-image:radial-gradient(ellipse at 62% 40%,transparent 30%,#000 75%);mask-image:radial-gradient(ellipse at 62% 40%,transparent 30%,#000 75%)}
.dots::before{content:'';position:absolute;inset:0;z-index:0;background:radial-gradient(circle,rgba(0,0,0,.28) 1.3px,transparent 1.6px) 0 0/6px 6px}
.focus::before{z-index:1}.spd::before,.spdv::before,.flash::before{z-index:1;background-color:transparent}
.bw .spd::before{background:repeating-linear-gradient(0deg,rgba(0,0,0,.55) 0 1.5px,transparent 1.2px 9px);-webkit-mask-image:linear-gradient(90deg,#000,transparent 35%,transparent 65%,#000);mask-image:linear-gradient(90deg,#000,transparent 35%,transparent 65%,#000)}
.bw .spdv::before{background:repeating-linear-gradient(90deg,rgba(0,0,0,.4) 0 1.5px,transparent 1.2px 10px);-webkit-mask-image:linear-gradient(#000,transparent 70%);mask-image:linear-gradient(#000,transparent 70%)}
.bw .flash::before{background:repeating-conic-gradient(from 3deg at 50% 45%,rgba(0,0,0,.5) 0 1.4deg,transparent 1.4deg 6deg);-webkit-mask-image:radial-gradient(ellipse at 50% 45%,transparent 35%,#000 80%);mask-image:radial-gradient(ellipse at 50% 45%,transparent 35%,#000 80%)}
.bw .focus::before{background:repeating-conic-gradient(from 0deg at 50% 52%,rgba(0,0,0,.45) 0 1.2deg,transparent 1.2deg 6.5deg)}
.tag2{background:#111;color:#fff;font:700 10.5px var(--jp);letter-spacing:.14em;padding:2px 6px;z-index:9;position:absolute}
.cover2{background:radial-gradient(circle at 340px 250px,#d7261e 0 116px,transparent 118px),repeating-conic-gradient(from 0deg at 340px 250px,#d7261e 0 6.5deg,#fff4e0 6.5deg 15deg);padding:0;overflow:hidden}
.cover2>img{position:absolute}
.cover2 .ttl{position:absolute;right:18px;top:20px;writing-mode:vertical-rl;font:900 78px/1 var(--jpm);color:#111;-webkit-text-stroke:2px #fff;paint-order:stroke;text-shadow:0 0 6px #fff;letter-spacing:.06em;z-index:5}
.cover2 .ettl{position:absolute;left:22px;top:22px;font:900 40px/1 var(--en);letter-spacing:.06em;color:#111;background:#fff;padding:4px 10px;border:4px solid #111;z-index:5}
.cover2 .vol{position:absolute;left:22px;top:84px;font:700 15px var(--jp);background:#111;color:#fff;padding:4px 10px;z-index:5}
.cover2 .obi{position:absolute;left:0;right:0;bottom:0;height:170px;background:#111;color:#fff;padding:18px 22px;z-index:6}
.cover2 .obi .a{font:900 24px var(--jpm);letter-spacing:.06em}.cover2 .obi .b{font:700 14px/1.4 var(--en);margin-top:8px;color:#ddd}.cover2 .obi .lic{position:absolute;bottom:10px;left:22px;font:700 11px var(--jp);color:#aaa}
.night .cr{filter:grayscale(1)}
.qt{position:absolute;z-index:9;color:#111;background:#fff;border:2px solid #111;box-shadow:3px 3px 0 #111;padding:6px 9px}
.qt .j{font:900 14px/1.4 var(--jpm);letter-spacing:.04em}.qt .e{font:italic 700 12px/1.3 Georgia,serif;margin-top:2px}.qt .s{font:700 9.5px var(--jp);color:#555;margin-top:3px;text-align:right}
.qt.cv{background:rgba(255,255,255,.9)}
.lesson::before{content:'覚\\A書';white-space:pre;writing-mode:horizontal-tb;line-height:1.25;padding:6px 3px}
.page.col{background:#fff8e7}.col .grid>.pn{background:#5ec8ef}.col .grid>.pn:nth-child(5n+2){background:#ffc93c}.col .grid>.pn:nth-child(5n+3){background:#ff8fb1}.col .grid>.pn:nth-child(5n+4){background:#9fa8ff}.col .grid>.pn:nth-child(5n+5){background:#6fd49a}.col .grid>.pn.blk{background:#c0392b}.col .grid>.pn.night,.col .night{background:linear-gradient(#0f2350,#5b2a6e)}.col .grid>.pn.focus{background:#ffd23f}.col .grid>.pn.bare{background:transparent}.col .cr,.col .night .cr,.col .gr .cr{filter:none}.col .lesson{background:#fff3c4}
'''
html = f'''<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>フーガの剣 The Fugue Blade · Chapter 1 · Computational Classnotes</title><style>{css}{extra}</style></head><body>{poses}{DEFS}
<div id="book">{"".join(pages)}</div></body></html>'''
(BK / 'chapter-1.html').write_text(html)
print(len(pages), 'pages')
