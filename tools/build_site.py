"""Build the static GitHub Pages tree in a fresh directory. No network or publishing."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
from site_service import build as service
import guide_i18n

ROOT = Path(__file__).resolve().parents[1]

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def build(target):
    target = target.resolve()
    if target.exists() and any(target.iterdir()):
        raise ValueError('Use a fresh output directory')
    target.mkdir(parents=True, exist_ok=True)

    def cp(src, dest):
        a, b = ROOT / src, target / dest
        if not a.is_file() or not a.resolve().is_relative_to(ROOT):
            raise ValueError(src)
        b.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(a, b)
        assert digest(a) == digest(b)
        return b

    for f in ('index.html', 'main.js', 'locale.js', 'mark.svg', 'languages.js', 'style.css'):
        cp('site/' + f, f)
    for f in ('index.html', 'guide.css', 'app.js', 'scene.js', 'motion.js',
              'assets/lessons.json', 'assets/tracks.json',
              'assets/cables.json', 'assets/models.json', 'assets/L.bin', 'assets/F.bin'):
        cp('site/assembly/' + f, 'assembly/' + f)
    for code in guide_i18n.data('controls'):
        if code != 'zh-TW':
            cp(f'site/assembly/assets/{code}.json', f'assembly/assets/{code}.json')
    (target / 'assembly/labels.js').write_bytes(guide_i18n.labels().encode())
    for f in ('three.module.min.js', 'THREE-LICENSE.txt'):
        cp('engineering/src/vendor/' + f, 'assembly/' + f)
    (target / '.nojekyll').write_bytes(b'')
    cp('engineering/06_design/colors/J_cover.png', 'J_cover.png')
    for name in ('02_Branch_frame', '04_Cable_covers', '06_Parallel_gripper'):
        cp('docs/images/j/' + name + '.png', 'gallery/' + name + '.png')
    cp('print/v0.2.2/Checklist.html', 'Checklist.html')
    for f in ('NOTICE', 'LICENSE', 'LICENSING.md'):
        cp(f, f)
    for index in range(1, 5):
        directory = 'print/' + ('v0.2.2' if index == 3 else 'v0.2.1')
        project = json.loads((ROOT / directory / 'checks/projects.json').read_bytes())[f'{index:02d}']
        f = project['file']
        assert digest(cp(directory + '/' + f, 'downloads/' + f)) == project['sha256']
    f = '00_Calibration_X1C_PETG_04_UH02H.3mf'
    cp('engineering/05_bambu/colors/Trials/' + f, 'downloads/' + f)
    cp('docs/f50i/SHA256SUMS.txt', 'f50i/SHA256SUMS.txt')
    for row in (target / 'f50i/SHA256SUMS.txt').read_text('utf8').splitlines():
        sha, f = row.split('  ', 1)
        if not (target / 'f50i' / f).resolve().is_relative_to(target / 'f50i'):
            raise ValueError(f)
        assert digest(cp('docs/f50i/' + f, 'f50i/' + f)) == sha, f
    guide_i18n.camera(target / 'f50i')
    service(target / 'Service.html')
    files = sorted(p for p in target.rglob('*') if p.is_file())
    print(len(files), 'files,', sum(p.stat().st_size for p in files), 'bytes')
    assert max(f.stat().st_size for f in files) < 100*1024*1024
    (target / 'SHA256SUMS.txt').write_bytes(''.join(
        digest(f) + '  ' + f.relative_to(target).as_posix() + '\n' for f in files).encode())

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    build(parser.parse_args().output)
