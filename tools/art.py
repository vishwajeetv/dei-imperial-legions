"""Paint the cover, logo, unit portraits and formation scene with Google's Nano Banana Pro (Gemini 3 Pro Image).

    set GEMINI_API_KEY=...        # never stored in the repo
    python tools/art.py           # paints whatever is missing: nine images, about 0.13 USD each

Originals are cached in .art_cache/ (git-ignored); delete one to repaint it. Needs: pip install pillow
Output: docs/art/*.jpg, docs/art/logo.png, docs/art/logo-256.png (also the Steam Workshop thumbnail).
The first portrait sets the light and palette for the others. The cover is painted last from all six portraits, so it
shows exactly the six units of this mod.
"""
import base64
import io
import json
import os
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parent.parent
CACHE = REPO / '.art_cache'
DOCS = REPO / 'docs' / 'art'
MODEL = 'gemini-3-pro-image-preview'

STYLE = """ Digital painting for a historical strategy game mod about first century AD Imperial Rome. Painterly,
weighty, cinematic. Low raking sunlight from the left on steel and brass; deep crimson, iron grey and pale fog. Unless
said otherwise, soldiers wear lorica segmentata. Historically accurate equipment, no fantasy armour, no blood, fictional
faces. No text, letters, numbers, logos, watermark, border or frame anywhere."""

ART = {
    'cover': ('16:9', '2K', """Heroic group key art of exactly six Roman soldiers and nobody else, one for each attached
portrait, keeping each one's face, armour, headgear and equipment recognisable. They stand shoulder to shoulder in a
shallow wedge, full figures, facing the viewer, each clearly different from the next:
1. the line legionary, holding two pila;
2. the scarred old veteran, braced behind his scutum;
3. the eagle bearer in his animal pelt, at the centre and slightly raised, holding the golden eagle standard high;
4. the Praetorian guardsman with crested helmet and drawn gladius;
5. the heavily armoured legionary with segmented arm guard, the bulkiest of the six;
6. the veteran of the German wars in mail and cloak, leaning forward, ready to charge.
Setting: the city of Rome at the height of the Empire, early morning. Marble temples with columns, a triumphal arch and
crimson banners rise behind them in golden haze, over broad paved steps. No crowd and no other soldiers. Place the group
in the right two thirds. Keep the left third dark and calm, shadowed architecture only, because a title goes there.
""" + STYLE),
    'legionaria': ('3:4', '1K', """Portrait of a line legionary mid-throw with a pilum, a second pilum held behind his
scutum, comrades in ranks behind him.""" + STYLE),
    'evocata': ('3:4', '1K', """Portrait of grizzled veteran legionaries locked in a tight shield wall, scuta overlapping,
one scarred older face watching over the rim. Immovable, defensive.""" + STYLE),
    'aquilae': ('3:4', '1K', """Portrait of the aquilifer of the First Cohort in a lion pelt over his helmet. Both hands grip
one single pole topped by one golden eagle, the only eagle in the picture. A deep dense mass of soldiers with shields
packs in around him.""" + STYLE),
    'praetorii': ('3:4', '1K', """Portrait of a Praetorian guardsman stepping forward with drawn gladius, crested Attic style
helmet, fine armour, large shield. Few men, lethal, poised.""" + STYLE),
    'clibanariorum': ('3:4', '1K', """Portrait of the most heavily armoured legionary in the army, massive and bulky, filling
the frame from the knees up. His whole sword arm, from shoulder to wrist, is covered by a manica: many narrow overlapping
horizontal steel bands, like an armadillo, with no bare skin on that arm. Lorica segmentata, thick helmet with crossed
iron reinforcing bars over the skull, steel greaves, big scutum held in front. No cloak. A wall of steel.""" + STYLE),
    'germanica': ('3:4', '1K', """Portrait of a veteran of the German wars charging through a dark wet forest edge, wearing
mail (lorica hamata), gladius drawn, shield forward, cloak flying.""" + STYLE),
    'formation': ('21:9', '2K', """High wide view of a full Roman legion deployed in three ordered lines on a misty plain,
cohorts as distinct blocks, eagle standard at the rear centre.""" + STYLE),
    'logo': ('1:1', '1K', """Emblem for a serious historical strategy game mod about the legions of Imperial Rome: a historically
accurate first century AD legionary scutum, like the Dura-Europos shield and Trajan's Column. A TALL upright rectangle, height
about 1.7 times its visible width, strongly curved from side to side like a section of a barrel, narrow riveted brass edge
binding, deep crimson face. Exactly in the centre a domed iron boss on a square riveted plate. Above the boss a golden eagle
with spread wings inside a golden laurel wreath, whole and untouched. Around and below the boss golden Roman wings and
thunderbolts, mirrored left and right. Embossed gold relief, monumental and austere, lit from the upper left, readable at 64
pixels, the shield filling the image height, plain very dark iron-grey background, nothing else in the picture. No coins,
spears, glow, text, letters, numbers, watermark, or modern or 20th century symbols."""),
}
UNITS = ('legionaria', 'evocata', 'aquilae', 'praetorii', 'clibanariorum', 'germanica')


def paint(name, refs=()):
    ratio, size, text = ART[name]
    path = CACHE / f'{name}.png'
    if path.exists():
        return path
    key = os.environ.get('GEMINI_API_KEY')
    if not key:
        raise SystemExit('set GEMINI_API_KEY first')
    parts = [{'text': text}]
    if len(refs) == 1:
        parts[0]['text'] += ' Match the light, palette and brushwork of the attached painting, not its composition.'
    for ref in refs:
        parts.append({'inline_data': {'mime_type': 'image/png', 'data': base64.b64encode(ref.read_bytes()).decode()}})
    body = json.dumps({'contents': [{'role': 'user', 'parts': parts}],
                       'generationConfig': {'responseModalities': ['IMAGE'],
                                            'imageConfig': {'aspectRatio': ratio, 'imageSize': size}}}).encode()
    url = f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent'
    for attempt in range(3):
        req = urllib.request.Request(url, body, {'Content-Type': 'application/json', 'x-goog-api-key': key})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                data = json.loads(r.read())
            break
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 503) or attempt == 2:
                raise SystemExit(f'{name}: {e.code} {e.read().decode(errors="replace")[:300]}')
            time.sleep(10 * (attempt + 1))
    for cand in data.get('candidates', []):
        for part in cand.get('content', {}).get('parts', []):
            if 'inlineData' in part:
                Image.open(io.BytesIO(base64.b64decode(part['inlineData']['data']))).convert('RGB').save(path)
                return path
    raise SystemExit(f'{name}: no image returned')


def main():
    CACHE.mkdir(exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)
    first = paint('legionaria')
    with ThreadPoolExecutor(3) as ex:
        jobs = {n: ex.submit(paint, n, () if n == 'logo' else (first,)) for n in ART if n not in ('cover', 'legionaria')}
    paths = {'legionaria': first, **{n: j.result() for n, j in jobs.items()}}
    paths['cover'] = paint('cover', [paths[n] for n in UNITS])
    for name, path in paths.items():
        img = Image.open(path)
        if name == 'logo':
            img.resize((512, 512), Image.LANCZOS).save(DOCS / 'logo.png', optimize=True)
            img.resize((256, 256), Image.LANCZOS).save(DOCS / 'logo-256.png', optimize=True)
            w = img.width  # the shield alone, for the page header
            img.crop((round(w * .22), round(w * .035), round(w * .79), round(w * .965))).resize((157, 256), Image.LANCZOS).save(DOCS / 'logo-shield.png', optimize=True)
            continue
        width = min(img.width, 1920)
        img.resize((width, round(img.height * width / img.width)), Image.LANCZOS).save(DOCS / f'{name}.jpg', quality=84)


if __name__ == '__main__':
    main()
