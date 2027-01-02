# Coelho Happidoh: A Crise Naval de Nogard (v0.94.0)
<img width="1277" height="713" alt="image" src="https://github.com/user-attachments/assets/e7120191-7b3f-4e71-9f6a-bd80dc510376" />

## v0.94.0 — Epílogo ilustrado e terminal de homologação

- Quatro pinturas originais para o epílogo da fase 30 (cidadela, estreito, retorno e novas jornadas), com créditos, retratos do grupo e participação condicional das protagonistas secretas.
- Trilha de epílogo exclusiva em 16 compassos, com flauta, harpa, violoncelo, cordas e trompa nos três stems já utilizados pelo mixer. Avanço, retorno, salto e reapresentação pelo resumo; epílogo pendente retorna ao carregar o save.
- Ctrl + Alt + T no mapa abre terminal local. `Unlock All Places` disponibiliza destinos principais, localidades e expedições; `Unlock All Heroes` disponibiliza todos os protagonistas. Sem execução de código, conclusão fictícia ou recompensas automáticas.
- Flags independentes persistidas, validação de saves com ou sem os novos campos; recrutamentos narrativos não são registrados apenas pelo comando. Mapa indica modo de teste; a campanha normal continua intacta.
- Testes de integração do encerramento, atalhos, restauração e áudio adicionados. Próxima etapa: homologação completa rumo à 1.0.

## v0.93.0 — Bestiário, expedições e desafio final

- Catálogo passa de 14 para 21 perfis (+50%): lobo corredor, escorpião couraçado, escaramuçador, atirador de vigília, escudeiro de muralha, alabardeiro e fundeiro naval. Distinções de cadência, alcance, defesa, recuo e trajetória de projéteis, com identificação visual e verbetes no Compêndio.
- Introdução progressiva a partir da fase 3, por contexto e bioma, preservando as unidades obrigatórias das missões, o sorteio principal e as identidades de recompensa.
- Quatro expedições recebem perigos adicionais anunciados: rocha em cisternas, carga e escaramuçador nos trilhos, rocha e atirador nas correntes, carga e fundeiro no farol.
- Fases 26–30: aumento gradual de 2–10% na vida e 1,2–6% no dano em relação à curva anterior; Guardião das Torres com mais uma oportunidade de rajada na segunda fase e ligeiro ajuste de vida dos dois chefes finais. Sem aumento de velocidade.
- Atributos, equipamento, XP, nível recomendado, treino de regresso e save da 0.92 preservados. Testes de comportamento, geração, expedições e desenho dos perfis adicionados.
- Próxima etapa: homologação completa em campanha, correções pontuais e preparação da versão 1.0.

## v0.92.0 — Atributos, curva de níveis e treino de regresso

- Cinco atributos naturais por classe (vigor, força, destreza, foco e resistência), com vida, dano, stamina, defesa, guarda, regeneração e esquiva derivados; mantidos os valores iniciais e a física, alcance, cadência e habilidades homologados.
- XP até o nível 20 passa de 13.300 para 26.750, com progressão mais espaçada após os primeiros níveis. Saves anteriores migram preservando nível e fração da barra de XP.
- Mapa e seleção indicam o nível recomendado do destino e a preparação do herói; inventário mostra atributos naturais, atributo ofensivo e ganhos previstos do próximo nível. Não há bloqueio artificial por nível.
- Treino de regresso em fases já concluídas pelo herói: começar do início, derrotar a quantidade indicada de inimigos distintos e concluir; XP adicional uma vez por herói e fase, com minério uma vez por fase para o grupo. Recompensas antigas continuam únicas.
- Diagnóstico reproduzível em `python balance_report.py --seeds 5`: rota rápida, equilibrada e exploratória, inimigos medianos e golpes básicos estimados; não substitui uma campanha jogada. Na amostra, chegada à fase 30 estimada nos níveis 15, 19 e 20, respectivamente.
- Próximo: 0.93.0 — variedade de inimigos, dificuldades das expedições opcionais e refinamento de Nogard (26–30).

## v0.91.0 — Arsenal e especialização dos cinco protagonistas

- Dez novos ataques secundários selecionáveis em I: dois por herói. Happidoh: ricochete e estocada; Forty: ruptura de guarda e varredura; Form: geada e pulso arcano; Néria: giro de bastão e golpe de repulsão; Liana: flecha de precisão e disparo cruzado.
- Disparos alternativos usam o ciclo de arco sincronizado; o giro de Néria tem rotação do bastão articulado e área bilateral. A geada reduz deslocamento de inimigos comuns temporariamente, sem mudar a cadência da IA.
- Oito peças de equipamento novas para Néria e Liana, encontráveis ao explorar; recompensas anteriores e progressão de forja preservadas.
- Espaços exclusivos de armadura, amuleto, botas, mão auxiliar e acessório. Arma/técnica de catálogo não soma bônus com arma/técnica alternativa; peças incompatíveis ficam guardadas. Armaduras convencionais têm vantagens diferentes por classe e possíveis custos de mobilidade.
- Saves anteriores continuam válidos; peças e níveis de forja são preservados. As alternativas já encontradas podem ser selecionadas no inventário.
- Próximas entregas: 0.92.0 curva de atributos e nível recomendado; 0.93.0 variação de inimigos e desafios finais, com homologação antes da 1.0.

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

## v0.90.12 — Identidades regionais e recrutamentos
- Elenco individual por fase, povoado, residência e contato civil nogard; nomes, retratos, sprites, Diário e Compêndio coerentes com o lugar. Reencontros justificáveis nas regiões próximas preservados.
- Néria aparece como guardatrilhas oleake e Liana Meywood como ranger de Thaelorien, com os próprios sprites e nomes na primeira casa de seus locais secretos. Documentos e condições de recrutamento inalterados.
- Memória de conversas e testemunhos por identidade individual; chaves mecânicas de missões, comércio e saves preservadas.

## v0.90.11 — Missões de recrutamento no Diário
- Recrutamentos opcionais passam de Pistas a Secundárias após o primeiro diálogo, com objetivo, livro específico, local de retorno e estados Em andamento, Retornar e Concluída; podem ser fixados.
- Saves anteriores reutilizam os registros de diálogo e de recrutamento, sem revelar personagens ou missões ainda não descobertas.

## v0.90.10 — Identidade visual do grupo
- Cinco retratos originais dos personagens jogáveis, na direção pictórica da 0.90.9, mantendo fisionomias, cores e atributos canônicos de Virtude.
- Arte compartilhada pelas telas de diálogo, inventário, HUD, seleção e Compêndio, com os recursos locais e cache existentes. Sprites, animações, combate e saves permanecem inalterados.
- As imagens de referência da Wikia permanecem no repositório de origem; retratos dos NPCs não foram alterados.

## v0.90.9 — Retratos originais de Virtude
- Cobertura de todos os NPCs com diálogo, inclusive vigia inicial, ofícios locais oleakes e moradores nogards. Retratos pictóricos originais em WebP; os retratos oficiais existentes são preservados.
- A guardatrilhas Néria também recebe retrato próprio, sem revelar seu recrutamento ou alterar o gameplay.
- Os mesmos arquivos alimentam diálogos e Compêndio, com enquadramento e cache existentes. Nenhuma mudança na física, missões ou saves.

## v0.90.8 — Compêndio de Virtude e imersão
- Atlas com Juu Daixo na encosta, Trogu na costa, Thaelorien, Sularien e Lombonia, tonalidades regionais suavizadas; marcadores jogáveis independentes.
- Compêndio no Diário (B): personagens, fauna e inimigos, geografia, povos, religião e história desbloqueados por encontros, conversas e leituras. Sem mostrar verbetes futuros.
- Retratos de Rima, Ima e Maelis da Wikia; enquadramento de busto comum, retratos genéricos derivados dos sprites. Corrigida primeira pessoa de Rima falando sobre Maelis.
- Esculturas, reservas, marcas e objetos culturais inspecionáveis. Alturas de NPCs padronizadas entre exteriores e interiores. R na porta interna retorna à vila.
- Casas ocasionais usam entradas já existentes com fachada, acervo e retorno à superfície. Portas receberam molduras de parede, sem nova colisão, loot ou rota. Homologar visualmente os interiores e o atlas.

## v0.90.7 — Atlas geográfico permanente
- Florestas, clareiras, baixios, dunas, brejos, escarpas e recursos hídricos representados como regiões permanentes na arte do atlas de Oleakia e Nogard. O detalhe da ilha acompanha o mesmo estilo.
- Fases, localidades, rotas e segredos continuam revelados apenas pelo progresso. Não há mudanças nas posições, rotas, saves ou geometria das fases; a decoração cartográfica é uma aproximação dos biomas de gameplay, não novos topônimos canônicos.
- Adequados dois testes de diálogo da 0.90.6: a pista precisa continuar presente e as opções antigas permanecem verificadas, mesmo com falas dos companheiros e perguntas de lore adicionais.

## v0.90.6 — Companhia, devoções e ficha de personagem
- Grupo em viagem no HUD com retratos, líder, comandos e recargas; companheiros aparecem somente ao abrir o acampamento ou pedir apoio. Apoios de 1,15 s, posicionamento à frente com verificação de piso e paredes, golpes/projéteis diferenciados; a cobertura de Forty conserva sua janela de proteção.
- Perguntas contextuais sobre Maelis, Nancy, Mira, Ima e outras referências; respostas descobertas no Diário. Membros recrutados participam dos encontros pertinentes, sem revelar futuros heróis.
- Setas entalhadas, esculturas leporinas, santuários e altares de Nancy em três regiões com pedidos de investigação e retorno, recompensas únicas e registros; inscrições costeiras de Varesh e da Vigília.
- R em cadernos domésticos abre leitura independente, permite consulta posterior e retorna ao interior da casa. I é Inventário e ficha; T abre Técnicas (ativos, custos, comandos, passivas, Ultimate descoberta e apoio); negociação distingue equipamentos guardados e habilidades.
- Forty: efeito visual da investida de escudo distinto da guarda defensiva. Variantes grandes de patrulhas restritas a solo principal após regressão de distribuição observada na 0.90.5.
- Preserva esquema dos saves, plantas e rotas principais. Homologação visual e de geração procedural continua necessária.

## v0.90.5 — Culturas, moradores e atlas
- 30 núcleos culturais originais, livros, cartas, pergaminhos, registros e placas contextualizados; mais documentos encontrados por fase, com leitura imediata e Diário.
- Fisionomias humanoides e reptilianas nogards, paletas e constituições variadas, civis neutros nos locais de pesca, travessia e ofício. Objetos ambientais de maré, redes, marcos, reservas e vigília.
- Interiores com funções distintas, moradores e cadernos domésticos acessíveis com R; H entra/sai. Atlas com bandeiras/fortalezas e pequenas marcas cartográficas de vegetação, dunas, água e construções.
- Missão global identificada como Campanha no Diário, separada dos objetivos das fases; filtro próprio. Sem alteração do roteiro ou dos identificadores de save.
- A expansão cultural é candidata à revisão autoral para incorporação na Wikia (LORE.md).

## v0.90.4 — Identidade visual das placas
- Ícones de inscrição para nomes e dicas, setas exclusivamente nas placas de direção. Leitura com R preservada.

## v0.90.3 — Placas discretas e interativas
- Placas compactas sem texto no cenário; aproxime-se, pressione R e leia a inscrição em um aviso temporário. A interação com NPCs, baús e passagens conserva prioridade.
- Posições, conteúdo, geometria e saves preservados.

## v0.90.2 — Homologação: vozes de Virtude e narrativa ambiental
- Abertura contextual própria nas 30 fases, diálogos ampliados com os contatos e respostas dos heróis segundo seus papéis. Memória das escolhas anteriores preservada.
- Tutorial inicial integrado à conversa; falas extensas paginadas automaticamente, sem reduzir a fonte ou sobrepor opções.
- Placas com nomes do atlas, postes de orientação e pequenas reservas com caixas, mantas e lanternas nas superfícies e galerias existentes. Decoração sem colisão, sem alterar sementes, caminhos, recompensas ou visibilidade de destinos secretos.
- O conteúdo é adaptação original de gameplay, conforme LORE.md. A homologação jogada continua necessária.

## v0.90.1 — Homologação: conversas e comércio
- Assuntos contextualizados, memória persistente de perguntas e respostas, múltiplas perguntas por encontro e opção explícita de encerramento. Reencontros sem novidades não repetem a conversa; reflexões solitárias não geram autoentrevista.
- Comércio com compra e venda simultâneas, filtro por herói, navegação por coluna e paginação. A/D troca herói, setas selecionam artigos, Enter negocia. Venda de peças guardadas exige confirmação; achados únicos físicos podem ser recomprados com seu nível de forja.
- Equipamentos em uso, habilidades aprendidas e equipamento base não são vendáveis.

## v0.90.0 — Virtude: histórias, escolhas e caminhos ocultos
- 30 documentos temáticos de 786, em livros, cartas e pergaminhos, com vozes de moradores, passagem, abastecimento, testemunhos e crise naval. A leitura abre automaticamente na primeira coleta de documentos relevantes; ENTER, Espaço ou ESC retoma a ação. J preserva o texto.
- Conversas com escolhas 1/2/3 ou clique; respostas variam conforme o interlocutor e o protagonista. R conversa; V fala com o comerciante, R/O negocia. G conversa com o grupo nas localidades e nos acampamentos. H entra/sai das casas quando próximo às portas.
- Seis jornadas pessoais anteriores, mais cinco linhas de investigação que cruzam regiões, visitas e provas reais. O membro a quem a missão pertence fala mesmo sem liderar o grupo. Diário apresenta objetivos por fase, situação de conclusão independente da campanha, e fixação de missões pessoais/secundárias com acompanhamento no HUD.
- Dois recrutamentos opcionais por pistas e destinos secretos. Não aparecem no seletor antes de descobertos. Têm equipamentos, progressão, habilidades e Ultimates próprias; apoios 3–6 se disponíveis. A ranger tem arco especializado e flechas múltiplas. Os nomes, detalhes de recrutamento e recompensas são segredos de exploração.
- Save esquema 7 migra formatos anteriores sem alterar os IDs de recompensas existentes. O roteiro principal e as plantas homologadas são preservados. Articulação narrativa e novas personagens ainda requerem homologação jogada; escolhas locais não alteram o desfecho canônico da crise. Ver LORE.md.

## v0.80.0 — Identidade das fases, atmosfera e desafio
- 30 assinaturas com começo, meio e fim distintos: larguras, módulos, distribuição preferencial das galerias e abertura variável. Trilhas marítimas mantêm conveses quase nivelados.
- Curva de vida, dano, velocidade e preparação dos inimigos cresce até a cidadela; patrulhas nogardianas com veteranos de maior resistência (a variação de altura original foi substituída pelo padrão de v0.90.16). Os primeiros setores mantêm combate mais acessível.
- Baterias navais a partir dos Pequenos Cais e artilharia das fortalezas: sinal de impacto antes do disparo, tiro não perseguidor, possibilidade de esquiva/defesa. Alas internas com arquitetura de pedra e salões com tetos sólidos somente onde a rota permanece livre.
- Combinação de desafios por fase e novos abismos opcionais no último arco; três novas trilhas procedurais originais e gradação visual e de tensão em três atos. A vitória mantém seu motivo próprio.
- Livros, cartas e pergaminhos coletáveis com entradas distintas no Diário, sem spoilers; textos breves de gameplay. A expansão narrativa, leitura automática e diálogos com escolhas continuam na 0.90.
- Saves anteriores mantêm a planta da 0.70 nas fases com progresso registrado; fases ainda inexploradas e novas campanhas usam as novas assinaturas. Os novos perigos e documentos são aditivos, sem apagar recompensas. Homologação jogada pendente.

## v0.70.0 — Oficina, progressão e combate
- Mouse direito: secundário; E: esquiva/guarda; Q e Shift continuam disponíveis. Menu de pausa permite voltar aos controles clássicos; preferência salva.
- I > K (Oficina), acessível fora das fases e nos acampamentos: preparar kits/tônicos e aprimorar receitas, armas, técnicas, armaduras, amuletos e acessórios adquiridos até +3. Ingredientes e custos visíveis antes de confirmar. Níveis de equipamento permanecem ao trocar.
- Minério, ervas, âmbar e relíquias são ingredientes; ordens e relatos permanecem documentos. Bolsas e inimigos comuns concedem menos moedas; excedentes de provisões encontrados em campo/baús viram materiais. Saves anteriores conservam seus saldos e estoques.
- Técnicas opcionais e Ultimates (X) são descobertas nas câmaras secretas existentes de cada herói; a espada lendária de Forty +3 apara projéteis frontalmente. Apoios 3/4 mais acessíveis; curativos/tônicos têm recarga, tônicos aceleram temporariamente a recuperação de stamina.
- O conteúdo narrativo, livros, diálogo interativo e leitura automática são reservados à 0.90.0, com distribuição de documentos planejada na 0.80.0.

## v0.60.1 — Diário e inventário RPG
- Diário: filtros clicáveis independentes de tipo, fase, situação e herói; mapas em página própria (G, A/D ou setas); estados destacados e seleção direta.
- Inventário: ficha corporal com arma e habilidade efetivas, armadura, amuleto e acessórios; baú geral separado por TAB ou clique. Equipar/retirar itens opcionais e comparar atributos com cores. Reforços de catálogo mantêm seus bônus quando se usa uma arma especial.

## v0.60.0 — Interfaces e exploração
- I abre o inventário unificado, O abre comércio; J abre o diário filtrável e C mantém Jornada. Equipamentos adquiridos permanecem guardados ao trocar; compare atributos antes de equipar. Saves anteriores migram os equipamentos atualmente existentes.
- Diário reúne missões recebidas, pistas, mapas, chaves e registros de lore; TAB filtra tipo, setas fase, F situação, H protagonista. ENTER fixa secundária local.
- Mapa revela somente caminhos acessíveis; saídas alternativas anunciam o destino sem entrar automaticamente. Fase concluída permite reiniciar do começo ou acampamento central.
- W+A/D salta lateralmente da escada em qualquer altura; A/D solta suavemente; A/D orienta o herói no cipó. NPCs de missões têm escala visual revisada.

## v0.52.2 — Salto direcional das escadas
- W+A/D no topo desembarca suavemente sobre um apoio acessível ou salta para o lado livre se não houver apoio. W sozinho espera no topo. Espaço+A/D permite saltar voluntariamente de qualquer altura; A/D no meio mantém a soltura lateral. O salto usa os atributos do herói e a colisão normal.

## v0.52.1 — Desembarque direcional nas escadas
- W/S sobe e desce. W sozinho mantém o herói no topo; W+A desembarca à esquerda e W+D à direita, com apoio e passagem livre. A/D sozinho ainda solta lateralmente no meio. Setas equivalentes; Espaço continua permitindo saltar.

## v0.52.0 — Interior de Nogard e conclusão da campanha
- Cinco novas fases principais (26–30), após a fortaleza costeira: ravinas, nascentes, torres, cristas e cidadela. Atlas com quadro de detalhe da ilha; 30 fases ao todo, 26 no percurso mínimo e quatro rotas alternativas revisitáveis.
- Combinações de perigos, galerias, correntes de planagem local (Espaço no ar) e água com fôlego em uma galeria opcional. Três acessórios lendários, novas missões locais e relatos.
- Guardião das Torres (28) e Marechal da Cidadela (30), peças próprias, patrulhas de elite e terceiro estágio do confronto final (onda baixa seguida de rajada alta). Duas novas partituras.
- Save esquema 6: migra versões 1–5, mantém equipamento, escolhas, descobertas, pontos e sementes. Quem venceu a fase 25 tem acesso à 26; a antiga conclusão fica como marco intermediário. O epílogo e a crônica final são apresentados após a 30. Saves novos não são retrocompatíveis com executáveis antigos.
- Narrativa e locais de gameplay provisórios; não representam fatos canônicos novos. A conclusão é sobre reabrir passagens e preparar negociação, não conquistar a ilha.

## v0.51.0 — Expedições secretas
- Quatro mapas bônus independentes, revelados por contatos de localidades secretas. B junto ao contato recebe a pista; a expedição passa a aparecer no atlas e pode ser revisitada. Não completa nem desbloqueia fases principais.
- Carrinhos de carga sobre abismos, fuga de cisternas inundáveis, planagem temporária (segure Espaço no ar), travessia marítima em tempestade com pressão de câmera e chefe opcional.
- Registros de lore no Jornal (J, TAB Expedições) e recompensas únicas: três acessórios raros e um arco lendário, integrados ao inventário.
- Retorne ao contato com B e escolha: pacto comunitário (15% de desconto permanente no comércio indicado, kits e tônicos) ou conservar o registro (180 moedas e duas relíquias). Escolha persistente, não cumulativa.
- A campanha principal continua com 25 fases; saves compatíveis sem alteração de esquema.

## v0.50.0 — Plataforma e combate
- Fases 11–25 terrestres: espinhos, abismos reais sinalizados com cipós, vento, piso escorregadio, fogo, esmagadores e metal fundido nas fortalezas. Os conveses de 22–23 preservam o percurso marítimo.
- Rotas suspensas opcionais com plataformas móveis horizontais, orbitais, temporárias e gangorras acionadas pelo peso do herói. Recompensa própria; a rota principal continua aberta.
- Ave de falésia com rasante anunciado, escavador de emboscada e guarda camuflado com aviso e janela vulnerável; alertas a patrulhas próximas. Novos inimigos a partir de 11, 14 e 17 respectivamente.
- Chefes 15/20/25 ganham ondas rasteiras anunciadas; na segunda fase podem atingir ambos os lados. Saltar e aproveitar a recuperação.
- Geração condicionada ao espaço disponível e aos acessos existentes, sem alterar as fases 1–10 nem o esquema do save.

## v0.49.3 — Refinamentos da homologação
- I durante a fase: inventário pausado; A/D seleciona herói, W/S seleciona arma ou técnica, Enter equipa, I/Esc retorna. Achados anteriores permanecem selecionáveis; acessórios dão bônus passivos.
- Jornal J: apenas missões aceitas, registros descobertos e objetivos da trama; Enter fixa uma missão local. Novos objetivos de ativação, encontro e investigação de catacumba.
- Saídas alternativas com sinal turquesa, chave distante, confirmação e localidades permanentes no mapa; sem concluir a fase convencional. Recompensa única na primeira visita.
- Câmera de agachamento com metade da amplitude. Escada: A/D abandona lateralmente; W+A/D permite desembarque superior.
- Poses articuladas de espada, cajado e magia; variação de módulos iniciais e da distribuição subterrânea. A expansão para 30 fases permanece no próximo ciclo.

## v0.49.2 — Disparo baixo
- Happidoh com arco tem agachamento mais profundo (hitbox de 38 px, antes 46); quadril, joelhos e braços acompanham a nova postura.
- Flechas disparadas agachado passam 23 px acima do apoio, alcançando lobos e escorpiões; disparo em pé, dano e cadência preservados. A origem continua sincronizada à mão e à corda.
- Demais heróis, equipamentos e itens do backlog inalterados.

## v0.49.1 — Animação do arco
- Happidoh empunha o arco com a mão distante e puxa a corda com a próxima, com cotovelos articulados, arco flexionado, flecha encaixada, reação do tronco e retorno à pose de transporte.
- F dispara após 100 ms de preparação, com a flecha e som sincronizados à soltura. Cadência, dano, alcance, stamina, movimentação e ataque secundário mantidos. As pernas continuam usando a marcha real durante o disparo; interrupções cancelam a flecha pendente.
- Quadros vetoriais reaproveitam o cache gráfico existente. Nenhuma outra alteração do backlog nesta versão.

## v0.49.0 — Jornada e arsenal
- Fases 1–10 com complexidade gradual: relevo inicial moderado, rotas suspensas na 2, galerias a partir da 3, poços de recuperação com molas a partir da 5 e escala vertical completa (1:3) na 10. Fases posteriores conservadas.
- 18 achados exclusivos de classe, seis por herói: arco e acessórios de batedor, espada de uma mão mantendo o escudo e equipamentos de defesa, Fireball e implementos arcanos. Acione R junto ao estojo para adquirir automaticamente; F usa a arma principal e E mantém a técnica de classe ou conjura Fireball. Achados permanentes por herói, mesmo quando encontrados por um companheiro.
- Inventário e status mostram equipamento; projéteis e armas têm arte própria. Saves existentes permanecem compatíveis: revisite fases anteriores para procurar o equipamento ainda não descoberto.

## v0.48.1 — Refinamento visual da escalada
- Vista posterior original para cada herói, com membros alternados, mãos livres, equipamento guardado e apoio sincronizado com degraus de 18 px.
- A pose congela quando o herói para, acompanha a descida em sentido inverso e ajusta os punhos aos montantes no desembarque. Física, controles e níveis inalterados.

## v0.48.0 — Rede subterrânea e molas
- Galerias adicionais sob patamares comuns: poços opcionais para quedas, câmaras conectadas e baús. S amplia a visão para o piso subterrâneo próximo.
- Bocais de caverna (R) ligam pontos diferentes da mesma fase em ambas as direções; os retornos permanecem disponíveis.
- Molas contextuais (R) dão impulso físico até acima da boca do poço. A/D permite escolher onde pousar. Escadas permitem sair lateralmente com A/D quando há espaço livre.
- Conveses marítimos e layouts legados conservados; os IDs anteriores de recompensas permanecem válidos.

## v0.47.0 — Galerias dentro dos maciços
- Escavação real de rocha em fases terrestres: corredores, pisos sobrepostos, poços e escadas internas, mantendo o percurso superior.
- Baús, chaves individuais, inimigos e contatos com missões de resgate, busca ou auxílio. Diário subterrâneo (J, TAB).
- Saídas opcionais seladas podem concluir fases sem a bandeira ou revelar comunidades secretas. As fases marítimas e layouts legados são preservados.

## v0.46.0 — Exploração em escala vertical

- Nas fases terrestres não legadas, a altura explorável (piso mais alto até o mais baixo) passa a aproximadamente 1/3 da largura jogável, sem contar o fundo decorativo ou as salas separadas. Escarpas passam a ligar grandes patamares no percurso principal; redes de plataformas em diferentes alturas oferecem escadas, portas, tesouros, e travessias de corda quando há espaço.
- Escalada redesenhada com alternância de mãos e joelhos, sincronizada ao deslocamento real, incluindo descida e pausa. A versão procedural de contingência também ganhou animação.
- Área final limitada a 1120 px nas fases comuns e 1500 px nas fortalezas; reduzida a distância da bandeira até a borda. Conveses marítimos mantêm seu perfil horizontal e layouts legados permanecem compatíveis. IDs anteriores e formato do save preservados.
- Renderização de terreno e degraus de escada restringida à faixa vertical visível para limitar custo.

## v0.45.0 — Escarpas e caminhos secretos

- As fases terrestres não legadas ganham duas escarpas grandes no próprio percurso, delimitando vales ou plataformas altas. Cada vão recebe patamar de recuperação e escada que permite voltar ao nível superior. S amplia a visão junto às escarpas.
- Novos conjuntos de quatro patamares em múltiplas alturas, com cipó/corda ligando plataformas afastadas e patamar inferior de recuperação com escada. A instalação depende do espaço disponível da semente, evitando colisões com terreno anterior. Conveses de mar aberto conservados.
- As câmaras profundas agora levam a uma segunda galeria com desníveis, escadas e tesouros. Quatro delas têm uma saída alternativa para destinos secretos (dois refúgios/vilas e dois entrepostos). Não concluem a missão principal; os destinos aparecem no mapa somente depois de descobertos e permanecem disponíveis para revisita.
- Saves v5 continuam compatíveis; descobertas são persistidas no inventário. Os 25 níveis principais, os IDs de recompensas existentes e as animações foram preservados. A topografia é regenerada ao entrar novamente; o layout legado permanece intacto.

## v0.44.0 — Exploração e missões secundárias

- Diário (J) separa objetivo principal, descobertas, missões pessoais, comunitárias e documentos/mapas. Use Tab para alternar páginas.
- Onze missões comunitárias: oito oferecidas por moradores de vilas e entrepostos (T), três iniciadas por notas escondidas. Busca, resgate de prisioneiros após derrotar guardas, socorro com curativos e mensagens entre assentamentos. Volte ao contato para receber moedas e XP; progresso persistente.
- O relevo anterior permanece. Cada fase ganha uma entrada baixa discreta, revelada ao agachar (S) nas proximidades e acessada com R. A câmara separada tem desnível de 500 px, escadas longas, patamares e baú. As 23 fases não marítimas ganham também uma rota alta com escada, duas plataformas distantes e corda para travessia; conveses 22 e 23 permanecem planos.
- Baús podem conter notas originais de exploração, mapas da geometria real da fase e cinco artefatos únicos não comercializáveis nas fases avançadas. Menos relatos de viagem avulsos; mais ervas, minerais, moedas e consumíveis. Mapas e notas ficam no diário.
- Animações e física preservadas. Save v5 compatível; duas novas mercadorias recebem zero em saves anteriores. Itens comuns ainda não recolhidos podem mudar de tipo nas revisitas.

## v0.43.0 — Relevo e caminhos ocultos

- As fases terrestres alternam degraus compactos, clareiras largas, encostas, vales e passarelas de várias alturas. Cada fase tem perfil de relevo e sequência de larguras próprios; a semente varia as plataformas e itens. Conveses de mar aberto continuam quase nivelados.
- Galerias mais profundas (até 218 px), algumas com balcão interno e piso inferior. S revela mais do terreno perto de suas entradas. Portas e baús espalhados por chão, terraços e cavernas, com câmaras de formatos variados; escadas podem surgir de ambos os lados.
- Selos especiais exigem investida de escudo ou dardo perfurante; mirantes dependem do alcance físico do salto. Pistas não ordenam jogar com um nome específico. IDs de missões, chaves e baús mantidos.
- Bandeira final recuada 125 px e caminhada de conclusão sincronizada pelo deslocamento. Preservamos os perfis de heróis/inimigos, combate e formato de save. As fases reconstroem o relevo na próxima entrada; recompensas antigas já registradas permanecem registradas, mas posições/índices de itens comuns podem mudar.

## v0.42.2 — Cadência e repouso

- Happidoh corre a 348 px/s (antes 408); ciclos dos três heróis com cadência menor, apoios dimensionados e menor elevação das botas.
- Corrigida a projeção cumulativa dos ombros em poses compartilhadas, especialmente no gesto de inspeção do equipamento e na escalada. Cotovelos permanecem articulados e o gesto retorna à pose neutra.
- Sem mudanças nas vilas, inimigos, colisões, impulso vertical ou saves.

## v0.42.1 — Passadas e apoios

- Ciclo visual proporcional ao deslocamento efetivo, com apoio da sola, flexão de joelhos e recuperação aérea diferentes para cada um dos três heróis.
- Marcha sincronizada também para soldados, pesados, chefes, arqueiros, lanceiros, cavalaria, lobos e escorpiões; fases não reiniciam a cada inversão.
- Sombra de contato discreta, menor inclinação exagerada, parada ao bloquear o deslocamento, e respiração/feições refinadas dos NPCs.
- Física, velocidade, colisões, combate e saves preservados. Cache de animação limitado aos mesmos 24 MiB, sombra reutilizada.

## v0.42.0 — Animações orgânicas

- Camada procedural compartilhada: transferência de peso do tronco, contrarrotação da cabeça, quadris e ombros, respiração e movimento atrasado de orelhas, lenços, capas e caudas.
- Perfis específicos para os três heróis, soldados, arqueiros, lanceiros, pesados, chefes, lobos, escorpiões e cavalaria (cavalo e cavaleiro).
- Transições visuais de início de marcha e parada dos heróis, início de patrulha/perseguição dos inimigos. Ataques, controles, hitboxes e saves preservados.
- Cache de quadros separado por categoria, espelhamento sem recompor o rig, recorte antes de reduzir a resolução, rotação de peças reutilizada e 24 FPS de animação dos inimigos (jogo continua a 60 FPS).
- Mantido o limite de 24 MiB dos caches de sprites, além do cache de cenários já existente. Benchmark reproduzível: `python tools/benchmark_animation.py`.

## v0.41.4 — Organicidade e perspectiva

- Torsos vetoriais em três quartos, com peito, gola e fivela voltados para o olhar; ombro próximo recuado e ombro distante atrás do tronco.
- Cotovelos relaxados, quadris coerentes, orelhas que deixam o rosto mais legível e contornos de braços mais suaves.
- Poses frontais, física, equipamentos e saves preservados.

## v0.41.3 — Identidade visual e animação

- Rosto, cabelo, paleta, vestes e orelhas redesenhados no atlas vetorial conforme os retratos v11 da Virtude Wikia; Forty tem uma orelha dobrada e Form não usa óculos.
- Passos em oito fases, braços e tecido com movimento secundário, saltos e quedas com evolução de pose, pousos por biotipo e marcha defensiva.
- Sem mudanças de velocidade, hitboxes, saltos, combate ou saves.

## v0.41.2 — Biotipos e movimento

- Silhuetas e articulações próprias: Happidoh esbelto, Forty robusto, Form intermediário.
- Cadência, passada, salto, queda, esquiva, guarda e deslocamento agachado com poses distintas.
- Velocidades de movimento e de agachamento/guarda refinadas; poeira dos passos acompanha a cadência.
- Colisões, altura e quantidade de saltos, equipamento e formato de save preservados.

## v0.41.1 — Retratos e câmera
- Retratos v11 da Virtude Wikia (Happidoh, Forty e Form) nos diálogos, seleção/status, HUD, inventário, acampamento e crônica. Arquivos locais originais, carregamento com cache e fallback para a arte anterior. Sprites de jogo preservados.
- Ao manter S/seta abaixo no chão, a câmera desce suavemente até 120 px. Ao soltar, volta à posição normal; não interfere em escadas/cipós, física ou saves.

## v0.41.0 — As águas do estreito
- **Cinco fases novas:** 21 Partida de Oleakia, 22 Estreito de Nogard, 23 Bloqueio naval, 24 Desembarque em Nogard e 25 Fortaleza costeira. A fase 20 desbloqueia a travessia; as quatro rotas alternativas antigas continuam opcionais. Conclusão mínima: 21 de 25 fases; exploração integral: 25/25.
- **Mar aberto:** conveses, mastros, velas, porões, cordas, guinchos e vãos sobre a água, com dimensões sorteadas por semente. Os conveses mantêm diferenças de altura pequenas e colisões estáveis, sem controle de navio nem balanço físico; ondas, velas e bandeiras têm animação visual. Usam os controles existentes e são acessíveis aos três heróis.
- **Combate:** invasor de convés (variante rápida do lanceiro) e marinheiro de patrulha (variante de ataque à distância), com braçadeiras, atributos e cadências próprias. Comandante do Estreito na fase 25, com equipamento vetorial próprio, rajadas, investidas, varreduras e segunda fase. Sem cavalaria sobre embarcações.
- **RPG:** cinco missões opcionais e dez registros adicionais, três diálogos de arco, crônica com cinco setores e cinco fortalezas. Duas partituras marítimas originais e uma de chefe, com stems adaptativos e preparação no carregamento.
- **Save schema 5:** migra os esquemas 1–4, preserva as vinte fases, sementes, equipamentos, missões pessoais e recompensas. A conclusão anterior da fase 20 permanece registrada; a nova conclusão é na fase 25. A crônica final volta a ser apresentada após o novo desfecho. Não é preciso reiniciar o jogo; versões anteriores não leem o novo esquema.
- Nomes e acontecimentos novos são adaptações de gameplay em 786, não declarações canônicas. Balanceamento, áudio e desempenho em hardware real aguardam homologação jogada.

## v0.40.0 — Caminhos de Oleakia (0.38 + 0.39 + 0.40)
- **0.38 — Equipamentos:** armas e trajes identificados por herói: adaga/gibão de Happidoh, escudo/brunea de Forty, dardos/casaco de Form. IDs e bônus anteriores mantidos; arma magistral (+9 ataque) no entreposto da Ponta. Equipamento melhor substitui automaticamente o anterior, sem destruir melhorias superiores. P mostra as quatro posições; TAB em vilarejos muda o herói presente.
- **0.39 — Jornadas pessoais:** seis missões, duas por herói. Conversar com o contato correto usando o protagonista indicado, recuperar um objeto novo da câmara exclusiva e retornar ao contato. Cada missão é opcional e paga uma vez. Primeiro capítulo concede arma pessoal (+4 ataque, se superior); segundo aprimora a técnica E (+0,20 no multiplicador de dano). Registros no diário J → TAB duas vezes e na crônica. Objetos não negociáveis, sem ocupar suprimentos ou chaves.
- **0.40 — Continuidade:** Ima Olek é uma interlocutora nas Tocas do Bosque, com fala sobre coordenação e autonomia das comunidades; Rima lembra as observações de Maelis Varen em 785. A presença e as falas de 786 são adaptações de gameplay, não novo cânone. Nenhuma nova localidade ou rota necessária.
- Save schema 4 mantido; recompensas, missões pessoais e melhorias persistem usando IDs de eventos existentes. As seis câmaras anteriores não perdem entradas nem tesouros; objetos pessoais aparecem só após aceitar a missão. Não é necessário reiniciar a campanha.

## v0.37.0 — Companheiros de Oleakia (0.35 + 0.36 + 0.37)
- **0.35 — Acampamentos:** os checkpoints intermediários se tornam áreas protegidas com tenda, braseiro e aliados recrutados. Preferência por clareiras, evitando túneis e cavalaria. R abre o acampamento; sem desviar a câmera ou carregar outra fase.
- **0.36 — Revezamento:** setas/A/D escolhem o líder, ENTER troca, T conversa, ESC/R continua a viagem. O grupo compartilha pontuação e bolsa, mas cada herói preserva sua vida, stamina e recargas durante a tentativa. A troca não restaura reservas nem reinicia cenário. Na derrota, o checkpoint mantém o líder escolhido e restaura sua vida como antes; as reservas conservam o estado registrado.
- **0.37 — Cooperação:** 3/4 chamam os companheiros disponíveis (slots se ajustam ao líder). Happidoh: corte rápido (22 stamina, 12 s); Forty: escudo para reduzir em 70% o próximo golpe bloqueável dentro de 3 s (26 stamina, 16 s); Form: dardo que para nas paredes (24 stamina, 13 s). Custo na stamina do líder, recarga de 4 s compartilhada além da própria. Só em solo firme, fora do acampamento e das câmaras secretas. Não há companheiro controlado por IA nem alteração dos poderes exclusivos.
- XP do companheiro por apoio efetivo, uma vez por herói e fase (15 XP); outro líder que progrediu na tentativa recebe 35 XP de participação ao concluí-la. 20 moedas por fase cooperativa com dois líderes participantes e apoio efetivo, sem repetição. Marcos de domínio por conclusão individual continuam valendo; toda a campanha principal permanece jogável com um único herói. Crônica mostra apoios, fases cooperativas e conversas.
- Saves mantêm o esquema 4 e retomam pelo mapa. Recompensas e conversas persistem; recursos físicos e cooldowns da tentativa são temporários. Nenhuma fase ou recrutamento adicional foi introduzido.

## v0.34.0 — Reconstrução de Oleakia (0.32 + 0.33 + 0.34)
- **0.32 — Atlas regional:** redesenho vetorial a partir do mapa de referência original, preservando Cavia, Bosque de Aurenval, península, estreito e ilha de Nogard. Conexões ficam atrás dos marcadores; vilas e entrepostos exigem a conclusão da fase-âncora.
- **0.33 — Relevo e geração:** 15.600 px por fase (50% a mais), assinaturas topográficas por fase, módulos e posições variados, passagens superiores e galerias com desníveis transitáveis. As rotas principais continuam acessíveis aos três heróis.
- **0.34 — Travessia:** W/seta acima e S/seta abaixo iniciam a escada; saltar até um cipó permite agarrá-lo automaticamente; W, seta acima ou Espaço soltam com impulso, A/D orientam o balanço. R permanece como alternativa. Escadas ligam patamares e cipós dão acesso a mirantes.
- **Compatibilidade:** saves 1–3 são migrados para schema 4. Fases já exploradas/recompensadas mantêm a planta antiga para que os IDs de recompensas não sejam trocados; fases inéditas e novas campanhas usam o novo gerador. Não é necessário apagar o save.
- A travessia marítima e as fases 21–25 ficam para outro ciclo.

## v0.31.0 — Música de Oleakia (entrega conjunta 0.29 + 0.30 + 0.31)

- **0.29 — Arranjos originais:** partituras de quatro ou oito compassos com duas frases nas regionais, tríades maiores/menores, baixo, arpejos, notas sustentadas e contracanto. Nove timbres sintetizados (flauta, palheta, alaúde, harpa, cordas, violoncelo, trompa, acordeão e sino) e percussão própria, com envelopes, harmônicos e vibrato. Sem samples externos.
- **0.30 — Música adaptativa:** três stems de igual duração por partitura (melodia, harmonia e ritmo), com mistura gradual conforme a ameaça. Dois bancos de reprodução permitem transições cruzadas de 0,72 s entre partituras de região, chefes, mapa e interiores. Chuva e ambiência continuam independentes. O volume baixa em diálogos e durante motivos. M silencia todos os canais.
- **0.31 — Identidade:** quatro variações de batalha para as fortalezas; motivos curtos diferentes de Happidoh, Forty e Form no início da fase e recrutamento, além de descoberta e vitória. Partituras próprias para vilarejos, câmaras e epílogo.
- Preparação das partituras comuns no início do jogo e das regionais/chefes no carregamento das fases. Cache LRU de até seis partituras PCM, buffers temporários liberados após síntese; nenhum render musical durante update/combate. As transições preservam os efeitos e o save. A síntese pode acrescentar alguns segundos no carregamento; qualidade percebida, latência entre canais e desempenho em Windows aguardam homologação auditiva.

## v0.28.0 — Segredos de Oleakia (entrega conjunta 0.26 + 0.27 + 0.28)

- **0.26 — Revisitas:** quatro passagens narrativas escondidas, reveladas ao terminar conversas específicas nos quatro vilarejos. As entradas ficam em fases anteriores; duas pedem chaves de outras fases e uma pede um registro encontrado adiante. As pistas e chaves persistem; as câmaras e baús são opcionais e não mudam a campanha principal.
- **0.27 — Identidade:** seis trilhas exclusivas (duas por herói). Happidoh chega a mirantes pelo salto duplo; Forty abre selos com a investida de escudo (E); Form abre contrapesos com o dardo perfurante (E). R entra na passagem. Cada herói tem respostas próprias nos diálogos locais; marcos de 3, 6 e 10 fases distintas recompensam fidelidade, e marcos de 1 e 3 por cada herói recompensam variedade. Os bônus em moedas são únicos, mesmo após retomar um save.
- **0.28 — Consolidação:** J / TAB alterna missões e descobertas, com requisitos e status; o mapa destaca pistas reveladas ainda não exploradas e a crônica mostra fases por herói. Cache limitado a um fundo de câmara, reaproveitamento de superfície de transição, bandeiras fora da tela não são desenhadas e F3 informa quadros acima de 33 ms nos últimos 10 segundos.
- Os dez interiores reutilizam a estrutura básica de câmaras, com recompensas e identidades próprias. Nenhuma nova região canônica foi introduzida; o mapa preserva a península e as 20 fases. Saves anteriores permanecem compatíveis (esquema 3 e eventos existentes); marcos de domínio anteriores são creditados na próxima conclusão de fase. Balanceamento e desempenho em Windows dependem de homologação jogada.

## v0.25.0 — Comunidades de Oleakia (entrega conjunta 0.24 + 0.25)

- Quatro entrepostos e quatro vilarejos opcionais, marcados com ícones próprios no mapa. Desbloqueiam conforme as fases de referência ficam acessíveis; não alteram o grafo, a contagem das 20 fases, os recordes ou o recrutamento. Todos permanecem na península, em locais de gameplay provisórios.
- Entrepostos físicos com ruas laterais, fachadas, bancas, caixotes, NPCs animados e cenários coerentes com interior, costa, sul e ponta. **A/D** ou setas para caminhar, **R** próximo de um NPC para conversar ou negociar, **ESC** para voltar ao mapa. Não há combate, dano ou obrigação de completar esses locais.
- Quatro comerciantes com inventários diferentes e preços regionais: Aurenval mantém o catálogo básico; Ancoradouros pagam melhor por ordens militares e vendem couraça (+24 vida); Meridional paga mais por âmbar/relíquias e vende amuleto (+20 stamina); Ponta oferece arma dos estaleiros (+6 ataque) e equipamento avançado. Os equipamentos substituem os anteriores do mesmo atributo (preço integral, sem acúmulo nem revenda); provisões e mercadorias continuam compartilhadas.
- **I** permanece como atalho de comércio para o entreposto disponível do setor da fase selecionada (ou setor desbloqueado mais próximo), ou o entreposto selecionado no mapa. Compras e vendas usam os preços/mercadorias daquele local; entrar fisicamente permite conversar com seus moradores.
- Dezesseis posições de moradores e comerciantes (alguns personagens reaparecem em locais diferentes), com informações sobre a crise, exploração, reservas, pesca e abastecimento. Diálogos mudam após a primeira conversa e a vitória sobre a fortaleza do setor. Rima Vel e Tima Oren reaparecem como adaptações de gameplay; os demais são papéis genéricos, sem novos topônimos canônicos.
- Visitas e contatos são contados na crônica e persistem em saves antigos, sem alterar a forma de retomar pelo mapa. Sem pontos/XP por repetir conversas. As portas narrativas, requisitos entre fases e caminhos próprios de heróis ficam para 0.26–0.27. Valores e cenas são provisórios para homologação.

## v0.23.0 — Tesouros de Oleakia

- Baús opcionais com abertura por **R**, desenho fechado/aberto e ferragens visíveis nos trancados. Um baú no primeiro patamar de cada fase, outro no abrigo a partir da fase 3 e um nas câmaras das galerias a partir da fase 11. A recompensa é creditada diretamente à bolsa, com XP uma vez por baú e aviso dos itens.
- A partir da fase 4, o baú superior guarda um croqui. **J** mostra a pista: a chave está na primeira galeria inferior e abre o baú trancado no abrigo do início da mesma fase. A chave fica guardada até abrir seu baú, inclusive entre revisitas; não pode ser vendida nem gasta em outro lugar. Nenhuma chave bloqueia a progressão principal.
- Relatos comuns continuam concedendo XP e valem 12 moedas; ordens militares valem 24 moedas e registram informações sobre o setor no diário mesmo após a entrega; croquis revelam pistas permanentes, e registros de missão continuam separados e não negociáveis.
- Âmbar de Aurenval (20 moedas) e relíquias antigas (30 moedas) são tesouros negociáveis. Kits, tônicos e moedas também aparecem em baús; a roupa e o armamento continuam sendo aprimorados pela bolsa. Tela de comércio ampliada para distinguir compra e venda, exibir quantidades e indicar chaves/croquis. A crônica contabiliza baús únicos.
- Saves 1 e 2 continuam legíveis, com novas mercadorias inicialmente vazias; ao salvar migram para o esquema 3. As recompensas antigas, IDs, cenários e sementes permanecem intactos. As novas recompensas são determinísticas e finitas, ainda em balanceamento. Entrepostos físicos e comércio regional (próximo marco), chaves entre fases e portas narrativas (v0.26) ainda não implementados.

## v0.22.0 — Passagens de Oleakia

- Escadas de madeira conectam patamares existentes, sem modificar o trajeto obrigatório. A quantidade cresce nas fases posteriores. **R** para agarrar, **W/S** (ou setas verticais) para subir/descer, **Espaço** para saltar e **R** para soltar.
- Cipós em vegetação e cordas em outros biomas, ancorados em suportes próximos aos mirantes a partir da fase 2. **R** perto da extremidade para agarrar; **Espaço** para lançar-se na direção do balanço, com A/D para conduzir o salto. Todos os heróis podem alcançar os mirantes, mas o momento do salto difere.
- Abrigos subterrâneos opcionais a partir da fase 3, com entradas contextualizadas pelo bioma. A partir da fase 11, outra câmara na galeria inferior. **R** para entrar e retornar pela porta interna. Interior protegido do vento e da chuva; conserva vida, equipamento e a situação da fase externa.
- Descobertas rendem moedas e XP; itens internos incluem moedas, kits e tônicos. Recompensas únicas por fase e entrada, inclusive após revisitas ou retomada de save; a crônica conta as câmaras descobertas. A partir da fase 8, parte dos itens fica em um patamar.
- Animações articuladas de escalada e balanço; indicações contextuais dos novos controles. Os 20 estágios, seeds e identificadores de recompensas anteriores continuam compatíveis. Chaves, baús, portas condicionais e mercadores serão desenvolvidos nos próximos marcos.

## v0.21.0 — Relevos de Oleakia

- Geração procedural de subidas e descidas em patamares, com direção, ponto de inflexão e altura determinados pela semente. Desníveis crescentes; a partir da fase 6 podem aparecer escarpas com patamar sólido intermediário, chegando a 144 px entre margens sem exigir salto duplo. Vento costeiro limita os vãos inclinados.
- Câmera vertical suave, com zona neutra; HUD e clima permanecem na tela. Colisões, inimigos, itens, bandeiras, efeitos, suportes e galerias usam coordenadas do mundo. O limite de queda acompanha a profundidade real da fase.
- Galerias acompanham a altura de seus conveses e mantêm passagens de entrada e saída. Plataformas móveis acompanham a margem mais baixa.
- Seeds, progresso, módulos, identificadores de recompensas e registros dos saves v0.20.x são preservados; a geometria vertical das fases muda ao entrar novamente. Sem escadas interativas ou cipós ainda (próximo marco).
- Testes de travessia nos dois sentidos com todos os heróis, múltiplas sementes, compatibilidade de recompensas e câmera vertical.

## v0.20.1 — Gestos e fluidez

- Os heróis alternam a pose de descanso entre olhar para os lados, breves olhares frontais e pequenos gestos de inspeção do equipamento. A direção visual durante o descanso não altera a direção do ataque, nem hitboxes ou movimento.
- NPCs de fase alternam olhares, piscadas e gestos; quando o jogador se aproxima, ficam atentos à interação. Retratos de conversa têm movimento discreto.
- Limite de memória dos caches de sprites e cenário (24 e 16 MiB de superfícies, respectivamente), separados para evitar expulsar árvores e texturas por frames de combate. Camadas dos biomas retêm até nove tiles; reaproveitamento de buffers de neblina e luz.
- Preparação das faixas na entrada da fase, inclusive a faixa de chefe; reduz a trava de primeira síntese durante combate. A transição inicial pode demorar um pouco mais.
- Salvamento periódico continua verificando mudanças a cada 2 s. Quando apenas o relógio ativo mudou, grava no máximo a cada 30 s; salvamentos explícitos e eventos importantes continuam imediatos. Em fechamento abrupto, até cerca de 30 s do contador de tempo podem não ser registrados.
- **F3** exibe RAM residente do processo (amostra a cada segundo), maior valor observado, tempo entre quadros e pico dos últimos dez segundos. Não mede a RAM total do computador nem prova a causa das travadinhas. F2 mantém o modo gráfico econômico.

## v0.20.0 — Crônica de Oleakia

- Desfecho do primeiro arco na Fortaleza da Ponta, sem atravessar o Estreito de Nogard. Após o diálogo final, a crônica da campanha mostra fases, fortalezas, recordes, missões, relatos recuperados, níveis, tempo ativo, tentativas, derrotas, adversários distintos e galerias descobertas.
- **C** ou o botão Jornada no mapa abre a crônica a qualquer momento. Enter, Esc ou o botão de retorno volta ao mapa. O arco pode terminar com 16/20 fases; as quatro alternativas continuam disponíveis. Concluir 20/20 não exige finalizar todas as missões.
- Pontuação soma somente os melhores resultados por fase. Adversários e galerias são contados por identificador de recompensa, sem multiplicar revisitas. Tentativas incluem retomadas de checkpoint; tempo ativo conta passos da simulação, excluindo menus, diálogos, pausa e celebração.
- Saves v0.19.0 são lidos normalmente e atualizados para o esquema 2 ao salvar. Os novos contadores começam na atualização; não é possível recuperar tempo, tentativas ou derrotas anteriores. A crônica final reaparece ao reabrir caso ainda não tenha sido confirmada.
- O jogo continua aberto à expansão da campanha. Nenhuma fase na ilha de Nogard foi adicionada neste marco.

## v0.19.0 — Jornada persistente

- Salvamento automático local (a cada 2 segundos quando há alterações, e também ao vencer fases, concluir diálogos, usar provisões, comprar, ativar checkpoint, voltar ao mapa ou sair). **F5** força o salvamento. Enter na tela inicial retoma a campanha; N abre uma confirmação antes de iniciar outra.
- Guarda semente, recordes, mapa, heróis recrutados, XP individual, recompensas já recebidas, moedas, provisões, equipamentos, missões, registros e preferências. Se fechar o jogo entre a vitória e o diálogo de recrutamento, o diálogo pendente é retomado. As tentativas e checkpoints físicos continuam restritos à sessão: ao reabrir, retorna ao mapa e pode reiniciar a fase com o mesmo cenário.
- Arquivo JSON com esquema validado, gravação atômica e cópia de segurança anterior (`campaign.bak`). Se a cópia principal for inválida, tenta a anterior; se ambas falharem, nenhuma substituição silenciosa. Dados em `%LOCALAPPDATA%/CoelhoHappidoh/campaign.json` no Windows e `$XDG_DATA_HOME/CoelhoHappidoh/campaign.json` no Linux (padrão `~/.local/share`). Nenhuma conta ou conexão necessária.
- Treino compartilhado ao recrutar ou concluir uma fase: heróis recrutados são elevados, se necessário, até três níveis abaixo do mais experiente. Não rende itens ou moedas. Curva de inimigos mais suave após a fase 5: na fase 20, multiplicador de HP 1,645 (antes 1,855), dano 1,496 (antes 1,646); aumento de velocidade e redução de preparo mais graduais. Primeiras cinco fases e regras de combate preservadas.
- **F2** alterna gráficos completos (até 60 FPS) e econômicos (até 30 FPS na renderização, simulação fixa de 60 Hz, menos partículas e detalhes atmosféricos). Preferência e silêncio são salvos. Objetos fora do enquadramento não são desenhados, brilhos e partículas reutilizam superfícies limitadas, e a sobreposição de clima é reaproveitada. Não altera plataformas, hitboxes, mundo procedural ou efeitos físicos do clima.
- Testes automáticos de recuperação, corrupção, duplicidade de recompensas, retomada de recrutas e reset confirmado. Balanceamento e desempenho em hardware real ainda sujeitos à homologação.

## v0.18.0 — A atmosfera de Virtude

- Quatro comandantes com elmos, brasões, armas, couraças e mantos próprios em peças SVG originais; usam o rig articulado do atlas, mantendo telegráficos, hitboxes, direções e janelas de combate.
- Cinco biomas complementam Aurenval com céu em gradiente, nuvens móveis, três profundidades de parallax, silhuetas costeiras, aldeias, embarcações, brejos e torres. Fortalezas trazem bandeiras nas cores de cada comandante. Terrenos e objetos decorativos recebem materiais próprios; a colisão continua idêntica.
- Bandeiras de checkpoint e saída animadas, névoa suave em todos os biomas, chuva e tempestade começam de modo gradual; galerias continuam protegidas dos efeitos. Tela inicial com floresta e iluminação difusa.
- Oito temas musicais originais (mapa/menu, seis biomas e chefão), sintetizados em PCM em tempo de jogo e cacheados, com troca contextual. Chuva, maré/vento e música têm canais reservados; efeitos de combate não os interrompem. M silencia a mixagem; a música fica mais baixa em pausas e diálogos de campo. Sem downloads ou dependências adicionais.
- Cache limitado, sem alteração do mapa, dos atributos, do gerador procedural ou do progresso. Audição e desempenho em hardware real ficam para a homologação; música sintetizada curta e arte modular, não uma trilha orquestral ou ilustração individual de cada fase.

## v0.17.0 — Campanha de Oleakia

- Vinte fases procedurais na península, divididas em quatro setores: interior de Aurenval, costa oriental, sul e ponta. Cada setor tem duas rotas alternativas que convergem antes da fortaleza (fases 5, 10, 15, 20). É possível terminar após 16 fases e revisitar as quatro alternativas; a ilha de Nogard fica reservada para um próximo arco.
- Mapa aproximado da península, com vinte pontos numerados e detalhes da etapa selecionada. A costa é a do atlas original; os nomes dos postos, ruínas e caminhos são provisórios de gameplay.
- Novo bioma de baixios e brejos, com água, juncos, névoa e chuva. Cais e estaleiros representam embarcações ancoradas na península. Três galerias inferiores a partir da fase 11, e mais módulos de ruínas.
- Quatro comandantes de duas fases, com ciclos, rajadas, vida, investidas e tempo de preparação próprios. Cavalaria somente em trechos firmes; presença militar cresce conforme a campanha.
- Vinte missões opcionais, quarenta registros, diário paginado, contatos locais e diálogos nas quatro fortalezas. Recrutamento anterior preservado; progressão individual até o nível 20.
- Arte dos chefes preserva a silhueta-base com cores distintivas; revisão artística abrangente na 0.18. Salvamento em disco previsto na 0.19.

## v0.16.0 — Vozes de Oleakia

- Cinco contatos no começo das fases, com indicação visual e conversa opcional (R), incluindo Rima Vel, Tima Oren e três interlocutores genéricos. Diálogos podem ser ignorados ou fechados com ESC; não bloqueiam a campanha.
- Cinco missões secundárias: galerias, registros dispersos, defesa das passagens contra soldados e verificação de acessos. Os objetivos podem ser encontrados antes de aceitar a missão; a recompensa é automática quando ambos os objetivos e o diálogo forem concluídos. Moedas e XP são creditados uma vez por campanha.
- Dez registros recuperáveis (dois por fase), em passarelas e galerias acessíveis a todos os heróis; não são pergaminhos negociáveis. Diário (J no mapa ou na fase), objetivos, registros recuperados e estado das missões; o jogo pausa durante leitura/conversa.
- Arte original vetorial desenhada por formas/cache com vestuário e acessórios diferenciados, contextualizada por atividade. NPCs são não combatentes sem colisão.
- Missões, registros e recompensas persistem durante a sessão mesmo em derrotas e revisitas. Nova campanha limpa o diário. Preços e XP seguem provisórios.
- Continuidade baseada no Registro Geral de Virtude v2.22, com distinção entre referências e adaptação (ver LORE.md). A Wikia pública não foi diretamente acessível; encontros e diálogos de 786 são provisórios.

## v0.15.0 — Provisões e comércio

- Bolsa e moedas compartilhadas pelo grupo; 20 moedas e um kit de curativos no início. Moedas de combate, descobertas, bolsas no cenário e conclusão. Recompensas de economia únicas por evento e fase, para todo o grupo; XP continua individual.
- Maçã permanece cura imediata de até 30 HP. Kit de curativos guardado na bolsa (tecla 1, até 45 HP) e tônico de viagem (tecla 2, até 50 stamina). Não são consumidos com recurso cheio. Provisões extras nas clareiras e galerias.
- Entreposto de Oleakia (I ou botão no mapa; I também na seleção e grupo), com comerciante genérico. Compra de kits por 18 moedas, tônicos por 14, entrega de pergaminhos por 12 moedas cada. Os pergaminhos mantêm o valor de XP e pontos; apenas um exemplar por evento entra na bolsa do grupo.
- Aprimoramentos individuais, equipados automaticamente quando comprados: arma +3 ataque (85 moedas), colete +12 HP (75), amuleto +10 stamina (65). Um de cada por herói, acumulam com os níveis e não alteram mobilidade. Sem venda de equipamentos ou substituições nesta etapa.
- Seleção do herói e comércio com teclado ou mouse. HUD indica bolsa, atalhos e moedas; tela de vitória resume ganho da tentativa.
- A economia não volta atrás em morte/checkpoint/reinício, inclusive consumíveis usados; uma nova campanha reinicializa tudo. Maçãs continuam parte do cenário e podem reaparecer em reinícios. Salvamento em disco segue previsto para 0.19. Valores provisórios para homologação.

## v0.14.0 — Evolução dos heróis

- XP individual, independente dos pontos: inimigos (10% da pontuação, mínimo 5), pergaminhos (+15), galerias descobertas (+25) e conclusão (+100).
- Até dez níveis, metas cumulativas crescentes (nível 2: 160 XP; nível 3: 380 XP). Por nível: Happidoh ganha 5 HP, 1 ataque e 4 stamina; Form, 6 HP, 2 ataque e 3 stamina; Forty, 8 HP, 2 ataque e 3 stamina. Mobilidade, defesa e custos preservados.
- XP recebido imediatamente em combate e exploração, mantido em derrotas, reinícios e revisitas. Cada herói recebe recompensa de cada evento procedural uma vez por fase/campanha, sem duplicação por checkpoint. Heróis recrutados começam no nível 1 e podem treinar revisitando fases; XP não altera recordes.
- HUD com nível e barra de XP, efeito visual/sonoro de evolução e resumo ao concluir a fase. P ou botão Grupo no mapa abre as fichas; a seleção de herói exibe os atributos atuais.
- A progressão permanece na sessão; iniciar uma nova campanha limpa XP. Salvamento em disco, inventário e economia serão desenvolvidos nos próximos marcos. Curva e ganhos provisórios para homologação manual.

## v0.13.0 — As tropas de Nogard

- Lanceiro (fase 2 em diante): estocada frontal de alcance maior, preparação visível, direção fixada e recuperação vulnerável.
- Infantaria pesada (fase 4 em diante): guarda frontal reduz dano, golpe lento de maça e resistência à repulsão fora da recuperação. Ataques pelas costas e durante a recuperação causam dano integral.
- Cavalaria nas dunas e nos arredores da fortaleza: patrulha em terreno aberto, anuncia a carga e investe em direção travada até recuperar ou chegar ao limite do trecho. Nunca aparece em porões, galerias ou navios.
- Arqueiros anunciam o disparo antes de soltar a flecha. Chefão alterna varredura, projétil e carga, sem dano passivo durante a perseguição. Na segunda metade da vida, prepara golpes mais depressa, recupera mais rápido e dispara três projéteis consecutivos.
- Novos inimigos e chefe causam no máximo um impacto de contato por ataque; hitboxes frontais acompanham o alcance das armas. A direção da guarda importa também para os soldados. O jogador recebe uma barra de vida do chefe e indicação de golpe.
- Atlas SVG ampliado, com lanceiro, armadura de placas, maça e cavalo articulado; novos clipes de preparação, ataque e recuperação. Fallback procedural mantido.
- Distribuição progressiva por bioma e perfil, com presença garantida das novas unidades nas etapas adequadas e sem alterar o mapa, o recrutamento ou a campanha de cinco fases. Valores de dano e frequência ficam sujeitos ao teste manual.

## v0.12.0 — Trilhas e segredos

- Planta procedural separada da montagem Pygame, com seis módulos: clareira de descanso, passarela frágil, terraços, mirante, galeria inferior e ruínas perigosas (a partir da fase 3), além do trecho final.
- A altura de referência do terreno passou de 600 para 550 px para reservar espaço visível às galerias sob as plataformas. Os saltos principais continuam limitados aos mesmos desníveis e vãos.
- Galerias físicas em todos os cinco biomas, com teto, piso, poços e dois degraus de saída. Uma nas fases iniciais e duas a partir da fase 3. Raízes, terraços, arenito, porões e alvenaria têm materiais próprios e lanternas; sinais discretos indicam as entradas.
- Todos os heróis podem atravessar os caminhos inferiores nas duas direções, sem especiais. As galerias abrigam do vento e os efeitos atmosféricos não cobrem seu interior. Nas etapas 3–5, há inimigos adicionais nas rotas inferiores.
- Pergaminhos e maçãs recompensam exploração; mirantes altos valorizam o salto duplo de Happidoh. Outros heróis continuam capazes de concluir qualquer fase e explorar os terraços e galerias.
- Cada nova campanha sorteia uma semente-mãe. Geradores por fase são reproduzíveis nessa campanha, inclusive em reinícios e revisitas; checkpoints preservam itens, descoberta de galerias e pontuação. Nova campanha produz outras combinações. Não há salva em disco nesta versão.
- Testes de planta com 500 sementes/cenários, travessia física bidirecional das galerias e salto duplo; nenhuma rota secundária é necessária para o objetivo. O conteúdo de cinco fases continua provisório.

## v0.11.0 — A formação do grupo

- A campanha começa com Happidoh. Forty e Form aparecem na seleção com estado bloqueado; teclado e clique só selecionam membros recrutados.
- Primeiro diálogo com um vigia de Aurenval (NPC genérico, com retrato SVG próprio). Ao concluir o bosque, uma conversa contextualiza a escolha de caminhos.
- Forty se junta ao grupo ao final da primeira rota alternativa (Clareiras ou Dunas), antes da terceira missão efetivamente jogada. O encontro adapta a localização à rota escolhida e não obriga a desviar para outra fase.
- Form entra antes da fase 5, no diálogo de aproximação da fortaleza, podendo ser selecionado para o chefe. Um epílogo encerra o arco provisório.
- Cenas com personagens ilustrados, fala e destaque do interlocutor, avanço por Enter/Espaço ou clique. Recrutamento efetivado na última fala e registrado uma única vez.
- Grupo visível no mapa; heróis recrutados permanecem disponíveis nas revisitas, derrotas, checkpoints e reinícios de fase. A tecla N no menu reinicia também a história e o grupo.
- Continuam as cinco fases provisórias. Diálogos são ficção de gameplay baseada nos papéis já definidos dos heróis, não eventos confirmados pela Wikia. NPCs presentes nas plataformas, missões, XP, inventário persistente e salvamento ficam para os próximos marcos.

## v0.10.0 — Mapa de campanha

- Mapa vetorial original de Oleakia, com referência ao atlas de Virtude (III Era, ano 788); os nós são locais de gameplay do arco provisório de 786, não novos assentamentos canônicos.
- Aurenval abre duas alternativas: Clareiras (leste) e Dunas (sul). Qualquer uma libera a travessia do Estreito; a travessia libera a fortaleza na Ilha de Nogard.
- Navegação por setas/WASD, Tab ou clique; Enter ou botão para entrar na fase. Esc volta ao menu. A seleção de herói continua disponível antes da entrada.
- Cenas de celebração preservadas; a conclusão retorna ao mapa, inclusive após a fortaleza. É possível revisitar fases e explorar o trajeto ignorado.
- Pontuação global soma o melhor resultado de cada fase, evitando acumular pontos indefinidamente por repetição. O avanço é mantido durante a sessão; retomada após fechar o jogo será implementada na v0.19.
- Grafo extensível, aceita pré-requisitos alternativos ou cumulativos. Cinco fases provisórias ainda; recrutamento narrativo na v0.11 e 20 fases iniciais na v0.17.
- No menu, N inicia nova campanha quando há progresso. Voltar ao mapa pela pausa abandona a tentativa e o checkpoint, sem perder recordes anteriores.

## v0.09.2 — Travessias, itens e celebração

- Gerador com rota principal garantida geometricamente: folga mínima de 94 px sob plataformas baixas, margens de 150 px para saltos, abismos limitados e desníveis moderados. Ramificações elevadas opcionais.
- Passarelas frágeis ligam apoios estáveis. Elevadores de corda atravessam vãos sem bloquear o salto principal. Perigos são associados à estrutura que os sustenta; visual adaptado por bioma.
- As dunas são uma interpretação litorânea do sul de Oleakia, com mar no horizonte. A campanha de cinco fases ainda é provisória (travessia e castelo mantidos); a topologia cartográfica fica para a v0.10.
- Ícones vetoriais de maçã e pergaminho. Maçã cura até 30 HP e não é consumida com vida cheia; pergaminho concede +100 pontos. O HUD informa os nomes e o ganho efetivo.
- Conclusão da fase: cena sem controle/ameaças, gesto individual de vitória e caminhada para fora do cenário. Pontuação de conclusão creditada uma única vez.
- Testes de geometria com múltiplas sementes, salto dos três heróis, coleta e conclusão. O mapa e o inventário completo ainda não estão implementados.

## v0.09.1 — Identidade visual unificada

- Todos os três protagonistas e os seis inimigos atuais usam arte vetorial articulada no atlas do jogo.
- Form usa traje azul, óculos, bolsa de investigação e dardo; Forty, pelagem ruiva, armadura verde e escudo. Happidoh mantém o traje de batedor.
- Nogard: arqueiro com arco e aljava, guarda com elmo fechado e escudo, chefe com manto e arma longa; fauna com patas, caudas e pinças articuladas.
- Rostos frontais para retratos, seleção e descanso; margem extra no canvas para o movimento de armas e orelhas. Âncoras de desenho por ator, sem alteração de hitboxes ou atributos.
- A arte procedural continua disponível como fallback; o parâmetro `--art-preview` compara o protótipo de Happidoh.
- Fases, plataformas, inventário e transição de vitória permanecem para os próximos marcos.

## v0.09.0 — Combate e stamina

- Combos de três ataques consecutivos: o terceiro causa 50% mais dano (com recuperação mais longa). Há uma pequena janela de entrada antecipada; o combo expira após uma pausa ou dano sem bloqueio. Ataques normais não gastam stamina.
- Stamina individual, regenerada automaticamente após 0,8 s sem gasto. Guarda consome 6/s mais o custo por impacto; só reduz ataques frontais. Guarda rompida exige soltar o botão para rearmar.
- Esquiva invulnerável curta (Q para qualquer herói), com custo e recarga. Mantém a direção inicial e não atravessa paredes.
- Happidoh: Corte Crescente de maior alcance (30 stamina); Form: Dardo Perfurante, atinge até dois inimigos distintos (34); Forty: Investida de Escudo, avanço no chão e maior repulsão (35). Chefes mantêm resistência a repulsão.
- HUD mostra vida, stamina, combo, custo e recarga de habilidades. Recuperação completa ao iniciar fase ou retornar ao checkpoint.
- Valores iniciais de balanceamento, sujeitos à homologação. Não altera campanha ou desbloqueio de personagens nesta etapa.

| Controle | Ação |
|---|---|
| WASD / setas; espaço | Andar, pular e agachar |
| Mouse esquerdo / F | Ataque normal / combo |
| Mouse direito | Esquiva (Happidoh/Form); segurar para guarda (Forty) |
| E / mouse central | Habilidade secundária |
| Q | Esquiva (todos) |
| Shift (segurar) | Guarda frontal (todos) |
| Esc / M | Pausa / áudio |

## v0.08.2 — Identidade visual de Aurenval

- Happidoh e o batedor de Nogard redesenhados em SVG, com animações articuladas e renderização suavizada em 2×.
- Bosque de Aurenval com cenário ilustrado, três planos de paralaxe, vegetação, feixes de luz e neblina móvel.
- Terreno vetorial alinhado à colisão existente; plataformas móveis e frágeis mantêm sua identificação.
- Sem alterações de atributos, física, combate ou progressão; demais personagens e biomas preservados.
- O modo `--art-preview` permite comparar o protótipo anterior de Happidoh.

## v0.08.1 — Infraestrutura de arte

- Gerenciador de assets com atlas PNG e manifesto JSON, cache LRU limitado e fallback procedural.
- Sistema de articulações com pivôs, hierarquia, interpolação de poses e clipes animados.
- Fonte vetorial SVG original e exportador Inkscape opcional (não é necessário para jogar).
- A arte normal permanece intacta. Para experimentar o rig provisório do Happidoh, execute `python main.py --art-preview`.
- Documentação da arquitetura gráfica em [art/README.md](art/README.md). Primeiro redesign visual na v0.08.2.

## v0.08.0 — Estabilização técnica

- Checkpoint consistente: restaura cenário, inimigos, itens e pontuação do momento da ativação; a vida volta ao máximo. Ações posteriores ao checkpoint podem ser refeitas. Reiniciar a fase limpa o checkpoint.
- Golpes corpo a corpo acertam cada adversário uma vez por ataque. Contato com inimigos comuns só causa dano durante ataque ativo (arqueiros usam projéteis; chefe durante perseguição).
- Transporte em plataformas móveis corrigido, projéteis colidem com plataformas sólidas dinâmicas e agachar não permite levantar ou saltar através de tetos.
- Física em passos fixos de 60 Hz, dano exibido após defesa, áudio inicializado no formato de síntese e tela final redesenhada corretamente.
- Testes de regressão e integração headless: `python -m unittest discover -s tests -v`.
- O conteúdo atual (5 fases, 3 heróis e arte procedural v7) permanece como base para o roadmap. Veja [ROADMAP.md](ROADMAP.md).

## Novidades da v7 (base histórica)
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
