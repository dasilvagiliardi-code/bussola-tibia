#!/usr/bin/env python3
"""Gera data/spawns.json (onde cada criatura nasce) para a Bússola do mapa.

Fonte: arquivo de spawns do projeto open source Canary (opentibiabr/canary, GPL-2.0).
Formato do XML: <spawn centerx= centery= centerz= radius=> <monster name= x= y= [z=] /> ...
As posições são agrupadas em células de 16x16 tiles para o arquivo ficar leve.

Uso:
  python build_spawns.py --file otservbr-monster.xml   # arquivo local
  python build_spawns.py --url <link raw do xml>       # baixa da internet
Se o link padrão mudar no GitHub, abra o repositório opentibiabr/canary, procure o arquivo
*monster.xml dentro de data-otservbr-global/world e passe o link raw em --url.
"""
import argparse, json, urllib.request, collections
import xml.etree.ElementTree as ET

DEFAULT = "https://raw.githubusercontent.com/opentibiabr/canary/main/data-otservbr-global/world/otservbr-monster.xml"
CELL = 16

API = "https://api.github.com/repos/opentibiabr/canary/contents/data-otservbr-global/world"

def find_urls():
    """Lista os arquivos *monster.xml da pasta world do Canary pela API do GitHub."""
    data = json.loads(urllib.request.urlopen(urllib.request.Request(API, headers={"User-Agent": "bussola"}), timeout=60).read())
    return [f["download_url"] for f in data if f["name"].lower().endswith(".xml") and "monster" in f["name"].lower() and "custom" not in f["name"].lower()]

def collect(raw, cells):
    root = ET.fromstring(raw)
    for sp in root.iter():
        if "centerx" not in sp.attrib:
            continue
        cx, cy, cz = int(sp.get("centerx")), int(sp.get("centery")), int(sp.get("centerz", 7))
        for m in sp:
            name = m.get("name")
            if not name:
                continue
            x, y, z = cx + int(m.get("x", 0)), cy + int(m.get("y", 0)), int(m.get("z", cz))
            cells[name.strip()][(x // CELL * CELL + CELL // 2, y // CELL * CELL + CELL // 2, z)] += 1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", help="XML local"); ap.add_argument("--url", help="link raw do XML")
    ap.add_argument("--out", default="data/spawns.json")
    a = ap.parse_args()
    cells = collections.defaultdict(lambda: collections.defaultdict(int))
    if a.file:
        collect(open(a.file, "rb").read(), cells)
    else:
        urls = [a.url] if a.url else []
        if not urls:
            try:
                urls = find_urls()
            except Exception as e:
                print("[aviso] API do GitHub falhou:", e); urls = [DEFAULT]
        for u in urls:
            try:
                collect(urllib.request.urlopen(u, timeout=120).read(), cells); print("[ok]", u)
            except Exception as e:
                print("[pulado]", u, e)
    if not cells:
        raise SystemExit("Nenhum spawn encontrado. Passe --file ou --url com o XML de monstros.")
    out = {n: [[x, y, z, c] for (x, y, z), c in sorted(v.items(), key=lambda kv: -kv[1])] for n, v in sorted(cells.items())}
    Path_out = a.out
    import os; os.makedirs(os.path.dirname(Path_out) or ".", exist_ok=True)
    json.dump(out, open(Path_out, "w"), separators=(",", ":"))
    print(f"{len(out)} criaturas, {sum(len(v) for v in out.values())} pontos -> {Path_out}")

main()
