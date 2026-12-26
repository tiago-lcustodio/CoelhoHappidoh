"""Explicações contextuais (conhecimento disponível em 786; sem spoiler de 787–788)."""
import re
TOPICS=(
 ("maelis",r"\bMaelis\b","Quem é Maelis Varen?","É uma estudiosa da natureza de Virtude. Em 785 percorreu Aurenval comigo e registrou observações sobre os moradores e as trilhas. Não veio para comandar as tocas; queria compreender seus modos de vida."),
 ("nancy",r"\bNancy\b|Mãe das Tocas","Quem é Nancy?","É uma das divindades dos Sete. Os oleakes a veneram como Mãe das Tocas, lembrando a orientação atribuída a ela durante a chegada dos Olek a Virtude. Abrigo, sementes e partilha de reservas fazem parte dessa devoção."),
 ("mira",r"\bMira Olek\b","Quem foi Mira Olek?","Uma matriarca das tradições de formação de Oleakia. É lembrada por repartir as reservas entre diferentes depósitos: perder um celeiro não deveria significar perder todo o alimento."),
 ("ima",r"\bIma Olek\b","Quem é Ima Olek?","Articula as decisões de tribos e assembleias. Não possui as tocas nem decide por todas elas. Neste ano de 786, reuniu comunidades para negociar as cobranças na passagem contestada."),
 ("uniao",r"União das Tocas","O que é a União das Tocas?","As comunidades de Oleakia conservam responsabilidades próprias. A União ajuda a coordenar decisões e ações comuns, sem tornar todos os depósitos propriedade de uma só pessoa."),
 ("vigilia",r"Vigília das Escamas","O que foi a Vigília das Escamas?","As tradições nogards lembram antigos guardiões que auxiliaram filhotes de dragões através de vínculos de mana. A continuidade desses vínculos por gerações está ligada à origem dos nogards."),
 ("varesh",r"\bVaresh\b","Quem é Varesh?","A Asa das Marés é venerada por tradições ligadas à travessia. Marinheiros e famílias expressam a devoção de maneiras variadas; ela não depende da aparência de uma pessoa."),
 ("azh",r"\bAzhren\b","Quem foi Azhren?","Azhren da Primeira Escama é lembrado pela reunião de comunidades dos santuários. Sua memória recebe interpretações distintas entre casas e linhagens."),
 ("lastro",r"Mesa do Lastro","O que é a Mesa do Lastro?","Reúne armadores e agentes ligados ao seguro e à circulação das cargas. Seus interesses podem divergir dos interesses das tripulações e do comando."),
 ("olek",r"\bEomundus\b","De onde vieram os Olek?","Os ancestrais dos oleakes vieram de Eomundus na transição entre a I e a II Eras, consolidando corpos materiais nas terras baixas de Virtude. Os detalhes dessa materialização ainda são discutidos."),
)
BY_ID={key:(question,answer) for key,_,question,answer in TOPICS}
def questions(text,speaker=None):
    for key,pattern,question,answer in TOPICS:
        if re.search(pattern,text,re.I):
            yield key,question,answer if speaker=="rima" else answer.replace("comigo","com Rima Vel")
