"""Paint the cover and logo with Google's Nano Banana Pro (Gemini 3 Pro Image).

    set GEMINI_API_KEY=...        # never stored in the repo
    python tools/art.py           # paints whatever is missing (about 0.13 to 0.24 USD per image)

Originals are cached in .art_cache/ (git-ignored); delete one to repaint it. Needs: pip install pillow
Output: docs/cover.jpg, docs/logo.png, docs/logo-256.png (also the Steam Workshop thumbnail)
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
DOCS = REPO / 'docs'
MODEL = 'gemini-3-pro-image-preview'

ART = {
    'cover': ('16:9', '2K', """Wide cinematic digital painting for a historical strategy game mod about the Imperial Roman
legions, first century AD. A disciplined line of legionaries in segmented plate armour (lorica segmentata), with curved
red rectangular scuta and Imperial Gallic helmets, advances towards the viewer out of cold morning mist. At the centre
an aquilifer raises a golden legionary eagle standard. One soldier wears a segmented arm guard (manica). Low raking
sunlight from the left picks out steel and gold; deep crimson, iron grey and pale fog palette. Painterly, weighty,
historically accurate equipment, no fantasy armour. Keep the left third calmer, mostly mist and distant standards.
No blood. No text, letters, numbers, logos, watermark, border or frame anywhere."""),
    'logo': ('1:1', '1K', """Emblem for a historical strategy game mod about Imperial Roman legions. A single bold golden
Roman legionary eagle (aquila), wings raised, gripping a thunderbolt, set on a curved crimson rectangular scutum shield
seen from the front, with a simple iron rim. Embossed metal relief, strong clean silhouette that still reads at 64
pixels, centred, filling most of the frame, plain very dark iron-grey background. No text, letters, numbers,
watermark, or modern or 20th century symbols."""),
}


def paint(name):
    ratio, size, text = ART[name]
    path = CACHE / f'{name}.png'
    if path.exists():
        return path
    key = os.environ.get('GEMINI_API_KEY')
    if not key:
        raise SystemExit('set GEMINI_API_KEY first')
    body = json.dumps({'contents': [{'role': 'user', 'parts': [{'text': text}]}],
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
    DOCS.mkdir(exist_ok=True)
    with ThreadPoolExecutor(2) as ex:
        cover, logo = ex.map(paint, ('cover', 'logo'))
    img = Image.open(cover)
    img.resize((1920, round(img.height * 1920 / img.width)), Image.LANCZOS).save(DOCS / 'cover.jpg', quality=86)
    img = Image.open(logo)
    img.resize((512, 512), Image.LANCZOS).save(DOCS / 'logo.png', optimize=True)
    img.resize((256, 256), Image.LANCZOS).save(DOCS / 'logo-256.png', optimize=True)


if __name__ == '__main__':
    main()
