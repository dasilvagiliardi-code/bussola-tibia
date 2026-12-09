# Jeito mais fácil: publicar sem instalar nada (GitHub Pages)

O GitHub gera o mapa e os spawns sozinho, de graça. Você só precisa de uma conta.

1. Crie uma conta em github.com e clique em **New repository** (nome: `bussola-tibia`, marque **Public**).
2. Na página do repositório, clique em **uploading an existing file** e **arraste o conteúdo desta pasta**
   (index.html, build_tiles.py, build_spawns.py, as pastas `data` e `.github`, e o arquivo `.nojekyll`). Clique em **Commit changes**.
3. Vá em **Settings → Pages** e, em **Source**, escolha **GitHub Actions**.
4. Vá na aba **Actions**, abra **Publicar mapa** e clique em **Run workflow**. Espere de 3 a 6 minutos.
5. Quando ficar verde, o endereço do mapa aparece em Settings → Pages (algo como `https://SEUUSUARIO.github.io/bussola-tibia/`).

Pronto: o mapa, as cidades e os monstros aparecem. Se algum passo falhar, abra a aba Actions, clique no passo vermelho e me mande o texto do erro.

---

# Mapa Interativo do Tibia — Bira_naarea

Módulo independente (não altera o site existente). Estilo "Google Maps": zoom progressivo por **tiles**, marcadores,
filtro por level, troca de andar e ficha de cada hunt.

## Tecnologia
- **Leaflet 1.9.4** (via cdnjs) com `L.CRS.Simple`
- Tiles gerados por `build_tiles.py` a partir do **tibia-map-data** (TibiaMaps.io, licença MIT)
- Sem build/frameworks: HTML + JS puro, igual ao site atual

## Como colocar no ar (3 passos)
1. `pip install pillow`
2. `python build_tiles.py` (baixa os 16 andares + `markers.json` e cria `tiles/`).
   Offline: baixe os `floor-XX-map.png` do repositório tibia-map-data e use `--local ./pasta`.
3. Publique esta pasta inteira (`index.html`, `tiles/`, `data/`) em qualquer hospedagem estática
   (GitHub Pages, Netlify, Cloudflare Pages…). Precisa de um servidor — abrir o arquivo com duplo clique não carrega os JSON.
   Teste local: `python -m http.server` e abra http://localhost:8000

**Confira:** o marcador "Thais" deve cair em cima do templo de Thais. Se estiver deslocado, ajuste `ORIGIN_X/ORIGIN_Y`
no `build_tiles.py` e rode de novo.

## Como o zoom funciona
O mapa original tem 1 pixel por tile do jogo. Níveis de zoom-out (0–4) são gerados reduzindo a imagem; ao aproximar além
do nativo o navegador amplia com `image-rendering: pixelated` (pixels nítidos, sem borrar), como o minimapa do jogo.
Cidades aparecem de longe, entradas de hunts em média distância e pontos de interesse com nome só bem de perto.

## Cadastrando coordenadas das hunts (`data/hunts.json`)
Cada hunt já está listada (130). Para ela aparecer no mapa, preencha:
```json
{ "id": "rotworms-liberty-bay-darashia", "name": "Rotworms Liberty Bay/Darashia", "minLevel": 8,
  "vocations": ["knight","paladin"], "exp": 35, "loot": 5, "city": "Darashia",
  "coords": { "x": 33200, "y": 32400, "z": 7 },
  "monsters": ["Rotworm", "Carrion Worm"],
  "route": ["Saia do DP…", "Vá para…"], "image": "img/rotworm.png" }
```
Pegue `x,y,z` clicando com o botão direito no mapa (copia as coordenadas) ou no tibiamaps.io.
`exp`/`loot` em milhares (k). `image` é opcional (use imagens que você tenha direito de usar).

## Créditos e licença
Dados do mapa: TibiaMaps.io / tibia-map-data (MIT). Tibia é © CipSoft GmbH — mantenha os créditos (já aparecem no rodapé do mapa)
e confira os termos de uso da CipSoft para sites de fãs.

## Bússola (onde cada criatura nasce)
Digite uma criatura no campo **🧭 Bússola** do topo. O mapa mostra círculos amarelos nos locais de spawn (quanto maior, mais spawns
naquele ponto) e leva a câmera para o maior deles. Os dados saem do arquivo de spawns do projeto **Canary** (GPL-2.0):

    python build_spawns.py --file otservbr-monster.xml     # arquivo baixado
    python build_spawns.py                                 # tenta baixar do GitHub

Isso cria `data/spawns.json`. Se o link do GitHub mudar, passe o link raw correto com `--url`.

## Vídeos e rotas
Hunts com `video`, `route`, `supplies` e `imbuements` preenchidos mostram o botão "Assistir no YouTube" e o passo a passo na ficha.
Mantenha os créditos ao criador do vídeo e à fonte dos dados (campos `channel` e `source`).

## Layout da Bússola (novo)
- **Busca única** no canto superior esquerdo: digite uma criatura (aparece o sprite dela em cada spawn), um lugar (cidade) ou uma hunt.
- **Controles à direita:** zoom, andar (0 = térreo, +1 acima, -1 abaixo), tela cheia e camadas (cidades, pontos de interesse, hunts).
- **Dock de hunts embaixo:** filtros por level (usa as faixas 1, 50, 100… 1000), vocação e criatura; cartões com vídeo, vocações e XP/h.
  Os primeiros 26 cartões ganham letras (A, B, C…) e o mesmo pino com letra aparece no mapa, se a hunt tiver coordenada.
- Os **sprites das criaturas** vêm de static.tibia.com (imagem da CipSoft carregada direto, sem copiar para o seu servidor). Se alguma não carregar, o mapa mostra só o ponto amarelo.

## Painel de baixo: "＋ Criatura" e "Filtros"
- **＋ Criatura** abre uma lista com busca; ao escolher, o mapa mostra **só** essa criatura (e as hunts onde ela aparece). Dá para somar várias.
- **Filtros**: vocação, só hunts com vídeo, só hunts com coordenada. O número ao lado mostra quantos filtros estão ativos.
- Sem `spawns.json` o filtro por criatura continua funcionando nos cartões de hunts; os sprites no mapa dependem do arquivo.
