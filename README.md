# Coelho Happidoh: A Crise Naval de Nogard (v7)

## Novidades da v7
- **Fenômenos atmosféricos por bioma (`WeatherSystem`):**
  - *Bosque de Aurenval:* chuva suave, névoa rasteira e sol limpo.
  - *Clareiras de Oleakia:* folhas/pétalas caindo, chuva rápida e céu limpo.
  - *Dunas Meridionais (deserto):* zero chuva — alterna entre tempestade de areia (com empurrão leve), ventania seca e céu limpo.
  - *Estreito de Nogard:* chuva com relâmpagos e trovões, borrifo do mar e cerração.
  - *Castelo de Nogard:* tempestade escura, brasas/cinzas subindo e névoa sombria.
- **Som ambiente de chuva dinâmico + trovão:** loop de ruído filtrado com volume acompanhando a intensidade da chuva.
- **Game feel completo:** hitstop (micro-pausa no acerto), screen shake proporcional e knockback direcional.
- **Verticalidade e obstáculos dinâmicos:** múltiplos níveis de plataforma, plataformas móveis (que carregam o jogador), plataformas que tremem e desabam, e rochas que caem ao passar por baixo.
- **Dificuldade escalonada por fase:** multiplicadores de vida, velocidade, dano e preparo (`windup`) da Fase 1 à 5, além de arqueiros de Nogard nas fases 4 e 5 e chefe com 2 fases.
- **Checkpoint no meio da fase (`~50%`)**, **menu de pausa (`ESC`)**, **barra de cooldown do especial** no HUD e **fade** na entrada da fase.

## Como executar
```bash
pip install -r requirements.txt
python3 main.py
```
