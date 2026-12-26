"""Paint the cover, logo, unit portraits and formation scene with Google's Nano Banana Pro (Gemini 3 Pro Image).

    set GEMINI_API_KEY=...        # never stored in the repo
    python tools/art.py           # paints whatever is missing: nine images, about 0.13 USD each

Originals are cached in .art_cache/ (git-ignored); delete one to repaint it. Needs: pip install pillow
Output: docs/art/*.jpg, docs/art/logo.png, docs/art/logo-256.png (also the Steam Workshop thumbnail).
The cover is painted first and sent along with the other scenes, so they share its light and palette.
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
    'cover': ('16:9', '2K', """Wide establishing shot. A disciplined line of legionaries with curved red rectangular scuta and
Imperial Gallic helmets advances out of cold morning mist. Right of centre an aquilifer raises a golden legionary eagle
standard. Keep the left third dark and calm, mostly mist and distant standards, because a title goes there.""" + STYLE),
    'legionaria': ('3:4', '1K', """Portrait of a line legionary mid-throw with a pilum, a second pilum held behind his
scutum, comrades in ranks behind him.""" + STYLE),
    'evocata': ('3:4', '1K', """Portrait of grizzled veteran legionaries locked in a tight shield wall, scuta overlapping,
one scarred older face watching over the rim. Immovable, defensive.""" + STYLE),
    'aquilae': ('3:4', '1K', """Portrait of the aquilifer of the First Cohort in an animal pelt over his helmet, raising the
golden eagle standard, with a deep mass of soldiers around him.""" + STYLE),
    'praetorii': ('3:4', '1K', """Portrait of a Praetorian guardsman stepping forward with drawn gladius, crested Attic style
helmet, fine armour, large shield. Few men, lethal, poised.""" + STYLE),
    'clibanariorum': ('3:4', '1K', """Portrait of an extremely heavily armoured legionary: lorica segmentata, segmented arm
guard (manica) on the sword arm, reinforced helmet with cross braces, greaves. A wall of steel.""" + STYLE),
    'germanica': ('3:4', '1K', """Portrait of a veteran of the German wars charging through a dark wet forest edge, wearing
mail (lorica hamata), gladius drawn, shield forward, cloak flying.""" + STYLE),
    'formation': ('21:9', '2K', """High wide view of a full Roman legion deployed in three ordered lines on a misty plain,
cohorts as distinct blocks, eagle standard at the rear centre.""" + STYLE),
    'logo': ('1:1', '1K', """Emblem for a historical strategy game mod about Imperial Roman legions. A single bold golden
Roman legionary eagle (aquila), wings raised, gripping a thunderbolt, set on a curved crimson rectangular scutum shield
seen from the front, with a simple iron rim. Embossed metal relief, strong clean silhouette that still reads at 64
pixels, centred, filling most of the frame, plain very dark iron-grey background. No text, letters, numbers,
watermark, or modern or 20th century symbols."""),
}


def paint(name, ref=None):
    ratio, size, text = ART[name]
    path = CACHE / f'{name}.png'
    if path.exists():
        return path
    key = os.environ.get('GEMINI_API_KEY')
    if not key:
        raise SystemExit('set GEMINI_API_KEY first')
    parts = [{'text': text}]
    if ref:
        parts[0]['text'] += ' Match the light, palette and brushwork of the attached painting, not its composition.'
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
    cover = paint('cover')
    with ThreadPoolExecutor(3) as ex:
        jobs = {n: ex.submit(paint, n, None if n == 'logo' else cover) for n in ART if n != 'cover'}
    paths = {'cover': cover, **{n: j.result() for n, j in jobs.items()}}
    for name, path in paths.items():
        img = Image.open(path)
        if name == 'logo':
            img.resize((512, 512), Image.LANCZOS).save(DOCS / 'logo.png', optimize=True)
            img.resize((256, 256), Image.LANCZOS).save(DOCS / 'logo-256.png', optimize=True)
            continue
        width = min(img.width, 1920)
        img.resize((width, round(img.height * width / img.width)), Image.LANCZOS).save(DOCS / f'{name}.jpg', quality=84)


if __name__ == '__main__':
    main()
