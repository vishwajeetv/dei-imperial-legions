"""Create or update the Steam Workshop item, through the Steam client you are signed in to (no password needed).

usage: python steam_publish.py STEAM_API64_DLL PACK [--note "change note"] [--text] [--gallery]

A new item is created Hidden; make it public yourself on its Workshop page. The item's id is saved in
tools/steam_item_id.txt, and later runs update that item (pack, thumbnail) without touching its visibility,
title or description, unless you add --text. --gallery adds the cover and unit portraits as screenshots (run it once).
"""
import argparse
import ctypes as C
import os
import shutil
import tempfile
import time
from pathlib import Path

APP = 214950  # Total War: ROME II
DEI_PARTS = (362473569, 1405475000, 1405479496)
TITLE = 'DeI Imperial Roman Legions (Unofficial Submod)'
TAGS = ('mod', 'Units')
HIDDEN = 2
REPO = Path(__file__).resolve().parent.parent
ID_FILE = REPO / 'tools' / 'steam_item_id.txt'
ART = REPO / 'docs' / 'art'


class Created(C.Structure):
    ID = 3403
    _fields_ = [('result', C.c_int32), ('item', C.c_uint64), ('legal', C.c_bool)]


class Submitted(C.Structure):
    ID = 3404
    _fields_ = [('result', C.c_int32), ('legal', C.c_bool), ('item', C.c_uint64)]


class Dependency(C.Structure):
    ID = 3412
    _fields_ = [('result', C.c_int32), ('item', C.c_uint64), ('child', C.c_uint64)]


class Strings(C.Structure):
    _fields_ = [('items', C.POINTER(C.c_char_p)), ('count', C.c_int32)]


class Steam:
    def __init__(self, dll):
        os.environ['SteamAppId'] = os.environ['SteamGameId'] = str(APP)
        self.lib = C.CDLL(str(dll))
        if not self.fn('SteamAPI_InitSafe', C.c_bool)():
            raise SystemExit('Steam did not accept the connection: is Steam running and signed in?')
        self.ugc = self.fn('SteamAPI_SteamUGC_v017', C.c_void_p)()
        self.utils = self.fn('SteamAPI_SteamUtils_v010', C.c_void_p)()
        user = self.fn('SteamAPI_SteamUser_v023', C.c_void_p)()
        if not self.fn('SteamAPI_ISteamUser_BLoggedOn', C.c_bool, C.c_void_p)(user):
            raise SystemExit('Steam is offline')
        if self.fn('SteamAPI_ISteamUtils_GetAppID', C.c_uint32, C.c_void_p)(self.utils) != APP:
            raise SystemExit('wrong app id')

    def fn(self, name, res, *args):
        f = getattr(self.lib, name)
        f.restype, f.argtypes = res, args
        return f

    def wait(self, call, kind, seconds=120):
        done = self.fn('SteamAPI_ISteamUtils_IsAPICallCompleted', C.c_bool, C.c_void_p, C.c_uint64, C.POINTER(C.c_bool))
        get = self.fn('SteamAPI_ISteamUtils_GetAPICallResult', C.c_bool, C.c_void_p, C.c_uint64, C.c_void_p, C.c_int,
                      C.c_int, C.POINTER(C.c_bool))
        failed, out, end = C.c_bool(), kind(), time.time() + seconds
        while not done(self.utils, call, C.byref(failed)):
            if time.time() > end:
                raise SystemExit(f'{kind.__name__}: no answer from Steam in {seconds}s')
            self.fn('SteamAPI_RunCallbacks', None)()
            time.sleep(0.1)
        if not get(self.utils, call, C.byref(out), C.sizeof(out), kind.ID, C.byref(failed)) or failed:
            raise SystemExit(f'{kind.__name__}: Steam reported a call failure')
        if out.result != 1:
            raise SystemExit(f'{kind.__name__}: Steam error code {out.result} (EResult)')
        return out

    def create(self):
        f = self.fn('SteamAPI_ISteamUGC_CreateItem', C.c_uint64, C.c_void_p, C.c_uint32, C.c_int)
        return self.wait(f(self.ugc, APP, 0), Created)

    def start(self, item):
        return self.fn('SteamAPI_ISteamUGC_StartItemUpdate', C.c_uint64, C.c_void_p, C.c_uint32, C.c_uint64)(self.ugc, APP, item)

    def put(self, name, update, value):
        kind = C.c_int if isinstance(value, int) else C.c_char_p
        value = value if isinstance(value, int) else str(value).encode('utf-8')
        if not self.fn('SteamAPI_ISteamUGC_' + name, C.c_bool, C.c_void_p, C.c_uint64, kind)(self.ugc, update, value):
            raise SystemExit(f'{name} refused')

    def tags(self, update):
        arr = (C.c_char_p * len(TAGS))(*[t.encode() for t in TAGS])
        s = Strings(C.cast(arr, C.POINTER(C.c_char_p)), len(TAGS))
        f = self.fn('SteamAPI_ISteamUGC_SetItemTags', C.c_bool, C.c_void_p, C.c_uint64, C.POINTER(Strings), C.c_bool)
        if not f(self.ugc, update, C.byref(s), False):
            raise SystemExit('SetItemTags refused')

    def submit(self, update, note):
        f = self.fn('SteamAPI_ISteamUGC_SubmitItemUpdate', C.c_uint64, C.c_void_p, C.c_uint64, C.c_char_p)
        return self.wait(f(self.ugc, update, note.encode('utf-8')), Submitted, 300)

    def picture(self, update, path):
        f = self.fn('SteamAPI_ISteamUGC_AddItemPreviewFile', C.c_bool, C.c_void_p, C.c_uint64, C.c_char_p, C.c_int)
        if not f(self.ugc, update, str(path).encode('utf-8'), 0):
            raise SystemExit(f'AddItemPreviewFile refused {path.name}')

    def require(self, item, child):
        f = self.fn('SteamAPI_ISteamUGC_AddDependency', C.c_uint64, C.c_void_p, C.c_uint64, C.c_uint64)
        self.wait(f(self.ugc, item, child), Dependency)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dll', type=Path)
    ap.add_argument('pack', type=Path)
    ap.add_argument('--note', default='First upload')
    ap.add_argument('--text', action='store_true', help='also replace the title and description')
    ap.add_argument('--gallery', action='store_true')
    a = ap.parse_args()
    thumb = ART / 'logo-256.png'
    if a.pack.read_bytes()[:4] != b'PFH4' or thumb.stat().st_size >= 1_000_000:
        raise SystemExit('pack or thumbnail is not usable')

    steam = Steam(a.dll.resolve())
    try:
        new = not ID_FILE.exists()
        if new:
            made = steam.create()
            ID_FILE.write_text(str(made.item))
            print('created item', made.item)
        item = int(ID_FILE.read_text())
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copy(a.pack, Path(tmp) / a.pack.name)
            shutil.copy(thumb, Path(tmp) / (a.pack.stem + '.png'))
            up = steam.start(item)
            if new:
                steam.put('SetItemVisibility', up, HIDDEN)
                steam.tags(up)
            if new or a.text:
                steam.put('SetItemTitle', up, TITLE)
                steam.put('SetItemDescription', up, (REPO / 'docs' / 'steam-description.txt').read_text('utf-8'))
            steam.put('SetItemContent', up, tmp)
            steam.put('SetItemPreview', up, thumb)
            res = steam.submit(up, a.note)
            print('uploaded pack and thumbnail; Workshop agreement still to accept:', res.legal)
        if new:
            for part in DEI_PARTS:
                steam.require(item, part)
            print('required items set')
        if a.gallery:
            up = steam.start(item)
            for n in ('cover', 'legionaria', 'evocata', 'aquilae', 'praetorii', 'clibanariorum', 'germanica'):
                steam.picture(up, ART / f'{n}.jpg')
            steam.submit(up, 'Screenshots')
            print('gallery added')
        print(f'https://steamcommunity.com/sharedfiles/filedetails/?id={item}')
    finally:
        steam.fn('SteamAPI_Shutdown', None)()


if __name__ == '__main__':
    main()
