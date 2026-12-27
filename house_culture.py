"""Interiores, moradores e acervo doméstico. Costumes locais propostos para o cânone."""
from story import Scene,Line
from culture import culture
from settlements import Resident,SITE_BY_ID

HOUSE_TYPES=(
 ("Casa de memória","healer","Caderno de família","Minha família mantém uma página para cada pessoa que acolheu durante a viagem. Não é uma lista de dívidas; é para sabermos a quem procurar quando faltar ajuda."),
 ("Oficina comunitária","carpenter","Caderno de ofício","As ferramentas são emprestadas junto com uma nota de reparo. Quem descobre uma maneira melhor de trabalhar deixa o desenho para o próximo aprendiz."),
 ("Despensa compartilhada","carrier","Livro de entregas","Anotamos a chegada de cada cesta em separado. Uma família que teve a colheita perdida pode pedir provisões sem que isso signifique abrir mão de sua toca."),
)
def details(site, x):
    idx=0 if x<600 else 1 if x<1000 else 2
    title,key,book,note=HOUSE_TYPES[idx]
    if site.theme=="ships" or site.anchor>=24:
        title,key,book,note=(
          ("Casa da vigília","nogard_keeper","Memória da vigília","Minha avó não media prestígio pelo formato do focinho ou pelas cristas. Na hora da refeição, cada pessoa trazia uma história de algo que aprendeu a cuidar."),
          ("Oficina das amarras","nogard_carpenter","Livro de reparos","Uma peça reparada guarda uma marca do artífice. Se a madeira rachar, sabemos a quem pedir uma nova avaliação; não é uma insígnia de tropa."),
          ("Casa das redes","nogard_fisher","Caderno de pesca","As redes menores são remendadas por toda a família. A parte da pesca destinada à conserva é separada antes de levar a carga ao cais.")
        )[idx]
    history= culture(site.anchor)[1]
    witness=culture(site.anchor)[5]
    return title,key,book,note+"\n\n"+(history if idx==0 else witness if idx==1 else culture(site.anchor)[3])

def resident(site,x):
    title,key,book,body=details(site,x)
    return Resident(key,body,body,body)

def scene(site,x,hero,reading=False):
    title,key,book,body=details(site,x)
    ident=f"house:{site.id}:{x}"+(":ledger" if reading else "")
    # O livro fica disponível também sem abordar o morador.
    lines=(Line(key,body),Line(hero,"É bom conhecer o que a viagem significa para quem mora aqui.")) if not reading else (Line(key,book+"\n\n"+body),)
    return Scene(ident,book if reading else title,site.name+" • "+title,lines)

def journal_record(event):
    bits=event.split(":")
    if len(bits)!=4 or bits[0]!="house" or bits[3]!="ledger":return None
    site=SITE_BY_ID.get(bits[1])
    if not site or not bits[2].isdigit():return None
    title,key,book,body=details(site,int(bits[2]))
    return book+" • "+site.name,body
