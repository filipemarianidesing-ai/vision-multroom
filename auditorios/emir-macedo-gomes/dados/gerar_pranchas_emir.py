#!/usr/bin/env python3
"""Pranchas de pré-projeto — EEEM Emir de Macedo Gomes.
Monta layout.json (elementos por disciplina, em metros) e gera o PDF de pranchas,
incluindo corte da arquibancada e diagramas de fluxo.

Sistema de coordenadas (metros): x = 0 no eixo do palco, positivo para a DIREITA DA PLANTA
(= esquerda de quem está sentado olhando o palco); y = 0 na borda do palco, positivo para o
fundo da plateia. Cotas de piso relativas à plateia existente (+0,20).

Uso (a partir desta pasta):  python3 gerar_pranchas_emir.py
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "agente"))
import pymupdf
import gerar_pranchas as G

ESC = json.load(open(os.path.join(HERE, "escola.json"), encoding="utf-8"))
BASE = os.path.join(HERE, "..", "base", "Planta_Auditorio_Emir_de_Macedo_Gomes.pdf")
OUT = os.path.join(HERE, "..", "03_Pranchas_Pre_Projeto_Emir.pdf")

# ---------------- geometria levantada da base (m)
XW = 9.30                      # face interna das paredes laterais (±)
Y_FUNDO = 18.70                # parede do fundo
Y_APOIO = -1.45                # parede frontal das salas de apoio e da plataforma (vetores da base: −1,45/−1,55 m)
Y_PALCO_FUNDO = -6.97          # parede de fundo do palco (gráfico)
XA = 0.75                      # meia largura do corredor central (1,50 m)
BW = 6.55                      # largura de cada bloco de 9 poltronas (até a face dos pilares)
XB = XA + BW                   # borda externa dos blocos (±7,30 = face interna dos pilares ⊗ a ±7,45)
XE = XB + 0.84                 # eixo das escadas laterais
ROW_FRONT = [2.05 + i for i in range(15)]          # borda frontal de cada fileira (1 = junto ao palco)
# ---- paredes superiores (projeção) extraídas dos vetores da base, convertidas para metros
K = 22.677; XC = 242.1; YB = 441.5
def M(xpt, ypt): return [round((xpt - XC) / K, 3), round((YB - ypt) / K, 3)]
_IN, _OUT = 73.2, 53.9
_seq = [(_IN, 28.7), (_OUT, 63.4), (_IN, 74.0), (_IN, 76.0), (_OUT, 110.6), (_IN, 121.3), (_IN, 123.2), (_OUT, 157.7),
        (_IN, 168.4), (_IN, 198.8), (_OUT, 233.5), (_IN, 244.1), (_IN, 246.1), (_OUT, 280.6), (_IN, 291.3), (_IN, 293.2),
        (_OUT, 327.9), (_IN, 338.5), (_IN, 368.9), (_OUT, 403.5), (_IN, 414.2), (_IN, 416.1), (_OUT, 450.8), (_IN, 461.3)]
ZZ_E = [M(x, y) for x, y in _seq]                       # lado esquerdo da planta
ZZ_D = [[-x, y] for x, y in ZZ_E]                        # espelho (conferido: vértices x = 411,0 / 430,4 pt)
PALCO_SUP = [M(141.2, 479.0), M(172.8, 545.0), M(172.8, 582.3), M(310.2, 582.3), M(311.5, 545.0), M(343.7, 479.0)]
PILARES = [M(73.2, 183.6), M(73.2, 353.7), M(411.0, 183.6), M(411.0, 353.7)]   # símbolos ⊗ (natureza a confirmar)

def camada_paredes(rotulos=True):
    it = []
    for s_, zz in ((-1, ZZ_E), (1, ZZ_D)):
        faixa = [[s_ * XW, zz[0][1]]] + zz + [[s_ * XW, zz[-1][1]]]
        it.append({"tipo": "poli", "pts": faixa, "cor": (0.35, 0.35, 0.35), "opacidade": 0.10, "espessura": 0.01})
        it.append({"tipo": "poli", "pts": zz, "fechado": False, "preenchido": False, "cor": (0.12, 0.12, 0.12), "espessura": 1.6})
        it.append({"tipo": "linha", "pts": [[s_ * 7.40, 18.7], [s_ * 7.40, -1.45]], "cor": (0.12, 0.12, 0.12), "espessura": 0.9, "tracejado": True})   # beiral reto 0,40 m (projeção)
    it.append({"tipo": "poli", "pts": PALCO_SUP, "fechado": False, "preenchido": False, "cor": (0.12, 0.12, 0.12), "espessura": 1.6})
    for q in PILARES:
        it.append({"tipo": "circ", "pts": [q], "raio_m": 0.16, "cor": (0.12, 0.12, 0.12), "opacidade": 0.9})
    if rotulos:
        it.append(T(-9.15, 15.0, "parede superior em dente de serra", cor=(0.12, 0.12, 0.12), rot=90, tam=5.6, negrito=True))
        it.append(T(-7.25, 1.0, "beiral reto 0,40 m (3,20 → 3,60 m)", cor=(0.12, 0.12, 0.12), rot=90, tam=5.0))
        it.append(T(-2.6, -6.6, "contorno superior do palco em leque", cor=(0.12, 0.12, 0.12), tam=5.6, negrito=True))
    return it

LEG_PAREDE = ((0.12, 0.12, 0.12), "linha", "Paredes superiores (projeção da base): dente de serra recuado 1,00–1,85 m na plateia; leque no palco (8,93 → 6,1 m). Tracejado em x = ±7,40 m: beiral reto de 0,40 m (3,20 → 3,60 m) na frente da marquise, alinhado aos pilares; a parede das janelas começa recuada, em cima dele. Faixa cinza: marquise sob a parede superior. ● = símbolo ⊗ da base (pilar/pendural?).")

PERFIL_B = [0, 0, 0, 0.01, 0.04, 0.07, 0.11, 0.15, 0.20, 0.26, 0.32, 0.39, 0.46, 0.54, 0.62]
PERFIL_A = [0, 0, 0, 0.04, 0.09, 0.15, 0.22, 0.31, 0.40, 0.49, 0.60, 0.71, 0.83, 0.95, 1.08]

def R(x0, y0, x1, y1, **kw):
    d = {"tipo": "ret", "pts": [[x0, y0], [x1, y1]]}; d.update(kw); return d
def C(x, y, **kw):
    d = {"tipo": "circ", "pts": [[x, y]]}; d.update(kw); return d
def L(pts, **kw):
    d = {"tipo": "linha", "pts": pts}; d.update(kw); return d
def S(a, b, **kw):
    d = {"tipo": "seta", "pts": [a, b]}; d.update(kw); return d
def T(x, y, t, **kw):
    d = {"tipo": "linha", "pts": [[x, y], [x, y]], "texto": t, "espessura": 0.01}; d.update(kw); return d

# ---------------- ARQUIBANCADA
arq = []
for i, yf in enumerate(ROW_FRONT):
    h = PERFIL_B[i]
    y0 = yf - 0.33; y1 = yf + 0.67
    op = 0.06 + 0.5 * h / 0.62
    arq.append(R(-XB, y0, -XA, y1, cor="arq", opacidade=op, espessura=0.4))
    arq.append(R(XA, y0, XB, y1, cor="arq", opacidade=op, espessura=0.4))
    arq.append(T(-XB - 0.15, yf + 0.45, f"F{i+1}  +{0.20 + h:.2f}".replace(".", ","), cor="arq", tam=5.6, txt_desloc=[-38, 0]))
# patamar do fundo
# corredor do fundo em rampa (sem degraus): patamar em nível +0,20 diante de cada porta do fundo (1,20 m),
# rampa de 8,3 % subindo até o centro e patamar central em +0,82, no nível do topo do corredor central
X_PAT = 9.30 - 1.20
arq.append(R(-XW, 16.72, XW, Y_FUNDO, cor=(0.10, 0.55, 0.30), opacidade=0.16, espessura=0.6))
arq.append(T(-6.6, 17.02, "CORREDOR DO FUNDO EM RAMPA — SEM DEGRAUS (rota acessível e de fuga)", cor=(0.10, 0.55, 0.30), tam=5.6, negrito=True))
for s_ in (-1, 1):
    arq.append(L([[s_ * X_PAT, 16.72], [s_ * X_PAT, Y_FUNDO]], cor="arq", espessura=0.6))
    arq.append(L([[s_ * XA, 16.72], [s_ * XA, Y_FUNDO]], cor="arq", espessura=0.6))
    arq.append(S([s_ * (X_PAT - 0.4), 17.95], [s_ * (XA + 0.4), 17.95], cor="arq", espessura=1.2))
    arq.append(T(s_ * (X_PAT + XA) / 2 - 1.3, 18.22, "RAMPA 8,3 % — 7,35 m — sobe 0,62", cor="arq", tam=5.6, negrito=True))
    arq.append(T(s_ * 8.75 - 0.3, 17.45, "+0,20", cor="arq", tam=5.0, negrito=True))
    arq.append(L([[s_ * XB, 16.72], [s_ * 9.30, 16.72]], cor="arq", espessura=1.6))  # guarda-corpo no topo da rampa lateral
    for yy in (16.80, Y_FUNDO - 0.06):
        arq.append(L([[s_ * X_PAT, yy], [s_ * XA, yy]], cor="arq", espessura=0.5, tracejado=True))  # corrimão duplo dos dois lados
arq.append(T(-0.3, 18.3, "+0,82", cor="arq", tam=5.0, negrito=True))
# rampas laterais
for s in (-1, 1):
    x0, x1 = s * XB, s * XW
    arq.append(R(min(x0, x1), 4.72, max(x0, x1), 16.72, cor="arq", opacidade=0.14, tracejado=True))
    arq.append(S([s * (XB + XW) / 2, 5.2], [s * (XB + XW) / 2, 15.8], cor="arq", espessura=1.4))
    arq.append(T(s * (XB + XW) / 2 - 0.25, 10.0, "RAMPA i máx. 8% — 0,62 m", cor="arq", rot=90, tam=6, negrito=True))
    # corrimãos
    arq.append(L([[s * (XW - 0.08), 4.72], [s * (XW - 0.08), 16.72]], cor="arq", espessura=0.6, tracejado=True))
# guarda-corpo na borda do patamar voltada à última fileira (onde houver desnível livre)
arq.append(L([[-XB, 16.72], [-XA, 16.72]], cor="arq", espessura=1.6))  # guarda-corpo de vidro na borda da F15 (desnível 0,62 m)
arq.append(L([[XA, 16.72], [XB, 16.72]], cor="arq", espessura=1.6))
# corredor central de 1,50 m (entrada da formatura), emendado em nível no patamar central do corredor do fundo
arq.append(R(-XA, 1.72, XA, 16.72, cor=(1, 1, 1), opacidade=0.85, espessura=0.01))
arq.append(R(-XA, 1.72, XA, 16.72, cor=(0.56, 0.13, 0.21), opacidade=0.30, espessura=0.8, tag="CORREDOR CENTRAL 1,50 m (rampa ≤ 8 %)", tag_desloc=[-80, 80]))
# percurso da entrada dos formandos (inclusive cadeirante): porta do fundo → rampa do corredor do fundo → corredor central
arq.append(L([[-8.9, 18.25], [-0.25, 18.25]], cor=(0.10, 0.55, 0.30), espessura=1.6, tracejado=True))
arq.append(L([[-0.25, 18.25], [-0.25, 17.0]], cor=(0.10, 0.55, 0.30), espessura=1.6, tracejado=True))
arq.append(S([-0.25, 16.6], [-0.25, 5.0], cor=(0.10, 0.55, 0.30), espessura=1.6, tracejado=True))
arq.append(T(-0.6, 9.5, "ENTRADA DA FORMATURA", cor=(0.10, 0.55, 0.30), rot=90, tam=6.2, negrito=True))
# lugares PCR (6) + acompanhante — distribuídos
pcr = [(-XB, 3.72, 1), (XB, 3.72, -1), (-XB, 10.72, 1), (XB, 10.72, -1), (-XB, 15.92, 1), (XB, 15.92, -1)]
for x, y, s in pcr:
    if s != 0:
        xa, xb = (x, x + s * 0.80)
        arq.append(R(min(xa, xb), y - 0.2, max(xa, xb), y + 1.0 - 0.2, cor=(0.0, 0.35, 0.9), opacidade=0.55, espessura=0.8))
    else:
        arq.append(R(x, y - 0.6, x + 1.0, y + 0.6, cor=(0.0, 0.35, 0.9), opacidade=0.55, espessura=0.8))
# espaços PCR existentes no desenho (frente)
arq.append(R(-6.19, 1.26, -3.58, 2.76, cor="alerta", preenchido=False, tracejado=True, espessura=0.8,
             tag="2 PCR NO DESENHO (DEC. 5.296: 6)", tag_desloc=[-30, 44]))
# operação
arq.append(R(0.80, 15.80, 2.85, 16.62, cor="som", opacidade=0.5, tag="FOH na F15 (3 lugares)", tag_desloc=[-20, 20]))
# alertas de saída
for s in (-1, 1):
    arq.append(R(s * XW - 0.3 if s > 0 else -XW, 17.1, s * XW if s > 0 else -XW + 0.3, 18.5, cor=(0.10, 0.55, 0.30), opacidade=0.85))
arq.append(T(-8.9, 18.35, "PORTA (acesso mantido)", cor=(0.10, 0.55, 0.30), tam=6, negrito=True))
# portas da frente (duplas 2 × 0,80 m, junto ao palco), escada de granito (direita) e plataforma elevatória (esquerda) — existentes, mantidas
for s in (-1, 1):
    arq.append(R(s * XW - 0.3 if s > 0 else -XW, -1.35, s * XW if s > 0 else -XW + 0.3, 0.25, cor=(0.10, 0.55, 0.30), opacidade=0.85))
arq.append(T(-8.9, 0.75, "PORTA DA FRENTE 1,60 m (mantida)", cor=(0.10, 0.55, 0.30), tam=6, negrito=True))
arq.append(T(5.6, 0.75, "PORTA DA FRENTE 1,60 m (mantida)", cor=(0.10, 0.55, 0.30), tam=6, negrito=True))
arq.append(R(4.5, -1.45, 6.0, 0.0, cor="cinza", opacidade=0.35, espessura=0.6, tag="ESCADA DE GRANITO 5 deg. (mantida)", tag_desloc=[-10, 30]))
arq.append(R(-6.0, -1.45, -4.5, 0.0, cor="cinza", opacidade=0.35, espessura=0.6, tag="ESCADA DE GRANITO (vistoria)", tag_desloc=[-40, 30]))
arq.append(R(-6.05, -1.6, -5.15, -1.45, cor="alerta", opacidade=0.5, tracejado=True, tag="PLATAFORMA ELEVATÓRIA da planta — não vista na vistoria", tag_desloc=[-120, 44]))
arq.append(R(-XW, -1.45, XW, 1.72, cor=(0.55, 0.70, 0.87), opacidade=0.10, espessura=0.01))
arq.append(T(1.3, 0.35, "CORREDOR DA FRENTE (carpete azul claro)", cor="arq", tam=5.6))
arq.append(T(6.2, 18.35, "PORTA (acesso mantido)", cor=(0.10, 0.55, 0.30), tam=6, negrito=True))
arq.append(T(-4.5, 1.0, "FILEIRAS 1–3 MANTIDAS EM +0,20 (zona acessível)", cor="arq", tam=6.2, negrito=True))
arq.append(T(-3.8, -3.5, "PALCO +1,20 (sem alteração)", cor="cinza", tam=7, negrito=True))

# ---------------- SOM
def zzx(zz, y):
    for a, b in zip(zz[:-1], zz[1:]):
        if (y - a[1]) * (y - b[1]) <= 0 and abs(b[1] - a[1]) > 0.05:
            return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
    return zz[0][0]
som = []
for s in (-1, 1):
    n = 1 if s < 0 else 2
    # colunas de voz principais: parede da frente, ao lado da boca de cena
    som.append(R(s * 5.0 - 0.10, Y_APOIO, s * 5.0 + 0.10, Y_APOIO + 0.16, cor="som", opacidade=0.95, tag=f"CV-{n} coluna de voz (parede)", tag_desloc=[8 if s > 0 else -118, 30]))
    ang = math.degrees(math.atan2(9.0 - Y_APOIO, s * 3.0 - s * 5.0))
    som.append({"tipo": "leque", "pts": [[s * 5.0, Y_APOIO + 0.1]], "raio_m": 10.5, "ang_ini": ang - 42, "ang_fim": ang + 42, "cor": "som", "opacidade": 0.06})
    # colunas de delay: paredes laterais, no meio do auditório, viradas para o fundo
    xd = zzx(ZZ_E if s < 0 else ZZ_D, 8.5)
    som.append(R(min(xd, xd - s * 0.14), 8.35, max(xd, xd - s * 0.14), 8.65, cor="som", opacidade=0.95, tag=f"DLY-{n} delay ≈ 30 ms", tag_desloc=[-70 if s > 0 else 8, -8]))
    angd = math.degrees(math.atan2(16.2 - 8.5, s * 3.6 - xd))
    som.append({"tipo": "leque", "pts": [[xd, 8.5]], "raio_m": 8.5, "ang_ini": angd - 36, "ang_fim": angd + 36, "cor": "som", "opacidade": 0.06})
    for xm in (1.6, 3.6):
        som.append(R(s * xm - 0.3, -1.25, s * xm + 0.3, -0.85, cor="som", opacidade=0.5, preenchido=True))
# subwoofers juntos no centro, no chão da plateia, encostados no palco
som.append(R(-0.58, 0.05, -0.02, 0.80, cor="som", opacidade=0.85, tag="SUB-1", tag_desloc=[-34, -6]))
som.append(R(0.02, 0.05, 0.58, 0.80, cor="som", opacidade=0.85, tag="SUB-2 18\"", tag_desloc=[10, -6]))
som.append(T(-2.0, -1.55, "MON (retornos)", cor="som", tam=5.8))
som.append(R(-7.2, -1.6, -6.6, -2.3, cor="infra", opacidade=0.9, tag="RACK", tag_desloc=[-30, 4]))
som.append(R(0.80, 15.80, 2.85, 16.62, cor="som", opacidade=0.6, tag="FOH: MESA + LUZ + VÍDEO", tag_desloc=[-48, -16]))
for (x, y, n) in [(-3.5, -0.55, "CP1"), (3.5, -0.55, "CP2"), (0, -6.2, "CP3"), (-5.6, -4.5, "CP4")]:
    som.append(C(x, y, raio_m=0.22, cor="infra", tag=n, tag_desloc=[4, -4]))
som.append(R(-3.45, -1.45, -2.95, -0.95, cor="video", opacidade=0.8, tag="PÚLPITO", tag_desloc=[-36, 14]))
for nome, y0, y1, cz in [("FRENTE", 1.7, 9.7, "colunas CV-1/CV-2"), ("FUNDO", 9.7, 18.6, "CV + delay DLY-1/DLY-2")]:
    som.append(L([[-XB, y1], [XB, y1]], cor="som", espessura=0.5, tracejado=True))
    som.append(T(-2.5, (y0 + y1) / 2, f"ZONA {nome}: {cz}", cor="som", tam=6.5, negrito=True))

# ---------------- VÍDEO
vid = []
vid.append(R(-2.0, -6.04, 2.0, -5.88, cor="video", opacidade=1.0, espessura=1.6, tag="PAINEL LED 4,00 × 3,00 m motorizado (P2,9)", tag_desloc=[-90, 16]))
for s in (-1, 1):
    vid.append(L([[s * 2.5, -3.0], [s * (2.5 + 21.6 * math.tan(math.radians(60))) * 0 + s * 13.0, 19.0 - 0.0]], cor="video", espessura=0.6, tracejado=True))
vid.append(T(-8.8, 13.5, "limite de visada lateral ±60°", cor="video", tam=5.8))
vid.append(R(-0.4, -0.35, 0.4, -0.1, cor="video", opacidade=0.7, tag="MONITOR RETORNO", tag_desloc=[8, 12]))
vid.append(R(-3.45, -1.45, -2.95, -0.95, cor="video", opacidade=0.8, tag="PÚLPITO: HDMI/USB-C + rede", tag_desloc=[-120, 16]))
vid.append(R(0.80, 15.80, 2.85, 16.62, cor="video", opacidade=0.5, tag="FOH: seletor de fontes + notebook", tag_desloc=[-60, -16]))
vid.append(R(-7.2, -1.5, -6.6, -2.2, cor="infra", opacidade=0.9, tag="RACK: processadora LED", tag_desloc=[-60, 18]))
for (x, y, n) in [(-3.5, -0.55, "CP1 vídeo"), (3.5, -0.55, "CP2 vídeo")]:
    vid.append(C(x, y, raio_m=0.22, cor="infra", tag=n, tag_desloc=[4, -4]))
vid.append(T(-4.8, 1.0, "1ª fileira a 5,4 m da tela | última a 19,4 m", cor="video", tam=6.2, negrito=True))
vid.append(T(-2.6, -5.2, "ALT.: projeção laser + tela 16:9", cor="video", tam=6))

# ---------------- LUZ
luz = []
for y, comp, nome in ((-1.6, 8.0, "VARA PALCO-1 (frontal)"), (-3.0, 7.4, "VARA PALCO-2 (preenchimento)"), (-4.4, 6.6, "VARA PALCO-3 (contraluz)")):
    luz.append(L([[-comp / 2, y], [comp / 2, y]], cor="luz", espessura=2.0, tag=nome, tag_desloc=[comp * 7 + 6, 4]))
    n = 6 if comp > 7 else 4
    for k in range(n):
        luz.append(C(-comp / 2 + comp * (k + 0.5) / n, y, raio_m=0.15, cor="luz"))
for x in (-2.7, -0.9, 0.9, 2.7):
    luz.append(S([x, -1.6], [x * 0.8, 0.6], cor="luz", espessura=0.5, tracejado=True))
# ribaltas RGBW: 6 por lado, na extremidade de baixo da parede das janelas (sobre o beiral da marquise), lavando o teto
for zz in (ZZ_E, ZZ_D):
    faces = [(a, b) for a, b in zip(zz[:-1], zz[1:]) if math.dist(a, b) > 1.2]
    faces.sort(key=lambda f: (f[0][1] + f[1][1]) / 2)
    for j in range(6):
        a, b = faces[round(j * (len(faces) - 1) / 5)]
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        luz.append(R(mx - 0.25, my - 0.25, mx + 0.25, my + 0.25, cor="luz", opacidade=0.9))
for x in (-5.4, -1.8, 1.8, 5.4):   # 4 ribaltas na parede do fundo, no mesmo nível das laterais
    luz.append(R(x - 0.5, 18.25, x + 0.5, 18.45, cor="luz", opacidade=0.9))
luz.append(T(-6.8, 0.25, "RIBALTAS RGBW (16): U no nível do beiral: 6 por lado + 4 no console do fundo, ≈ 3,65 m, viradas para o teto", cor="luz", tam=6, negrito=True))
# luz de serviço (branca fria 6500 K): 20 luminárias lineares no forro, circuito próprio
for x in (-6.6, -2.2, 2.2, 6.6):
    for z in (2.15, 5.75, 9.35, 12.95, 16.55):
        luz.append(R(x - 0.09, z - 0.75, x + 0.09, z + 0.75, cor=(0.35, 0.55, 0.85), opacidade=0.55))
luz.append(T(-4.0, 10.6, "LUZ DE SERVIÇO: 20 luminárias lineares LED 6500 K no forro (circuito próprio, botoeira nas portas)", cor=(0.25, 0.45, 0.75), tam=5.8, negrito=True))
# balizadores de LED de parede (facho rasante): rampa do fundo e rampas laterais, a 25 cm do piso
for i in range(17):
    luz.append(C(-8.8 + i * 1.10, 18.58, raio_m=0.09, cor="luz"))
for s_ in (-1, 1):
    for k in range(11):
        luz.append(C(s_ * 9.18, 16.0 - k * 1.40, raio_m=0.09, cor="luz"))
luz.append(T(-6.6, 17.55, "BALIZADORES LED (39): 17 na parede do fundo + 11 em cada parede lateral, h = 25 cm do piso, facho rasante na rampa", cor="luz", tam=5.6, negrito=True))
luz.append(R(0.80, 15.80, 2.85, 16.62, cor="luz", opacidade=0.5, tag="FOH: mesa DMX", tag_desloc=[-30, -16]))
luz.append(R(-8.4, -1.6, -7.8, -2.3, cor="luz", opacidade=0.9, tag="SPLITTER DMX / QD-LUZ", tag_desloc=[-20, 30]))
luz.append(R(-2.0, -6.04, 2.0, -5.88, cor="video", opacidade=0.9))
luz.append(T(-4.0, 14.6, "Luz de plateia existente → controlada por DMX (dimmer/relé)", cor="luz", tam=6.2, negrito=True))
luz.append(T(-4.6, 6.0, "Varas só dentro do palco, atrás da boca de cena (nenhuma vara na plateia)", cor="luz", tam=6))

# ---------------- ACÚSTICA — placas difusoras diamante em todo o perímetro acima das janelas
acu = []
for zz in (ZZ_E, ZZ_D):
    for a, b in zip(zz[:-1], zz[1:]):
        if abs(a[0] - b[0]) < 0.05: continue
        acu.append(L([a, b], cor="acu", espessura=3.2))
acu.append(T(-6.9, 14.2, "PAREDES SUPERIORES: forro de madeira cinza claro (fecha as janelas) + placas diamante cinza escuro, do beiral (≈ 3,20 m) ao forro", cor="acu", tam=5.6, negrito=True))
acu.append(R(-XW, 18.45, XW, 18.7, cor="acu", opacidade=0.85, tag="FUNDO: console das ribaltas no nível do beiral (U); placas de ≈ 3,68 m ao forro", tag_desloc=[-190, -10]))
acu.append(T(-4.8, 3.2, "Teto frontal refletor (mantém reflexão útil da fala)", cor="cinza", tam=6))
acu.append(L([[-3.0, -6.05], [3.0, -6.05]], cor="acu", espessura=3.0, tag="CORTINA DE FUNDO", tag_desloc=[30, -2]))
for s in (-1, 1):
    for y, hw in ((-2.6, 4.05), (-4.0, 3.35)):
        acu.append(L([[s * (hw - 1.2), y], [s * hw, y]], cor="acu", espessura=2.4))
acu.append(T(-6.2, -5.5, "PERNAS no leque (ou existentes?)", cor="acu", tam=5.8))
acu.append(L([[-4.5, -1.35], [4.5, -1.35]], cor="acu", espessura=1.4, tracejado=True, tag="CORTINA BOCA DE CENA", tag_desloc=[40, 16]))
acu.append(T(-4.0, 13.5, "Medir TR e ruído de fundo antes de fechar áreas", cor="acu", tam=6.2, negrito=True))

# ---------------- INFRA
inf = []
rota = [[0.0, 16.2], [-7.6, 16.2], [-7.6, 1.0], [-8.6, 1.0], [-8.6, -1.6]]
inf.append(L(rota, cor="infra", espessura=1.8, tag="DUTO FOH↔RACK sob arquibancada (2× Ø2\" + cabo de rede/fibra)", tag_desloc=[-160, -50]))
inf.append(L([[-7.0, -1.8], [-3.5, -0.55], [3.5, -0.55]], cor="infra", espessura=1.2, tracejado=True))
inf.append(L([[-7.0, -1.8], [0.0, -6.2]], cor="infra", espessura=1.2, tracejado=True))
inf.append(L([[-7.0, -1.8], [-7.0, -0.85]], cor="infra", espessura=1.2))
inf.append(L([[-7.0, -0.9], [7.0, -0.9]], cor="infra", espessura=1.0, tracejado=True))
inf.append(L([[-7.6, 10.9], [-7.45, 10.9]], cor="infra", espessura=0.8, tracejado=True))
inf.append(L([[7.6, 10.9], [7.45, 10.9]], cor="infra", espessura=0.8, tracejado=True))
inf.append(L([[-7.6, 16.2], [7.6, 16.2], [7.6, 10.9]], cor="infra", espessura=0.8, tracejado=True))
inf.append(R(-7.2, -1.5, -6.6, -2.2, cor="infra", opacidade=0.9, tag="RACK AV", tag_desloc=[-36, 4]))
inf.append(R(-8.4, -1.5, -7.8, -2.2, cor="alerta", opacidade=0.8, tag="QD-AV (novo)", tag_desloc=[-52, 22]))
for (x, y, n) in [(-3.5, -0.55, "CP1"), (3.5, -0.55, "CP2"), (0, -6.2, "CP3"), (-5.6, -4.5, "CP4")]:
    inf.append(C(x, y, raio_m=0.22, cor="infra", tag=n, tag_desloc=[4, -4]))
inf.append(R(-2.0, -6.04, 2.0, -5.88, cor="video", opacidade=0.9, tag="LED + talhas: circuitos dedicados", tag_desloc=[-80, 16]))
inf.append(L([[-8.1, -1.9], [-8.1, -3.0], [-2.5, -3.0]], cor="alerta", espessura=1.0, tracejado=True))
inf.append(L([[-8.1, -1.9], [-6.0, 3.0]], cor="luz", espessura=0.8, tracejado=True))
inf.append(L([[-8.1, -1.9], [-5.8, -1.9]], cor="luz", espessura=0.8, tracejado=True))
inf.append(T(-5.0, 7.5, "Plenum da arquibancada = caminho de cabos protegido", cor="infra", tam=6.5, negrito=True))
inf.append(T(-5.0, 8.3, "(prever caixas de passagem com tampa a cada 6–8 m)", cor="infra", tam=6))
inf.append(R(0.80, 15.80, 2.85, 16.62, cor="som", opacidade=0.5, tag="FOH: 2 TUG + rede + áudio", tag_desloc=[-56, -16]))

LEG_BASE = [("cinza", "ret", "Base: prancha 02/08 PSCIP (esmaecida). Equipamentos de incêndio, rotas e saídas existentes devem ser preservados."), LEG_PAREDE]

layout = {"pranchas": [
    {"codigo": "ARQ-01", "titulo": "Arquibancada — elevação do piso", "descricao": "Arquitetura: perfil B (rampa acessível), lugares reservados, operação e pontos de compatibilização",
     "itens": arq,
     "legenda": LEG_BASE + [
        ("arq", "ret", "Patamares das fileiras — tom mais escuro = mais alto. Cotas absolutas F1…F15 (plateia existente +0,20). Sem escadas no fundo: o corredor do fundo é rampa."),
        ((0.10, 0.55, 0.30), "ret", "Corredor do fundo mantido em +0,20 e as 2 portas existentes (cantos do fundo): rota de fuga e acesso preservados."),
        ("arq", "trac", "Corredores laterais em rampa (2,00 m, da parede até a linha dos pilares) com corrimão duplo junto à parede (lado das poltronas livre para o acesso às fileiras); inclinação ≤ 8 %; desnível 0,62 m; carpete azul claro e fita LED nas duas bordas."),
        ((0.10, 0.55, 0.30), "ret", "Portas existentes mantidas: 2 na frente (junto ao palco) e 2 no fundo, duplas de 1,60 m, com barra antipânico e placa SAÍDA. Escadas de granito nos dois lados do palco mantidas. Plataforma elevatória da planta (esquerda) não foi vista na vistoria: confirmar."),
        ("arq", "linha", "Guarda-corpo/borda de patamar (altura e tipo conforme NBR 14718 e NT CBMES)."),
        ((0.0, 0.35, 0.9), "ret", "Espaços P.C.R. propostos (6) + assento de acompanhante ao lado — distribuídos na frente, meio e fundo."),
        ("alerta", "trac", "Espaços P.C.R. do desenho original (2) — insuficientes para 270 lugares (Dec. 5.296/2004 art. 23)."),
                ("som", "ret", "Posição de operação (FOH) — fileira 15, ao lado do corredor central, no lugar de 3 poltronas."),
        ((0.56, 0.13, 0.21), "ret", "Corredor central de 1,50 m em rampa (≤ 8 %), emendado sem degraus no corredor do fundo: entrada dos formandos, inclusive cadeirantes, pela porta do fundo (percurso tracejado em verde)."),
     ],
     "notas": [
        "Perfil B calculado para ver o apresentador a partir de 0,40 m acima do piso do palco com poltronas alternadas (C ≈ 0,06 m). Perfil A (C = 0,08) leva o fundo a +1,28 e exige degraus. Ver corte ARQ-02.",
        "Hoje, com piso plano, da 4ª fileira em diante a cabeça da frente encobre o apresentador da cintura para baixo (C < 0,06 m).",
        "Corredor central (pedido da direção, 24/11/2026): 1,50 m no eixo, em rampa que acompanha as fileiras, com passadeira e LED nas bordas. Mantém 18 poltronas por fileira (2 blocos de 9); as poltronas vão até a linha dos pilares e os corredores laterais ficam com 2,00 m (parede → pilar). Cada poltrona fica a no máximo 4 lugares de um corredor.",
        "Rota sem degraus (aluno cadeirante na formatura): o corredor do fundo (1,98 m) vira rampa. Diante de cada porta do fundo fica um patamar em nível (+0,20, 1,20 m); dali a rampa sobe 0,62 m em 7,35 m (8,3 %) até o patamar central em +0,82, que emenda no topo do corredor central. Corrimão duplo dos dois lados (parede e guarda-corpo). Sem as escadas laterais, o topo dos corredores laterais termina na F15 com guarda-corpo: a saída deles é pelas portas da frente — validar com o CBMES na revisão do PSCIP.",        "Estrutura da arquibancada: estrutura metálica leve + painéis cimentícios/OSB com lã mineral no vazio (evita efeito tambor) ou alvenaria + laje. Carga de uso conforme NBR 6120 — validar com engenheiro estrutural.",
        "Pé-direito livre sobre a F15 e, principalmente, NAS RAMPAS LATERAIS: elas ficam sob a faixa da parede superior em dente de serra (1,00–1,85 m da parede). Se ali houver forro/viga rebaixado, a elevação de até 0,62 m pode reduzir a altura livre — medir na vistoria (meta ≥ 2,50 m livres).",
        "Contagem gráfica do desenho: 14 fileiras × 18 + 14 poltronas na 1ª fileira = 266 poltronas + 2 espaços P.C.R. Legenda indica 270 lug. — validar lotação aprovada.",
     ]},
    {"codigo": "SOM-01", "titulo": "Sonorização — posições e cobertura", "descricao": "Colunas de voz na parede, colunas de delay, subgraves no centro, retornos, operação e rack",
     "itens": som,
     "legenda": LEG_BASE + [
        ("som", "ret", "CV-1/CV-2: colunas de voz principais presas na parede da frente, ao lado da boca de cena (x = ±5,0 m, centro ≈ 3,3 m), inclinadas 6° para baixo e giradas 15° para o centro."),
        ("som", "ret", "DLY-1/DLY-2: colunas de delay nas paredes laterais, no meio do auditório (y ≈ 8,5 m, centro ≈ 3,9 m), viradas para o fundo; atraso ≈ 30 ms no DSP."),
        ("som", "ret", "SUB-1/SUB-2: 2 subwoofers de 18\" lado a lado no chão da plateia, no centro, encostados no palco — via independente, desligáveis em palestras."),
        ("som", "ret", "MON: 4 retornos de chão; posição para reduzir vazamento e microfonia."),
        ("infra", "circ", "CP1–CP4: caixas de piso/parede no palco (microfones, linha, rede, vídeo, energia)."),
        ("video", "ret", "Púlpito com microfone gooseneck e ponto de vídeo."),
     ],
     "notas": [
        "Caminho do som: as colunas da frente cobrem da 1ª fileira até o meio (leque claro); as colunas de delay cobrem do meio até a última fileira. Sem caixas suspensas no teto.",
        "Atraso das colunas de delay ≈ 30 ms (≈ 10,3 m entre as colunas da frente e as de delay); ajuste fino por medição de resposta ao impulso, para o som chegar junto com o da frente e parecer vir do palco.",
        "Subwoofers juntos no centro: os graves somam de forma uniforme em toda a plateia. Eles ocupam a chegada do corredor central: os formandos sobem ao palco pelas escadas de granito das laterais.",
        "Cobertura, SPL, STI e margem antes da microfonia: confirmar em simulação (EASE/fabricante) com pé-direito e materiais levantados.",
        "FOH na fileira 15, ao lado do corredor central (3 lugares a menos): escuta representativa, sem ocupar corredores.",
        "As faces do dente de serra voltadas ao palco refletem a energia das colunas para a plateia; mirar as colunas para não excitar as faces curtas (voltadas ao fundo).",
        "Rack na sala de apoio esquerda (junto à plataforma): exige ventilação/climatização, porta com chave e acesso frontal e traseiro.",
     ]},
    {"codigo": "VID-01", "titulo": "Imagem — painel LED e pontos de vídeo", "descricao": "Painel LED no palco, visibilidade, pontos de conexão e alternativa por projeção",
     "itens": vid,
     "legenda": LEG_BASE + [
        ("video", "ret", "Painel LED 4,00 × 3,00 m (8 × 6 gabinetes de 0,50 m), pitch 2,9 mm, na parede do fundo do palco, com 2 talhas elétricas e guias para subir e descer."),
        ("video", "trac", "Limite de visada lateral (±60° do eixo da tela)."),
        ("video", "ret", "Monitor de retorno para o apresentador e púlpito com HDMI/USB-C."),
        ("infra", "circ", "Pontos de vídeo no palco (CP1/CP2) ligados ao rack por HDBaseT/fibra."),
     ],
     "notas": [
        "Altura útil mínima pela regra 1/8 da última fileira (19,4 m): 2,42 m. Proposta 2,81 m (≈ 1/7). Texto mínimo recomendado nos slides: ≈ 4–5 cm de altura de letra na tela.",
        "1ª fileira a ≈ 8,4 m e última a ≈ 22,4 m da tela: altura de 3,00 m atende a regra de 1/8 (≥ 2,8 m). P2,9 dá ≈ 1379 × 1034 px; P2,6 ≈ 1538 × 1153 px. O formato é 4:3: conteúdo 16:9 ocupa 4,00 × 2,25 m (faixas pretas em cima e embaixo).",
        "Consumo médio ≈ 2,8 kW e máximo ≈ 8,4 kW; peso ≈ 420 kg + estrutura — validar com fabricante e estrutural.",
        "Posição a 3,0 m da borda preserva área de apresentação à frente; para teatro, avaliar trilho/estrutura móvel ou LED no fundo do palco (exigiria ≈ 5,5 × 3,1 m).",
        "Projeção (alternativa): laser ≈ 9.000 lm efetivos na mesma tela, exige controle de luz ambiente (janelas laterais) e tem menor contraste com luz acesa.",
     ]},
    {"codigo": "LUZ-01", "titulo": "Iluminação cênica — varas e controle DMX", "descricao": "Varas dentro do palco, ribaltas RGBW no teto, luz de plateia e controle",
     "itens": luz,
     "legenda": LEG_BASE + [
        ("luz", "linha", "3 varas de luz dentro do palco, atrás da boca de cena: PALCO-1 (8,0 m), PALCO-2 (7,4 m) e PALCO-3 (6,6 m), a ≈ 5,2 m."),
        ((0.35, 0.55, 0.85), "ret", "Luz de serviço: luminárias lineares LED 6500 K (branca fria) no forro, em circuito próprio com botoeira junto às portas e cena “Serviço” na mesa: acende tudo para a saída e a limpeza; independente da luz de plateia dimerizável."),
        ("luz", "circ", "Balizadores de LED de parede (39), embutidos a 25 cm do piso nas paredes das rampas (fundo e laterais): facho rasante 1–3 W, 24 V, IP54, em circuito DMX próprio (fixo, sequencial, pulsar, cores) e no circuito de emergência para manter a rota acessível iluminada."),
        ("luz", "circ", "Refletores LED: elipsoidais na PALCO-1 (frontal, com facas para não atingir o LED), wash RGBW na PALCO-2 e contraluz/moving na PALCO-3."),
        ("luz", "ret", "Ribaltas RGBW (16): 6 por lado sobre o beiral da marquise e 4 no console do fundo, que continua o beiral em U, todas a ≈ 3,65 m, abaixo das placas, lavando as paredes de difusores e o teto; splitter DMX e quadro de luz."),
        ("video", "ret", "Painel LED (referência para controle de luz incidente)."),
     ],
     "notas": [
        "Frontal: a vara PALCO-1 fica logo atrás da boca de cena, escondida pela bambolina; o ângulo sobre o apresentador na borda do palco é mais íngreme (≈ 60°). Se as fotos/vídeos dos eventos pedirem luz de rosto melhor, prever 2 elipsoidais nas paredes laterais da frente.",
        "Varas dimensionadas DENTRO do contorno em leque do palco (8,93 m na boca → 6,1 m no fundo).",
        "Ribaltas: escolher faces fora da sombra do ar-condicionado existente; cores por cena (formatura, música, intervalo).",
        "Cenas programadas: Palestra, Cerimônia/Formatura, Apresentação, Vídeo, Plateia/Intervalo. Acionamento simples por botoeira/tablet; mesa DMX completa para o técnico.",
        "Cargas: refletores LED reduzem consumo e calor; circuitos e pontos DMX a confirmar com o quadro elétrico.",
        "Fixações em teto/estrutura exigem validação estrutural, cabo de segurança em cada refletor e acesso seguro para foco (NR-35).",
     ]},
    {"codigo": "ACU-01", "titulo": "Tratamento acústico — placas difusoras diamante", "descricao": "Perímetro acima das janelas (laterais e fundo), cortinas de palco e pontos de vedação",
     "itens": acu,
     "legenda": LEG_BASE + [
        ("acu", "ret", "Placas difusoras diamante ≈ 120 × 60 cm, cinza escuro: espuma acústica 50 mm revestida de tecido, classe de reação ao fogo conforme CBMES — sobre forro de madeira cinza claro que fecha as janelas altas, do beiral (≈ 3,20 m) ao forro nas paredes superiores, cobrindo a face do beiral e, no fundo, do nível do beiral (≈ 3,68 m, acima do console das ribaltas) ao forro."),
        ("acu", "linha", "Cortinas de palco: fundo, pernas, bambolinas e boca de cena (veludo pregueado com afastamento)."),
     ],
     "notas": [
        "Placas diamante cinza escuro (espuma 50 mm revestida de tecido acústico) sobre forro de madeira revestido de tecido cinza claro, que fecha as janelas altas: ≈ 220 m² com pé-direito de 6,5 m (estimado pelas fotos — confirmar com trena a laser). TR estimado cai de 1,4–2,2 s para ≈ 1,1 s (500–1 kHz, ocupado), dentro da meta de fala da DIN 18041. Sem nuvens no teto.",
        "Faixa azul-marinho (até ≈ 3,0 m), marquise (≈ 3,2 m) e beiral reto de 0,40 m (até ≈ 3,60 m) existentes ficam como estão; nas laterais as placas começam na face do beiral, no fundo acima do console das ribaltas, que continua a linha do beiral em U, e vão até o forro.",
        "Espuma absorve pouco nos graves (125 Hz): o TR em baixa frequência fica um pouco acima da meta; corrigir, se preciso, com cortinas pesadas ou caixas de grave no fundo do palco.",
        "Áreas finais só após medir TR (ISO 3382-2) e ruído de fundo (NBR 10152:2017) e levantar pé-direito, forro e materiais.",
        "Paredes superiores em dente de serra: as placas acompanham todas as faces, mantendo o desenho original; as quinas em diamante espalham o som que não é absorvido, evitando eco e reflexões concentradas.",
        "As janelas altas são fechadas pelo forro de madeira: perdem luz natural e ventilação; a climatização existente atende (confirmar com a escola).",
        "Contorno do palco em leque: cortinas de fundo (≈ 6 m) e pernas acompanham o leque. Se o serrilhado da base representar cortinas existentes, avaliar reaproveitamento.",
        "Verificar ruído da climatização e transmissão por janelas, portas e cobertura; propor vedação apenas onde a medição mostrar transmissão relevante.",
        "Painéis não podem cobrir extintores, sinalização, iluminação de emergência ou detectores.",
     ]},
    {"codigo": "INF-01", "titulo": "Infraestrutura — energia, sinal e caminhos", "descricao": "Dutos, caixas de piso, rack, quadro AV e alimentações",
     "itens": inf,
     "legenda": LEG_BASE + [
        ("infra", "linha", "Duto principal FOH ↔ rack aproveitando o vazio da arquibancada."),
        ("infra", "trac", "Eletrodutos/eletrocalhas para caixas de palco, caixas acústicas, reforços e varas."),
        ("alerta", "ret", "QD-AV: quadro dedicado (DR/DPS/aterramento) — capacidade a confirmar no quadro geral."),
        ("luz", "trac", "Alimentação e DMX das varas de luz."),
     ],
     "notas": [
        "Separar circuitos de áudio, vídeo/LED e iluminação; aterramento único equipotencial (NBR 5410).",
        "Demanda preliminar: áudio 3–5 kW, iluminação LED 3–5 kW, painel LED até 8,4 kW pico — total da ordem de 15–20 kVA a confirmar com equipamentos escolhidos e quadro existente.",
        "FOH: 2 tomadas dedicadas, 2 cabos de rede Cat6, link de áudio digital (stagebox) e DMX.",
        "Caixas de passagem acessíveis; nenhum cabo solto em rotas de fuga; identificação de cabos e portas nas duas pontas.",
     ]},
]}
for _pr in layout["pranchas"]:
    _pr["itens"] = camada_paredes() + _pr["itens"]
json.dump(layout, open(os.path.join(HERE, "layout.json"), "w"), ensure_ascii=False, indent=1)

# ================= gera pranchas base
base = pymupdf.open(BASE)
doc = pymupdf.open()
total = len(layout["pranchas"]) + 4
for i, pr in enumerate(layout["pranchas"], 1):
    p = G.Prancha(doc, ESC, base, pr["titulo"], pr["codigo"], i, total, pr["descricao"])
    for it in pr["itens"]:
        p.item(it)
    p.escala()
    p.legenda([tuple(x) for x in pr["legenda"]], pr["notas"])

# ================= ARQ-02 corte longitudinal
p = G.Prancha(doc, ESC, None, "Corte longitudinal — linhas de visão", "ARQ-02", len(layout["pranchas"]) + 1, total,
              "Corte esquemático pelo eixo do palco: piso existente x perfis A/B, palco, LED, colunas de voz e de delay, alturas estimadas")
pg = p.page
SC = 30.0  # pt por metro
OX, OY = 50 + 7.4 * SC, 560  # y=0 (borda palco) e z=0 (plateia +0,20)
def Q(y, z): return pymupdf.Point(OX + y * SC, OY - z * SC)
sh = pg.new_shape()
# palco
sh.draw_polyline([Q(-7.0, 0), Q(-7.0, 1.0), Q(0, 1.0), Q(0, 0)]); sh.finish(color=(0.3, 0.3, 0.3), fill=(0.85, 0.85, 0.85), width=1)
# piso existente
sh.draw_line(Q(0, 0), Q(18.7, 0)); sh.finish(color=(0.2, 0.2, 0.2), width=1.2)
sh.draw_line(Q(-7.0, 0), Q(-7.0, -0.3)); sh.finish(color=(0.2, 0.2, 0.2), width=0.6)
sh.commit()
def degraus(perfil, cor, dash=False, fill=None):
    pts = [Q(0, 0), Q(1.72, 0)]
    for i, yf in enumerate(ROW_FRONT):
        y0 = yf - 0.33
        pts += [Q(y0, perfil[i]), Q(y0 + 1.0, perfil[i])]
    pts += [Q(16.72, perfil[-1]), Q(16.72, 0)]
    s = pg.new_shape(); s.draw_polyline(pts)
    s.finish(color=G.hexrgb(cor), width=1.3, dashes="[4 2] 0" if dash else None, fill=fill, fill_opacity=0.25 if fill else 1)
    s.commit()
degraus(PERFIL_B, "arq", fill=G.hexrgb("arq"))
degraus(PERFIL_A, (0.5, 0.5, 0.5), dash=True)
# cabeças e olhos (perfil B), linhas de visão
foco = Q(0, 1.40)
for i, yf in enumerate(ROW_FRONT):
    ye = yf + 0.35; ze = PERFIL_B[i] + 1.12
    s = pg.new_shape()
    s.draw_circle(Q(ye + 0.05, ze + 0.05), 0.11 * SC); s.finish(color=(0.25, 0.25, 0.25), fill=(0.95, 0.9, 0.8), width=0.5)
    s.draw_line(Q(ye, PERFIL_B[i] + 0.45), Q(ye + 0.3, PERFIL_B[i] + 0.45)); s.finish(color=(0.3, 0.3, 0.3), width=1.2)
    if i in (3, 7, 11, 14):
        s.draw_line(Q(ye, ze), foco); s.finish(color=G.hexrgb("arq"), width=0.6, dashes="[3 2] 0")
    s.commit()
s = pg.new_shape(); s.draw_circle(foco, 3); s.finish(color=G.hexrgb("alerta"), fill=G.hexrgb("alerta")); s.commit()
p.texto(pymupdf.Point(foco.x - 120, foco.y - 6), "ponto focal: 0,40 m acima do piso do palco", size=6.5, cor="alerta")
# LED
s = pg.new_shape(); s.draw_rect(pymupdf.Rect(Q(-6.04, 4.6), Q(-5.88, 1.6))); s.finish(color=G.hexrgb("video"), fill=G.hexrgb("video"), width=1); s.commit()
p.texto(Q(-6.9, 5.0), "LED 3,00 m no fundo do palco (motorizado)", size=6.5, cor="video")
# colunas de voz (parede da frente) e de delay (paredes laterais) — projeção no corte
s = pg.new_shape(); s.draw_rect(pymupdf.Rect(Q(-1.45, 4.0), Q(-1.30, 2.6))); s.finish(color=G.hexrgb("som"), fill=G.hexrgb("som"), width=1); s.commit()
p.texto(Q(-4.6, 4.25), "coluna de voz CV (parede)", size=6.5, cor="som")
for yy in (2.4, 5.4, 9.4):
    s = pg.new_shape(); s.draw_line(Q(-1.3, 3.3), Q(yy, 1.12 + (PERFIL_B[min(14, int(yy - 2.05))] if yy > 2.05 else 0))); s.finish(color=G.hexrgb("som"), width=0.4, dashes="[1 2] 0"); s.commit()
s = pg.new_shape(); s.draw_rect(pymupdf.Rect(Q(8.45, 4.6), Q(8.6, 3.7))); s.finish(color=G.hexrgb("som"), fill=G.hexrgb("som"), width=1); s.commit()
p.texto(Q(8.8, 4.75), "coluna de delay DLY (≈ 30 ms)", size=6.5, cor="som")
for yy in (11.4, 14.4, 17.0):
    s = pg.new_shape(); s.draw_line(Q(8.6, 4.15), Q(yy, 1.12 + PERFIL_B[min(14, int(yy - 2.05))])); s.finish(color=G.hexrgb("som"), width=0.4, dashes="[1 2] 0"); s.commit()
# pé-direito (estimado pelas fotos), faixa azul e marquise
for H, lab, xl, yl in ((6.5, "forro ≈ 6,5 m (estimado pelas fotos — confirmar)", -6.9, 6.58),
                       (3.6, "beiral reto 0,40 m (3,20 → 3,60 m): ribaltas; placas na face do beiral e acima", 9.6, 3.72),
                       (3.2, "", 0, 0), (3.0, "faixa azul até ≈ 3,0 m", 0.3, 2.78)):
    s = pg.new_shape(); s.draw_line(Q(-7.0, H), Q(18.7, H)); s.finish(color=(0.6, 0.6, 0.6), width=0.5, dashes="[6 3] 0"); s.commit()
    if lab: p.texto(Q(xl, yl), lab, size=6, cor="cinza")
# beiral em vista (parede lateral ao fundo do corte): faixa entre a marquise e o topo do beiral
s = pg.new_shape(); s.draw_rect(pymupdf.Rect(Q(-1.45, 3.6), Q(18.7, 3.2))); s.finish(color=(0.45, 0.45, 0.45), fill=(0.93, 0.93, 0.93), width=0.6, fill_opacity=0.6); s.commit()
# cortina da boca de cena: do piso do palco até o forro
s = pg.new_shape(); s.draw_line(Q(-1.38, 1.0), Q(-1.38, 6.5)); s.finish(color=G.hexrgb("acu"), width=1.6, dashes="[5 2] 0"); s.commit()
p.texto(Q(-1.2, 6.15), "cortina da boca de cena até o forro", size=6.3, cor="acu")
s = pg.new_shape(); s.draw_line(Q(-6.08, 1.0), Q(-6.08, 6.5)); s.finish(color=G.hexrgb("acu"), width=1.6, dashes="[5 2] 0"); s.commit()
p.texto(Q(-6.9, 6.15), "cortina de fundo até o forro (porta atrás)", size=6.3, cor="acu")
# vara de luz dentro do palco
s = pg.new_shape(); s.draw_circle(Q(-1.6, 5.2), 4); s.finish(color=G.hexrgb("luz"), fill=G.hexrgb("luz")); s.commit()
s = pg.new_shape(); s.draw_line(Q(-1.6, 5.2), Q(-0.4, 2.0)); s.finish(color=G.hexrgb("luz"), width=0.6, dashes="[3 2] 0"); s.commit()
p.texto(Q(-4.8, 5.45), "vara PALCO-1 (atrás da boca de cena)", size=6.5, cor="luz")
# porta fundo
s = pg.new_shape(); s.draw_rect(pymupdf.Rect(Q(17.1, 2.3), Q(18.5, 0))); s.finish(color=(0.10, 0.55, 0.30), width=1.2, dashes="[3 2] 0"); s.commit()
s = pg.new_shape(); s.draw_line(Q(16.72, 0.62 + 1.10), Q(16.72, 0.62)); s.finish(color=G.hexrgb("arq"), width=2.0); s.commit()
s = pg.new_shape(); s.draw_line(Q(16.72, 0.62), Q(18.70, 0.62)); s.finish(color=(0.4, 0.4, 0.4), width=0.8, dashes="[2 2] 0"); s.commit()   # patamar central do corredor do fundo (+0,82) em projeção
p.texto(Q(12.6, 2.95), "portas laterais existentes +0,20 (projeção)", size=6.3, cor=(0.10, 0.55, 0.30))
p.texto(Q(12.6, 2.45), "corredor do fundo em rampa: +0,20 nas portas → +0,82 no centro", size=6.3, cor=(0.10, 0.55, 0.30))
p.texto(Q(11.4, 1.95), "guarda-corpo de vidro 1,10 m; sem escadas (rampa no corredor do fundo)", size=6.3, cor="arq")
# cotas e rótulos
for i in (0, 3, 7, 11, 14):
    yf = ROW_FRONT[i]
    p.texto(Q(yf - 0.2, -0.45), f"F{i+1}", size=6.5, bold=True)
    p.texto(Q(yf - 0.35, -0.75), f"+{0.20 + PERFIL_B[i]:.2f}".replace(".", ","), size=6, cor="arq")
p.texto(Q(-5.8, 0.45), "PALCO +1,20", size=8, bold=True)
p.texto(Q(4.5, -1.3), "PLATEIA — distância à borda do palco (m)", size=7)
for yy in range(0, 19, 2):
    s = pg.new_shape(); s.draw_line(Q(yy, -0.95), Q(yy, -1.05)); s.finish(color=(0, 0, 0), width=0.5); s.commit()
    p.texto(Q(yy - 0.1, -1.05 - 0.25), str(yy), size=5.5)
# régua de escala
for i in range(5):
    s = pg.new_shape(); s.draw_rect(pymupdf.Rect(60 + i * SC, 790, 60 + (i + 1) * SC, 793)); s.finish(color=(0, 0, 0), fill=(0, 0, 0) if i % 2 == 0 else (1, 1, 1), width=0.4); s.commit()
p.texto(pymupdf.Point(60 + 5 * SC + 6, 793), "0–5 m (escala gráfica do corte)", size=6)
p.texto(pymupdf.Point(50, 80), "CORTE ESQUEMÁTICO — eixo longitudinal do auditório (mesma escala na horizontal e na vertical)", size=10, bold=True)
p.legenda([("arq", "ret", "Perfil B (recomendado): fileiras 1–3 em +0,20; elevação progressiva até +0,82 na 15ª fileira; rampas laterais ≤ 8 %; corredor do fundo em rampa (+0,20 nas portas → +0,82 no centro), sem degraus."),
           ((0.5, 0.5, 0.5), "trac", "Perfil A (visibilidade plena, C = 0,08 m): fundo em +1,28; corredores com degraus — não recomendado sem reprojeto de saídas."),
           ("arq", "trac", "Linhas de visão das fileiras 4, 8, 12 e 15 ao ponto focal."),
           ("som", "trac", "Som direto das colunas de voz (frente) e de delay (meio) à plateia elevada — incidência menos rasante sobre as cabeças."),
           ("cinza", "trac", "Alturas estimadas pelas fotos e vídeos da vistoria (a planta não tem corte) — confirmar com trena a laser."),
          ],
          ["Por que elevar: com piso plano e palco 1,00 m acima, da 4ª fileira em diante a plateia vê o apresentador apenas da cintura para cima; com o perfil B todas as fileiras veem a partir de 0,40 m do piso do palco (poltronas alternadas).",
           "Ganho acústico: a elevação reduz a incidência rasante do som direto sobre as cabeças (efeito de absorção da plateia), melhora a voz natural, o teatro e a música acústica, e encurta o caminho livre das caixas até o fundo. Com sistema de som, o ganho principal vem da mira das colunas; a elevação complementa.",
           "O vazio sob os patamares vira caminho de cabos (FOH ↔ palco) e recebe lã mineral para não ressoar.",
           "Cotas do perfil arredondadas a 1 cm; executivo deve ajustar ao piso real medido (nível a laser) e ao modelo de poltrona.",
          ])

# ================= Diagramas
def diag_page(cod, titulo, desc, n):
    pp = G.Prancha(doc, ESC, None, titulo, cod, n, total, desc)
    return pp

# --- Áudio
pp = diag_page("DIA-01", "Diagrama de fluxo — áudio", "Caminho do sinal de áudio e o que a equipe opera", len(layout["pranchas"]) + 2)
pg = pp.page
B = pymupdf.Rect
pp.texto(pymupdf.Point(40, 70), "FLUXO DE ÁUDIO — entradas → mesa digital → DSP → amplificação → caixas", size=11, bold=True)
ent = [("Mic. púlpito", "gooseneck"), ("Mic. sem fio ×4", "mão/headset (UHF)"), ("Mic. com fio ×6", "contingência/palco"),
       ("DI ×4", "instrumentos/teclado"), ("Notebook / vídeo", "áudio via USB/HDMI-extração"), ("Player / streaming", "Bluetooth/rede")]
for i, (t, s_) in enumerate(ent):
    G.caixa(pg, B(40, 100 + i * 70, 180, 150 + i * 70), t, s_, cor="som")
G.caixa(pg, B(240, 160, 380, 400), "STAGEBOX DIGITAL", "16 entradas / 8 saídas no palco (CP1/CP2) — um cabo de rede até a mesa", cor="infra")
G.caixa(pg, B(440, 160, 600, 400), "MESA DIGITAL (FOH)", "≥ 16 canais mic + estéreo; cenas salvas; controle por tablet; gravação USB; reserva ≥ 25 %", cor="som", fill=0.2)
G.caixa(pg, B(660, 130, 820, 430), "DSP / MATRIZ (RACK)", "roteamento, EQ, delay, limitador por via; presets: PALESTRA · FORMATURA · MÚSICA · VÍDEO", cor="som", fill=0.2)
outs = [("CV-1 / CV-2", "colunas de voz na parede"), ("SUB-1 / SUB-2", "2 × 18\" no centro — desligáveis"), ("Front-fill*", "só se a medição indicar"),
        ("DLY-1 / DLY-2", "colunas de delay ≈ 30 ms"), ("Retornos ×4", "vias de monitor"), ("Gravação / transmissão", "saída de linha da mesa/DSP")]
G.caixa(pg, B(660, 470, 820, 560), "AMPLIFICAÇÃO", "multicanal classe D (ou caixas ativas com ponto de energia + sinal)", cor="som")
for i, (t, s_) in enumerate(outs):
    G.caixa(pg, B(900 - 50, 100 + i * 75, 0, 0) if False else B(40 + i * 135, 640, 165 + i * 135, 690), t, s_, cor="som")
for i in range(6):
    G.seta(pg, (180, 125 + i * 70), (240, 280), cor="som")
G.seta(pg, (380, 280), (440, 280), cor="infra", txt="rede (AES50/Dante)")
G.seta(pg, (600, 280), (660, 280), cor="som", txt="AES/Dante/analógico")
G.seta(pg, (740, 430), (740, 470), cor="som")
for i in range(6):
    G.seta(pg, (740, 560), (102 + i * 135, 640), cor="som")
G.caixa(pg, B(440, 440, 600, 560), "OPERAÇÃO DA ESCOLA", "Painel/tablet com 5 botões: LIGAR · PALESTRA · FORMATURA · MÚSICA/TEATRO · VÍDEO · DESLIGAR. Volumes limitados por preset.", cor="arq", fill=0.15)
G.seta(pg, (520, 440), (520, 400), cor="arq", dash=True, txt="chama cena")
G.seta(pg, (600, 500), (660, 400), cor="arq", dash=True)
G.caixa(pg, B(240, 440, 380, 560), "TÉCNICO (EVENTO GRANDE)", "assume a mesa completa na FOH; libera vias, retornos e efeitos", cor="luz", fill=0.12)
G.seta(pg, (380, 500), (440, 360), cor="luz", dash=True)
pp.legenda([("som", "ret", "Áudio"), ("infra", "ret", "Rede/transporte digital"), ("arq", "ret", "Operação simplificada pela escola"), ("luz", "ret", "Operação técnica")],
           ["* itens condicionados à simulação/medição.",
            "Quantidades de microfones e canais são preliminares; dimensionar pelo roteiro de eventos da escola (formatura e música definem o máximo).",
            "Teste de aceitação: STI, cobertura ±3 dB, margem antes da microfonia ≥ 6 dB no púlpito, chamada de cenas pela equipe."])

# --- Vídeo
pp = diag_page("DIA-02", "Diagrama de fluxo — imagem", "Fontes, seleção, processamento e telas", len(layout["pranchas"]) + 3)
pg = pp.page
pp.texto(pymupdf.Point(40, 70), "FLUXO DE IMAGEM — fontes → seletor → processadora → painel LED / retornos", size=11, bold=True)
fontes = [("Notebook do apresentador", "púlpito — HDMI/USB-C (CP1)"), ("Notebook da operação", "FOH"), ("PC fixo / mídia", "rack"),
          ("Câmera (completo)", "palco/plateia — SDI/NDI"), ("Entrada auxiliar", "CP2 — palco")]
for i, (t, s_) in enumerate(fontes):
    G.caixa(pg, B(40, 110 + i * 85, 200, 170 + i * 85), t, s_, cor="video")
    G.seta(pg, (200, 140 + i * 85), (280, 320), cor="video")
G.caixa(pg, B(280, 220, 460, 420), "SELETOR / SWITCHER", "matriz HDMI/HDBaseT com escalonamento; seleção por botão: PÚLPITO · FOH · AUX · CÂMERA", cor="video", fill=0.2)
G.caixa(pg, B(520, 220, 680, 420), "PROCESSADORA LED", "recebe 1920×1080, escala para o painel, ajusta brilho por cena", cor="video", fill=0.2)
G.caixa(pg, B(740, 160, 840, 300), "PAINEL LED", "4,00 × 3,00 m · fundo do palco · talhas elétricas", cor="video", fill=0.3)
G.caixa(pg, B(740, 340, 840, 460), "MONITOR DE RETORNO", "palco (apresentador)", cor="video")
G.caixa(pg, B(520, 480, 680, 580), "ÁUDIO DO VÍDEO", "de-embedder → mesa de som", cor="som")
G.seta(pg, (460, 320), (520, 320), cor="video", txt="HDBaseT/fibra")
G.seta(pg, (680, 300), (740, 230), cor="video", txt="rede LED")
G.seta(pg, (460, 380), (740, 400), cor="video")
G.seta(pg, (460, 400), (520, 530), cor="som")
G.caixa(pg, B(280, 480, 460, 580), "OPERAÇÃO DA ESCOLA", "botão de fonte no painel de cenas + liga/desliga do LED", cor="arq", fill=0.15)
G.seta(pg, (370, 480), (370, 420), cor="arq", dash=True)
pp.legenda([("video", "ret", "Vídeo"), ("som", "ret", "Áudio embutido"), ("arq", "ret", "Operação simplificada")],
           ["Alternativa por projeção: o projetor substitui a processadora + painel; mesma lógica de seleção.",
            "Teste de aceitação: legibilidade de texto padrão da última fileira e das laterais; tempo de troca de fonte; sem cintilação em câmera (taxa de atualização ≥ 3840 Hz)."])

# --- Luz
pp = diag_page("DIA-03", "Diagrama de fluxo — iluminação e cenas", "Controle DMX, universos e cenas de operação", len(layout["pranchas"]) + 4)
pg = pp.page
pp.texto(pymupdf.Point(40, 70), "FLUXO DE ILUMINAÇÃO — controle → DMX/Art-Net → splitter → refletores", size=11, bold=True)
G.caixa(pg, B(40, 120, 220, 230), "BOTOEIRA / TABLET DE CENAS", "PALESTRA · CERIMÔNIA · APRESENTAÇÃO · VÍDEO · PLATEIA · BLACKOUT", cor="arq", fill=0.15)
G.caixa(pg, B(40, 270, 220, 380), "MESA DMX (FOH)", "técnico: ≥ 2 universos, fixtures com biblioteca, cue list", cor="luz", fill=0.2)
G.caixa(pg, B(300, 190, 470, 320), "INTERFACE / NODE", "Art-Net/sACN ↔ DMX; guarda cenas para operação sem mesa", cor="luz")
G.caixa(pg, B(540, 190, 700, 320), "SPLITTER DMX", "saídas isoladas por vara/torre", cor="luz")
dest = [("VARA PALCO-1", "elipsoidais LED — frontal"), ("VARA PALCO-2", "wash — preenchimento"), ("VARA PALCO-3", "wash + moving (completo) — contraluz/cenário"),
        ("RIBALTAS RGBW ×12", "teto e parede de difusores"), ("LUZ DE PLATEIA", "dimmer/relé DMX"), ("PAINEL LED", "brilho por cena (via processadora)")]
for i, (t, s_) in enumerate(dest):
    G.caixa(pg, B(760, 90 + i * 80, 845, 150 + i * 80), t, s_, cor="luz")
    G.seta(pg, (700, 255), (760, 120 + i * 80), cor="luz")
G.seta(pg, (220, 175), (300, 240), cor="arq", dash=True)
G.seta(pg, (220, 325), (300, 280), cor="luz")
G.seta(pg, (470, 255), (540, 255), cor="luz")
# tabela de cenas
y = 440
pp.texto(pymupdf.Point(40, y), "CENAS PRÉ-PROGRAMADAS (o que a equipe aciona)", size=9, bold=True); y += 14
cenas = [("PALESTRA", "frontal 70 %, preenchimento 40 %, plateia 30 %, LED 40 %", "fala + vídeo; sub desligado"),
         ("CERIMÔNIA / FORMATURA", "frontal 85 %, cruzada 50 %, contraluz âmbar, plateia 50 %", "microfones + música"),
         ("APRESENTAÇÃO (teatro/música)", "cenas de cor, contraluz, plateia 0 %", "técnico assume a mesa"),
         ("VÍDEO", "frontal 0 %, plateia 10 %, LED 60 %", "áudio do notebook"),
         ("PLATEIA / INTERVALO", "plateia 100 %, palco 20 %", "música ambiente baixa")]
for c in cenas:
    pp.texto(pymupdf.Point(40, y), c[0], size=7, bold=True, cor="luz")
    pp.texto(pymupdf.Point(220, y), c[1], size=7)
    pp.texto(pymupdf.Point(560, y), c[2], size=7, cor="som")
    y += 13
pp.legenda([("luz", "ret", "Iluminação"), ("arq", "ret", "Operação simplificada")],
           ["Percentuais são pontos de partida, ajustados no comissionamento.",
            "Teste de aceitação: cada cena acionada pela equipe da escola em demonstração; luz frontal sem atingir o LED; sem ofuscamento da plateia."])

doc.save(OUT, garbage=3, deflate=True)
print("ok", OUT, doc.page_count)
