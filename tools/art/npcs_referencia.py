"""NPCs no padrão dos personagens principais.

Pedidos do usuário: "ainda existem NPCs que estão fora do padrão gráfico"
(2026-11-14) e, sobre o primeiro redesenho, reduzido direto da referência:
"ficou muito estranho a imagem desse NPC, deixe todos mais elaborados assim
como o personagem principal" (2026-11-15).

A referência (design/art/referencias/personagens/) é uma figura de corpo
inteiro, alta: reduzida a 40 px, o rosto vira 5 px e some. Por isso cada NPC
é desenhado à mão, pixel a pixel, nas proporções de Yggnus (cabeça grande,
uns 16 px de 41, rosto de 14 px com olhos de 2 × 2 px), com a paleta e as
peças da referência e o mesmo contorno escuro de 1 px. Grava
assets/art/personagens/npc_<nome>.png; o mapa liga a entidade com
"look": "<nome>" e Room desenha a figura em pé na célula.

- exodia: a inventora da referência 21: cabelo grisalho cacheado com laço
  azul e engrenagem, óculos redondos de latão, vestido azul, avental
  laranja com bolso de ferramentas, lampião na cintura e o braço de latão
  na cintura.
- mecanica: a Mecânica do Cais da bomba d'água (sem referência própria):
  outra pessoa com a mesma roupa de trabalho, de lenço vermelho de bolinhas,
  cabelo castanho, sem óculos, vestido verde, avental de couro e uma chave
  de aço na mão.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image  # noqa: E402

from recorte import contorno  # noqa: E402

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "art", "personagens")

# Cores da referência 21. Cabelo A/B/C (luz, meio, sombra), pele S/T/U,
# olho e, branco w/x, latão g/G/Y, boca m, bochecha r, vestido N/M/O,
# avental a/b/c, couro l/L, botas k/j.
PALETA = {
    "A": (208, 200, 210), "B": (158, 146, 164), "C": (102, 90, 114),
    "S": (168, 106, 68), "T": (130, 78, 50), "U": (90, 52, 36),
    "e": (30, 18, 24), "w": (242, 234, 214), "x": (196, 176, 150),
    "g": (240, 196, 84), "G": (170, 118, 40), "Y": (255, 240, 160),
    "m": (84, 28, 34), "r": (190, 96, 76),
    "N": (96, 92, 176), "M": (62, 56, 128), "O": (38, 32, 82),
    "a": (234, 162, 62), "b": (198, 120, 42), "c": (142, 80, 30),
    "l": (124, 72, 42), "L": (82, 46, 28), "k": (134, 78, 48), "j": (86, 48, 32),
}

# A Mecânica troca as cores: cabelo castanho, lenço R/Q, vestido verde,
# avental de couro, aço no lugar do latão.
PALETA_MECANICA = dict(PALETA, **{
    "A": (112, 72, 46), "B": (84, 52, 34), "C": (58, 36, 26),
    "R": (198, 62, 54), "Q": (140, 38, 40),
    "N": (98, 152, 94), "M": (64, 112, 70), "O": (40, 74, 50),
    "a": (178, 126, 82), "b": (142, 96, 60), "c": (100, 64, 40),
    "g": (198, 202, 212), "G": (130, 136, 150), "Y": (240, 242, 248),
    "S": (192, 132, 92), "T": (152, 98, 68), "U": (108, 64, 44),
})

EXODIA = [
    "..........BCAB.BAB..........",
    "........BCAABACBAAABB..MMM..",
    "......BAACBAABACAABAAB.MNNM.",
    ".....BACBAABCAABAACAABMgYgM.",
    "....CBAABACBBAACABAAABMGgM..",
    "....BACBAABCBACBAABCABBMNM..",
    "...CBAACBBCCBCCBCCBBCAAB.OM.",
    "...BAACTSSSSSSSSSSSSTCAAB.MO",
    "...BAACSSSSSSSSSSSSTTCBAB.MO",
    "..CBAACSSgggSSSSgggTTCBAAB.O",
    "..BAAACSgweegGGgeewgTCBAAB..",
    "..BAAACSgSeegTTgeeSgTCBAAC..",
    "..CBAACSSgggSSSSgggTTgCBAB..",
    "...BAAgTSrSSSTTSSSrTTgCBC...",
    "...CBA.UTSSSSmmSSSSTU.BAC...",
    "....CC..UTTSSSSSSTTU..CC....",
    ".........xwwUTTUwwx.........",
    ".......NMMxwwwwwwxMMN.......",
    ".....NNMMlxxwwwwxxlMMNN.....",
    "....NNMMMlaaaGgaaalMMOMNN...",
    "...SNNMMMlaabgYgbaalMOMMNN..",
    "..SSNNMMMlaaabGbaaalMNOMgGg.",
    "..STNNMOMlaaaaaaaaalMNOgYGg.",
    "..TTUNMOMlbaaaaaaablMNOgGgG.",
    "...UNMMOLLLLLggLLLLLMOOgGg..",
    "...CgGMMlbBwGBcaaablMOOOGG..",
    "..gYgGMMlbcwwcaaaablMOMO....",
    "..GgYGMMlbccLcaaacblNOMO....",
    "...gGgOMlbaaaaaaaccLNNOO....",
    "....lOOMlbbaaaaaaccLNOOO....",
    "....LNOMlbbbaaaaacclMNOO....",
    "...NNNMMlcbbbbbbbcclMONNO...",
    "...NNMMMlccbbbbbbccLMONNO...",
    "..NNNMMMLcccccccccLLMOMNNO..",
    "..NMNgMMMOLLLLLLLLOMMgOMNO..",
    "..OMNMMgMMMMMMMMMMMMgOMMMO..",
    "...OOOOOOMOOOOOOOOMOOOOOO...",
    "......xxwwxx....xxwwxx......",
    ".......jkkkj....jkkkj.......",
    "......jkkkkj....jkkkkj......",
    "......jjjjjj....jjjjjj......",
]

MECANICA = [
    "..........QRRRRQ............",
    "........QRRRRRRRRQ..........",
    "......QRRRwRRRRRwRRQ........",
    ".....QRRRRRRRwRRRRRRQ.......",
    "....CBQQRRRRRRRRRRQQBC.RQ...",
    "....BACBQQQQQQQQQQQBABRRQ...",
    "...CBAACBBCCBCCBCCBBCAAB.Q..",
    "...BAACTSSSSSSSSSSSSTCAAB...",
    "...BAACSSSSSSSSSSSSTTCBAB...",
    "..CBAACSSUUSSSSSUUSTTCBAAB..",
    "..BAAACSSeeSSSSSeeSTTCBAAB..",
    "..BAAACSSewSSTTSewSTTCBAAC..",
    "..CBAACSSSSSSSSSSSTTTCBAB...",
    "...BAA.TSrSSSTTSSSrTT.CBC...",
    "...CBA.UTSSSSmmSSSSTU.BAC...",
    "....CC..UTTSSSSSSTTU..CC....",
    ".........xwwUTTUwwx.........",
    ".......NMMxwwwwwwxMMN.......",
    ".....NNMMlxxwwwwxxlMMNN.....",
    "....NNMMMlaaaGgaaalMMOMNN...",
    "...SNNMMMlaabgYgbaalMOMMNN..",
    "..SSNNMMMlaaabGbaaalMNOMgGg.",
    "..STNNMOMlaaaaaaaaalMNOgYGg.",
    "..TTUNMOMlbaaaaaaablMNOgGgG.",
    "...UNMMOLLLLLggLLLLLMOOgGg..",
    "...CgGMMlbBwGBcaaablMOOOGG..",
    "..gYgGMMlbcwwcaaaablMOMO....",
    "..GgYGMMlbccLcaaacblNOMO....",
    "...gGgOMlbaaaaaaaccLNNOO....",
    "....lOOMlbbaaaaaaccLNOOO....",
    "....LNOMlbbbaaaaacclMNOO....",
    "...NNNMMlcbbbbbbbcclMONNO...",
    "...NNMMMlccbbbbbbccLMONNO...",
    "..NNNMMMLcccccccccLLMOMNNO..",
    "..NMNgMMMOLLLLLLLLOMMgOMNO..",
    "..OMNMMgMMMMMMMMMMMMgOMMMO..",
    "...OOOOOOMOOOOOOOOMOOOOOO...",
    "......xxwwxx....xxwwxx......",
    ".......jkkkj....jkkkj.......",
    "......jkkkkj....jkkkkj......",
    "......jjjjjj....jjjjjj......",
]

FIGURAS = {"exodia": (EXODIA, PALETA), "mecanica": (MECANICA, PALETA_MECANICA)}


def desenhar(linhas, paleta):
    """A figura de [linhas] (um caractere por pixel, "." vazio) com o
    contorno escuro de 1 px."""
    largura = len(linhas[0])
    if any(len(l) != largura for l in linhas):
        raise ValueError("npcs: linhas de larguras diferentes")
    # Uma borda vazia de 1 px para o contorno caber em volta.
    im = Image.new("RGBA", (largura + 2, len(linhas) + 2), (0, 0, 0, 0))
    for y, linha in enumerate(linhas):
        for x, ch in enumerate(linha):
            if ch != ".":
                im.putpixel((x + 1, y + 1), paleta[ch] + (255,))
    return contorno(im)


def gerar():
    os.makedirs(OUT, exist_ok=True)
    feitos = {}
    for nome, (linhas, paleta) in FIGURAS.items():
        feitos[nome] = desenhar(linhas, paleta)
        feitos[nome].save(os.path.join(OUT, "npc_%s.png" % nome))
    return feitos


if __name__ == "__main__":
    for n in gerar():
        print("npc:", n)
