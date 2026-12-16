# Guia: imagens fotorrealistas com o ChatGPT – Auditório Emir de Macedo Gomes

O ChatGPT (gerador de imagens) recebe uma imagem do nosso 3D e devolve uma versão com cara de fotografia. A imagem de base é sempre o render da maquete: é ele que garante as medidas, a quantidade de fileiras, as rampas e a posição de cada equipamento.

## Como usar

1. Abra o ChatGPT e comece uma conversa nova (uma por imagem).
2. Anexe **uma** imagem da pasta `img/` (as de alta qualidade, 1920 × 1080).
3. Cole o **prompt-base** abaixo e, logo depois, o **complemento** da imagem escolhida.
4. Gere. Se algo mudar no projeto, peça a correção com as frases da seção "Correções".
5. Confira com o **checklist** antes de usar. Se não passar, descarte e gere de novo.
6. Salve com o mesmo nome da imagem e o sufixo `_ia` (ex.: `show_fundo_ia.jpg`).

## Prompt-base (cole sempre)

```
Transforme esta imagem de maquete 3D em uma fotografia profissional de arquitetura de interiores, como tirada com câmera full-frame e lente grande-angular, tripé, luz natural do ambiente.

REGRAS OBRIGATÓRIAS – é um projeto técnico, não invente nada:
- Mantenha EXATAMENTE o mesmo enquadramento, a mesma perspectiva e a mesma geometria.
- Não mude a quantidade nem a posição das fileiras de poltronas, corredores, rampas, escadas, guarda-corpos, pilares, portas, palco, cortinas, painel de LED, caixas de som, ribaltas e placas acústicas.
- Não acrescente nem remova objetos, janelas, luminárias ou equipamentos.
- Mantenha as cores: poltronas azul-marinho com braços de madeira, faixa azul-marinho nas paredes, placas acústicas cinza-escuro em formato diamante sobre fundo cinza-claro, piso azul-claro, palco de madeira, cortinas azuis.
- Não coloque texto, marca d'água ou logotipos novos.

O QUE MELHORAR:
- Materiais reais: tecido das poltronas com textura e costura, madeira com veios, carpete com fibra, pintura com leve textura, inox com reflexo.
- Luz realista: sombras de contato suaves, rebatimento de luz nas paredes e no teto, brilho natural das luminárias e das fitas de LED.
- Acabamento fotográfico: cor natural, contraste equilibrado, nitidez de fotografia profissional, sem aspecto de videogame.
```

## Complementos por imagem

| Imagem | Complemento (cole depois do prompt-base) |
|---|---|
| `dia_geral.jpg` | Auditório de dia, luzes do teto acesas, vazio e limpo, pronto para um evento. |
| `dia_fundo.jpg` | Vista do fundo para o palco, corredor central com fita de LED nas bordas. Luz uniforme. |
| `dia_palco.jpg` | Vista de cima do palco para a plateia, poltronas alinhadas, arquibancada subindo para o fundo. |
| `dia_diag.jpg` | Vista diagonal, destaque para a parede de placas acústicas e a marquise lateral. |
| `dia_rampa.jpg` | Corredor do fundo em rampa, com guarda-corpo de vidro e corrimão de inox. |
| `show_fundo.jpg` | Noite de evento: luzes do teto apagadas, iluminação cênica colorida (vermelho, verde, azul) lavando as paredes e o teto, palco iluminado. Clima de espetáculo. |
| `show_palco.jpg` | Noite de evento, vista do palco: plateia na penumbra, cores das ribaltas nas paredes e no teto. |
| `show_rampa.jpg` | Noite: balizadores de LED lavando a rampa do fundo com luz âmbar, rasante no piso. |

**Variação com público (opcional, só para divulgação):** acrescente "Com público sentado em parte das poltronas, pessoas de várias idades, roupas comuns, rostos sem nitidez, ninguém olhando para a câmera." Não use essa versão em documentos técnicos.

## Correções (se o ChatGPT mudar algo)

- "Volte a geometria exatamente como na imagem original; você mudou [o número de fileiras / a rampa / o palco]."
- "Remova [objeto] que não existe no projeto."
- "Mantenha as cores originais das poltronas (azul-marinho) e do piso (azul-claro)."
- "Menos efeito, mais fotografia: reduza o brilho e a saturação."

## Checklist antes de usar a imagem

- [ ] Mesmo enquadramento do render (compare lado a lado)
- [ ] Mesma quantidade de fileiras e os dois corredores laterais + o central
- [ ] Rampa do fundo sem degraus, com guarda-corpo de vidro
- [ ] Palco, cortinas, painel de LED e caixas de som no mesmo lugar
- [ ] Placas acústicas acima da marquise e ribaltas em U no nível do beiral
- [ ] Nenhum texto inventado, logotipo estranho ou objeto a mais
- [ ] Rostos (se houver público) sem nitidez e sem deformações

## Onde cada imagem pode ser usada

| Uso | Render da maquete | Imagem do ChatGPT |
|---|---|---|
| Pranchas, planilha, documentos para a SEDU | Sim | **Não** |
| Apresentação à direção | Sim | Sim, com a legenda "imagem ilustrativa" |
| Instagram e divulgação | Sim | Sim, com a legenda "imagem ilustrativa" |

A imagem gerada por IA é uma ilustração do projeto, não um documento técnico: as medidas e quantidades valem pelo render e pelas pranchas.
