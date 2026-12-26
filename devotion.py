"""Santuários e pequenas jornadas de memória, usando eventos persistentes."""
from field_documents import Document
# Tradições locais propostas; Nancy é a Mãe das Tocas (RG 2.27/2.30).
RITES={
 2:("O pão de regresso","Santuário da Mãe das Tocas","Altar das sementes","A guardiã deixou um pedido no caderno: confira o altar das sementes mais adiante e volte com notícias. A contagem dos grãos é um compromisso de cuidado, não uma promessa de alimento criado por magia.","A cesta traz sementes separadas para o próximo cultivo. Uma pequena tábua indica quem cuidou do altar; a chuva não apagou o registro.","A guardiã agradece a conferência. Que a próxima família encontre a cesta e saiba a quem pedir auxílio."),
 6:("A lâmpada dos caminhos","Templo do abrigo","Marco da lamparina","Os moradores pedem que alguém verifique a lamparina do caminho de retorno. Nancy é lembrada na proteção dos que viajam; volte ao templo após conferir o marco.","A lanterna está protegida pela madeira. Os nomes das famílias que a mantêm estão entalhados no suporte.","A notícia foi anotada no livro do templo. Os responsáveis poderão continuar o turno de vigília."),
 11:("O registro dos refúgios","Santuário das reservas","Nicho das cestas","Uma guardiã registra o estado de depósitos separados. Examine a inscrição no nicho adiante e retorne: nenhuma toca deveria perder toda a reserva de uma vez.","Dois recipientes repousam sobre estrados. O registro distingue semente de alimento para consumo; será possível avisar os responsáveis.","O testemunho permite organizar a manutenção sem concentrar todas as reservas num só depósito."),
}
FOREIGN={19:("Memória de Varesh","Lâmpada e concha lembram Varesh, a Asa das Marés. Há famílias que preservam o costume de desejar uma travessia segura; outras expressam sua devoção de modo diferente."),
         27:("Nicho da Vigília","Uma chama protegida recorda a antiga Vigília das Escamas e os vínculos de cuidado que deram origem aos nogards. A devoção não determina profissão ou lealdade.")}
def event(part):return "devotion:"+part
def status(inv,sid):
    if inv.claimed(sid,event("complete")):return "complete"
    if inv.claimed(sid,event("witness")):return "ready"
    if inv.claimed(sid,event("accept")):return "active"
    return "unknown"
def interact(inv,sid,kind,paired):
    """Retorna documento e indica conclusão pela primeira vez."""
    if sid in FOREIGN:
        title,body=FOREIGN[sid];inv.mark(sid,event("read"));return Document("Inscrição",title,body),False
    title,temple,altar,brief,witness,thanks=RITES[sid]
    state=status(inv,sid)
    if kind=="altar":
        if state in ("active","ready"):inv.mark(sid,event("witness"))
        return Document("Inscrição",altar,witness+("\n\nVolte ao santuário." if state in ("active","ready") else "")),False
    inv.mark(sid,event("read"))
    if not paired:return Document("Inscrição",temple,"Nancy é venerada como Mãe das Tocas. Aqui os moradores deixam sementes e registram reservas para os viajantes."),False
    if state=="unknown":
        inv.mark(sid,event("accept"));return Document("Pedido da guardiã",title,brief),False
    if state=="active":return Document("Pedido da guardiã",title,brief),False
    if state=="ready":
        inv.mark(sid,event("complete"));return Document("Registro",title,thanks),True
    return Document("Registro",title,thanks),False
def journal(c):
    from journal_entries import Entry
    for sid,(title,temple,altar,brief,witness,thanks) in RITES.items():
        st=status(c.inventory,sid)
        if st!="unknown":
            body=brief+"\n\n"+("Concluída: "+thanks if st=="complete" else "Retorne ao santuário: "+temple if st=="ready" else "Procure: "+altar)
            yield Entry("Secundárias",sid,title,body,st,kind="devotion")
        if c.inventory.claimed(sid,event("read")):
            yield Entry("Lore",sid,temple,"A devoção a Nancy associa abrigo, sementes e partilha de reservas.")
    for sid,(title,body) in FOREIGN.items():
        if c.inventory.claimed(sid,event("read")):yield Entry("Lore",sid,title,body)
