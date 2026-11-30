# vCard — Le Label Records

Carte de visite du **Le Label Records** au format [vCard 4.0 (RFC 6350)](https://www.rfc-editor.org/rfc/rfc6350) : [le-label-records.vcf](le-label-records.vcf).

- Dépôt GitHub : [lelabelrecords-stack/vcard](https://github.com/lelabelrecords-stack/vcard)
- Site : [https://le-label.org](https://le-label.org)

## Contenu de la vCard

- Nom / organisation : Le Label Records (label indépendant, Nîmes)
- E-mails : `le.label.contact@gmail.com` (contact) et `lelabel@le-label.org` (démos)
- Adresse : 8 rue Nationale, 30000 Nîmes, France
- URLs : site `le-label.org` et dépôt GitHub `lelabelrecords-stack/vcard`
- Réseaux : Bandcamp, Linktree, YouTube

## Import du fichier .vcf

- **iOS / macOS** : ouvrir `le-label-records.vcf` → « Ajouter à un contact »
- **Android** : Contacts → Importer → sélectionner le fichier `.vcf`
- **Thunderbird / Outlook** : importer le fichier `.vcf` dans le carnet d'adresses

Le fichier utilise des fins de ligne CRLF et des lignes pliées à 75 octets, conformément au RFC 6350.

## Cartes de visite digitales (`cartes/`)

Cartes minimalistes de **Christophe Bonnici** (co-fondateur) et **Roxane Gire** (co-fondatrice), aux couleurs du site (`#db0000` sur blanc, bordures 1 px, Archivo / Archivo Black, logo contour) :

```
cartes/
├── index.html                  # les deux cartes
├── christophe-bonnici.html     # carte digitale + bouton « Ajouter aux contacts »
├── roxane-gire.html
├── christophe-bonnici.svg/.png # carte statique (1080×1350, PNG 2160×2700)
├── roxane-gire.svg/.png
├── christophe-bonnici.vcf      # vCard 4.0 importable
├── roxane-gire.vcf
├── assets/logo-contour-rouge.svg
├── assets/apple-touch-icon.png   # icône écran d'accueil iOS (180x180, fond blanc + logo rouge #DB0000)
├── assets/apple-touch-icon.svg   # source SVG de l'icône
├── fonts/*.woff2               # Archivo auto-hébergée
├── build.py                    # régénère .svg/.html/.vcf + QR
├── make_qr.py                  # régénère seulement les QR codes
├── christophe-bonnici-qr.svg/.png  # QR vers le-label.org/vcard/christophe-bonnici
├── roxane-gire-qr.svg/.png         # QR vers le-label.org/vcard/roxane-gire
└── qr-manifest.json            # URL embarquée dans chaque QR
```

Le bouton **« Ajouter à mes contacts »** de chaque page HTML pointe directement vers le fichier `.vcf` (vCard 4.0 : CRLF, lignes pliées à 75 octets) : sur smartphone, le téléchargement s'ouvre dans l'app Contacts pour un import en un geste. Si `cartes/<slug>.jpg` (ou `.png`) est présent, la photo est embarquée dans la vCard (`PHOTO;TYPE=JPEG;ENCODING=b`, base64 brut) et affichée sur la carte.

### Ajouter les photos

1. Déposer `cartes/christophe-bonnici.jpg` et `cartes/roxane-gire.jpg`.
2. `python3 cartes/build.py` → régénère `.vcf` (avec `PHOTO`), `.svg`, `.html`.
3. Re-rendre les PNG (2×) depuis les SVG avec n'importe quel rasteriseur SVG (rsvg-convert, Inkscape, sharp…).

## QR codes

Chaque personne a un **QR code** (SVG vectoriel + PNG) qui redirige vers sa carte sur le domaine du site, tracé en **rouge marque `#DB0000`** sur blanc (correction d'erreur H, zone calme de 4 modules) :

- Christophe Bonnici : `https://le-label.org/vcard/christophe-bonnici` → `cartes/christophe-bonnici-qr.svg` / `.png`
- Roxane Gire : `https://le-label.org/vcard/roxane-gire` → `cartes/roxane-gire-qr.svg` / `.png`

Les QR sont générés par `cartes/make_qr.py` (ou `python3 cartes/build.py`) après `pip install -r requirements.txt` (`qrcode` + `Pillow`), embarqués dans chaque carte SVG/HTML, listés dans `cartes/qr-manifest.json` et vérifiés en CI (couleur `#DB0000`, URL embarquée, présence dans la page et la carte).

## Hébergement sur Cloudflare Pages

Le dépôt est 100 % statique (aucun build) et prêt à être servi tel quel par **Cloudflare Pages** :

- `wrangler.jsonc` : `pages_build_output_dir: "."` — le dépôt est servi à la racine, `index.html` redirige vers `cartes/`.

Configuration (dashboard Cloudflare, après merge de la PR #1 sur `main`) :

1. Workers & Pages → Create application → Pages → Connect to Git → dépôt `lelabelrecords-stack/vcard`, branche `main`.
2. Build settings : **Build command** vide, **Build output directory** = `.`
3. Premier déploiement → URL `https://<projet>.pages.dev` ; domaine perso optionnel (ex. `vcard.le-label.org`) via Custom domains.

Alternative : servir les cartes sous `https://le-label.org/vcard/` via le projet Pages existant du dépôt `website`.

## CI

`.github/workflows/validate-vcard.yml` valide à chaque PR et push sur `main` :
- tous les `.vcf` (CRLF, lignes ≤ 75 octets, `BEGIN:VCARD`/`VERSION:4.0`/`FN`/`UID`/`END:VCARD`) via `.github/scripts/validate_vcard.py` ;
- les assets des cartes (SVG bien formés, PNG valides, références locales des HTML, QR codes `#DB0000` dont le contenu correspond à leur URL `le-label.org`) via `.github/scripts/validate_assets.py`.
