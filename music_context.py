"""Seleção de partitura e tensão em função do estado, sem efeitos colaterais."""

BOSS_TRACKS={5:"battle",10:"battle_coast",15:"battle_south",20:"battle_tip",25:"battle_strait",28:"battle_strait",30:"battle_citadel"}
STAGE_TRACKS={2:"green_paths",6:"green_paths",9:"green_paths",11:"coast_watch",13:"coast_watch",16:"coast_watch",19:"coast_watch",21:"coast_watch",22:"strait",23:"blockade",24:"coast_watch",26:"island_march",27:"island_march",28:"blockade",29:"island_march",30:"citadel"}


def context(game,dt):
    state=game.state
    if state=="EPILOGUE":return "epilogue",False,.22
    if state=="TEST_CONSOLE":return "hub",True,0.
    if state=="DOCUMENT":state="SETTLEMENT_DIALOGUE" if getattr(game,"document_return","PLAY")=="SETTLEMENT" else "PAUSE"
    if state=="DIALOGUE" and getattr(game,"dialogue_return",None)=="CAMP":state="CAMP"
    quiet=state in ("PAUSE","FIELD_DIALOGUE","SETTLEMENT_DIALOGUE","GAME_OVER","DIALOGUE","CAMP")
    if state=="DIALOGUE" and game.dialogue and game.dialogue.id in ("ending","finale"):
        return "ending",True,0.
    if state=="JOURNAL":
        quiet=True
        state="PAUSE" if game.journal_return=="PLAY" else game.journal_return
        if state=="DOCUMENT":state="SETTLEMENT_DIALOGUE" if getattr(game,"document_return","PLAY")=="SETTLEMENT" else "PAUSE"
    if state in ("SETTLEMENT","SETTLEMENT_DIALOGUE") or (state=="SHOP" and game.shop_return=="SETTLEMENT"):
        return "village",quiet,0.
    stage=game.level is not None and state in ("PLAY","CELEBRATE","PAUSE","FIELD_DIALOGUE","GAME_OVER","STAGE_CLEAR","BONUS_CLEAR","CAMP")
    if not stage:return "hub",quiet,0.
    if game.room_return is not None:return "secret",quiet,0.
    from constants import STAGE_INFO
    meta=STAGE_INFO[game.stage_idx]
    theme=("strait" if game.level.get("bonus_mode")=="storm" else "secret") if game.level.get("bonus_id") else STAGE_TRACKS.get(meta["id"],meta["theme"])
    if state=="CAMP":return theme,True,0.
    if state in ("CELEBRATE","STAGE_CLEAR","BONUS_CLEAR","GAME_OVER"):return theme,quiet,0.
    player=game.player
    tension=(.0 if meta["id"]<=10 else .12 if meta["id"]<=20 else .24)
    boss=False
    for enemy in game.level["enemies"]:
        if enemy.hp<=0:continue
        dx=abs(enemy.rect.centerx-player.rect.centerx)
        dy=abs(enemy.rect.centery-player.rect.centery)
        if dy>180:continue
        if enemy.kind=="nogard_boss" and (dx<850 or (game.music_boss and dx<1150)):
            boss=True;tension=1.
        elif dx<420:
            danger=.85 if enemy.ai_state in ("windup","attack") else .55
            tension=max(tension,danger*(1-dx/550))
    # Histerese no limite espacial do chefe evita troca repetida de partitura.
    game.music_boss=boss
    return (BOSS_TRACKS.get(STAGE_INFO[game.stage_idx]["id"],"battle") if boss else theme),quiet,tension
