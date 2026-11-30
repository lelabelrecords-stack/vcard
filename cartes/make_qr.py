#!/usr/bin/env python3
"""Régénère uniquement les QR codes des cartes de visite (SVG + PNG).

Usage : pip install -r requirements.txt && python3 cartes/make_qr.py

Chaque QR embarque l'URL de la carte de la personne sur le domaine du site
(https://le-label.org/vcard/<slug>), tracé en rouge marque #DB0000 sur blanc
(correction d'erreur H, zone calme de 4 modules). Voir cartes/qr-manifest.json.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from build import generate_qr  # noqa: E402

if __name__ == "__main__":
    generate_qr()
