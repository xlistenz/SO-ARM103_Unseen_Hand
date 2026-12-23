"""Build shared UI strings and localize the standalone camera viewer for Pages."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'site'
DOCS = ROOT / 'docs'


def data(name):
    return json.loads((SITE / 'i18n' / (name + '.json')).read_bytes())


def script(name, obj):
    encoded = json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    return f'window.UH{name}={encoded};\n'


def labels():
    controls = data('controls')
    parts = {}
    for code in controls:
        lines = (DOCS / code / 'PARTS.md').read_text('utf8').splitlines()
        parts[code] = {row[1].strip(' ' + chr(96)): row[2].strip()
                       for row in (line.split('|') for line in lines if line.startswith('| ' + chr(96)))}
        if len(parts[code]) != 56 or set(parts[code]) != set(parts['zh-TW']):
            raise ValueError(f'Check {code} part names')
    return script('Controls', controls) + script('Parts', parts)


def camera_assets():
    """Read just the published geometry, preview, engine and licence from the verified original."""
    packed = (DOCS / 'f50i/F50_B201_3D.html').read_text('utf8')
    for key, prefix, end in (
        ('FALLBACK', 'id="preview" src="data:image/png;base64,', '"'),
        ('METADATA', 'id="metadata">', '</script>'),
        ('SCENEDATA', 'id="mesh" type="text/plain">', '</script>'),
        ('THREECOPY', 'id="licence">', '</script>'),
        ('THREEBASE', 'import * as THREE from "data:text/javascript;base64,', '"')
    ):
        start = packed.index(prefix) + len(prefix)
        yield '%%' + key + '%%', packed[start:packed.index(end, start)]


def camera(target):
    common = (SITE / 'locale.js').read_text('utf8') + '\n'
    common += script('Controls', data('controls')) + script('Start', data('start'))
    for template, output in [('start', 'START.html'), ('view', 'F50_B201_3D.html')]:
        page = (SITE / 'camera' / (template + '.html')).read_text('utf8')
        assert page.count('<!--LANG-->') == 1
        js = common
        if template == 'view':
            js += script('Camera', data('camera'))
            assets = dict(camera_assets())
            assert set(re.findall(r'%%[A-Z]+%%', page)) == assets.keys()
            page = re.sub(r'%%[A-Z]+%%', lambda m: assets[m[0]], page)
        page = page.replace('<!--LANG-->', '<script>' + js + '</script>')
        (target / output).write_text(page, encoding='utf8', newline='\n')

    manifest = target / 'SHA256SUMS.txt'
    rows = []
    for row in manifest.read_text('utf8').splitlines():
        sha, name = row.split('  ', 1)
        if name in {'START.html', 'F50_B201_3D.html'}:
            sha = hashlib.sha256((target / name).read_bytes()).hexdigest()
        rows.append(f'{sha}  {name}\n')
    manifest.write_bytes(''.join(rows).encode('utf8'))
