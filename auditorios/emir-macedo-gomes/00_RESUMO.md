# Pré-projeto — Auditório EEEM Emir de Macedo Gomes (Linhares/ES)

Mariani Áudio e Vídeo · Rev. 1 · 03/12/2026 · **Simulação de pré-projeto**
Apresentação online (3D + imagens realistas + galeria): https://claude.ai/artifact/BUnQyZm7ZPwPNj8V3BLbze · site independente para compartilhar: `Site_Apresentacao_Auditorio_Emir.zip` (gerado por `dados/gerar_site_emir.py`) · roteiro da reunião: `14_Roteiro_Reuniao_Direcao.md`

## Arquivos

| Arquivo | Para que serve |
|---|---|
| `01_Indice_Anexos.md` | Anexos usados e documentos que faltam pedir |
| `02_Diagnostico.md` | O que a planta confirma, divergências, problemas, hipóteses e pendências, com a fonte de cada dado |
| `03_Pranchas_Pre_Projeto_Emir.pdf` | 10 pranchas A3: ARQ-01 arquibancada · SOM-01 · VID-01 · LUZ-01 · ACU-01 · INF-01 · ARQ-02 corte com linhas de visão · DIA-01/02/03 fluxos de áudio, imagem e luz |
| `05_Quadro_Tecnico_e_Orcamento_Emir.xlsx` | Quadro item a item (57 itens: problema, local, porquê, quantidade, critério, dependências, teste) · orçamento por cenário com preço, fonte e data em aberto · resumo por categoria · pendências |
| `06_Cenarios_SEDU.md` | Cenários essencial e completo, o que exige obra civil e as etapas |
| `07_Roteiro_Vistoria.md` | Medidas e fotos priorizadas |
| `08_Plano_Testes_Entrega.md` | Testes com instrumento × demonstração e critérios de aceitação |
| `09_Apresentacao/` | Fonte da apresentação de 12 slides (a mesma do link acima) e imagens |
| `dados/escola.json` | Dados calibrados da planta (entrada dos scripts) |
| `dados/calculos_pre_projeto.md` | Linhas de visão, perfis da arquibancada, P.C.R., reverberação, cobertura, delay e LED |
| `dados/layout.json` | Posição de cada elemento por disciplina, em metros |
| `dados/gerar_pranchas_emir.py` · `dados/gerar_planilha_emir.py` | Regeneram as pranchas e a planilha |
| `base/` | Planta original |

## Principais números
- Plateia 18,60 × 19,45 m; palco 1,00 m acima; 15 fileiras com passo de 1,00 m; última fileira a 16,4 m da borda do palco.
- **Visibilidade:** com piso plano, C < 0,06 m da 4ª fileira em diante. O perfil B eleva até +0,82 no fundo, com rampas ≤ 8 %.
- **P.C.R.:** são exigidos 6 espaços e há 2 no desenho; mais 6 assentos reservados.
- **Reverberação estimada:** 1,4–2,2 s hoje e meta de 0,8–1,1 s. Com forro de madeira + placas ≈ 1,1 s ocupado no pé-direito de 6,5 m, dentro da meta de fala; ≈ 1,0 s com as pernas e bambolinas do cenário completo (sem nuvens; T3 em `dados/calculos_pre_projeto.md`, revisado em 04/12/2026 com o beiral).
- **Som:** 2 colunas de voz presas na parede ao lado da boca de cena, 2 colunas de delay (≈ 30 ms) nas paredes laterais no meio do auditório e 2 subwoofers de 18" lado a lado no chão, no centro, à frente do palco.
- **Acústica:** forro de madeira cinza claro fechando as janelas altas, com placas difusoras diamante cinza escuro (120 × 60 cm) nas paredes laterais a partir da marquise (≈ 3,20 m), cobrindo a face do beiral reto de 0,40 m que existe sobre ela e o dente de serra acima e na parede do fundo a partir do nível do beiral (≈ 3,68 m, acima do console das ribaltas), até o forro: ≈ 208 m² (≈ 220 m² com perdas). Sem nuvens.
- **Luz:** 3 varas só dentro do palco, atrás da boca de cena, 16 ribaltas RGBW (6 por lado sobre o beiral da marquise e 4 no console do fundo, formando um U no nível do beiral, abaixo das placas), lavando paredes e teto, luz de serviço branca fria (20 luminárias 6500 K no forro, LUZ-10) e 39 balizadores de LED de parede (17 na rampa do fundo e 11 em cada rampa lateral, a 25 cm do piso) com facho rasante e efeitos (LUZ-09). Na maquete 3D, o botão **Luzes** liga e desliga cada circuito (serviço, teto, marquise, LED dos corredores, balizadores, ribaltas), troca a cor das ribaltas e o efeito dos balizadores e tem cenas prontas (serviço/limpeza, aula, formatura, show, palestra, vídeo).
- **Circulação:** todos os corredores (laterais, central, fundo e frente) em carpete azul claro, com fita LED nas duas bordas das rampas; corrimão duplo só junto à parede.
- **Portas:** 4 portas duplas de 1,60 m mantidas, 2 na frente (junto ao palco) e 2 no fundo; escadas de granito nos dois lados do palco.
- **Fundo sem escadas (aluno cadeirante):** o corredor do fundo vira rampa: patamar em nível (+0,20) diante de cada porta, rampa de 8,3 % até o centro em +0,82, emendando no corredor central. Da porta do fundo até a frente não há nenhum degrau. Para subir ao palco, plataforma elevatória (ARQ-09, necessária).
- **Capacidade (layout atual):** 257 poltronas + 8 espaços para cadeira de rodas = 265 lugares (15 fileiras × 18 posições, menos 3 da operação e 10 posições ocupadas pelos espaços P.C.R.). Opção: as 2 vagas P.C.R. da 1ª fileira voltam a ser 4 poltronas → 261 poltronas + 6 P.C.R. = 267 lugares. Lotação final depende do PSCIP.
- **Corredor central (formatura):** 1,50 m em rampa com passadeira e LED, emendado sem degraus na rampa do corredor do fundo; 2 blocos de 9 poltronas por fileira, poltronas até a linha dos pilares, corredores laterais de 2,00 m (parede → pilar).
- **LED:** 4,00 × 3,00 m, P2,9, motorizado no fundo do palco; projeção laser ≈ 9.000 lm como alternativa.

## Decisões em aberto
1. Essencial ou completo, ou essencial agora e completo por etapas.
2. Arquibancada: corredor do fundo em rampa, sem escadas (definido em 03/12/2026, aluno cadeirante); falta a revisão do PSCIP pela mudança de layout, incluindo os corredores laterais que passam a sair só pela frente.
3. Painel LED ou projeção.
4. Reaproveitar ou trocar as poltronas.
5. Lotação oficial: 266 + 2 P.C.R. no desenho × 270 no rótulo.
6. Modelos, potências e quantidades finais, que saem da vistoria, da simulação e das cotações.
