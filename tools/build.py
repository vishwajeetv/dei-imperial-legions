"""Build !!!_imperial_legions.pack, a Divide et Impera submod for Total War: Rome II.

Reads the unit tables straight from your installed DeI part 1 pack and writes a pack holding only the
rows for the six Imperial legion units. Nothing else in DeI is touched. Needs Python 3, no packages.

usage: python build.py PATH_TO/___divide_et_impera_010_part1.pack [OUT.pack]
"""
import re
import struct
import sys

NAME = '!!!_imperial_legions'

#  unit: (men, armour, melee attack, melee defence, damage, AP damage, charge, morale, bonus HP, pila)
#  Bonus HP is added to the 70 every one of these soldiers has in DeI's battle_entities table.
DESIGN = {
    'Rom_Legionary_Cohort':             (240, 42, 12, 8, 26, 4, 18, 50, 0, 2),    # main line
    'Rom_Evocati_Cohort':               (240, 44, 10, 16, 26, 4, 14, 56, 0, 1),   # shield wall
    'Rom_Eagle_Cohort':                 (480, 44, 14, 10, 28, 4, 16, 62, 10, 1),  # core
    'Rom_Praetorian_Guard':             (200, 48, 20, 14, 34, 10, 28, 58, 20, 1), # elite killers
    'Rom_Armour_Legionaries':           (200, 54, 10, 12, 26, 4, 12, 54, 0, 1),   # armoured wall
    'Rom_Vexillatio_Evocata_Germanica': (240, 40, 16, 8, 26, 14, 34, 52, 0, 1),   # armour breakers
}

# Column layouts. i int32, f float, b bool, s string, o optional string
LAND = ('i:accuracy i:ammo s:armour i:campaign_action_points s:category i:charge_bonus s:class '
        'i:dismounted_charge_bonus i:dismounted_melee_attack i:dismounted_melee_defence s:historical_description_text '
        's:key o:man_animation s:man_entity i:melee_attack i:melee_defence i:morale i:bonus_hit_points o:mount '
        'i:num_animals o:animal i:num_mounts s:primary_melee_weapon o:primary_missile_weapon i:rank_depth s:shield '
        's:short_description_text s:spacing s:strengths_weaknesses_text b:supports_first_person s:training_level '
        'i:num_guns s:officers o:articulated_record o:engine b:is_male f:spot_min f:spot_max f:ability_global_recharge '
        'o:attribute_group f:spot_dist_tree f:spot_dist_scrub o:chariot i:num_chariots i:reload b:loose_spacing '
        'o:spotting_and_hiding s:selection_vo s:selected_vo_secondary s:selected_vo_tertiary f:hiding_scalar').split()
WEAPON = ('b:armour_penetrating b:armour_piercing i:bonus_v_cavalry i:bonus_v_elephants i:bonus_v_infantry s:key '
          'i:damage i:ap_damage i:first_strike b:shield_piercing f:weapon_length s:melee_weapon_type '
          's:audio_material').split()
ARMOUR = 'i:armour_value o:bonus_v_missiles s:key o:weak_v_missiles s:audio_material'.split()


def read_pack(path, prefixes):
    """Files in a PFH4 pack whose path starts with one of the prefixes: {path: bytes}"""
    out = {}
    with open(path, 'rb') as f:
        magic, typ, _, pfs, count, isize = struct.unpack('<4s5I', f.read(24))
        if magic != b'PFH4':
            raise SystemExit(f'not a Rome II pack: {path}')
        f.seek(28 + pfs)
        idx = f.read(isize)
        pos, off = 0, 28 + pfs + isize
        for _ in range(count):
            size = struct.unpack_from('<I', idx, pos)[0]
            pos += 8 if typ & 0x40 else 4
            end = idx.index(b'\0', pos)
            name = idx[pos:end].decode('latin-1')
            pos = end + 1
            if name.lower().startswith(prefixes):
                f.seek(off)
                out[name] = f.read(size)
            off += size
    return out


def write_pack(path, files):
    items = sorted(files.items(), key=lambda kv: kv[0].lower())
    index = b''.join(struct.pack('<I', len(d)) + k.encode('latin-1') + b'\0' for k, d in items)
    with open(path, 'wb') as f:
        f.write(b'PFH4' + struct.pack('<6I', 3, 0, 0, len(items), len(index), 0) + index + b''.join(d for _, d in items))


def split(b):
    """(header incl. GUID and version, version, row count, row bytes)"""
    p = version = 0
    if b[:4] == b'\xfd\xfe\xfc\xff':
        p = 6 + 2 * struct.unpack_from('<H', b, 4)[0]
    if b[p:p + 4] == b'\xfc\xfd\xfe\xff':
        version = struct.unpack_from('<I', b, p + 4)[0]
        p += 8
    p += 1
    return b[:p], version, struct.unpack_from('<I', b, p)[0], b[p + 4:]


def table(header, rows):
    return header + struct.pack('<I', len(rows)) + b''.join(rows)


def pstr(t):
    e = t.encode('latin-1')
    return struct.pack('<H', len(e)) + e


def parse(b, layout, want_version, label):
    header, version, count, body = split(b)
    if version != want_version:
        raise SystemExit(f'{label}: table version {version}, expected {want_version}; DeI changed, update this script')
    rows, p = {}, 0

    def string():
        nonlocal p
        n = struct.unpack_from('<H', body, p)[0]
        v = body[p + 2:p + 2 + n].decode('latin-1')
        p += 2 + n
        return v

    for _ in range(count):
        row = {}
        for field in layout:
            t, name = field.split(':')
            if t in 'if':
                row[name] = struct.unpack_from('<' + t, body, p)[0]
                p += 4
            elif t == 's':
                row[name] = string()
            else:
                flag = body[p]
                p += 1
                row[name] = flag if t == 'b' else (string() if flag else None)
        rows[row['key']] = row
    if p != len(body):
        raise SystemExit(f'{label}: column layout does not fit; DeI changed, update this script')
    return header, rows


def serialise(row, layout):
    out = b''
    for field in layout:
        t, name = field.split(':')
        v = row[name]
        if t in 'if':
            out += struct.pack('<' + t, v)
        elif t == 'b':
            out += bytes([v])
        elif t == 's':
            out += pstr(v)
        else:
            out += b'\0' if v is None else b'\1' + pstr(v)
    return out


def main_unit_rows(b, label):
    """{unit key: raw row}. Rows are cut on their fixed pattern; every byte must be accounted for."""
    header, version, count, body = split(b)
    if version != 14:
        raise SystemExit(f'{label}: table version {version}, expected 14; DeI changed, update this script')
    # 5 bytes, weight class, int 1, flag, unit key
    start = re.compile(rb'.{5}(..)([a-z_]{3,20})\x01\x00\x00\x00[\x00\x01](..)(?=[A-Za-z_@])', re.S)
    marks = []
    for m in start.finditer(body):
        if struct.unpack('<H', m.group(1))[0] == len(m.group(2)):
            n = struct.unpack('<H', m.group(3))[0]
            marks.append((m.start(), body[m.end():m.end() + n].decode('latin-1')))
    if len(marks) != count or marks[0][0] != 0:
        raise SystemExit(f'{label}: found {len(marks)} rows of {count}; DeI changed, update this script')
    ends = [s for s, _ in marks[1:]] + [len(body)]
    return header, {k: body[s:e] for (s, k), e in zip(marks, ends)}


def main():
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    out_path = sys.argv[2] if len(sys.argv) == 3 else NAME + '.pack'
    dirs = ('land_units', 'main_units', 'melee_weapons', 'unit_armour_types')
    src = read_pack(sys.argv[1], tuple(f'db\\{d}_tables\\' for d in dirs))

    def tables(d):
        return {k: v for k, v in sorted(src.items()) if k.lower().startswith(f'db\\{d}_tables\\')}

    def holding(d):
        """the single table in d that defines our units"""
        hits = [k for k, v in tables(d).items() if any(pstr(u) in v for u in DESIGN)]
        if len(hits) != 1:
            raise SystemExit(f'expected one {d} table with the legion units, found {hits}')
        return hits[0], src[hits[0]]

    weapons, armours = {}, {}
    for k, v in tables('melee_weapons').items():
        weapon_header, rows = parse(v, WEAPON, 6, k)
        weapons.update(rows)
    for k, v in tables('unit_armour_types').items():
        armour_header, rows = parse(v, ARMOUR, 1, k)
        armours.update(rows)
    land_name, land_bytes = holding('land_units')
    land_header, land = parse(land_bytes, LAND, 27, land_name)
    main_name, main_bytes = holding('main_units')
    main_header, mains = main_unit_rows(main_bytes, main_name)

    land_rows, main_rows, weapon_rows, armour_rows = [], [], [], {}
    print('| Unit key | | Men | Armour | Attack | Defence | Damage | AP | Charge | Morale | Bonus HP | Pila |')
    print('|---|---|---|---|---|---|---|---|---|---|---|---|')
    for unit, (men, arm, ma, md, dmg, ap, charge, morale, hp, pila) in DESIGN.items():
        row = dict(land[unit])
        weapon = dict(weapons[row['primary_melee_weapon']])
        raw = mains[unit]
        at = raw.index(pstr(unit)) + len(pstr(unit))
        old = (struct.unpack_from('<i', raw, at)[0], armours[row['armour']]['armour_value'], row['melee_attack'],
               row['melee_defence'], weapon['damage'], weapon['ap_damage'], row['charge_bonus'], row['morale'],
               row['bonus_hit_points'], row['ammo'])
        if old[0] not in (200, 400):
            raise SystemExit(f'{unit}: unexpected size {old[0]}')
        print(f'| {unit} | DeI | ' + ' | '.join(map(str, old)) + ' |')
        print('| | new | ' + ' | '.join(map(str, DESIGN[unit])) + ' |')

        # new armour and weapon entries, so other units sharing DeI's entries are unaffected
        armour = dict(armours[row['armour']], key=f'imperial_legions_arm{arm}', armour_value=arm)
        armour_rows[arm] = serialise(armour, ARMOUR)
        weapon.update(key='imperial_legions_' + unit.lower(), damage=dmg, ap_damage=ap)
        weapon_rows.append(serialise(weapon, WEAPON))
        row.update(armour=armour['key'], primary_melee_weapon=weapon['key'], melee_attack=ma, melee_defence=md,
                   charge_bonus=charge, morale=morale, bonus_hit_points=hp, ammo=pila)
        land_rows.append(serialise(row, LAND))
        main_rows.append(raw[:at] + struct.pack('<i', men) + raw[at + 4:])

    write_pack(out_path, {
        f'db\\land_units_tables\\{NAME}': table(land_header, land_rows),
        f'db\\main_units_tables\\{NAME}': table(main_header, main_rows),
        f'db\\melee_weapons_tables\\{NAME}': table(weapon_header, weapon_rows),
        f'db\\unit_armour_types_tables\\{NAME}': table(armour_header, list(armour_rows.values())),
    })
    print(f'\nwrote {out_path}')


if __name__ == '__main__':
    main()
