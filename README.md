<img src="docs/art/logo.png" alt="Mod logo: a legionary's scutum" width="160">

# DeI Imperial Roman Legions

![The six Imperial legion units standing together in ancient Rome](docs/art/cover.jpg)

> **Unofficial.** This is a submod of Divide et Impera (DeI) for Total War: Rome II, but not an official one. The DeI
> team didn't make, endorse or review it, so please report problems
> [here](https://github.com/vishwajeetv/dei-imperial-legions/issues), not to them.

**[See the units and their roles](https://vishwajeetv.github.io/dei-imperial-legions/)** ·
**[Subscribe on Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=3863766670)** ·
**[Download](https://github.com/vishwajeetv/dei-imperial-legions/releases)**

I felt DeI's Imperial units were too weak, and not different enough from one another. So I made them powerful and gave
each one its own job. The design reflects my own taste and choices; it isn't a balance patch.

## The units

Each cell is plain DeI → this submod. Armour and defence exclude the shield, which is unchanged.

| Unit | Role | Max per army | Men | Armour | Attack | Defence | Damage | AP | Charge | Morale | Health per man | Pila |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Cohors Legionaria | Main line | No limit | 200 → 240 | 41 → 42 | 11 → 12 | 7 → 8 | 26 | 4 | 18 | 49 → 50 | 70 | 1 → 2 |
| Cohors Evocata | Shield wall | 5 | 200 → 240 | 41 → 44 | 13 → 10 | 9 → 16 | 26 | 4 | 20 → 14 | 52 → 56 | 70 | 1 |
| Cohors Aquilae | Core | 1 | 400 → 480 | 41 → 44 | 13 → 14 | 8 → 10 | 28 | 4 | 20 → 16 | 60 → 62 | 75 → 80 | 1 |
| Custodes Praetorii | Elite killers | 2 | 200 | 41 → 48 | 13 → 20 | 8 → 14 | 28 → 34 | 4 → 10 | 20 → 28 | 52 → 58 | 70 → 90 | 1 |
| Legionarii Clibanariorum | Armoured wall | No limit | 200 | 46 → 54 | 11 → 10 | 7 → 12 | 26 | 4 | 18 → 12 | 52 → 54 | 70 | 1 |
| Evocata Germanica | Armour breakers | 5 | 200 → 240 | 38 → 40 | 12 → 16 | 8 | 28 → 26 | 4 → 14 | 22 → 34 | 52 | 70 | 1 |

Men are at the largest unit size. The limits per army are DeI's own and apply to the player in campaigns.

Nothing else changes: reforms, research, recruitment, costs, buildings and other units stay as DeI has them. The changes
belong to the units, so an AI Rome that reaches the Imperial reforms gets them too.

**Status:** pre-release. The data has been checked against DeI's tables, but not yet confirmed in a full campaign.

## Install

1. Subscribe to [Divide et Impera](https://steamcommunity.com/sharedfiles/filedetails/?id=362473569) and check that it runs.
2. [Subscribe to this submod](https://steamcommunity.com/sharedfiles/filedetails/?id=3863766670) on the Steam Workshop. Or download the zip from
   [Releases](https://github.com/vishwajeetv/dei-imperial-legions/releases) and put `!!!_imperial_legions.pack` in `Total War Rome II\data`.
3. Tick it in the mod manager, above every DeI part in the load order.

To remove it, untick it or delete the pack. In multiplayer, everyone needs the same mods.

## Build it yourself

Needs Python 3 and DeI. The script reads the six units from your DeI part 1 pack, so run it again after a DeI update:

```
python tools/build.py "C:\Program Files (x86)\Steam\steamapps\workshop\content\214950\362473569\___divide_et_impera_010_part1.pack"
```

The numbers are in the `DESIGN` table at the top of [`tools/build.py`](tools/build.py). The last build used the DeI
files dated 5 September 2026. [`tools/art.py`](tools/art.py) paints the cover, logo and unit portraits with Google's Nano Banana Pro
(it needs a `GEMINI_API_KEY`). The page follows its own small [design system](https://vishwajeetv.github.io/dei-imperial-legions/docs/design-system.html).

## Credits

Design by [vishwajeetv](https://github.com/vishwajeetv). The original units are the work of the Divide et Impera team.
Total War: Rome II is by Creative Assembly and SEGA. Fan-made and free.
