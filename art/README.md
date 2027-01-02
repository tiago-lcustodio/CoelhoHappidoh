# Pipeline gráfico — v0.09.2

Os três heróis e os seis inimigos existentes usam arte original articulada por padrão.
Aurenval usa um atlas de cenário separado; outros biomas e o fallback de atores
continuam procedurais.
Para comparar o protótipo anterior de Happidoh:
```bash
python main.py --art-preview
```
Nenhuma dessas alterações muda hitboxes, física, ataques, atributos ou progressão.

- atlas.svg: fonte vetorial editável, organizada em peças.
- atlas.png: exportação RGBA já incluída, usada no runtime (sem dependência de Inkscape).
- atlas.json: manifesto schema 1, retângulos [x,y,w,h] em pixels, rigs e clipes.
- aurenval.svg/png/json: atlas independente de vegetação, árvores e terreno.
- Para reexportar após alterar o SVG: instalar Inkscape e rodar
  `python tools/build_atlas.py`. Alterações de posição ou dimensão de regiões requerem atualizar o JSON.

## Rig e coordenadas
Cada osso possui região do atlas, pai opcional, offset em relação ao pivô do pai
(e ao canvas para a raiz), e pivot na imagem recortada. Clipes têm duração,
loop ou pose de parada e keyframes com transformações locais [dx,dy,ângulo].
As poses são interpoladas, os filhos acompanham o pai e draw_order define a
sobreposição independentemente da hierarquia. Ângulos positivos são anti-horários.

Em actors, mapear os identificadores dos atores para o nome do rig ativo.
preview_actors substitui apenas os rigs listados no modo de comparação.
render_scale=2 permite exportar as peças em dobro da resolução lógica, com
o mesmo sistema de coordenadas e suavização na composição final.
Os novos atores possuem canvas transparente com margem para os movimentos.
ground_y determina a linha dos pés/patas em coordenadas lógicas; a renderização
usa essa âncora em relação ao bottom da hitbox, sem alterar o tamanho de colisão.
state_regions permite substituir uma peça em um clipe específico (por exemplo
cabeça frontal em idle_front), preservando o pivô e o esqueleto.
A escala de menu e retrato usam o mesmo gerenciador. Não alterar superfícies
compartilhadas do cache; copiar antes de aplicar efeitos destrutivos.

Os clipes victory usam state_regions para o rosto frontal e mãos gestuais;
clip.hide permite ocultar o equipamento durante uma comemoração. Itens
item_scroll e item_berry são regiões independentes, reutilizadas no cenário/HUD.

## Mapa regional

`oleakia.svg` contém a cartografia vetorial original em 900 × 600; `oleakia.png` é o recurso rasterizado usado pelo Pygame. Os marcadores e caminhos são desenhados por `campaign_view.py`, a partir de coordenadas locais de `campaign.py`. A arte é uma interpretação do mapa de referência, não uma alteração do cânone.

## Personagem de diálogo

`vigia.svg` é o retrato vetorial original do NPC genérico de Aurenval, rasterizado em `vigia.png` como reserva. Os retratos pictóricos de diálogos, HUD, inventário e Compêndio ficam em `portraits/`, independentes dos sprites articulados de gameplay.

## Tropas de Nogard (0.13.0)

O atlas vetorial inclui armaduras, armas e peças articuladas de montaria. Os rigs `nogard_lancer_013`, `nogard_heavy_013` e `nogard_cavalry_013` têm poses de ataque e recuperação; o rig de comandante possui clipes específicos para varredura, investida e rajada.

## Atlas da campanha (Oleakia e Nogard)
- `oleakia.svg` é a fonte cartográfica de 900 × 600; `oleakia.png` é a exportação utilizada pelo jogo. A geografia é estática; os marcadores e caminhos são desenhados separadamente por campaign_view.py.
- Para reexportar: `inkscape art/oleakia.svg --export-filename=art/oleakia.png --export-width=900 --export-height=600`.
- As manchas vegetais, hachuras e cursos hídricos representam os biomas de gameplay de forma esquemática e não definem novos lugares canônicos.


## Epílogo ilustrado (0.94.0)

`epilogue.webp` é um atlas original de quatro pinturas em matriz 2 × 2: cidadela, estreito, vila de Oleakia e trilha para o horizonte. O runtime carrega e escala os quatro quadros apenas ao abrir o epílogo; retratos do grupo são composição do jogo. Os quadros são ilustrações narrativas originais, não novos mapas ou representações cartográficas canônicas.
