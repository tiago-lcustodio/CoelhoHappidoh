# Pipeline gráfico — v0.08.1

A arte de demonstração é original e intencionalmente provisória. O jogo normal
continua usando sprites procedurais. Para validar o novo motor em jogo:
```bash
python main.py --art-preview
```
Somente Happidoh usa o rig experimental nesse modo; não altera hitboxes, física,
ataques, atributos, fases ou progressão. Form, Forty e inimigos mantêm a arte antiga.

- atlas.svg: fonte vetorial editável, organizada em peças.
- atlas.png: exportação RGBA já incluída, usada no runtime (sem dependência de Inkscape).
- atlas.json: manifesto schema 1, retângulos [x,y,w,h] em pixels, rigs e clipes.
- Para reexportar após alterar o SVG: instalar Inkscape e rodar
  `python tools/build_atlas.py`. Alterações de posição ou dimensão de regiões requerem atualizar o JSON.

## Rig e coordenadas
Cada osso possui região do atlas, pai opcional, offset em relação ao pivô do pai
(e ao canvas para a raiz), e pivot na imagem recortada. Clipes têm duração,
loop ou pose de parada e keyframes com transformações locais [dx,dy,ângulo].
As poses são interpoladas, os filhos acompanham o pai e draw_order define a
sobreposição independentemente da hierarquia. Ângulos positivos são anti-horários.

Em actors, mapear "hero:happidoh" para o nome do rig apenas quando a arte estiver
homologada. preview_actors habilita substituições somente no modo de teste.
Os atores seguem a âncora de desenho histórica do jogo; manter o canvas
112x98 e pés em torno de y=90 para preservar o alinhamento com colisões.
A escala de menu e retrato usam o mesmo gerenciador. Não alterar superfícies
compartilhadas do cache; copiar antes de aplicar efeitos destrutivos.
