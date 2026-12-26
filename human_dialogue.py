"""Vozes de 786: ficção de gameplay apoiada na continuidade de LORE.md."""
from story import Line

# Cada abertura situa o pedido no cotidiano daquela região antes da tarefa.
FIELD = (
    "Ainda bem que encontrei você. Ontem uma família saiu para colher ervas e precisou se esconder quando ouviu a patrulha. Aqui nós chamamos de abrigo aquelas pequenas câmaras sob as raízes, onde se guardam provisões e se espera o perigo passar. Não são fortes nem postos militares.",
    "Veja estas clareiras. Cada toca trouxe suas próprias sementes e mantimentos; se perdemos uma reserva, as outras ainda alimentam alguém. O problema é que as contas ficaram espalhadas quando o caminho deixou de ser seguro.",
    "Hoje nem consegui pôr o barco na água. Há quem queira cobrar pela passagem, mas ninguém explica de onde veio a ordem. Uma patrulha não é o mesmo que os pescadores que conheço da outra margem.",
    "O depósito guarda o alimento de várias famílias. A última vez que alguém tentou passar, encontrou a entrada fechada. Se pudermos reabrir o mecanismo, o vigia saberá se é seguro trazer os carregadores de volta.",
    "Sabe o que mais assusta as crianças? Não é a muralha, é deixar a toca sem saber se poderão voltar. O abrigo ali adiante pode nos dar uma chance de regressar.",
    "Quando começou a chover, perdi o rastro de dois carregadores. Eles conhecem a estrada, mas nem todos sabem onde descansar quando o caminho principal é interditado.",
    "Não gosto de ver barcos parados com a carga apodrecendo. O sinal do cais orienta quem se aproxima; apagado, ele deixa todo mundo às cegas.",
    "A água está por toda parte, mas água limpa é outra história. As famílias chegaram exaustas; preciso que a fonte volte a funcionar antes que tenham de procurar outro lugar.",
    "Eu vinha trazendo mantimentos para leste. Tivemos de largar parte da carga quando a patrulha tomou a estrada. Se soubermos o que aconteceu, talvez os donos recuperem o que perderam.",
    "Nem todos os guardas receberam a mesma instrução. Ouvi duas versões da ordem de retenção, e não quero levar um boato à assembleia como se fosse verdade.",
    "Os lobos tomaram conta de um lugar que costumávamos usar como refúgio. O pessoal evita a catacumba desde então; precisamos saber se ainda existe um caminho utilizável.",
    "Aqui o vento apaga rastros em questão de horas. Um marco de orientação faz mais diferença do que a memória de um viajante. Sem ele, uma caravana pode se separar.",
    "Os cais pequenos vivem dos barcos que não conseguem pagar as esperas nos ancoradouros maiores. Conheço famílias de ambos os lados que perderam dias de trabalho.",
    "Estas pedras não foram colocadas por nós. Mas enquanto a estrada estiver bloqueada, a passagem que elas guardam pode ser útil. O explorador sabe mais do mecanismo do que eu.",
    "A guarnição tem armaduras, nós temos sacos de provisões e crianças cansadas. Não peço que vençam uma guerra por nós. Peço um caminho para sair daqui.",
    "Os brejos escondem água e terreno firme atrás da vegetação. Quando se transportam remédios, vale mais encontrar um chão seco que chegar alguns minutos antes.",
    "Uma embarcação pode passar dias esperando uma peça. Com o sinal apagado, nem sabemos quais barcos ainda precisam de reparos.",
    "Já vi viajantes insistirem no alto da falésia e acabarem sem abrigo. Às vezes o caminho menos evidente é o que fica protegido do vento.",
    "O cais depende da vigília e não tivemos notícias do último turno. Se o sinal de alarme voltar a funcionar, teremos uma chance de avisar os que estão no mar.",
    "A ponta é a última saída antes da água. Cada ordem diferente que chega aqui afeta gente que não tem participação nas decisões da guarnição.",
    "Carregamos o que pudemos sem comprometer o alimento das tocas. Antes de soltar as amarras, alguém precisa conferir de quem são as provisões.",
    "Em mar aberto, não há como simplesmente voltar pela estrada. Os porões servem de proteção quando o convés fica exposto; procure os acessos entre os níveis.",
    "Uma ordem de abordagem não diz por si só quem a autorizou. O que vi foi uma embarcação civil obrigada a esperar enquanto as patrulhas passavam.",
    "Chegou à ilha, então? Há caminhos que os moradores usam todos os dias, embora as tropas nem sempre os conheçam. A baliza ajuda a orientar quem desembarca.",
    "Eu quero voltar à minha família tanto quanto você quer voltar à sua. O comando costeiro guarda papéis que talvez expliquem por que ainda não podemos atravessar.",
    "As ravinas parecem um labirinto para quem vem da costa. Os moradores aprenderam a caminhar por baixo das escarpas, sobretudo quando a patrulha fecha o alto.",
    "A nascente sustenta mais gente do que parece. Com a comporta fechada, os moradores precisam ir longe buscar água. A curandeira está esperando uma notícia.",
    "O mensageiro não voltou da última vigília. Não sabemos se encontrou uma patrulha ou se perdeu o caminho. A baliza pode ajudá-lo a reconhecer a direção.",
    "O vento aqui sopra com força nas cristas. Não quero enviar mais ninguém por uma passagem da qual não saiba retornar. Precisamos de um caminho que sirva também aos menos ágeis.",
    "Chegamos perto de onde saem as ordens. Se os registros sobreviverem, os moradores de ambas as margens poderão finalmente confrontar o que lhes foi dito.",
)
REPLY = {
    "happidoh":"Deixe comigo. Vou olhar também fora da estrada; anoto o que encontrar no diário para não perder o fio da busca.",
    "forty":"Entendi. Vou abrir espaço para quem precisa passar. Não adianta vencer a patrulha se deixarmos as famílias sem caminho.",
    "form":"Vamos por partes. Quero conferir o que se pode observar no terreno antes de tirar conclusões; guardarei as anotações.",
    "neria":"Vou pensar em quem teria dificuldade para percorrer esse caminho. Se houver uma saída mais segura, quero encontrá-la.",
    "liana":"Vou observar o terreno e os sinais de passagem. Um rastro sozinho não me basta; procurarei o que confirma a história.",
}
def field_lines(q, hero, state, level):
    if state=="complete":
        return (Line(q.npc, "Você voltou! Fico aliviado em saber que resolveu o que combinamos. Vou contar aos outros que podem consultar o registro de "+q.title.lower()+"; obrigado por não deixar isso para trás."),)
    if state=="active":
        return (Line(q.npc, "Ainda estou por aqui, caso precise de mim. Sobre "+q.title.lower()+": confira as etapas que faltam no diário (J). Não é necessário começar tudo de novo."),)
    return (Line(q.npc,FIELD[q.stage-1]),Line(q.npc,q.briefing),Line(hero,REPLY[hero]))

# Os textos anteriores são preservados como identificadores históricos da memória.
# Estes são os diálogos que o jogador efetivamente ouve.
TOPIC_VOICES={
 "rima":(("Como foi mostrar o bosque à Maelis?", "Em 785, Maelis Varen me procurou para conhecer nossas rotas. Caminhamos devagar: mostrei onde as famílias colhem e onde se escondem quando precisam. Não dá para aprender Aurenval olhando um mapa de árvores; é preciso escutar quem vive aqui."),
         ("Como sei que uma trilha tem volta?", "Repare nas placas de madeira e nas setas dos troncos. As que apontam para os dois lados ajudam a reconhecer por onde se veio. Já os croquis que guardamos nos baús mostram passagens que a placa não revela.")),
 "ima":(("Então cada toca decide por si?", "Em parte, sim. A União ajuda a coordenar o que se decide em conjunto. Mas não me cabe entrar numa toca e determinar como aquela família deve cuidar das suas reservas. Escutar as assembleias demora; ainda assim vale a pena."),
        ("Por que não reunir todo o alimento num só lugar?", "Pense se a estrada até esse lugar for fechada. Uma comunidade que guarda parte de suas provisões perto de casa ainda pode escolher como alimentar os filhos. Não é desconfiança dos vizinhos; é uma maneira de preservar a autonomia.")),
 "tima":(("Como você sabe se uma carga está em ordem?", "Antes de guardar qualquer coisa, confiro a quantidade, quem trouxe a carga e quem vai cuidar dela. Se só uma pessoa assina por todos, ninguém sabe a quem perguntar quando algo falta."),
         ("Uma conta errada significa que alguém roubou?", "Nem sempre. Já vi números copiados de um dia anterior e cargas que chegaram atrasadas. Compare data, quantidade e lugar antes de acusar alguém. Uma testemunha merece ser ouvida também.")),
 "fisher":(("Você conhece pescadores de Nogard?", "Claro. O vento que derruba nossas redes também derruba as deles. Alguns até me ensinaram onde esperar a maré mudar. Não vejo motivo para uma ordem de um comandante transformar todos eles em inimigos."),
           ("Como saber se um barco está sendo retido?", "Observe a maré e a posição do barco. Às vezes o piloto espera porque ainda não pode seguir sem risco. Quando a espera é imposta por uma patrulha, anote quem deu a ordem e onde aconteceu.")),
 "carrier":(("O que acontece quando uma carga desaparece?", "Já passei um saco por três mãos antes de chegar ao depósito. Sem saber quem recebeu e quem entregou, a perda vira culpa de qualquer um. É por isso que insisto em anotar cada transferência."),
            ("Para que servem esses abrigos pequenos?", "São lugares de espera, com caixas, mantas e luz quando conseguimos mantê-la acesa. Se um caminho é fechado, o abrigo permite que a carga e quem a carrega esperem uma oportunidade de voltar.")),
 "healer":(("Como tem sido cuidar de quem foge?", "Primeiro faço a pessoa sentar. Às vezes a ferida é pequena, mas ela não dorme há dois dias. Dou água, procuro um lugar seco e tento saber quem ainda ficou pelo caminho."),
           ("O que devo carregar para ajudar?", "Ervas, água limpa e um curativo bem guardado. Moedas ajudam no entreposto, mas no meio da chuva não fecham uma ferida. Não espere estar quase sem forças para descansar.")),
 "tracker":(("Como você encontra caminho sem estrada?", "Olho o chão antes de olhar o horizonte. A passagem de alguém altera a terra, e o desenho das rochas ajuda a lembrar por onde viemos. Na dúvida, agache-se e examine o que existe abaixo."),
            ("E se eu descer e não conseguir voltar?", "Procure o retorno antes de se meter no escuro. Uma escada, uma saída lateral ou outra passagem pode levar de volta à superfície. Nem todo abismo esconde chão; não confie só na sorte.")),
 "lookout":(("O que você escreve no fim da vigília?", "O que vi, a hora que consigo estimar e de onde estava observando. Não escrevo aquilo que imagino que o comando gostaria de ouvir. Se alguém viu diferente, registro a outra versão."),
            ("Quais provas devemos guardar?", "Uma ordem de passagem não é o mesmo que uma cobrança. Guarde as duas separadas, e também os nomes dos barcos envolvidos. Isso evita que uma suspeita vire acusação sem prova.")),
 "refuge":(("O que você espera encontrar depois daqui?", "Um lugar onde meus filhos possam dormir sem ouvir passos de tropas. Não quero que alguém declare vitória por mim; quero poder voltar à toca sem dever favor a um soldado."),
           ("Por que não mostram todos os abrigos no mapa?", "Alguns são usados por famílias que precisam de silêncio e proteção. Não é bom divulgar o caminho a qualquer um. Se descobrir um deles, respeite quem estiver lá.")),
 "farmer":(("O que acontece com as hortas se a estrada fecha?", "Perdemos a troca de sementes e o acesso à água. Estes terraços deram trabalho por gerações; ninguém os levanta de novo em uma tarde."),
           ("Mas ainda dá para colher alguma coisa?", "Hoje, talvez. A dificuldade é a próxima estação. Se as sementes e as ferramentas não chegarem agora, a falta só aparecerá meses depois.")),
 "carpenter":(("Você trabalha para os dois lados?", "Eu trabalho com madeira. Um barco de pesca pode sair da mesma oficina que uma embarcação de patrulha. Não é o casco que decide por quem o marinheiro luta."),
              ("Há algum cuidado ao passar pelos conveses?", "Veja como as cordas estão presas e se as tábuas têm apoio. Quando o vento aperta, muitos procuram os compartimentos de baixo. Um porão bem feito também tem saída.")),
 "dockworker":(("Você sabe onde ficaram as cargas?", "Carreguei parte delas. Quem escreveu a lista sabe quantas caixas saíram; eu sei em que cais as fizeram parar. Junte as duas histórias antes de decidir o que aconteceu."),
               ("O que precisa constar no manifesto?", "Separe a comida das famílias, as peças de reparo e aquilo que foi pedido pelos militares. Não quero que as provisões de um pescador desapareçam numa conta de patrulha.")),
}
