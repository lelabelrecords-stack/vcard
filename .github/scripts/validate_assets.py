import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CARTES = ROOT / "cartes"


def fail(msg):
    print(f"ERREUR: {msg}")
    sys.exit(1)


svgs = sorted(CARTES.glob("*.svg"))
if not svgs:
    fail("aucun SVG dans cartes/")
for s in svgs:
    try:
        ET.parse(s)
    except Exception as e:
        fail(f"SVG invalide {s.name}: {e}")
    print(f"SVG OK {s.name}")

for p in sorted(CARTES.glob("*.png")):
    data = p.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        fail(f"PNG invalide: {p.name}")
    w, h = struct.unpack(">II", data[16:24])
    if w == 0 or h == 0:
        fail(f"PNG dimensions nulles: {p.name}")
    print(f"PNG OK {p.name} {w}x{h}")

for h in sorted(CARTES.glob("*.html")):
    text = h.read_text(encoding="utf-8")
    if 'id="add"' in text and "BEGIN:VCARD" not in text:
        fail(f"{h.name}: bouton vCard présent mais aucun générateur (BEGIN:VCARD)")
    for ref in re.findall(r'(?:href|src)="([^"]+)"', text):
        if ref.startswith(("http://", "https://", "#", "data:", "mailto:", "tel:")):
            continue
        if ref.lower().endswith((".jpg", ".jpeg")):
            continue
        if not (h.parent / ref).exists():
            fail(f"{h.name}: référence locale manquante: {ref}")
    print(f"HTML OK {h.name}")

root_html = ROOT / "index.html"
if root_html.exists():
    text = root_html.read_text(encoding="utf-8")
    for ref in re.findall(r'(?:href|src)="([^"]+)"', text):
        if ref.startswith(("http://", "https://", "#", "data:", "mailto:", "tel:")):
            continue
        if not (ROOT / ref.rstrip("/")).exists():
            fail(f"index.html: référence locale manquante: {ref}")
    print("HTML OK index.html (racine)")

# --- QR codes (rouge #DB0000, URL le-label.org) ---
manifest_path = CARTES / "qr-manifest.json"
if not manifest_path.exists():
    fail("cartes/qr-manifest.json manquant — lancer python3 cartes/make_qr.py")
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
for slug in ("christophe-bonnici", "roxane-gire"):
    entry = manifest.get(slug)
    if not entry:
        fail(f"qr-manifest.json : entrée manquante pour {slug}")
    expected_url = f"https://le-label.org/vcard/{slug}"
    if entry.get("url") != expected_url:
        fail(f"QR {slug} : URL {entry.get('url')!r} != {expected_url!r}")
    for key in ("svg", "png"):
        if not (CARTES / entry[key]).exists():
            fail(f"QR {slug} : fichier manquant {entry[key]}")
    svg_qr_path = CARTES / entry["svg"]
    svg_qr = svg_qr_path.read_text(encoding="utf-8")
    try:
        ET.parse(svg_qr_path)
    except Exception as e:
        fail(f"QR SVG invalide {entry['svg']} : {e}")
    if "#db0000" not in svg_qr.lower():
        fail(f"QR {slug} : #DB0000 absent de {entry['svg']}")
    if not (CARTES / entry["png"]).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
        fail(f"QR PNG invalide : {entry['png']}")
    # le contenu encodé doit correspondre à l'URL (re-génération déterministe)
    try:
        import qrcode
    except ImportError:
        qrcode = None
    if qrcode is not None:
        qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, border=4)
        qr.add_data(expected_url)
        qr.make(fit=True)
        m = qr.get_matrix()
        n = qr.modules_count
        if len(m) == n:
            pad = [False] * (n + 8)
            m = (
                [pad[:] for _ in range(4)]
                + [[False] * 4 + list(row) + [False] * 4 for row in m]
                + [pad[:] for _ in range(4)]
            )
        expected_path = "".join(
            f"M{c} {r}h1v1h-1z" for r, row in enumerate(m) for c, v in enumerate(row) if v
        )
        if expected_path not in svg_qr:
            fail(f"QR {slug} : le path SVG ne correspond pas à {expected_url}")
    # intégration : page HTML + carte SVG
    html = (CARTES / f"{slug}.html").read_text(encoding="utf-8")
    if entry["svg"] not in html:
        fail(f"{slug}.html ne référence pas {entry['svg']}")
    card = (CARTES / f"{slug}.svg").read_text(encoding="utf-8")
    vb = f'0 0 {entry.get("modules")} {entry.get("modules")}'
    if f'viewBox="{vb}"' not in card:
        fail(f"{slug}.svg n'intègre pas le QR (viewBox '{vb}' absent)")
    print(f"QR OK {slug} -> {expected_url} ({entry['svg']}, {entry['png']})")

print("Assets OK")
