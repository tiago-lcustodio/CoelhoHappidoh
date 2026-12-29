# Coelho Happidoh: A Crise Naval de Nogard

**TLC Software • RPG de ação e plataforma 2D • Universo de Virtude**

<img width="1277" height="713" alt="image" src="https://github.com/user-attachments/assets/e7120191-7b3f-4e71-9f6a-bd80dc510376" />

> Versão atual: **0.90.24** — campanha principal completa, em homologação rumo à versão 1.0.

Em 786 da III Era, a circulação entre Oleakia e Nogard é ameaçada por retenções de embarcações, taxas contestadas e patrulhas militares. Happidoh parte para reconhecer as rotas de Aurenval; ao longo da viagem, forma um grupo que procura proteger as comunidades, reunir testemunhos e restabelecer as passagens entre as duas margens do estreito.

O jogo combina a velocidade de um plataforma de ação com exploração vertical, combate de classes distintas, equipamentos individuais, missões e descobertas narrativas. A campanha tem **30 fases principais, três protagonistas centrais da história, dois personagens secretos jogáveis e quatro expedições opcionais**, além de vilas, entrepostos, galerias e localidades escondidas.

## v0.90.24 — Reconstrução da caminhada Nogard

- Novo ciclo de apoio independente das poses antigas de patrulha: trajetória linear da sola durante o apoio, flexão verdadeira dos joelhos, transferência de peso e compensação do olhar.
- Passada por classe, sincronizada à distância percorrida e à escala horizontal renderizada; inclui recuo em guarda e os soldados marítimos/camuflados. O apoio pintado permanece no chão.
- Preservados o arco homologado, os heróis, a fauna, a cavalaria, a estatura, os atributos, a IA e os tempos de combate.

## v0.90.23 — Polimento da animação e do grupo

- Arqueiros: ancoragem junto à mandíbula, braço de sustentação estendido e breve continuidade após a soltura; mantidos os 150 ms até o disparo, a cadência e a mira baixa.
- Caminhada dos heróis com contrabalanço dos braços e passada de apoio mais regular; soldados Nogards com apoio, flexão e balanço próprios de cada classe. Refinadas as proporções do torso e das pernas sem alterar a altura padrão ou hitboxes.
- Barra compacta de apoio com retratos, teclas 3–6, custo, recarga e detalhes ao passar o cursor; sem duplicar o herói ativo.
- Efeito de dano preserva toda a máscara de transparência, evitando o retângulo branco.

## v0.90.22 — Equilíbrio anatômico dos combatentes Nogards

- Ajuste fino das duas fisionomias em relação à Liana: cabeça e pescoço mais visíveis, cintura e ombros mais estreitos, pernas e braços proporcionais. Armadura pesada conserva volume e função, sem dominar a figura.
- Recuperação após o ataque termina em postura ereta. A sola pintada não afunda no chão; o esqueleto e o equipamento se deslocam juntos na correção visual.
- Mantidos o intervalo de estatura de 106–112 px, hitboxes, regras de combate, cadência, heróis, civis, lobos e cavalaria.

## v0.90.21 — Arco, fluidez e anatomia Nogard

- Preparação do arco em duas etapas: braço de sustentação quase totalmente estendido, mão de tração recuando até a face e soltura sincronizada à flecha aos 150 ms. Mantida a cadência de disparo e a mira baixa.
- Caminhada ereta homologada refinada com transferência de peso, elevação suave da perna em retorno e oposição dos braços. Soldados Nogards usam marcha pendular e 24 amostras por ciclo; locomoção de lobos e cavalaria preservada.
- Proporções humanas para ambas as fisionomias Nogards: cabeça, cintura, ombros, coxas e canelas ajustados juntos; altura adulta preservada. Referência: Wikia de Virtude v0.62, entrada Nogards e ilustração v36-nogards.webp. Física, alcance e hitboxes mantidos.

## v0.90.20 — Nova passada pendular dos heróis

- Caminhada normal substituída por um ciclo simétrico de pernas em oposição, com metade do ciclo por apoio e flexão dos joelhos limitada a 25 graus. A altura do quadril é ancorada pela sola mais baixa. Mantidos a cadência por distância, a amostragem a 48 Hz, a física e os clipes de agachamento, defesa, salto, ataque e escalada. A passada prioriza a naturalidade visual sobre a aderência horizontal exata dos pés em velocidade máxima.

## v0.90.19 — Caminhada com joelhos e transições mais naturais

- Limite de flexão em ambas as pernas durante a caminhada normal, com compensação da pelve e apoio próximo ao chão; elimina a flexão exagerada da perna de retorno observada em jogo.
- Caminhada amostrada a 48 quadros por segundo, inclusive com armas equipadas, mantendo o cache limitado e o sincronismo do arco. Física, velocidade, agachamento, ataques e saltos permanecem inalterados.

## v0.90.18 — Caminhada ereta dos protagonistas

- Apoios com extensão natural dos joelhos, ajuste de altura do quadril nas duas direções, inclinação única do tronco e retorno dos pés mais próximo do piso. Happidoh, Néria, Form, Forty e a animação derivada de Liana preservam velocidade, colisões, saltos, agachamento e ataques.

## v0.90.17 — Proporções dos Nogards humanoides

- Reduzida a cabeça dos combatentes de fisionomia humana junto ao pivô do pescoço, preservando cristas, armaduras, armas e animações. A altura do corpo é compensada em relação à referência de Liana, sem mudanças nas colisões, atributos ou nos Nogards reptilianos.

## v0.90.16 — Estatura padronizada dos Nogards

- Civis e combatentes adultos, com fisionomia dracônica ou humanoide, seguem a altura de Liana Meywood (106–112 px de referência em pé), ligeiramente acima dos Oleakes.
- Oficiais, guardas e unidades pesadas variam em robustez e equipamentos, não em gigantismo. Os antigos bônus dos veteranos permanecem independentes da estatura; a montaria não é ampliada.
- Compêndio, registros culturais e lore foram alinhados à diretriz autoral. Colisões são ampliadas apenas dentro da folga disponível de cada patrulha, preservando apoio e percurso.

## v0.90.15 — Grande revisão da identidade visual de Virtude

- Happidoh, Forty, Form e Néria recebem atlas pintado exclusivo de partes articuladas, preservando biotipos, expressões, roupas, armas e cinemática. A arte homologada de Liana permanece.
- Novas vistas traseiras dos quatro Oleakes na escalada, com contatos nos degraus preservados. Bastão de madeira de Néria distinto do cajado arcano; espada e escudo de Forty continuam articulados separadamente.
- Nogards combatentes com quatro morfologias de rosto, armaduras e vestes pintadas; sete comandantes mantêm capas e armas próprias. Cavalo de cavalaria, lobo e escorpião também ganham novas peças.
- Civis oleakes e nogards recebem corpos pintados de tamanho natural, variação por identidade e profissão; quatro nogards com desenho diretamente inspirado no retrato individual, inclusive Thessari. Retratos narrativos e dados de campanha preservados.
- Nenhuma mudança em colisões, atributos, controles ou cadência dos ataques; atlas anterior e arte procedural disponíveis como fallback.

## v0.90.14 — Liana Meywood (conceito A)

- Atlas articulado exclusivo: cabelo ondulado com mecha branca, orelhas élficas, túnica verde-oliva, capa bordada, aljava e botas; altura élfica preservada.
- Arco guardado nas cenas de repouso; arte integrada a caminhada, tiro, agachamento, salto e escalada. Corrigida a ausência das articulações próximas no rig e conservado o retrato canônico.

## v0.90.13 — Inventário, cartografia e arte de Virtude

- Aba **Reserva** no inventário (R), com armas/equipamentos guardados e seus preços; comércio prioriza as peças livres. Venda de equipamento ativo exige confirmação explícita e remove os bônus; achados únicos podem ser recuperados no comércio.
- Mapas e croquis registrados por origem, inclusive múltiplos na mesma fase, com trecho de terreno destacado quando a localização é conhecida. Saves anteriores continuam usando os eventos já gravados.
- HUD mostra os segundos restantes e a barra de recarga do kit de curativos; leituras automáticas avançam somente com Enter.
- Aviso de queda aponta para o vão e é retirado quando existe plataforma no percurso; embarcações de artilharia usam a linha d'água dos demais barcos.
- Retratos preservam a composição sem novos recortes. Liana tem silhueta mais alta e traços élficos; civis nogards recebem trajes, cristas, cabelos e morfologias individualizadas, aproximados aos retratos; combatentes compartilham a anatomia revisada.
- A variedade de morfologias oleakes entra nos registros de lore e no Compêndio, após descoberta.

## Índice

- [Instalação e primeiros passos](#instalação-e-primeiros-passos)
- [Controles](#controles)
- [A campanha e o mapa](#a-campanha-e-o-mapa)
- [Os protagonistas](#os-protagonistas)
- [Combate e exploração](#combate-e-exploração)
- [Progressão e equipamentos](#progressão-e-equipamentos)
- [Vilas, comércio e oficina](#vilas-comércio-e-oficina)
- [Missões, diário e narrativa](#missões-diário-e-narrativa)
- [Segredos e revisitas](#segredos-e-revisitas)
- [Salvamento e configurações](#salvamento-e-configurações)
- [Universo de Virtude e desenvolvimento](#universo-de-virtude-e-desenvolvimento)

## Instalação e primeiros passos

O jogo é desenvolvido em Python e Pygame. Recomenda-se Python 3.12 (versão utilizada nos testes automatizados), Pygame 2.5 ou posterior e um computador com suporte à exibição e reprodução de áudio do Pygame. Não é necessário instalar uma engine de desenvolvimento de jogos nem baixar assets adicionais.

1. Baixe ou clone o repositório na branch `main`.
2. Abra o terminal na pasta que contém `main.py`.
3. Instale as dependências e execute o jogo.

```bash
git clone -b main https://github.com/tiago-lcustodio/CoelhoHappidoh.git
cd CoelhoHappidoh
python -m pip install -r requirements.txt
python main.py
```

Em sistemas onde o comando do Python é `python3`, substitua `python` por `python3`. No Windows, também é possível utilizar `py`.

Na tela inicial, pressione **Enter** ou **Espaço** para começar ou continuar a campanha. O mapa apresenta os destinos disponíveis; selecione o Bosque de Aurenval para iniciar a jornada. Happidoh é o primeiro personagem jogável. Os demais entram no grupo à medida que a história avança ou por meio da exploração opcional.

## Controles

Os comandos abaixo correspondem ao esquema de ação padrão. As telas do jogo também apresentam instruções contextuais.

### Movimentação e combate

| Comando | Ação |
| --- | --- |
| A / D ou ← / → | Mover-se para a esquerda / direita |
| W, ↑ ou Espaço | Saltar; W / ↑ também interage com estruturas escaláveis próximas |
| S ou ↓ | Agachar e olhar um pouco mais abaixo; descer quando escalando |
| F ou botão esquerdo do mouse | Ataque primário, de acordo com a arma equipada |
| Botão direito ou botão central do mouse | Ataque secundário |
| E | Esquiva; mantenha pressionado para a guarda de Forty |
| Q | Esquiva, inclusive com Forty |
| Shift (segurar) | Guarda frontal |
| X | Ultimate, caso desbloqueada |
| R | Interagir com contato, baú, porta, passagem, mecanismo ou acampamento |
| 1 / 2 | Usar curativo / tônico de stamina |
| 3–6 | Solicitar apoio dos companheiros recrutados, conforme os atalhos exibidos no HUD |
| I | Inventário do grupo |
| J | Diário |
| Esc | Pausar |

No menu de pausa, o esquema **Clássico** permite trocar o ataque secundário para E e a esquiva/guarda especial para o botão direito. Q, Shift e o botão central permanecem disponíveis para suas respectivas funções.

### Mapa, localidades e menus

| Contexto | Comando | Ação |
| --- | --- | --- |
| Mapa | WASD, setas, Tab ou clique | Selecionar destino acessível |
| Mapa | Enter / Espaço | Entrar na fase ou localidade selecionada |
| Mapa | P | Fichas e seleção do grupo |
| Mapa | C | Crônica da jornada |
| Mapa, seleção, grupo | O | Comércio disponível |
| Vila ou entreposto | A / D | Caminhar pelo local |
| Vila ou entreposto | R / V | Interagir com moradores / conversar com comerciante |
| Vila ou entreposto | O | Abrir comércio, quando disponível |
| Vila ou entreposto | H | Entrar ou sair de casas próximas à porta |
| Vila ou entreposto | T | Conversar sobre uma missão comunitária |
| Vila ou entreposto | G | Conversar com o grupo |
| Vila ou entreposto | B | Interagir com um contato de expedição, quando houver |
| Vila ou entreposto | Tab | Trocar o protagonista controlado |
| Acampamento | A / D ou ← / → | Selecionar companheiro |
| Acampamento | Enter / Espaço | Assumir o controle do companheiro selecionado |
| Acampamento | T / G | Conversa individual / conversa do grupo |
| Acampamento | R / Esc | Voltar à exploração |
| Diálogo | 1–4 ou clique | Selecionar uma opção quando exibida |
| Diálogo | Enter / Espaço | Avançar; quando há opções, seleciona a primeira |
| Documento | Enter / Espaço / Esc | Encerrar a leitura e prosseguir |

### Comandos globais

| Comando | Ação |
| --- | --- |
| M | Silenciar ou reativar o áudio |
| F2 | Alternar gráficos completos (60 FPS) e econômicos (30 FPS) |
| F3 | Exibir ou ocultar indicadores de desempenho |
| F5 | Salvar a campanha |
| N (tela inicial) | Iniciar nova campanha quando já existe progresso, com confirmação |

## A campanha e o mapa

A jornada é dividida em seis setores de dificuldade crescente. O atlas revela novos destinos conforme o jogador conclui as fases ou encontra acessos secretos. As fases terrestres, marítimas e fortificadas têm estruturas e ambientes distintos. Bandeiras e torres identificam fases e fortalezas, sem numeração nos marcadores. O atlas representa também Juu Daixo, Trogu, Thaelorien, Sularien e Lombonia como referências cartográficas, não locais jogáveis desta campanha. A geografia permanente representa bosques, clareiras, prados, baixios, dunas, brejos, cursos hídricos e escarpas costeiras desde o início, incluindo o relevo da ilha de Nogard. Somente os marcadores de fases, localidades e conexões são revelados com o progresso; o detalhe do interior de Nogard aparece ao alcançar essa parte da jornada. A cartografia é uma representação esquemática dos biomas e não antecipa os segredos.

| Setor | Fases | Ambiente predominante |
| --- | --- | --- |
| Aurenval | 1–5 | Bosques, clareiras, tocas e depósitos |
| Costa oriental | 6–10 | Ancoradouros, baixios e passagens costeiras |
| Sul de Oleakia | 11–15 | Bosques, dunas, ruínas e fortalezas |
| Ponta de Oleakia | 16–20 | Brejos, estaleiros, falésias e guarnições |
| Travessia naval | 21–25 | Conveses, porões, estreito e desembarque |
| Interior de Nogard | 26–30 | Ravinas, nascentes, torres, cristas e cidadela |

Os quatro primeiros setores oferecem caminhos principais alternativos que convergem antes da fortaleza. Não é preciso concluir as 30 fases para terminar a história: o percurso principal mínimo passa por 26, e as demais podem ser revisitadas. As expedições secretas são independentes, não integram essa contagem.

Cada fase possui um objetivo narrativo principal, associado ao avanço da jornada, e pode ter objetivos opcionais. As fortalezas e outros confrontos importantes exigem derrotar o adversário que bloqueia a saída antes de prosseguir. Após concluir uma fase pelo caminho principal, é possível voltar a ela e escolher começar pelo início ou pelo acampamento central.

## Os protagonistas

O jogador controla um herói por vez. Os membros recrutados permanecem disponíveis na seleção do mapa e nos acampamentos, com evolução, habilidades, equipamentos e recursos próprios.

| Protagonista | Papel | Estilo de jogo |
| --- | --- | --- |
| **Happidoh** | Batedor da Costa | Ágil e versátil; salto duplo, combate rápido com adaga e possibilidade de adquirir arcos. |
| **Forty** | Defensor Comunitário | Resistente, com vida e defesa elevadas, escudo, guarda e investidas; pode adquirir espadas de uma mão. |
| **Form** | Verificador de Relatos | Combate tático à distância, inicialmente com dardos; pode descobrir cajados, talentos arcanos e Fireball. |

Há ainda **dois protagonistas secretos**. Eles possuem armas, equipamentos, jornadas e habilidades próprias. Seus nomes, localizações e condições de recrutamento foram omitidos deste manual para preservar a descoberta durante a campanha.

Os heróis em reserva não lutam automaticamente ao lado do jogador, mas podem prestar apoios rápidos por meio das teclas 3–6. Cada apoio tem um efeito próprio, custo ou tempo de recuperação e restrições de uso. O HUD identifica os membros recrutados, o herói ativo e a disponibilidade dos apoios. Os apoios aparecem alguns passos à frente, se houver terreno seguro, e permanecem visíveis por 1,15 s; o efeito depende da especialidade do aliado. No acampamento, é possível selecionar outro companheiro sem reiniciar o cenário. Os aliados em reserva não são exibidos fisicamente junto ao checkpoint.

## Combate e exploração

### Combate

- Ataques primários variam com o herói e o equipamento. Golpes rápidos, armas pesadas, arcos e projéteis arcanos oferecem diferentes maneiras de enfrentar os adversários.
- Ataques normais podem formar combos. Habilidades secundárias, esquivas e guarda utilizam stamina; habilidades e consumíveis possuem recargas.
- A guarda é direcional: mantenha-se voltado para o ataque. Os golpes ofensivos com escudo de Forty são distintos da postura defensiva, com indicação visual própria. Esquive de golpes anunciados e aproveite os períodos de recuperação dos inimigos.
- Alguns equipamentos alteram o próprio estilo de combate, não apenas o dano. Ao utilizar arcos, agachar permite disparar mais baixo contra inimigos próximos ao chão.
- Observe o HUD para acompanhar vida, stamina, experiência, habilidades, consumíveis e os apoios disponíveis.

A campanha apresenta fauna hostil, patrulhas de Nogard, combatentes com diferentes constituições e equipamentos, arqueiros, unidades pesadas, cavalaria e adversários especiais, como criaturas voadoras ou camufladas. Os chefes desenvolvem padrões progressivamente mais exigentes.

### Travessia e exploração vertical

Pequenas placas de madeira ajudam a reconhecer os trechos da campanha, sem texto permanente no cenário. Ícones de inscrição identificam nomes de lugares e dicas; setas identificam somente orientações de caminho. Aproxime-se de uma placa e pressione R para ler o nome do lugar, a orientação de ida ou retorno ou uma dica por alguns segundos; pequenas reservas de caixas, mantas e lanternas dão contexto aos caminhos e às galerias. Elas são referências visuais, não novos itens coletáveis nem garantias de que um abismo seja seguro. Observe também marcas de direção nos troncos, esculturas de madeira e santuários regionais. R junto a objetos notáveis abre uma inspeção e registra o contexto no Compêndio. Algumas entradas de campo são casas com acervo e retorno pela porta; os acessos possuem fachadas ou molduras. Alguns santuários permitem conhecer tradições locais e receber missões opcionais.

A rota principal convive com patamares elevados, galerias subterrâneas, câmaras e atalhos. Use S para olhar abaixo de bordas e identificar um possível caminho oculto. Nem toda queda é segura: alguns abismos são perigos reais.

- Escadas: W/S para subir e descer; A/D permite soltar lateralmente; W+A/D ou Espaço+A/D permite saltar para o lado, quando há espaço livre. W sozinho não força uma saída pelo topo.
- Cipós: utilize os comandos direcionais para orientar o personagem e salte para atravessar vãos.
- Molas e mecanismos: pressione R próximo ao elemento interativo indicado para ativá-lo.
- Portas e bocais de caverna: R entra, sai ou atravessa conexões entre galerias; algumas exigem chaves ou uma habilidade adequada.
- Em trechos específicos há correntes de planagem: segure Espaço no ar para aproveitar o efeito.

A partir das regiões intermediárias aparecem espinhos, fogo, lava, plataformas móveis ou temporárias, armadilhas, ventos e projéteis de baterias navais. As últimas fortalezas incluem espaços internos e desafios mais concentrados. Preste atenção aos sinais de ataques e aos limites do terreno.

## Progressão e equipamentos

Cada protagonista possui experiência individual e pode avançar até o nível 20. Combate, exploração, registros, missões e conclusões concedem XP. Os companheiros em reserva recebem um ajuste de nível de acompanhamento, evitando que fiquem excessivamente atrás dos heróis mais utilizados.

O ouro, os consumíveis e os materiais são compartilhados pelo grupo. Equipamentos e aprimoramentos pertencem a cada herói.

### Inventário e ficha de personagem (I)

O inventário pode ser acessado durante a fase, no mapa, nos acampamentos e nas localidades. Ele mostra a ficha corporal do personagem, os itens equipados, as peças guardadas, a bolsa geral e a comparação dos atributos.

| Comando | Ação |
| --- | --- |
| A / D ou ← / → | Alternar herói |
| W / S ou ↑ / ↓ | Selecionar equipamento |
| Enter / Espaço | Equipar ou retirar, quando permitido |
| Tab | Alternar entre equipamento e baú geral |
| T | Consultar técnicas ativas, passivas e apoios do herói |
| K | Acessar a oficina quando disponível |
| J | Consultar documentos no diário |
| I / Esc | Fechar inventário |

O arsenal reúne armas, armaduras, amuletos, reforços e acessórios. Compare vida, ataque, defesa, stamina, velocidade, alcance e recargas antes de trocar o equipamento; peças novas nem sempre são melhores para todos os estilos de combate.

Itens guardados não são perdidos quando outro equipamento é utilizado. As armas iniciais permanecem como opções básicas. Habilidades especiais e Ultimates podem ser desbloqueadas por descobertas e jornadas próprias.

## Vilas, comércio e oficina

Vilas e entrepostos são locais pacíficos para conversar, investigar, reorganizar o grupo e preparar a próxima etapa. Alguns moradores introduzem missões que exigem voltar a uma região anterior ou procurar outra testemunha. Casas acessíveis (H junto à porta) têm interiores de memória, oficinas, despensas e casas de pesca ou vigília, conforme o lugar. Use R junto ao morador para conversar, junto à porta interna para sair, ou junto ao caderno para abrir diretamente seu conteúdo; a leitura é independente da conversa e pode ser consultada no Diário.

### Comércio (O)

Os entrepostos oferecem artigos e preços próprios. A tela de negociação é dividida em **Comprar** (esquerda) e **Vender** (direita).

- A / D seleciona o herói.
- ← / → ou Tab alterna a coluna; W/S ou ↑/↓ seleciona o artigo.
- Enter, Espaço ou clique negocia o item. Os controles de paginação permitem acessar listas longas.
- Peças guardadas e mercadorias aceitas pelo comerciante podem ser vendidas. Equipamentos em uso precisam ser retirados antes.
- Vendas de equipamento exigem confirmação. Achados únicos negociáveis vendidos podem ser recuperados na coluna de compra, preservando seu nível de forja.
- Habilidades aprendidas e equipamento inicial não são negociáveis. Documentos e pistas importantes permanecem registrados no Diário, mesmo quando o jogo permite negociar a mercadoria correspondente.

### Oficina (I → K)

A oficina está disponível fora das fases e nos acampamentos. Permite preparar consumíveis e aprimorar equipamentos e receitas até **+3**. Os custos em moedas e materiais são exibidos antes da confirmação.

Ervas medicinais, minério polido, âmbar e relíquias têm valor tanto para o comércio quanto para o artesanato. Decida se vale a pena vender o material ou guardá-lo para um equipamento importante.

| Provisão | Uso |
| --- | --- |
| Maçã | Cura imediata ao coletar, quando a vida não está cheia |
| Kit de curativos | Recupera vida; tecla 1; possui recarga |
| Tônico de viagem | Recupera stamina e acelera temporariamente sua regeneração; tecla 2 |

A preparação de provisões e os aprimoramentos das receitas podem melhorar sua eficácia. As provisões são recursos partilhados; evite gastá-las sem necessidade.

## Missões, diário e narrativa

O Diário (J) mede o progresso narrativo e as descobertas, sem revelar missões ainda não recebidas.

| Conteúdo | Finalidade |
| --- | --- |
| Principal | Missão global da campanha e objetivos individuais de cada fase; filtro Campanha mostra apenas o registro global |
| Secundárias | Pedidos locais ou comunitários, resgates, investigações, entregas, mecanismos, expedições descobertas e recrutamentos opcionais já iniciados |
| Pessoais | Jornadas ligadas aos protagonistas e suas histórias individuais |
| Pistas | Indícios de caminhos, chaves, localidades ou outras descobertas |
| Lore | Testemunhos, livros, cartas, pergaminhos e registros encontrados |
| Chaves | Identificação das chaves encontradas e indicação de uso |
| Mapas | Croquis e plantas de exploração recuperados |

Na página de registros, selecione os filtros de **tipo, fase, situação e herói** diretamente na interface. O teclado também permite selecionar categorias (1–7), fases (A/D ou setas), situação (F), herói (H) e registros (W/S ou setas verticais). Enter fixa uma missão compatível, permitindo acompanhar seus objetivos no HUD. Page Up/Page Down ou a roda do mouse percorrem textos extensos.

O Compêndio de Virtude, na aba B do Diário, reúne personagens, bestiário, geografia, povos, devoções e história que o grupo descobriu. Conversas, documentos, inspeções, visitas e encontros acrescentam informações; verbetes desconhecidos não são listados.

Missões de recrutamento descobertas aparecem em Secundárias, mostram o documento procurado e o local de retorno, e atualizam o estado ao obter o documento ou concluir o recrutamento. Não revelam personagens antes do encontro.

Os mapas ficam em uma página própria; pressione G ou clique na aba correspondente. Use ←/→ ou A/D para alternar entre os mapas descobertos.

### Conversas e documentos

Os moradores, contatos de fase, comerciantes e civis nogards têm identidades estáveis por localidade, com nomes, retratos e aparência próprios. O Diário e o Compêndio identificam o mesmo contato visto no jogo; reencontros próximos são intencionais. Os personagens jogáveis e os NPCs com diálogos têm retratos pictóricos próprios, com identidade visual comum. Os cinco heróis usam ilustrações originais do jogo baseadas nas referências canônicas de Virtude, preservadas na Wikia de origem. Os NPCs com retratos oficiais mantêm sua arte, e os restantes têm ilustrações próprias. Os retratos são reutilizados nas telas pertinentes, incluindo HUD, inventário, diálogos e Compêndio. Os sprites de exploração permanecem independentes dessa arte.

Os dois recrutamentos secretos usam os nomes, sprites e retratos das próprias personagens quando elas estão presentes na residência de encontro. As condições de descoberta e de retorno continuam registradas no Diário após o primeiro contato.

A conversa inicial ensina os comandos básicos dentro da história; as falas de campo explicam por que os moradores precisam de ajuda e como suas tarefas se encaixam na crise. Textos mais longos são divididos em páginas legíveis com Enter/Espaço, sem perder conteúdo.

As conversas oferecem assuntos contextualizados e permitem escolher mais de uma resposta antes do encerramento. O jogo memoriza o que já foi discutido e prioriza novidades em reencontros. Os membros pertinentes das jornadas pessoais participam do diálogo mesmo quando outro protagonista é o líder. Companheiros recrutados podem comentar assuntos pertinentes; perguntas sobre pessoas, deuses e tradições surgem quando mencionados no contexto, sem revelar assuntos futuros.

Ao encontrar documentos narrativos relevantes, a leitura abre automaticamente e pausa a ação. Enter, Espaço ou Esc devolve o controle ao jogo. O texto recuperado permanece no Diário para consulta posterior.

Livros, cartas, pergaminhos, registros e placas exploram as origens, ofícios e tradições oleakes e nogards ao longo das 30 fases. Pescadores, artesãos e outros moradores nogards neutros aparecem em contextos pertinentes, com fisionomias humanoides ou reptilianas, cristas e estatura próxima à humana e élfica, normalmente acima dos Oleakes. Redes, estacas de maré, marcos e objetos domésticos reforçam o contexto sem acrescentar colisão. A narrativa distingue a crise militar das relações entre moradores e comunidades. As escolhas locais podem mudar testemunhos e descobertas, mas não reescrevem o desfecho histórico central.

## Segredos e revisitas

A exploração opcional faz parte da identidade do jogo:

- Galerias em vários níveis, túneis conectados, câmaras e passagens escondidas.
- Baús, chaves, mapas, acessórios raros, equipamentos exclusivos e habilidades.
- Mecanismos que exigem capacidades específicas de determinados heróis.
- Saídas alternativas identificadas, que exigem chaves ou condições de acesso e revelam novos locais no mapa.
- Quatro expedições opcionais independentes, com desafios próprios e recompensas únicas.

Uma saída alternativa não substitui a conclusão principal da fase. Ao confirmá-la, o mapa revela o local secreto; o jogador escolhe quando visitá-lo. Nas expedições, retornar ao contato permite decidir como tratar o registro recuperado, com benefícios que dependem da escolha.

Uma nova campanha gera uma semente procedural própria. Dentro da mesma campanha, as fases mantêm sua planta reproduzível, permitindo voltar a caminhos ainda não explorados. Recompensas únicas de exploração e progressão não são creditadas novamente de forma ilimitada.

## Salvamento e configurações

A campanha possui salvamento automático e manual (F5), com cópia de segurança. São preservados os destinos descobertos, heróis recrutados, experiência, equipamentos, moedas, inventário, missões, escolhas, registros, sementes e recordes.

A retomada em disco ocorre pelo mapa, não pela posição exata do personagem no cenário. O checkpoint central ajuda durante a tentativa da fase; derrotas e reinícios não revertem as recompensas persistentes já creditadas. Não há necessidade de manter o jogo aberto para conservar o progresso.

Local padrão dos arquivos de salvamento:

- Windows: `%LOCALAPPDATA%\CoelhoHappidoh\campaign.json`.
- Linux/macOS: `$XDG_DATA_HOME/CoelhoHappidoh/campaign.json`, ou `~/.local/share/CoelhoHappidoh/campaign.json` quando a variável não estiver definida.
- A cópia de segurança utiliza `campaign.bak` na mesma pasta.

A versão atual migra salvamentos anteriores compatíveis. Fases já exploradas em versões mais antigas podem conservar a geometria anterior. Não é recomendável abrir um salvamento novo com executáveis antigos. A opção de iniciar uma nova campanha substitui o espaço de salvamento após confirmação; mantenha uma cópia externa se desejar conservar campanhas diferentes.

A atmosfera inclui cenários em paralaxe, clima por bioma, ambiência e trilhas instrumentais originais que acompanham os contextos da jornada. F2 reduz a carga gráfica e limita a apresentação a 30 FPS, preservando a lógica de jogo. F3 auxilia na avaliação de desempenho e M controla o áudio.

## Universo de Virtude e desenvolvimento

Coelho Happidoh: A Crise Naval de Nogard é um projeto da **TLC Software**, situado no universo ficcional de Virtude. Os acontecimentos centrais têm como referência a crise naval de 786; diálogos, localidades de gameplay, missões e demais contribuições narrativas são adaptações originais, sujeitas à validação de continuidade. Consulte [LORE.md](LORE.md) para conhecer o fundamento narrativo e a distinção entre referência e conteúdo criado para o jogo.

A campanha está em homologação. Entre os pontos a revisar antes de 1.0 estão dificuldade, economia, acessibilidade de passagens procedurais em diferentes sementes, fluidez de diálogos, animações e desempenho. A geração procedural e o balanceamento não são garantias de ausência de falhas.

### Referências do projeto

- [TLC Software](https://tlc-software.netlify.app) — portfólio do estúdio.
- [Histórico de versões na branch dev](https://github.com/tiago-lcustodio/CoelhoHappidoh/blob/dev/README.md) — registro técnico e cronológico das entregas.
- [Roadmap](ROADMAP.md) — planejamento e acompanhamento do projeto.
- [Documentação da arte](art/README.md) — infraestrutura gráfica e assets.
- [Repositório e issues](https://github.com/tiago-lcustodio/CoelhoHappidoh) — código e acompanhamento técnico.

Para executar os testes automatizados:

```bash
python -m unittest discover -s tests -v
```

O README da branch `main` é o manual de referência da versão disponível ao jogador. A branch `dev` conserva o histórico incremental dos desenvolvimentos. A cada nova entrega, este manual deve refletir o estado atual das funcionalidades, sem acumular o registro de versões.

