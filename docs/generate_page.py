#!/usr/bin/env python3
"""Generate a GitHub Pages index.html from the keyboard layout and release data."""
import argparse
import json
from pathlib import Path

# ---------------------------------------------------------------------------
# Layout definitions — one entry per branch
# Each layout has two halves (left, right), each with 5 rows × 6 keys.
# Empty string = transparent (pass-through) key.
# ---------------------------------------------------------------------------

LAYOUTS = {
    'main': {
        'title': 'Caldera Keyboard — Personal Layout',
        'subtitle': "Justin Holt's personal firmware for the "
                    '<a href="https://github.com/christianselig/caldera-keyboard">Caldera</a> '
                    'split keyboard.',
        'branch_prefix': 'main',
        'default': (
            [  # left half
                ['`',   '1',  '2',  '3',  '4',  '5'],
                ['⇥',   'Q',  'W',  'E',  'R',  'T'],
                ['ESC', 'A',  'S',  'D',  'F',  'G'],
                ['⇧',   'Z',  'X',  'C',  'V',  'B'],
                ['⌃',   '⌥',  '⌘',  '␣',  '⌥',  '⌘'],
            ],
            [  # right half
                ['6',  '7',   '8',  '9',  '0',   '⌫'],
                ['Y',  'U',   'I',  'O',  'P',   '\\'],
                ['H',  'J',   'K',  'L',  ';',   '↵'],
                ['N',  'M',   ',',  '.',  '/',   "'"],
                ['␣',  'LWR', '◀',  '▼',  '▲',  '▶'],
            ],
        ),
        'lower': (
            [  # left half
                ['',    'BT1', 'BT2', 'BT3', 'BT4', 'BT5'],
                ['',    '',    '',    '',    '',    ''],
                ['',    'CAPS','',    '(',   ')',   ''],
                ['',    '',    '',    '',    '',    ''],
                ['',    '',    '',    '',    '',    ''],
            ],
            [  # right half
                ['',    '',    '',    '',    '',    'CLR'],
                ['',    '',    '',    '',    '',    ''],
                ['',    '[',   ']',   '-',   '=',   ''],
                ['',    '',    '',    '',    '',    ''],
                ['',    'LWR', '',    '',    '',    ''],
            ],
        ),
    },
    'caldera': {
        'title': 'Caldera Keyboard — Stock Layout',
        'subtitle': 'Stock firmware for the '
                    '<a href="https://github.com/christianselig/caldera-keyboard">Caldera</a> '
                    'split keyboard by Christian Selig.',
        'branch_prefix': 'caldera',
        'default': (
            [  # left half
                ['`',  '1',  '2',  '3',  '4',  '5'],
                ['⇥',  'Q',  'W',  'E',  'R',  'T'],
                ['⇪',  'A',  'S',  'D',  'F',  'G'],
                ['⇧',  'Z',  'X',  'C',  'V',  'B'],
                ['⌃',  '⌥',  '⌘',  '␣',  '⌥',  '⌘'],
            ],
            [  # right half
                ['6',  '7',   '8',  '9',  '0',  '⌫'],
                ['Y',  'U',   'I',  'O',  'P',  '\\'],
                ['H',  'J',   'K',  'L',  ';',  '↵'],
                ['N',  'M',   ',',  '.',  '/',  "'"],
                ['␣',  'LWR', '◀',  '▼',  '▲', '▶'],
            ],
        ),
        'lower': (
            [  # left half
                ['',   'BT1', 'BT2', 'BT3', 'BT4', 'BT5'],
                ['',   '',    '',    '',    '',    ''],
                ['',   '',    '',    '(',   ')',   ''],
                ['',   '',    '',    '',    '',    ''],
                ['',   '',    '',    '',    '',    ''],
            ],
            [  # right half
                ['',   '',    '',    '',    '',    'CLR'],
                ['',   '',    '',    '',    '',    ''],
                ['',   '[',   ']',   '-',   '=',  ''],
                ['',   '',    '',    '',    '',    ''],
                ['',   'LWR', '',    '',    '',    ''],
            ],
        ),
    },
}


def render_half(rows: list) -> str:
    cells = []
    for row in rows:
        for key in row:
            if key:
                label = key.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                cells.append(f'<div class="key">{label}</div>')
            else:
                cells.append('<div class="key empty">·</div>')
    return '<div class="half">' + ''.join(cells) + '</div>'


def render_keyboard(halves: tuple) -> str:
    left, right = halves
    return render_half(left) + render_half(right)


def render_release_rows(releases: list) -> str:
    if not releases:
        return '<tr><td colspan="4">No releases yet.</td></tr>'
    rows = []
    for r in releases:
        tag = r['tag_name']
        date = (r.get('published_at') or '')[:10]
        assets = {a['name']: a['browser_download_url'] for a in r.get('assets', [])}
        left_url = next((u for n, u in assets.items() if 'left' in n), None)
        right_url = next((u for n, u in assets.items() if 'right' in n), None)
        left_link = f'<a href="{left_url}">↓ Left</a>' if left_url else '—'
        right_link = f'<a href="{right_url}">↓ Right</a>' if right_url else '—'
        rows.append(
            f'<tr>'
            f'<td><code>{tag}</code></td>'
            f'<td>{date}</td>'
            f'<td>{left_link}</td>'
            f'<td>{right_link}</td>'
            f'</tr>'
        )
    return '\n'.join(rows)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--branch', required=True, help='Branch name (main or caldera)')
    p.add_argument('--releases', required=True, help='Path to releases JSON file')
    p.add_argument('--output', required=True, help='Output HTML file path')
    args = p.parse_args()

    layout = LAYOUTS.get(args.branch, LAYOUTS['caldera'])
    releases = json.loads(Path(args.releases).read_text())

    template = (Path(__file__).parent / 'template.html').read_text()

    html = (
        template
        .replace('{{TITLE}}', layout['title'])
        .replace('{{SUBTITLE}}', layout['subtitle'])
        .replace('{{DEFAULT_LAYER}}', render_keyboard(layout['default']))
        .replace('{{LOWER_LAYER}}', render_keyboard(layout['lower']))
        .replace('{{RELEASE_ROWS}}', render_release_rows(releases))
    )

    Path(args.output).write_text(html)
    print(f'Generated {args.output}')


if __name__ == '__main__':
    main()
