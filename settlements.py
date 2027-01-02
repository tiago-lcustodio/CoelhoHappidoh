"""Locais pacíficos da campanha. Pontos de gameplay, não topônimos canônicos."""
from dataclasses import dataclass
from inventory import CATALOG, REPORT_PRICE, TRADE_GOODS
from story import Scene, Line


@dataclass(frozen=True)
class Market:
    buys: tuple  # artigos oferecidos ao jogador, em ordem de interface
    sells: tuple # artigos aceitos do jogador (trade ou sell:...)
    def rows(self):
        return tuple(k for k,_ in (*self.buys,*self.sells))

    def price(self,kind):
        return dict((*self.buys,*self.sells)).get(kind)


BASE_MARKET=Market(
    tuple((k,CATALOG[k].price) for k in ("bandage","tonic","weapon","armor","charm")),
    (("trade",REPORT_PRICE),*((f"sell:{k}",a.price) for k,a in TRADE_GOODS.items())))


@dataclass(frozen=True)
class Resident:
    key: str
    first: str
    repeat: str
    after: str


@dataclass(frozen=True)
class Settlement:
    id: str
    name: str
    position: tuple  # atlas original de 900x600
    anchor: int
    theme: str
    description: str
    residents: tuple
    market: Market | None = None
    secret: bool = False
    bonus: bool = False

    @property
    def merchant(self):
        return self.residents[0].key if self.market else None

    @property
    def sector_end(self):
        return ((self.anchor-1)//5+1)*5

    def available(self,campaign):
        if getattr(campaign,"testing_all_places",False):return True
        if self.secret:return campaign.inventory.claimed(self.anchor,f"site:{self.id}:discover")
        return any(n.stage_id==self.anchor and k in campaign.completed for k,n in campaign.nodes.items())

    def visited(self,campaign):
        return campaign.inventory.claimed(self.anchor,f"site:{self.id}:visit")

    def talk_event(self,resident):
        return f"site:{self.id}:talk:{resident.key}"

    def scene(self,campaign,resident,hero):
        cleared=any(n.stage_id==self.sector_end and k in campaign.completed for k,n in campaign.nodes.items())
        spoken=campaign.inventory.claimed(self.anchor,self.talk_event(resident))
        message=resident.after if cleared else resident.repeat if spoken else resident.first
        from expeditions import EXPEDITIONS
        pact=next((e for e in EXPEDITIONS if e.source==self.id and e.npc==resident.key and e.decision(campaign)),None)
        if pact:
            message="Compartilhamos o registro com as famílias. O pacto mantém o desconto em "+SITE_BY_ID[pact.market].name+"." if pact.decision(campaign)=="community" else "Seu grupo preservou o registro. A passagem continua aberta para futuras expedições."
        from discoveries import BY_CONTACT
        replies={"happidoh":"Obrigado por me contar. Prefiro verificar as passagens eu mesmo a mandar alguém por um caminho que não conheço.",
                 "forty":"Entendo. Se houver gente precisando atravessar, quero que consiga chegar do outro lado em segurança.",
                 "form":"Isso ajuda a entender o que encontrei pelo caminho. Posso comparar seu relato com os registros que carregamos."}
        lines=(Line(resident.key,message),Line(hero,replies.get(hero,"Vou escutar quem conhece estas rotas.")))
        secret=BY_CONTACT.get((self.id,resident.key))
        if secret:
            followup={"happidoh":"Vou marcar essa entrada no meu roteiro de reconhecimento.",
                      "forty":"Se o abrigo guardar recursos, podem servir às comunidades.",
                      "form":"Vou cruzar a pista com os relatórios antes de voltar."}
            lines=(lines[0],Line(hero,followup.get(hero,"Vou verificar essa pista com atenção.")),Line(resident.key,secret.clue))
        return Scene(f"site:{self.id}:{resident.key}",self.name,"Conversa local",lines)


SITES=(
    Settlement("posto_bosque","Entreposto de Aurenval",(260,175),1,"deep_forest",
        "Provisões, equipamento básico e troca de relatos. Primeiro ponto de apoio.",
        (Resident("merchant_forest","As famílias trocam o que conseguem reunir. Traga relatos e âmbar; posso oferecer equipamento.",
                  "As reservas são repartidas entre as tocas.", "As trilhas estão reabrindo. Ainda precisamos repor as reservas."),
         Resident("tima","O que guardamos aqui pertence às famílias que trouxeram os mantimentos. Quando a patrulha fechou as trilhas, algumas anotações ficaram nas passarelas e nas galerias. Se você encontrar alguma, traga notícias; precisamos conferir o que ainda temos.",
                  "Guarde kits para quando estiver ferido. Maçãs curam na hora.", "Agora podemos reorganizar os depósitos sem a pressão da guarnição.")), BASE_MARKET),
    Settlement("tocas_bosque","Tocas do Bosque",(435,205),2,"meadow",
        "Refúgio de famílias e ponto de troca de notícias nas margens interiores.",
        (Resident("rima","Se você olhar bem, o bosque é muito mais que uma estrada entre árvores. Tem lugares de coleta, pequenas câmaras sob as raízes e reservas para quem precisa esperar a chuva passar. Aprendi essas trilhas com moradores daqui; conhecê-las pode salvar uma família.",
                  "Lembro de Maelis Varen percorrendo Aurenval comigo em 785. Os croquis que deixamos nos baús ajudam quem não conhece as galerias. Procure marcas nos troncos e mantenha o diário por perto, assim não esquece o que encontrou.", "A trilha voltou a servir às famílias. Que siga assim."),
         Resident("farmer","A chuva alimenta os cultivos, mas as passarelas se tornam difíceis. Procure patamares firmes.",
                  "Cuide dos escudos e das provisões antes de partir.", "As pequenas hortas voltam a receber trabalhadores."),
         Resident("ima","A coordenação das tocas depende de ouvir suas assembleias. Os acessos devem servir às famílias.",
                  "Não decidimos pela comunidade sem escutá-la.", "Mantenham os caminhos abertos; a defesa deve preservar a circulação."))),
    Settlement("posto_leste","Entreposto dos Ancoradouros",(477,290),6,"meadow",
        "Comércio costeiro: proteção reforçada e procura por documentos militares.",
        (Resident("merchant_east","Documentos de patrulha são valiosos para entender as retenções. Tenho proteção melhor para quem segue aos cais.",
                  "Pago mais pelas ordens militares; as relíquias têm outros compradores.", "Os barcos voltam devagar. Ainda precisamos conferir as cargas."),
         Resident("dockworker","Não confunda a guarnição com quem descarrega os barcos. O comércio depende do acesso à água.",
                  "Passagens inferiores protegem do vento que vem do mar.", "Com os acessos abertos, podemos retomar parte do trabalho.")),
        Market((("bandage",20),("tonic",12),("weapon",90),("armor_coastal",142)),
               (("trade",13),("sell:dispatch",36),("sell:amber",17),("sell:herbs",11),("sell:ore",15)))),
    Settlement("patio_leste","Pátio dos Ancoradouros",(428,344),9,"wetland",
        "Comunidade de trabalhadores junto às rotas orientais, protegida das patrulhas.",
        (Resident("fisher","Os pescadores precisam de passagem, não de uma nova disputa. Há relatos sobre cobranças nos cais.",
                  "Os croquis não são mercadoria. A informação permanece no diário.", "Deixem os barcos civis circular; essa é a nossa prioridade."),
         Resident("healer","As famílias encontraram abrigo nos baixios. Há suprimentos escondidos em câmaras abaixo do caminho.",
                  "Um tônico recupera o vigor quando a viagem exige muitas habilidades.", "Agora os feridos podem receber ajuda longe da estrada."))),
    Settlement("posto_sul","Entreposto Meridional",(309,388),11,"meadow",
        "Rotas terrestres e coletores: provisões e amuletos, compra de achados antigos.",
        (Resident("merchant_south","Procuro relíquias e âmbar. Tenho amuletos de viajantes para quem atravessa os ventos do sul.",
                  "Aqui as relíquias valem mais do que documentos militares.", "Com a passagem livre, os coletores podem voltar às ruínas."),
         Resident("tracker","As dunas escondem caminhos junto ao arenito. A rota baixa exige atenção ao acesso de saída.",
                  "O vento dificulta o salto. Use os patamares quando puder.", "Os guias voltaram a conduzir pequenas caravanas.")),
        Market((("bandage",14),("tonic",16),("armor",70),("charm_deep",135)),
               (("trade",12),("sell:amber",31),("sell:relic",42),("sell:herbs",14),("sell:ore",19)))),
    Settlement("refugio_sul","Refúgio Meridional",(310,495),14,"desert",
        "Pequeno abrigo de famílias e viajantes nas proximidades das ruínas.",
        (Resident("refuge","Chegamos aqui por caminhos escondidos. Precisamos que as passagens continuem abertas.",
                  "As guarnições não falam por todos os habitantes de Nogard.", "A ameaça diminuiu. Muitos querem voltar para casa."),
         Resident("carrier","As caravanas carregam provisões e registros. Alguns baús ficaram pelo caminho.",
                  "As chaves pertencem a lugares específicos; não as confunda com tesouros negociáveis.", "As cargas poderão chegar às comunidades novamente."))),
    Settlement("posto_ponta","Entreposto da Ponta",(465,444),16,"ships",
        "Ferramentas dos estaleiros, armas melhoradas e trocas antes da vigília costeira.",
        (Resident("merchant_tip","A vigília está difícil. Tenho lâminas e ferramentas trabalhadas nos estaleiros; compre antes de seguir.",
                  "Os ancoradouros ainda recebem mercadorias, embora a passagem esteja contestada.", "A ponta respira melhor, mas o estreito continua adiante."),
         Resident("carpenter","As embarcações precisam de madeira e reparos. Empenhem-se em manter os acessos seguros.",
                  "Os cipós e as cordas ajudam a alcançar passadiços altos.", "Agora podemos trabalhar nos barcos sem a guarnição à porta.")),
        Market((("bandage",17),("tonic",13),("weapon_fine",150),("weapon_master",245),("armor_coastal",150),("charm_deep",145)),
               (("trade",14),("sell:dispatch",30),("sell:relic",35),("sell:herbs",10),("sell:ore",23)))),
    Settlement("aldeia_ponta","Aldeia dos Estaleiros",(580,550),19,"ships",
        "Moradores e artesãos em um pequeno abrigo na ponta continental.",
        (Resident("carpenter","As ordens militares mudam, mas a madeira e a água continuam necessárias. Evite ferir os moradores.",
                  "A travessia do estreito exige mais do que vencer um comandante.", "As ferramentas estão de volta às bancadas. O estreito ainda aguarda."),
         Resident("lookout","Da vigília vemos a passagem para Nogard, mas a missão atual termina na península.",
                  "Registre o que encontrar; será útil quando chegar a hora de atravessar.", "A crise ainda exige conversa. A próxima jornada será além da ponta."))),
)
# Destinos opcionais: só aparecem no mapa depois da saída secreta.
SECRET_SITES=(
    Settlement("refugio_raizes","Refúgio das Raízes",(350,130),2,"deep_forest",
        "Uma pequena comunidade protegida pelas raízes do bosque.",
        (Resident("rima","Poucos conhecem esta trilha. As famílias guardam aqui suas sementes.",
                  "A passagem antiga liga as galerias ao bosque.","A trilha continua aberta para quem descobriu o abrigo."),
         Resident("healer","Se encontrar viajantes nas câmaras, ajude-os.","As reservas são pequenas.","As famílias agradecem.")),None,True),
    Settlement("posto_brejo","Entreposto dos Canais",(285,341),8,"wetland",
        "Comércio discreto de curativos e recursos dos baixios.",
        (Resident("merchant_east","Você encontrou a passagem dos trabalhadores. Temos provisões.",
                  "Traga ervas ou minerais para trocar.","As trocas continuam longe da estrada."),
         Resident("fisher","As águas escondem trilhas antigas.","O caminho das galerias é seguro.","Os pescadores voltaram.")),
        Market((("bandage",12),("tonic",11)),(("sell:herbs",18),("sell:ore",20))),True),
    Settlement("posto_arenito","Entreposto das Fendas",(245,507),14,"desert",
        "Um posto de viajantes escondido por uma rota de arenito.",
        (Resident("merchant_south","A trilha entre as câmaras leva a este posto. Negociamos achados.",
                  "Os antigos depósitos ainda guardam recursos.","O comércio voltou."),
         Resident("tracker","Há outros caminhos além das ruínas visíveis.","Observe as escarpas.","As caravanas estão chegando.")),
        Market((("bandage",13),("tonic",12),("charm_deep",120)),(("sell:amber",32),("sell:relic",48),("sell:ore",24))),True),
    Settlement("abrigo_nogard","Abrigo além das Falésias",(735,415),24,"desert",
        "Um pequeno abrigo civil longe da guarnição costeira.",
        (Resident("refuge","A patrulha não conhece esta saída. Aqui buscamos paz.",
                  "O refúgio acolhe viajantes.","Que a circulação volte a ser livre."),
         Resident("carrier","As câmaras ligam trilhas que não estão nos mapas comuns.",
                  "Guarde os mapas encontrados.","Os caminhos são de todos.")),None,True),
)
SECRET_SITES += tuple(
    Settlement(key,name,pos,stage,theme,"Refúgio descoberto por uma saída alternativa.",
        (Resident("tracker","Você encontrou nosso caminho reservado. Aceite estas provisões de viagem.",
                  "O caminho continua aberto.","Que as rotas permaneçam livres."),),
        Market((("bandage",12),("tonic",10),
                ("weapon_fine",115) if stage<16 else ("weapon_master",180),
                ("charm_deep",105)),(("trade",16),("sell:relic",48),("sell:ore",24))) if market else None,True)
    for stage,key,name,pos,theme,market in (
        (3,"refugio_margens","Tocas da Margem",(215,276),"meadow",False),
        (6,"posto_trilhas","Entreposto dos Batedores",(515,280),"deep_forest",True),
        (11,"refugio_salgueiros","Refúgio dos Salgueiros",(260,405),"deep_forest",False),
        (16,"posto_brejos","Entreposto das Águas",(525,560),"wetland",True),
        (21,"posto_partida","Ancoradouro Escondido",(600,565),"ships",True)))
SECRET_BY_STAGE={s.anchor:s for s in SECRET_SITES}
from expeditions import EXPEDITIONS
BONUS_SITES=tuple(Settlement(e.id,e.name,e.position,e.anchor,e.theme,e.brief,(),None,True,True) for e in EXPEDITIONS)
SITE_BY_ID={s.id:s for s in (*SITES,*SECRET_SITES,*BONUS_SITES)}

def visible_sites(campaign):
    return (*SITES,*(s for s in (*SECRET_SITES,*BONUS_SITES) if s.available(campaign)))


def nearest_market(campaign,stage):
    markets=[s for s in visible_sites(campaign) if s.market and s.available(campaign)]
    return min(markets,key=lambda s:(abs((s.anchor-1)//5-(stage-1)//5),s.anchor)) if markets else None
