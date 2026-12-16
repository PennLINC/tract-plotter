"""Build the atlas tract tables in atlases.html from the atlas spreadsheets.

The spreadsheets in data/autotrack_<year>/abbreviations.xlsx are the single
source for tract names. After editing one, run from the repository root:

    python docs/build_atlas_tables.py

This rewrites the tables between the BEGIN/END markers in docs/atlases.html
and copies the spreadsheets to docs/downloads/.
"""

import html
import os
import re
import shutil

import pandas as pd

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(REPO, 'docs', 'atlases.html')
DOWNLOADS = os.path.join(REPO, 'docs', 'downloads')
ATLASES = ['2026', '2022']
COLUMNS = ['tract', 'group', 'both_hemispheres', 'short_name', 'hemisphere', 'full_name', 'file_stem']


def code(name):
    return f'<code>{html.escape(name)}</code>'


def side_cell(rows, hemisphere):
    if (rows['hemisphere'] == 'midline').all():
        return 'midline'
    match = rows[rows['hemisphere'] == hemisphere]
    return code(match['short_name'].iloc[0]) if len(match) else '&ndash;'


def table_rows(sheet):
    lines = []
    for (group, tract), rows in sheet.groupby(['group', 'tract'], sort=True):
        cells = [html.escape(tract), html.escape(group), code(rows['both_hemispheres'].iloc[0]),
                 side_cell(rows, 'left'), side_cell(rows, 'right')]
        lines.append('<tr>' + ''.join(f'<td>{cell}</td>' for cell in cells) + '</tr>')
    return '\n'.join(lines)


page = open(PAGE).read()
os.makedirs(DOWNLOADS, exist_ok=True)
for atlas in ATLASES:
    path = os.path.join(REPO, 'data', f'autotrack_{atlas}', 'abbreviations.xlsx')
    sheet = pd.read_excel(path)
    missing = set(COLUMNS) - set(sheet.columns)
    if missing:
        raise SystemExit(f'{path} is missing columns: {sorted(missing)}')
    pattern = re.compile(rf'(<!-- BEGIN atlas-table {atlas} -->\n).*?(\n<!-- END atlas-table {atlas} -->)', re.S)
    if not pattern.search(page):
        raise SystemExit(f'No table markers for {atlas} in {PAGE}')
    page = pattern.sub(lambda m: m.group(1) + table_rows(sheet) + m.group(2), page)
    shutil.copy(path, os.path.join(DOWNLOADS, f'tract_names_{atlas}.xlsx'))
    print(f'{atlas}: {sheet["tract"].nunique()} tracts, {len(sheet)} files')

open(PAGE, 'w').write(page)
