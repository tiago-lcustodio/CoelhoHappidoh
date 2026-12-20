# Pipeline gráfico — v0.08.2

A arte original de Happidoh e do batedor de Nogard usa rigs articulados por padrão.
Aurenval usa um atlas de cenário separado. Form, Forty e os demais inimigos
e biomas continuam com a arte procedural, como fallback e base da migração.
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
Os atores seguem a âncora de desenho histórica do jogo; manter o canvas
112x98 e pés em torno de y=90 para preservar o alinhamento com colisões.
A escala de menu e retrato usam o mesmo gerenciador. Não alterar superfícies
compartilhadas do cache; copiar antes de aplicar efeitos destrutivos.
