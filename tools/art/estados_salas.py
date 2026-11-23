"""Estados pintados das salas (design/gdd/salas-pintadas.md §3, regra 17).

Pedido do usuário (2026-11-23): "parece que a imagem só foi colada dentro do
cenário... se faz parte do contexto do jogo e eu passo por um determinado
momento que aquele portão está fechado, a porta dele tem que estar fechada.
Se depois eu vou pegar uma chave para abrir, aí sim essa porta abre e
permanece aberta."

A pintura mostra cada porta num estado; esta ferramenta faz o outro a partir
da própria pintura, para o jogo trocar um pelo outro em vez de colar uma
barreira por cima:

- "aberta": as folhas abertas para dentro, um corredor em perspectiva feito
  das pedras da própria sala e a sala seguinte acesa no fundo.
- "aberta" de uma parede rachada: o buraco que a bomba abre, com entulho.
- "fechada": para uma passagem pintada aberta que o jogo ainda fecha, as
  folhas de madeira fechadas pintadas na torre (porta de baixo da
  antecâmara), no tamanho do vão.

Grava assets/art/salas/estados/<sala>__<porta>_<estado>.png (o recorte do
vão) e assets/data/estados-salas.json: sala -> id da porta -> {"pintada":
estado que a pintura mostra, "<estado>": {"textura", "pos"}}. Coordenadas
em pixels do jogo (o fundo já reduzido). Chamado por gerar_salas.py.
"""

import json
import os

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "art", "salas", "estados")
DATA = os.path.join(ROOT, "assets", "data", "estados-salas.json")

# sala -> [(id da porta, nome curto, estado pintado, arco do vão (x0, x1,
# topo, começo da reta, pé), caixa de chão e caixa de parede para as
# pedras do corredor)].
ESTADOS = {
    "t00_base": [("door.t00_base.t01_guardas", "cadeado", "fechada",
                  (278, 364, 19, 46, 127), (380, 200, 560, 250), (380, 200, 560, 250))],
    "t01_guardas": [("door.t01_guardas.t02_oficina", "norte", "fechada",
                     (288, 353, 26, 52, 118), (420, 236, 560, 266), (420, 236, 560, 266))],
    "t04_pesos": [("door.t04_pesos.t05_sinos", "norte", "fechada",
                   (294, 346, 28, 50, 88), (300, 100, 340, 130), (300, 100, 340, 130))],
    "t05_sinos": [("door.t05_sinos.t06_marco", "norte", "fechada",
                   (298, 344, 30, 50, 90), (300, 140, 420, 200), (300, 140, 420, 200))],
    "t06_marco": [("door.t06_marco.t07_igris", "norte", "fechada",
                   (291, 349, 30, 52, 93), (380, 160, 540, 200), (380, 160, 540, 200)),
                  ("door.t05_sinos.t06_marco", "sul", "fechada",
                   (283, 357, 288, 316, 356), (380, 160, 540, 200), (380, 160, 540, 200)),
                  ("door.t06_marco.t08_mirante", "mirante", "fechada",
                   (474, 549, 288, 316, 356), (380, 160, 540, 200), (380, 160, 540, 200))],
    "t02_oficina": [("door.t01_guardas.t02_oficina", "sul", "fechada",
                     (287, 353, 272, 300, 349), (380, 200, 500, 240), (380, 200, 500, 240))],
    "t03_treino": [("door.t03_treino.t04_pesos", "norte", "fechada",
                    (299, 341, 11, 24, 47), (300, 52, 340, 70), (300, 52, 340, 70))],
    "v00_oficina": [("door.v00_oficina.v01_praca", "rua", "fechada",
                     (292, 347, 291, 314, 362), (250, 262, 300, 290), (250, 262, 300, 290))],
    "v01_praca": [("door.v00_oficina.v01_praca", "oficina", "fechada",
                   (169, 194, 52, 63, 93), (240, 200, 300, 240), (240, 200, 300, 240))],
}

# Passagens pintadas abertas que o jogo fecha até uma condição: sala ->
# [(id da porta, nome curto, x0, x1 do vão, pé do portão)]. O portão
# ocupa a largura do vão e tem a altura da porta de origem nessa escala.
FECHADAS = {
    "r02_bomba": [("door.r02_bomba.r03_poco", "sul", 264, 338, 366)],
    "t00_base": [("door.t07_igris.t00_base", "leste", 480, 544, 366)],
    "t01_guardas": [("door.t01_guardas.t03_treino", "leste", 470, 540, 366)],
    "t07_igris": [("door.t07_igris.t00_base", "oeste", 122, 172, 367)],
    "v01_praca": [("door.v01_praca.r00_estrada", "estrada", 290, 340, 52)],
}
# Paredes rachadas que a bomba abre: sala -> [(id da porta, nome curto, centro
# x do buraco, pé, largura, altura, caixa da parede de onde sai o entulho)].
QUEBRADAS = {
    "r03_poco": [("door.r03_poco.r04_adega", "rachadura", 336, 124, 40, 50, (284, 84, 316, 108))],
}

# A porta fechada de origem: sala e arco (x0, x1, topo, começo da reta, pé)
# das folhas com o batente de madeira.
FONTE_FECHADA = ("t06_marco", (281, 359, 282, 316, 357))

# Portas sem trava que a pintura mostra fechadas abrem só com Yggnus perto
# (como uma porta de casa); as com trava, uma vez abertas, ficam abertas.
PERTO = {"door.v00_oficina.v01_praca", "door.t03_treino.t04_pesos"}
# Até quantas células do meio do vão uma porta PERTO abre (gravado no json
# como "_alcance_perto"; menos de 1,5 abre em cima de Yggnus, mais de 4
# abre de longe demais).
ALCANCE_PERTO = 2.5


def mascara_arco(size, x0, x1, top, spring, bottom):
    """Máscara booleana (altura × largura) de um vão em arco: meia elipse de
    top até spring em cima de um retângulo até bottom."""
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    d.rectangle([x0, spring, x1, bottom], fill=255)
    d.ellipse([x0, top, x1, spring + (spring - top)], fill=255)
    return np.asarray(m) > 0

def _amostra(a, caixa):
    """O pedaço (x0, y0, x1, y1) da imagem a, para texturas de pedra."""
    x0, y0, x1, y1 = caixa
    return a[y0:y1, x0:x1]

def porta_aberta(fundo, arco, chao, parede, folha=22, fresta=9, luz=(255, 190, 110)):
    """A pintura com a porta aberta: corredor em perspectiva com o chão e as
    paredes feitos das pedras da própria sala, uma passagem acesa no fundo e
    as folhas vistas de lado nos batentes."""
    x0, x1, top, spring, bottom = arco
    im = fundo.convert("RGB")
    a = np.asarray(im).astype(float)
    H, W = a.shape[:2]
    m = mascara_arco((W, H), x0, x1, top, spring, bottom)
    tc = _amostra(a, chao); tp = _amostra(a, parede)
    cx = (x0 + x1) / 2.0
    wd = x1 - x0; hd = bottom - top
    # Boca do fundo (a passagem acesa).
    fw = wd * 0.30; fb = bottom - hd * 0.34; fh = hd * 0.40
    fx0, fx1, fy0 = cx - fw / 2, cx + fw / 2, fb - fh
    out = a.copy()
    for y in range(top, bottom + 1):
        for x in range(x0, x1 + 1):
            if not m[y, x]:
                continue
            # Profundidade de cada superfície (0 na porta, 1 no fundo).
            if y >= fb:  # chão
                z = (bottom - y) / max(1, bottom - fb)
                half = wd / 2 + z * (fw / 2 - wd / 2)
                if abs(x - cx) <= half:
                    d = 1 / (1.0 - 0.8 * z)
                    tx = int(((x - cx) / half * 0.5 + 0.5) * (tc.shape[1] - 1))
                    ty = int((d * 9) % tc.shape[0])
                    c = tc[ty, tx] * (0.30 + 0.40 * z)
                    out[y, x] = c
                    continue
            r = fw / 2
            arco_y = fy0 + r * 0.7
            dentro = fx0 <= x <= fx1 and fy0 <= y < fb and (
                y >= arco_y or ((x - cx) / r) ** 2 + ((y - arco_y) / (r * 0.7)) ** 2 <= 1)
            if dentro:
                # A sala seguinte, acesa: mais clara embaixo, borda escura.
                v = (y - fy0) / fh
                borda = min(x - fx0, fx1 - x) < 1.5
                out[y, x] = np.array(luz) * (0.40 + 0.40 * v) * (0.6 if borda else 1.0)
                continue
            # Paredes laterais e teto.
            if x < fx0:
                z = (x - x0) / max(1, fx0 - x0); lado = 0
            elif x > fx1:
                z = (x1 - x) / max(1, x1 - fx1); lado = 1
            else:
                z = (y - top) / max(1, fy0 - top); lado = 2
            z = min(max(z, 0.0), 1.0)
            d = 1 / (1.0 - 0.8 * z)
            if lado < 2:
                tx = int((d * 7) % tp.shape[1])
                ty = int(((y - top) % tp.shape[0]))
                c = tp[ty, tx] * (0.16 + 0.30 * z)
            else:
                c = np.array([16.0, 10, 20]) * (0.8 + 0.6 * z)
            out[y, x] = c
    # Luz quente que sai do fundo pelo chão.
    ys, xs = np.mgrid[0:H, 0:W]
    halo = np.exp(-(((xs - cx) / (wd * 0.32)) ** 2 + ((ys - fb) / (hd * 0.22)) ** 2)) * m * (ys >= fb - 2)
    out += (np.array(luz) * 0.30)[None, None] * halo[..., None]
    # Folhas abertas, de lado, nos batentes.
    for lado in (0, 1):
        if lado == 0:
            tira = im.crop((x0, top, x0 + folha, bottom))
        else:
            tira = im.crop((x1 - folha, top, x1, bottom)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        t_a = np.asarray(tira.resize((fresta, bottom - top), Image.Resampling.BOX)).astype(float) * 0.6
        if lado == 1:
            t_a = t_a[:, ::-1]
        xa = x0 if lado == 0 else x1 - fresta
        mm = m[top:bottom, xa:xa + fresta, None]
        out[top:bottom, xa:xa + fresta] = np.where(mm, t_a, out[top:bottom, xa:xa + fresta])
    return Image.fromarray(out.clip(0, 255).astype(np.uint8))


def porta_fechada(fonte, x0, x1, pe):
    """As folhas fechadas de FONTE_FECHADA no tamanho do vão: devolve a peça
    RGBA (fora do arco transparente) e o canto de cima à esquerda."""
    _, arco = FONTE_FECHADA
    ax0, ax1, top, _spring, bottom = arco
    m = Image.fromarray((mascara_arco(fonte.size, *arco) * 255).astype(np.uint8))
    peca = fonte.convert("RGBA")
    peca.putalpha(m)
    peca = peca.crop((ax0, top, ax1 + 1, bottom + 1))
    w = x1 - x0 + 1
    h = round(peca.height * w / peca.width)
    peca = peca.resize((w, h), Image.Resampling.LANCZOS)
    a = np.asarray(peca).copy()
    a[..., 3] = np.where(a[..., 3] > 128, 255, 0)  # borda dura de pixel art
    return Image.fromarray(a), (x0, pe - h + 1)


def parede_quebrada(fundo, cx, pe, larg, alt, pedra, seed=7):
    """A parede rachada depois da bomba: um buraco de contorno irregular no
    lugar da rachadura pintada, a face da pedra quebrada clara do lado da luz,
    o túnel escuro com um brilho frio no fundo e entulho da própria parede
    no chão. Devolve a peça RGBA e o canto de cima à esquerda."""
    rng=np.random.default_rng(seed)
    a = np.asarray(fundo.convert('RGB')).astype(float)
    x0=int(cx-larg/2-6); x1=int(cx+larg/2+6); y0=int(pe-alt-6); y1=int(pe+12)
    yy,xx=np.mgrid[y0:y1,x0:x1].astype(float)
    # Contorno irregular: raio por ângulo, com saltos de pedra.
    ang = np.arctan2(-(yy - pe) / alt, (xx - cx) / (larg / 2))  # 0..pi acima
    n = 24
    jit = rng.uniform(-0.12, 0.12, n + 1)
    k=np.clip((ang/np.pi*n).astype(int),0,n)
    r=np.hypot((xx-cx)/(larg/2),(yy-pe)/alt)
    lim=1+jit[k]
    dentro=(r<lim)&(yy<=pe)
    borda=(r<lim+0.16)&(yy<=pe+1)&~dentro
    out=a[y0:y1,x0:x1].copy()
    # Interior: escuro, um pouco mais claro embaixo (chão do túnel).
    v=np.clip((yy-(pe-alt))/alt,0,1)
    fundo_c=np.array([20,13,20])*(1-v)[...,None]+np.array([46,32,36])*v[...,None]
    # Um brilho frio vindo de dentro, no fundo do túnel.
    g=np.exp(-(((xx-cx)/(larg*0.18))**2+((yy-(pe-alt*0.35))/(alt*0.22))**2))
    fundo_c+= np.array([40,46,70])[None,None]*g[...,None]
    out=np.where(dentro[...,None],fundo_c,out)
    # Borda: face da pedra quebrada, clara em cima/esquerda (luz da sala).
    lado=np.where(xx<cx,1.35,1.1)
    out=np.where(borda[...,None],out*lado[...,None],out)
    # Sombra fina dentro da borda.
    sombra=(r<lim)&(r>lim-0.10)&(yy<=pe)
    out=np.where(sombra[...,None],out*0.5,out)
    # Entulho no chão: pedaços da parede caídos.
    entulho = a[pedra[1]:pedra[3], pedra[0]:pedra[2]]
    for i in range(9):
        w=rng.integers(3,7); h=rng.integers(2,4)
        px=int(cx+rng.uniform(-larg*0.7,larg*0.7)-x0); py=int(pe+rng.uniform(1,9)-y0)
        if py+h+1>=out.shape[0] or px<1 or px+w+1>=out.shape[1]: continue
        sy = rng.integers(0, max(1, entulho.shape[0] - h))
        sx = rng.integers(0, max(1, entulho.shape[1] - w))
        out[py+h, px:px+w]*=0.55  # sombra
        out[py:py+h, px:px+w]=entulho[sy:sy+h, sx:sx+w]*1.15
        out[py, px:px+w]=out[py,px:px+w]*1.2
    alpha=np.ones(out.shape[:2])*255
    im=Image.fromarray(np.dstack([out.clip(0,255),alpha]).astype(np.uint8),'RGBA')
    return im,(x0,y0)

def gerar(fundos):
    """Grava os estados de cada porta listada em ESTADOS e o json."""
    os.makedirs(OUT, exist_ok=True)
    dados = {}
    for room_id, portas in ESTADOS.items():
        fundo = fundos[room_id]
        for door_id, nome, pintada, arco, chao, parede in portas:
            x0, x1, top, _spring, bottom = arco
            aberta = porta_aberta(fundo, arco, chao, parede)
            m = Image.fromarray((mascara_arco(fundo.size, *arco) * 255).astype(np.uint8))
            peca = aberta.convert("RGBA")
            peca.putalpha(m)
            caixa = (x0, top, x1 + 1, bottom + 1)
            textura = "%s__%s_aberta" % (room_id, nome)
            peca.crop(caixa).save(os.path.join(OUT, textura + ".png"))
            dados.setdefault(room_id, {})[door_id] = {
                "pintada": pintada, "perto": door_id in PERTO,
                "aberta": {"textura": textura, "pos": [x0, top]}}
    for door_id in PERTO:  # só porta sem trava abre ao chegar perto
        for room_id in ESTADOS:
            with open(os.path.join(ROOT, "assets", "data", "maps", room_id + ".json"), encoding="utf-8") as f:
                for porta in json.load(f)["doors"]:
                    assert porta["id"] != door_id or not porta.get("gate"), door_id + " tem trava"
    dados["_alcance_perto"] = ALCANCE_PERTO
    fonte = fundos[FONTE_FECHADA[0]]
    for room_id, portas in FECHADAS.items():
        for door_id, nome, x0, x1, pe in portas:
            peca, (px, py) = porta_fechada(fonte, x0, x1, pe)
            textura = "%s__%s_fechada" % (room_id, nome)
            peca.save(os.path.join(OUT, textura + ".png"))
            dados.setdefault(room_id, {})[door_id] = {
                "pintada": "aberta", "perto": False,
                "fechada": {"textura": textura, "pos": [px, max(0, py)]}}
    for room_id, portas in QUEBRADAS.items():
        for door_id, nome, cx, pe, larg, alt, pedra in portas:
            peca, (px, py) = parede_quebrada(fundos[room_id], cx, pe, larg, alt, pedra)
            textura = "%s__%s_aberta" % (room_id, nome)
            peca.save(os.path.join(OUT, textura + ".png"))
            dados.setdefault(room_id, {})[door_id] = {
                "pintada": "fechada", "perto": False,
                "aberta": {"textura": textura, "pos": [px, py]}}
    with open(DATA, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    return dados
