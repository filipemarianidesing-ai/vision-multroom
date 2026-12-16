"""Vídeo vertical de divulgação (Reels/Stories) 1080 x 1920, 30 fps.
Uso: python3 montar_reels.py SAIDA.mp4 [--teste]
Imagens: renders verticais re*.png (mesma câmera nas etapas da obra, então a dissolvência mostra o auditório sendo montado)."""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

OUT = sys.argv[1]; TESTE = '--teste' in sys.argv
W, H, FPS = 1080, 1920, 30
AQUI = os.path.dirname(os.path.abspath(__file__)); R3 = os.path.dirname(AQUI)
FT = '/tmp/claude-0/-home-user-vision-multroom/98d48f15-d2f8-59ad-9277-36aeab508cec/scratchpad/fontes/'
BEBAS, BC_B, BC_M, BAR, BAR_SB = FT + 'f5.ttf', FT + 'f4.ttf', FT + 'f3.ttf', FT + 'f1.ttf', FT + 'f2.ttf'
OURO = (242, 181, 74); BRANCO = (245, 247, 250); FUNDO = (9, 13, 22)

ARQ = {   # chave -> arquivo do render (o teste usa as prévias pequenas)
    'antes': 're0_dia_vert', 'estrutura': 're1_dia_vert', 'piso': 're3_dia_vert', 'poltronas': 're5_dia_vert',
    'acustica': 're6_dia_vert', 'pronto': 're7_dia_vert', 'show': 're7s_show_vert', 'palco': 're7p_show_vpalco'}
TESTE_ALT = {'antes': 'vt_e0_dia_vert', 'estrutura': 'vt_e1_dia_vert', 'piso': 'vt_e1_dia_vert', 'poltronas': 'vt_e7_dia_vert',
             'acustica': 'vt_e7_dia_vert', 'pronto': 'vt_e7_dia_vert', 'show': 'vt_e7_dia_vert', 'palco': 'vt_e7_dia_vpalco'}

_cache = {}
def img(k):
    if k in _cache: return _cache[k]
    jpg = os.path.join(AQUI, k + '.jpg')
    p = jpg if os.path.exists(jpg) else os.path.join(R3, (TESTE_ALT[k] if TESTE else ARQ[k]) + '.png')
    im = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)
    if k == 'antes':   # "antes": cor apagada, um pouco mais escuro, como foto de sala sem uso
        im = ImageEnhance.Color(im).enhance(0.45); im = ImageEnhance.Brightness(im).enhance(0.88)
    _cache[k] = np.asarray(im, dtype=np.float32) / 255.0
    return _cache[k]

def zoom(arr, t, z0=1.0, z1=1.07, cy=0.5):
    z = z0 + (z1 - z0) * t
    cw, ch = W / z, H / z; x = (W - cw) / 2; y = (H - ch) * cy
    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.resize((W, H), Image.LANCZOS, box=(x, y, x + cw, y + ch)), dtype=np.float32) / 255.0

def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)

# ---------- camadas de texto (RGBA) ----------
def fonte(p, s): return ImageFont.truetype(p, s)
def camada(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))

def sombra_topo(d, h=760, a=200):
    for i in range(h):
        d.line([(0, i), (W, i)], fill=(5, 8, 14, int(a * (1 - i / h) ** 1.4)))
def sombra_base(d, h=900, a=220):
    for i in range(h):
        d.line([(0, H - 1 - i), (W, H - 1 - i)], fill=(5, 8, 14, int(a * (1 - i / h) ** 1.3)))

def texto_c(d, y, t, f, cor, esp=0):
    w = d.textlength(t, font=f) + esp * (len(t) - 1)
    if not esp: d.text(((W - w) / 2, y), t, font=f, fill=cor); return
    x = (W - w) / 2
    for ch in t: d.text((x, y), ch, font=f, fill=cor); x += d.textlength(ch, font=f) + esp

def marca(d, y=150, a=255):
    fb, fs = fonte(BEBAS, 64), fonte(BC_B, 26)
    wb = d.textlength('MARIANI', font=fb); ws = d.textlength('ÁUDIO E VÍDEO', font=fs) + 6 * 12
    x = (W - (wb + 16 + ws)) / 2
    d.text((x, y), 'MARIANI', font=fb, fill=BRANCO[:3] + (a,))
    xx = x + wb + 16
    for ch in 'ÁUDIO E VÍDEO': d.text((xx, y + 30), ch, font=fs, fill=OURO + (a,)); xx += d.textlength(ch, font=fs) + 6

def L_gancho():
    c = camada(); d = ImageDraw.Draw(c); sombra_topo(d, 900, 215)
    marca(d)
    texto_c(d, 300, 'DIRETOR(A) DE ESCOLA,', fonte(BC_B, 54), OURO, esp=4)
    f = fonte(BEBAS, 128)
    for i, t in enumerate(['O AUDITÓRIO', 'DA SUA ESCOLA', 'AINDA É ASSIM?']): texto_c(d, 380 + i * 122, t, f, BRANCO)
    return c

def selo(d, x, y, t, cor_fundo, cor_txt):
    f = fonte(BC_B, 40); w = d.textlength(t, font=f) + 8 * (len(t) - 1)
    d.rounded_rectangle([x, y, x + w + 48, y + 70], 14, fill=cor_fundo)
    xx = x + 24
    for ch in t: d.text((xx, y + 10), ch, font=f, fill=cor_txt); xx += d.textlength(ch, font=f) + 8
    return w + 48

def L_selo(t, lado):
    c = camada(); d = ImageDraw.Draw(c)
    f = fonte(BC_B, 40); w = d.textlength(t, font=f) + 8 * (len(t) - 1) + 48
    x = 60 if lado == 'e' else W - 60 - w
    selo(d, x, 1290, t, (8, 12, 20, 215) if t == 'ANTES' else OURO + (255,), BRANCO if t == 'ANTES' else (12, 14, 20))
    return c

def L_virada():
    c = camada(); d = ImageDraw.Draw(c); sombra_topo(d, 760, 200)
    marca(d)
    f = fonte(BEBAS, 132)
    texto_c(d, 330, 'PODE FICAR', f, BRANCO); texto_c(d, 455, 'ASSIM.', f, OURO)
    return c

def L_etapa(n, titulo, sub):
    c = camada(); d = ImageDraw.Draw(c); sombra_base(d, 980, 235)
    y = 1180
    texto_c(d, y, 'COMO MONTAMOS', fonte(BC_B, 34), OURO, esp=8)
    fn = fonte(BEBAS, 220); texto_c(d, y + 40, str(n), fn, OURO)
    f = fonte(BEBAS, 104 if len(titulo) < 16 else 88)
    linhas = titulo.split('\n')
    for i, t in enumerate(linhas): texto_c(d, y + 255 + i * 96, t, f, BRANCO)
    texto_c(d, y + 268 + len(linhas) * 96, sub, fonte(BAR, 36), (215, 222, 232))
    # barra de progresso das 5 etapas
    for k in range(5):
        x0 = 140 + k * 168
        d.rounded_rectangle([x0, 1130, x0 + 150, 1138], 4, fill=(OURO + (255,)) if k < n else (255, 255, 255, 70))
    return c

def L_show(t1, t2):
    c = camada(); d = ImageDraw.Draw(c); sombra_topo(d, 700, 190)
    texto_c(d, 250, t1, fonte(BC_B, 46), OURO, esp=6)
    f = fonte(BEBAS, 120)
    for i, t in enumerate(t2.split('\n')): texto_c(d, 315 + i * 114, t, f, BRANCO)
    return c

SERV = ['Projeto 3D e arquitetônico', 'Tratamento acústico e revestimento', 'Elevação de piso (arquibancada)',
        'Poltronas com assento rebatível', 'Som profissional e painel de LED', 'Iluminação cênica e de serviço']
def L_servicos():
    c = camada(); d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, H], fill=(6, 9, 16, 205))
    marca(d, 230)
    texto_c(d, 400, 'FAZEMOS O PROJETO', fonte(BEBAS, 112), BRANCO)
    texto_c(d, 510, 'COMPLETO DO AUDITÓRIO', fonte(BEBAS, 112), OURO)
    f = fonte(BAR_SB, 46)
    for i, t in enumerate(SERV):
        y = 720 + i * 112
        d.rounded_rectangle([110, y, W - 110, y + 88], 18, fill=(255, 255, 255, 22), outline=(255, 255, 255, 50), width=2)
        d.ellipse([140, y + 32, 164, y + 56], fill=OURO + (255,))
        d.text((190, y + 16), t, font=f, fill=BRANCO)
    return c

def L_cta():
    c = camada(); d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, H], fill=(6, 9, 16, 150)); sombra_base(d, 1100, 200)
    marca(d, 300)
    f = fonte(BEBAS, 150)
    texto_c(d, 560, 'SOLICITE SEU', f, BRANCO); texto_c(d, 700, 'ORÇAMENTO', f, OURO)
    texto_c(d, 880, 'Projeto 3D personalizado', fonte(BAR, 48), (225, 230, 238))
    texto_c(d, 942, 'para o auditório da sua escola', fonte(BAR, 48), (225, 230, 238))
    # botão
    fb = fonte(BEBAS, 84); t = 'LINK NA BIO'; w = d.textlength(t, font=fb)
    d.rounded_rectangle([(W - w) / 2 - 60, 1100, (W + w) / 2 + 60, 1230], 30, fill=OURO + (255,))
    d.text(((W - w) / 2, 1118), t, font=fb, fill=(12, 14, 20))
    texto_c(d, 1290, 'ou mande uma mensagem no direct', fonte(BAR, 38), (200, 208, 220))
    texto_c(d, 1480, 'Imagens ilustrativas de projeto', fonte(BAR, 28), (150, 160, 175))
    return c

def comp(base, lay, a=1.0):
    if lay is None or a <= 0: return base
    l = np.asarray(lay, dtype=np.float32) / 255.0
    al = l[..., 3:4] * a
    return base * (1 - al) + l[..., :3] * al

# ---------- roteiro ----------
# cada trecho: (duração, função que devolve o quadro para t em 0..1)
CAM = {}
def cena(k, t, z0=1.0, z1=1.07, cy=0.5): return zoom(img(k), t, z0, z1, cy)

def mix(a, b, x): return a * (1 - x) + b * x

lay = {}
def L(nome, f, *a):
    if nome not in lay: lay[nome] = f(*a)
    return lay[nome]

def fade_in(t, d=0.12): return ease(t / d)
def fade_io(t, d=0.12): return ease(t / d) * ease((1 - t) / d)

def t_gancho(t):
    q = cena('antes', t, 1.08, 1.0)
    q = comp(q, L('gancho', L_gancho), fade_in(t, 0.15))
    return comp(q, L('s_antes_e', L_selo, 'ANTES', 'e'), fade_in(t, 0.2))

def t_virada(t):
    # cortina: o "depois" entra da direita para a esquerda, com a linha dourada
    a = cena('antes', 0.0, 1.0, 1.0); b = cena('show', t * 0.4, 1.0, 1.04)
    x = ease(min(1, t / 0.55)); cut = int(W * (1 - x))
    q = a.copy(); q[:, cut:] = b[:, cut:]
    if 0 < cut < W: q[:, max(0, cut - 4):cut + 4] = np.array(OURO) / 255.0
    q = comp(q, L('s_antes_e', L_selo, 'ANTES', 'e'), 1 - x)
    q = comp(q, L('s_depois_d', L_selo, 'DEPOIS', 'd'), ease((t - 0.35) / 0.3))
    return comp(q, L('virada', L_virada), ease((t - 0.45) / 0.25))

ETAPAS = [('estrutura', 1, 'ESTRUTURA METÁLICA', 'Arquibancada em aço, nivelada e chumbada'),
          ('piso', 2, 'PISO E DEGRAUS', 'Compensado naval, carpete e LED nos degraus'),
          ('poltronas', 3, 'POLTRONAS', 'Estofadas, com assento rebatível'),
          ('acustica', 4, 'ACÚSTICA E REVESTIMENTO', 'Ripado de madeira e difusores: fala clara'),
          ('pronto', 5, 'SOM, LED E LUZ', 'Painel de LED, LED nos degraus e luz cênica')]

def t_obra(t):
    # 5 etapas na mesma câmera: dissolvência entre elas = o auditório sendo montado
    n = len(ETAPAS); seg = 1 / n; i = min(n - 1, int(t / seg)); u = (t - i * seg) / seg
    ant = 'antes' if i == 0 else ETAPAS[i - 1][0]
    z = 1.0 + 0.012 * (i + u)
    q = mix(zoom(img(ant), 0, z, z), zoom(img(ETAPAS[i][0]), 0, z, z), ease(u / 0.35))
    k, num, tit, sub = ETAPAS[i]
    q = comp(q, L('et' + k, L_etapa, num, tit, sub), ease(u / 0.25) * (1 if i == n - 1 else ease((1 - u) / 0.12)))
    return q

def t_show(t):
    if t < 0.5:
        u = t / 0.5; q = cena('show', u, 1.04, 1.1)
        return comp(q, L('sh1', L_show, 'ILUMINAÇÃO CÊNICA', 'CADA EVENTO\nCOM SUA COR'), fade_io(u, 0.15))
    u = (t - 0.5) / 0.5; q = cena('palco', u, 1.0, 1.08, 0.45)
    if u < 0.15: q = mix(cena('show', 1.0, 1.04, 1.1), q, ease(u / 0.15))
    return comp(q, L('sh2', L_show, 'FORMATURAS · TEATRO · PALESTRAS', 'SOM, IMAGEM\nE LUZ DE SHOW'), fade_io(u, 0.15))

def t_servicos(t):
    q = cena('palco', 1.0, 1.08, 1.08, 0.45)
    q = np.asarray(Image.fromarray((q * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18)), dtype=np.float32) / 255.0
    return comp(q, L('serv', L_servicos), fade_in(t, 0.1))

def t_cta(t):
    q = cena('show', t, 1.1, 1.16)
    return comp(q, L('cta', L_cta), fade_in(t, 0.12))

ROTEIRO = [(3.2, t_gancho), (3.0, t_virada), (13.0, t_obra), (6.0, t_show), (4.2, t_servicos), (4.6, t_cta)]

def quadros():
    total = sum(d for d, _ in ROTEIRO); print('duração', total, 's', flush=True)
    ant = None
    for di, (dur, fn) in enumerate(ROTEIRO):
        n = int(round(dur * FPS))
        for i in range(n):
            q = fn(i / max(1, n - 1))
            if ant is not None and i < 8 and fn not in (t_virada,):   # dissolvência curta entre trechos
                q = mix(ant, q, (i + 1) / 9)
            yield q
            last = q
        ant = last

if __name__ == '__main__':
    if TESTE:
        for k in TESTE_ALT: img(k)
        # quadros de conferência em vez de vídeo
        for nome, (dur, fn), tt in [('a', ROTEIRO[0], 0.9), ('b', ROTEIRO[1], 0.9), ('c', ROTEIRO[2], 0.1), ('d', ROTEIRO[2], 0.95),
                                    ('e', ROTEIRO[3], 0.25), ('f', ROTEIRO[4], 0.9), ('g', ROTEIRO[5], 0.9)]:
            Image.fromarray((np.clip(fn(tt), 0, 1) * 255).astype(np.uint8)).resize((360, 640)).save(os.path.join(AQUI, f'chk_{nome}.jpg'))
        sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for q in quadros(): ff.stdin.write((np.clip(q, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait(); print('ok', OUT)
