"""Gera o site independente da apresentação (pasta netlify-maquete-construtiva/ e o .zip para publicar).
Uso: python3 dados/gerar_site_emir.py
O arquivo da maquete é um fragmento (o Claude completa o HTML ao publicar); aqui ele vira uma página completa."""
import os, re, shutil, zipfile
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(B, '11_Maquete_Construtiva_Emir.html'); OUT = os.path.join(B, 'netlify-maquete-construtiva')
s = open(SRC, encoding='utf-8').read()
s = s.replace('https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js', 'js/three.min.js')
s = s.replace('https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js', 'js/OrbitControls.js')
assert 'js/three.min.js' in s and 'js/OrbitControls.js' in s
s = re.sub(r'<title>.*?</title>\s*', '', s, count=1)
s = s.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', '')
head = '''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Auditório EEEM Emir de Macedo Gomes · Mariani Áudio e Vídeo</title>
<meta name="description" content="Pré-projeto de modernização do auditório da EEEM Emir de Macedo Gomes (Linhares/ES): arquibancada acessível, acústica, som, luz cênica e painel de LED.">
<meta property="og:title" content="Auditório EEEM Emir de Macedo Gomes">
<meta property="og:description" content="Apresentação do pré-projeto · Mariani Áudio e Vídeo">
<meta property="og:image" content="img/show_fundo.jpg">
<meta name="theme-color" content="#0B1019">
<style>html, body { margin: 0; height: 100%; background: #10151F; color: #ECEFF4; font: 14px system-ui, sans-serif; } img { max-width: 100%; } [hidden] { display: none !important; }</style>
</head>
<body>
'''
os.makedirs(os.path.join(OUT, 'img'), exist_ok=True); os.makedirs(os.path.join(OUT, 'js'), exist_ok=True)
for f in ('three.min.js', 'OrbitControls.js'): shutil.copy2(os.path.join(B, 'dados', 'site_js', f), os.path.join(OUT, 'js', f))
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(head + s + '\n</body>\n</html>\n')
for f in os.listdir(os.path.join(B, 'img')):
    shutil.copy2(os.path.join(B, 'img', f), os.path.join(OUT, 'img', f))
z = os.path.join(B, 'Site_Apresentacao_Auditorio_Emir.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
    for raiz, _, arqs in os.walk(OUT):
        for a in arqs:
            p = os.path.join(raiz, a); zf.write(p, os.path.relpath(p, OUT))
print('ok', OUT, z, round(os.path.getsize(z) / 1e6, 1), 'MB')
