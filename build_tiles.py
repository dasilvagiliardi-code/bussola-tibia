#!/usr/bin/env python3
"""Gera a pirâmide de tiles do mapa do Tibia para o Leaflet.

Fonte (licença MIT): https://github.com/tibiamaps/tibia-map-data
O jogo Tibia e seu conteúdo são de CipSoft GmbH. Dê crédito ao TibiaMaps.io e à CipSoft.

Uso:
  pip install pillow
  python build_tiles.py                 # baixa os PNGs e o markers.json da internet
  python build_tiles.py --local ./pngs  # usa PNGs já baixados (floor-07-map.png ...)
  python build_tiles.py --floors 7 6 8  # só alguns andares
"""
import argparse, io, json, math, urllib.request
from pathlib import Path
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
BASE = "https://tibiamaps.github.io/tibia-map-data/"
ORIGIN_X, ORIGIN_Y = 31744, 30976   # coordenada do pixel (0,0) dos PNGs
TS, LEVELS = 256, 4                 # tamanho do tile; níveis de zoom-out (0..4, 4 = resolução nativa)

def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()

def cut(img, out, z):
    w, h = img.size
    for ty in range(math.ceil(h / TS)):
        for tx in range(math.ceil(w / TS)):
            tile = img.crop((tx * TS, ty * TS, min((tx + 1) * TS, w), min((ty + 1) * TS, h)))
            d = out / str(z) / str(tx)
            d.mkdir(parents=True, exist_ok=True)
            tile.save(d / f"{ty}.png", optimize=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--local", help="pasta com floor-XX-map.png")
    ap.add_argument("--floors", type=int, nargs="*", default=list(range(16)))
    ap.add_argument("--out", default="tiles")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(exist_ok=True)
    done, size = [], None
    for f in a.floors:
        name = f"floor-{f:02d}-map.png"
        try:
            raw = (Path(a.local) / name).read_bytes() if a.local else get(BASE + name)
        except Exception as e:
            print(f"[pulado] andar {f}: {e}"); continue
        img = Image.open(io.BytesIO(raw)).convert("RGBA")
        size = size or img.size
        for k in range(LEVELS + 1):                       # k=0: nativo; k>0: reduzido 2^k
            sc = 2 ** k
            im = img if k == 0 else img.resize((max(1, img.width // sc), max(1, img.height // sc)), Image.BOX)
            cut(im, out / str(f), LEVELS - k)
        done.append(f); print(f"[ok] andar {f} ({img.width}x{img.height})")
    if not done:
        raise SystemExit("Nenhum andar gerado.")
    (out / "meta.json").write_text(json.dumps({"width": size[0], "height": size[1], "originX": ORIGIN_X,
                                                "originY": ORIGIN_Y, "levels": LEVELS, "floors": done}))
    if not a.local:
        try:
            Path("data").mkdir(exist_ok=True)
            Path("data/markers.json").write_bytes(get(BASE + "markers.json")); print("[ok] data/markers.json")
        except Exception as e:
            print("[aviso] markers.json não baixado:", e)

main()
