#!/usr/bin/env python3
"""Write a RealDash CAN XML for a Holley Terminator X / X Max, for YOUR ECU's serial number.

Holley puts the ECU serial in every CAN ID, so a RealDash XML made for one ECU shows nothing
on another. This script builds the frame IDs from your serial:

    frame id = 0x1E000000 | (channel index << 14) | 0x1000 | (serial & 0x7FF)

Usage:
  python make_realdash_xml.py 123456                 -> Holley_123456_dash.xml
  python make_realdash_xml.py 123456 --out my.xml

The serial is the number printed on the ECU's label. Only its low 11 bits end up in the ID.
"""
import argparse
from pathlib import Path

# (Holley channel index, RealDash value name, RealDash targetId or None, units or None)
CHANNELS = [
    (1, 'HX 001 RPM', 37, None),
    (2, 'HX 002 Inj PW', 35, None),
    (6, 'HX 006 AFR', 0, None),
    (5, 'HX 005 Target AFR', 2, None),
    (22, 'HX 022 Timing', 38, None),
    (28, 'HX 028 MAP kPa', 31, None),
    (29, 'HX 029 TPS', 42, None),
    (30, 'HX 030 MAT', 27, 'F'),
    (31, 'HX 031 Coolant', 14, 'F'),
    (33, 'HX 033 Battery', 12, None),
    (34, 'HX 034 Oil psi', 151, 'psi'),
    (35, 'HX 035 Fuel psi', 202, 'psi'),
    (126, 'HX 126 Boost psi', None, 'psi'),
    (220, 'HX 220 MPH', 81, 'mph'),
    (298, 'HX 298 Flex Input1', None, None),
    (299, 'HX 299 Wheel spd Input2', None, None),
    (44, 'HX 044 Fan1 status', 153, None),
    (45, 'HX 045 Fan2 status', None, None),
    (46, 'HX 046 FP2 status', None, None),
    (219, 'HX 219 Gear', 200, None),
    (23, 'HX 023 Knock retard', 28, 'deg'),
]
# For knock retard the units go on the named value only (as RealDash exported it)
TARGET_UNITS_SKIP = {23}

E = 'endianess="big" endianness="big"'
V = f'offset="0" length="4" {E} float="true"'


def frame_id(idx, serial):
    return 0x1E000000 | (idx << 14) | 0x1000 | (serial & 0x7FF)


def build(serial):
    out = ['<?xml version="1.0" encoding="utf-8"?>', '<RealDashCAN version="2">', '  <frames>']
    for idx, name, target, units in CHANNELS:
        u = f' units="{units}"' if units else ''
        out.append(f'    <frame id="0x{frame_id(idx, serial):08X}" {E}>')
        out.append(f'      <value name="{name}" {V}{u}></value>')
        if target is not None:
            tu = '' if idx in TARGET_UNITS_SKIP else u
            out.append(f'      <value targetId="{target}" {V}{tu}></value>')
        out.append('    </frame>')
    out += ['  </frames>', '</RealDashCAN>', '']
    return '\n'.join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('serial', type=int, help="your ECU's serial number")
    ap.add_argument('--out')
    a = ap.parse_args()
    out = Path(a.out or f'Holley_{a.serial}_dash.xml')
    out.write_text(build(a.serial), encoding='utf-8', newline='\n')
    print(f'wrote {out} (ID suffix 0x{a.serial & 0x7FF:03X})')


if __name__ == '__main__':
    main()
