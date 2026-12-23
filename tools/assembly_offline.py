"""Pack the multilingual SO-ARM103 lessons into one local HTML file.

No network requests are needed to display the models. The optional reference
links still open the live Pages site or the repository.
"""
from base64 import b64encode
from pathlib import Path
import argparse
import json
import re
import guide_i18n

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'site'
COURSE = SITE / 'assembly'
VENDOR = ROOT / 'engineering/src/vendor'
PUBLIC = 'https://xlistenz.github.io/SO-ARM103_Unseen_Hand/'


def encoded(data):
    return b64encode(data).decode('ascii')


def bundle(target):
    html = (COURSE / 'index.html').read_text('utf8')
    for script, source in [('../locale.js', (SITE / 'locale.js').read_text('utf8')),
                           ('labels.js', guide_i18n.labels())]:
        html = html.replace(f'<script src="{script}"></script>', '<script>' + source + '</script>')
    css = (COURSE / 'guide.css').read_text('utf8')
    html = html.replace('<link rel="stylesheet" href="guide.css">', '<style>' + css + '</style>')
    html = html.replace('../mark.svg', 'data:image/svg+xml;base64,' + encoded((SITE / 'mark.svg').read_bytes()))
    html = html.replace('href="../', 'href="' + PUBLIC)
    modules = {'three.module.min.js': (VENDOR / 'three.module.min.js').read_bytes()}
    for name in ('app.js', 'scene.js', 'motion.js'):
        js = (COURSE / name).read_text('utf8')
        js = re.sub(r"from '\./([a-z.]+\.js)'", r"from 'so103/\1'", js)
        if name == 'app.js':
            js = js.replace("'../", "'" + PUBLIC)
            js = js.replace("const response=await fetch('assets/'+path);", """
 const el=document.getElementById('asset-'+path);
 if(!el)throw Error('Missing '+path);
 const data=atob(el.textContent), bytes=new Uint8Array(data.length);
 for(let i=0;i<bytes.length;i++)bytes[i]=data.charCodeAt(i);
 const response=new Response(bytes);""")
            assert "fetch('assets/" not in js
        modules[name] = js.encode()
    imports = {'so103/' + k: 'data:text/javascript;base64,' + encoded(data) for k, data in modules.items()}
    parts = ['<!--\n' + (VENDOR / 'THREE-LICENSE.txt').read_text('utf8') + '\n-->',
             '<script type="importmap">' + json.dumps(dict(imports=imports)) + '</script>']
    for file in sorted((COURSE / 'assets').iterdir()):
        if file.suffix in {'.bin', '.json'}:
            parts.append(f'<script type="application/octet-stream" id="asset-{file.name}">' +
                         encoded(file.read_bytes()) + '</script>')
    parts.append('<script type="module">import "so103/app.js";</script>')
    html = html.replace('<script type="module" src="app.js"></script>', '\n'.join(parts))
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_text(html, encoding='utf8', newline='\n')
    print(target.name, target.stat().st_size, 'bytes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', type=Path)
    bundle(parser.parse_args().target)
