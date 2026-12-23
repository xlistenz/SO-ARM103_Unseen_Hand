"""Build the standalone v0.2.2 parts viewer from the unchanged workshop edition.

Requires Python 3.10+ and NumPy. Usage: python tools/site_service.py OUT/Service.html
Only the two shared geometry slots, inventory, F52 guide ID and labels change.
The camera and associated hardware are separate in f50i/F50_B201_3D.html.
"""
import argparse
import base64
import json
from pathlib import Path
import re
import zlib

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "workshop/Service.html"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def triangles(path):
    data = path.read_bytes()
    count = int.from_bytes(data[80:84], "little")
    require(len(data) == count * 50 + 84, f"Invalid binary STL: {path}")
    dtype = [("normal", "<3f4"), ("p", "<9f4"), ("flags", "<u2")]
    return np.frombuffer(data, dtype, offset=84)["p"].reshape(-1, 3, 3).astype(float)


def encode(p):
    """Same little-endian packed format as the WebGL viewer. Keep sharp STL edges."""
    normals = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    lengths = np.linalg.norm(normals, axis=1)
    require(np.all(lengths > 0), "Degenerate triangle")
    normals = np.rint(normals / lengths[:, None] * 127).astype("i1")
    p = p.reshape(-1, 3)
    origin = p.min(axis=0)
    step = np.ptp(p, axis=0) / 65535
    q = np.rint((p - origin) / step).astype("<u2")
    require(np.max(abs(p - (origin + q * step))) < .001, "Mesh precision")
    # Share vertices with identical positions and normals.
    records = np.empty(len(p), dtype=[("q", "<u2", 3), ("n", "i1", 3)])
    records["q"] = q
    records["n"] = np.repeat(normals, 3, axis=0)
    unique, index = np.unique(records.view("V9"), return_inverse=True)
    unique = unique.view(records.dtype)
    n = len(unique)
    packed = unique["q"].tobytes() + unique["n"].tobytes()
    packed += bytes(-len(packed) % 4) + index.astype("<u4" if n > 65535 else "<u2").tobytes()
    return dict(a=origin.tolist(), step=step.tolist(), N=n, F=len(normals),
                data=base64.b64encode(packed).decode("ascii"))


def update_geometry(data):
    arms = data["arms"]
    follower = arms["F"]["parts"]
    turret = follower["F10"]["mesh"]
    wrist = follower["F50"]["mesh"]
    changed = {k for a in arms.values() for k, v in a["parts"].items()
               if v["mesh"] in (turret, wrist)}
    require(changed == {"F10", "L10", "F50"}, "Unexpected mesh sharing")
    folder = ROOT / "print/v0.2.1/cad"
    p = triangles(folder / "F10 - Turret.stl")
    require(np.array_equal(p, triangles(folder / "L10 - Turret.stl")), "Turrets differ")
    # Return both print-oriented STLs to the component frames used by the viewer.
    p = p[:, :, [2, 1, 0]] * [1, 1, -1] + [-59.8, 42.3, 0]
    require(np.allclose(p.min((0, 1)), [-59.8, .2, -23], atol=.0001), "Turret origin")
    data["meshes"][turret] = encode(p)
    p = triangles(ROOT / "docs/f50i/stl/F50I_Orange_B201.stl")
    # Undo docs/f50i/source/rebuild.py print tilt. Symmetric X, and the F50
    # mating datums Y=-11.7, Z=-62 in the single-part STEP remain unchanged.
    t = np.deg2rad(37)
    c, s = np.cos(t), np.sin(t)
    p = p @ np.array([[1, 0, 0], [0, c, s], [0, -s, c]])
    p[:, :, 1:] += [-11.7, -62] - p.min((0, 1))[1:]
    require(np.allclose(p.max((0, 1)), [20.023, 80.43926, -7.10369], atol=.001),
            "Unexpected F50I extents")
    data["meshes"][wrist] = encode(p)
    follower["F50I"] = follower.pop("F50")
    guide = arms["F"]["moves"]["F52"]
    require(guide["guide"] == "F50", "F52 reference changed")
    guide["guide"] = "F50I"


def update_inventory(html):
    projects = {}
    for version in ("v0.2.1", "v0.2.2"):
        path = ROOT / "print" / version / "checks/projects.json"
        projects.update(json.loads(path.read_text(encoding="utf-8-sig")))
    match = re.search(r"const book=(.*?),sheets=(.*?);", html)
    book, sheets = map(json.loads, match.groups())
    book = {"F50I" if k == "F50" else k: v for k, v in book.items()}
    book["F50I"][2] = "腕部相機一體座"
    for row in sheets:
        plate = projects[row[0][:2]]["plates"][int(re.search(r"第 (\d+) 盤", row[0])[1])-1]
        row[1] = ["F50I" if k == "F50" else k for k in row[1]]
        require(sorted(row[1]) == sorted(plate["codes"]), row[0])
        row[2] = round(plate["grams"], 2)
        row[3] = round(plate["seconds"] / 60)
    updated = "const book=" + json.dumps(book, ensure_ascii=False)
    updated += ",sheets=" + json.dumps(sheets, ensure_ascii=False) + ";"
    html = html[:match.start()] + updated + html[match.end():]
    html = html.replace("UH02H　 /　 J", "J　/　v0.2.2")
    html = html.replace("J 版零件與藏線", "J 版零件與藏線 · v0.2.2")
    html = html.replace("相機預留出口", "F50I 相機線出口")
    html = html.replace("先拆本蓋，再取下 41。", "斷電後先拆本蓋，再取下 41。")
    html = html.replace('if(!codes.includes(k))k="L23";',
                        'if(k==="F50")k="F50I";if(!codes.includes(k))k="L23";')
    return html


def build(target):
    require(target.resolve() != SOURCE.resolve(), "Refusing to overwrite workshop source")
    html = SOURCE.read_text(encoding="utf-8")
    binary = re.search('<script id="binary"[^>]*>([^<]+)', html)
    data = json.loads(zlib.decompress(base64.b64decode(binary[1])))
    update_geometry(data)
    payload = json.dumps(data, separators=(",", ":")).encode()
    packed = base64.b64encode(zlib.compress(payload, 6)).decode("ascii")
    html = update_inventory(html[:binary.start(1)] + packed + html[binary.end(1):])
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    build(parser.parse_args().target)
