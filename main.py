# -*- coding: utf-8 -*-
"""Coelho Happidoh: A Crise Naval de Nogard (v0.51.0 — Expedições secretas)."""

import sys
from copy import deepcopy
import random
import pygame
import forest_art
import world_art
from constants import (
    VERSION, WIDTH, HEIGHT, FPS, WHITE, GOLD, RED, GREEN, TEAL, UI_BG, UI_BORDER,
    CHARACTERS, HERO_ORDER as CHAR_ORDER, STAGE_INFO
)
from audio import SoundManager
from music_context import STAGE_TRACKS, BOSS_TRACKS, context as music_context
from campaign import Campaign
from savegame import SaveStore, snapshot, default_path
from progression import MAX_LEVEL, SCROLL_XP, TUNNEL_XP, CLEAR_XP, TRAINING_EVENT, training_target, training_xp
import field_quests
import expeditions
from personal_quests import dialogue as personal_dialogue, finish_dialogue as finish_personal, install_token, BY_SECRET
from inventory import article_for, base_article, CATALOG, CONSUMABLES, POUCH_COINS, CLEAR_COINS, PERSISTENT_PICKUPS, RESOURCE_NAMES
from treasure import Chest
from discoveries import HiddenDoor, build_secret_room, learn, mastery_awards
from settlements import SITES, SITE_BY_ID, nearest_market, visible_sites
from settlement_view import Street, SettlementView
from campaign import project
import math
from inventory_view import InventoryView
from quests import QUESTS, NPC_NAMES
from journal_view import JournalView
import caverns
import underworld
import hero_gear
from journey_view import JourneyView
from epilogue import EpilogueView
from test_console import TestConsole
from performance import Performance
from npc_art import npc_sprite,world_size
import npc_cast
from story import Scene, Line
from item_art import item_symbol
from campaign_view import CampaignView
from party import PartySession, SUPPORT, SUPPORT_XP, PARTICIPATION_XP, COOP_COINS, in_camp, camp_zone, camp_conversation
from camp_view import CampView, draw_camp, draw_appearances
from dialogue_view import DialogueView
from locomotion import advance_phase
from assets import configure_assets, get_assets, make_portrait
from entities import Player, Particle, AmbientMote, FloatingText, WeatherSystem, solid_rects, Projectile
from exploration import Portal, Ladder, Vine, contextual_attach, attach, release, position, build_room, draw_room_background, draw_objects
from levels import (build_level, draw_background, draw_platform, draw_props, draw_structures,
                    active_tunnel, draw_tunnel_backdrops, tunnel_platform_tints)


class Game:
    def __init__(self, art_preview=False, save_path=None):
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption(f"Coelho Happidoh: A Crise Naval de Nogard — v{VERSION}")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.overlay_surface=pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        configure_assets(preview=art_preview)
        self.art_preview = art_preview
        self.clock = pygame.time.Clock()
        self.performance = Performance()
        self.sounds = SoundManager()
        self.music_boss=False

        self.f_title = pygame.font.SysFont("georgia", 46, bold=True)
        self.f_sub = pygame.font.SysFont("georgia", 24)
        self.f_ui = pygame.font.SysFont("consolas", 19, bold=True)
        self.f_sm = pygame.font.SysFont("georgia", 16)
        self.f_pop = pygame.font.SysFont("consolas", 18, bold=True)

        self.state = "TITLE"
        self.stage_idx = 0
        self.selected_char_idx = 0
        self.total_score = 0
        self.campaign = Campaign()
        self.map_view = CampaignView()
        self.site_focus = None
        self.street = None
        self.settlement_view = SettlementView()
        self.settlement_resident = None
        self.inventory_view = InventoryView()
        self.journal_view = JournalView()
        self.journey_view = JourneyView()
        self.epilogue_view = EpilogueView()
        self.test_console = TestConsole()
        self.journal_return = 'MAP'
        self.journal_focus = 1
        self.journal_discoveries = False
        self.shop_focus = 0
        self.shop_return = 'MAP'
        self.shop_message = ''
        self.dialogue_view = DialogueView()
        self.dialogue = None
        self.dialogue_index = 0
        self.dialogue_return = None
        self.attempt_base_score = 0
        self.last_reward = 0
        self.attempt_xp = 0
        self.attempt_coins = 0
        self.mastery_rewards=[]
        self.level_up_timer = 0.0
        self.level = None
        self.room_return = None
        self.player = None
        self.portrait = None
        self.projectiles = []
        self.particles = []
        self.floating_texts = []
        self.motes = []
        self.weather = None
        self.cam_x = 0.0
        self.cam_y = 0.0
        self.camera_look_y = 0.0
        self.time_s = 0.0
        self.hint_timer = 0.0
        self.hitstop_timer = 0.0
        self.shake_timer = 0.0
        self.shake_mag = 0
        self.fade_alpha = 0.0
        self.pause_idx = 0
        self.respawn_pos = None
        self.checkpoint_snapshot = None
        self.party_session=PartySession()
        self.camp_view=CampView()
        self.camp_focus=None
        self.camp_lines=()
        self.celebration_t = 0.0
        self.save_store = SaveStore(save_path) if save_path is not None else None
        self.low_effects = False
        self.save_notice = ""
        self.save_notice_timer = 0.0
        self.autosave_elapsed = 0.0
        prepare_common=getattr(self.sounds,"prepare_common_music",None)
        if prepare_common:
            self.screen.fill(UI_BG)
            self.screen.blit(self.f_sub.render("Preparando a trilha de Oleakia...",True,GOLD),(42,42))
            pygame.display.flip()
            prepare_common()
        self.has_saved = False
        self.load_notice = ""
        if self.save_store:
            loaded,self.load_notice = self.save_store.load()
            self.save_notice=self.load_notice
            if loaded:
                self.campaign,hero,self.low_effects,muted=loaded
                self.selected_char_idx=CHAR_ORDER.index(hero)
                self.total_score=self.campaign.total_score
                if muted:self.sounds.toggle_mute()
                self.has_saved=True

    def save_campaign(self, explicit=False, replace=False, periodic=False):
        if self.save_store is None:return False
        if self.save_store.blocked and not replace:
            if explicit:
                self.save_notice=self.load_notice
                self.save_notice_timer=4
            return False
        self.ensure_selected_hero()
        try:
            self.save_store.write(snapshot(self.campaign,CHAR_ORDER[self.selected_char_idx],
                self.low_effects,getattr(self.sounds,"muted",False)),replace=replace,periodic=periodic)
            self.has_saved=True
            if explicit:
                self.save_notice="Campanha salva • retomada pelo mapa"
                self.save_notice_timer=3
            return True
        except (OSError,ValueError,TypeError,KeyError) as exc:
            self.save_notice="Não foi possível salvar a campanha."
            self.save_notice_timer=5
            return False

    def continue_campaign(self):
        if self.save_store and self.save_store.blocked:
            self.save_notice=self.load_notice
            self.save_notice_timer=5
            return
        # A vitória é gravada antes da celebração. Se o jogador fechar o jogo
        # antes do recrutamento/diálogo, o evento pendente reaparece ao retomar.
        for key in sorted(self.campaign.completed,key=lambda k:self.campaign.nodes[k].stage_id):
            scene=self.campaign.story.clear_scene(self.campaign.nodes[key].stage_id)
            if scene:
                self.stage_idx=next(i for i,stage in enumerate(STAGE_INFO) if stage["id"]==self.campaign.nodes[key].stage_id)
                self.open_dialogue(scene,"MAP")
                return
        if self.campaign.finished and not self.campaign.journey.acknowledged:self.open_epilogue()
        else:self.state="MAP"

    def open_epilogue(self):
        if not self.campaign.finished:return
        self.epilogue_view.reset(self.campaign)
        prepare=getattr(self.sounds,"prepare_music",None)
        if prepare:
            self.epilogue_view.draw(self.screen,0.)
            pygame.display.flip()
            prepare("epilogue")
        self.state="EPILOGUE"

    def advance_epilogue(self):
        if self.epilogue_view.advance():self.state="SUMMARY"

    def close_summary(self):
        if self.campaign.finished:
            self.campaign.journey.acknowledged = True
        self.state = "MAP"
        self.save_campaign()

    def play_motif(self,key):
        play=getattr(self.sounds,"play_motif",None)
        if key in ("liana","neria"):key="discovery"
        if play:play(key)

    def start_stage(self, from_checkpoint=False, bonus=None):
        self.bonus_id=bonus
        self.music_boss=False
        self.room_return = None
        self.site_focus = None
        self.street = None
        stage_meta = STAGE_INFO[self.stage_idx]
        self.ensure_selected_hero()
        char_id = CHAR_ORDER[self.selected_char_idx]
        snapshot = self.checkpoint_snapshot if from_checkpoint else None
        if snapshot is None:
            self.party_session=PartySession()
            self.attempt_base_score = self.total_score
            self.attempt_xp = 0
            self.attempt_coins = 0
            self.training_kills={h:set() for h in CHAR_ORDER}
            self.training_full=bool(not bonus and not getattr(self,"revisit_middle",False) and self.campaign.node_for_stage(stage_meta["id"]) in self.campaign.completed)
            self.training_reward=0
            self.checkpoint_snapshot = None
            self.level = expeditions.build(expeditions.BY_ID[bonus],self.campaign.seed_for_stage(stage_meta["id"])) if bonus else build_level(stage_meta["id"], seed=self.campaign.seed_for_stage(stage_meta["id"]), legacy=stage_meta["id"] in self.campaign.legacy_stages, classic=stage_meta["id"] in self.campaign.classic_stages)
            self.respawn_pos = self.level["spawn"]
            from compendium import mark as codex_mark
            if not bonus:codex_mark(self.campaign,stage_meta["id"],"stage:"+str(stage_meta["id"]))
            if getattr(self,"revisit_middle",False) and not bonus and self.campaign.node_for_stage(stage_meta["id"]) in self.campaign.completed:
                cp=self.level["checkpoint"]
                self.respawn_pos=(cp.x,cp.bottom-Player.STAND_H)
                self.level["checkpoint_active"]=True
            self.revisit_middle=False
            self.weather = WeatherSystem(WIDTH, HEIGHT, expeditions.BY_ID[bonus].theme if bonus else stage_meta["theme"])
            if bonus and expeditions.BY_ID[bonus].mode=="storm":
                self.weather.modes=["storm"];self.weather.mode="storm";self.weather.intensity=.75;self.weather.target=.95
            self.motes = [AmbientMote(WIDTH, HEIGHT, stage_meta["theme"]) for _ in range(28)]
        else:
            self.level = deepcopy(snapshot["level"])
            self.respawn_pos = snapshot["pos"]
            self.party_session=deepcopy(snapshot["party_session"])
            self.training_kills=deepcopy(snapshot.get("training_kills",{h:set() for h in CHAR_ORDER}))
            self.training_full=snapshot.get("training_full",False)
            self.training_reward=0
            char_id=snapshot["hero"]
            self.selected_char_idx=CHAR_ORDER.index(char_id)
            self.party_session.effects.clear()
            # Retry restores the checkpoint leader (as before), not all reserves.
            self.party_session.vitals.pop(char_id,None)
        sx, sy = self.respawn_pos
        inv = self.campaign.inventory
        self.player = Player(char_id, sx, sy, self.campaign.progress.level(char_id),
                             inv.stat_bonuses(char_id),inv.loadout(char_id))
        self.player.control_scheme=getattr(self.campaign,"control_scheme","modern")
        self.camp_focus=None
        self.camp_lines=()
        self.player.safe_camp=in_camp(self.level,self.player)
        for pk in self.level["pickups"]:
            if pk.kind in PERSISTENT_PICKUPS and inv.claimed(stage_meta["id"], getattr(pk, "xp_key", None)):
                pk.collected = True
            if pk.kind == "record" and f"record:{pk.record_index}" in self.campaign.journal.facts[stage_meta["id"]]:
                pk.collected = True
        self.level_up_timer = 0.0
        self.player.score = snapshot["score"] if snapshot else self.total_score
        self.player.scrolls = snapshot["scrolls"] if snapshot else 0
        self.portrait = make_portrait(char_id, 52)
        self.projectiles = []
        self.particles = []
        self.floating_texts = []
        self.cam_x = max(0.0, sx - WIDTH / 3.0)
        self.cam_y = self.player.rect.bottom - 550.0
        self.camera_look_y = 0.0
        self.hint_timer = 8.0
        self.hitstop_timer = 0.0
        self.shake_timer = 0.0
        self.shake_mag = 0
        self.fade_alpha = 255.0
        self.celebration_t = 0.0
        self.document_queue=[]
        self.quest_notice = ''
        self.quest_notice_timer = 0.0
        # O primeiro acesso a cada faixa era síncrono dentro de update(),
        # inclusive ao aproximar-se do chefe. Preparar na transição da fase.
        prepare=getattr(self.sounds,"prepare_music",None)
        if prepare:
            self.screen.fill(UI_BG)
            label=self.f_sub.render("Preparando a fase...",True,GOLD)
            self.screen.blit(label,label.get_rect(center=(WIDTH//2,HEIGHT//2)))
            pygame.display.flip()
            prepare(("strait" if expeditions.BY_ID[bonus].mode=="storm" else "secret") if bonus else STAGE_TRACKS.get(stage_meta["id"],stage_meta["theme"]))
            if any(e.kind=="nogard_boss" for e in self.level["enemies"]):
                prepare(BOSS_TRACKS.get(stage_meta["id"],"battle"))
            if stage_meta["id"] in (20,30):prepare("ending")
            draw_background(self.screen,stage_meta["theme"],self.cam_x,WIDTH,HEIGHT,self.level["width"],self.time_s,stage_meta["id"])
        self.campaign.journey.attempts += 1
        self.state = "PLAY"
        if not snapshot and self.level["checkpoint_active"] and not bonus:self.capture_checkpoint()
        if bonus:
            self.quest_notice=expeditions.BY_ID[bonus].brief;self.quest_notice_timer=7.
        elif self.training_full and self.campaign.progress.training_available(char_id,stage_meta["id"]):
            self.quest_notice=f"Treino de regresso • derrote {training_target(stage_meta['id'])} inimigos e conclua a fase"
            self.quest_notice_timer=6.
        if not from_checkpoint:self.play_motif(char_id)

    def enter_map_node(self):
        if self.site_focus is not None:
            return self.enter_settlement(self.site_focus)
        key = self.campaign.focus
        if not self.campaign.available(key):
            return False
        stage_id = self.campaign.nodes[key].stage_id
        self.stage_idx = next(i for i, stage in enumerate(STAGE_INFO) if stage["id"] == stage_id)
        self.checkpoint_snapshot = None
        self.sounds.play("select")
        self.ensure_selected_hero()
        self.revisit_middle=False
        if key in self.campaign.completed:
            self.state="REVISIT"
        else:self.open_dialogue(self.campaign.story.entry_scene(stage_id), "SELECT")
        return True

    def return_to_map(self, after_clear=False):
        if getattr(self,"bonus_id",None):
            self.site_focus=self.bonus_id;self.bonus_id=None
            self.room_return=None;self.checkpoint_snapshot=None
            self.state="MAP";self.sounds.set_rain_volume(0.0);self.save_campaign();return
        self.room_return = None
        key = self.campaign.node_for_stage(STAGE_INFO[self.stage_idx]["id"])
        self.campaign.focus = self.campaign.next_focus(key) if after_clear else key
        self.checkpoint_snapshot = None
        self.sounds.set_rain_volume(0.0)
        scene = self.campaign.story.clear_scene(STAGE_INFO[self.stage_idx]["id"]) if after_clear else None
        self.open_dialogue(scene, "MAP")
        self.save_campaign()

    def available_hero_indices(self):
        return tuple(i for i, hero in enumerate(CHAR_ORDER) if hero in self.campaign.story.party)

    def ensure_selected_hero(self):
        choices = self.available_hero_indices()
        if self.selected_char_idx not in choices:
            self.selected_char_idx = choices[0]

    def cycle_hero(self, step):
        self.ensure_selected_hero()
        choices = self.available_hero_indices()
        self.selected_char_idx = choices[(choices.index(self.selected_char_idx) + step) % len(choices)]

    def init_dialogue(self,scene,continuation,state,stage):
        import narrative
        self.dialogue_stage=stage
        scene=narrative.with_companions(self.campaign,scene,stage)
        if scene:
            from dataclasses import replace
            cast={}
            for line in scene.lines:
                role=line.speaker
                if role in CHARACTERS:continue
                if scene.id.startswith("field:") and role==QUESTS[stage].npc:
                    cast[role]=npc_cast.field(stage)
                elif scene.id.startswith("civil:"):
                    cast[role]=npc_cast.civil(stage,role)
                elif state=="SETTLEMENT_DIALOGUE" and self.street:
                    site=self.street.site.id
                    person=npc_cast.house(site,self.street.house_x) if self.street.inside else npc_cast.street(site,role)
                    if person and npc_cast.role_of(person)==role:cast[role]=person
            scene=replace(scene,cast=tuple(cast.items()))
        self.dialogue=self.dialogue_view.paginate(narrative.prepare_scene(self.campaign,scene,stage))
        self.dialogue_index=0
        self.dialogue_return=continuation if scene else None
        self.dialogue_declined=False
        self.dialogue_closed=False
        self.dialogue_original=scene
        self.state=state if scene else continuation
        if self.dialogue:
            from compendium import observe_text
            first=self.dialogue.lines[0]
            observe_text(self.campaign,stage,first.text,dict(self.dialogue.cast).get(first.speaker,first.speaker))
        if self.dialogue and scene.id.startswith(("site:","house:","civil:","group:")) and self.dialogue.lines[0].text==narrative.NO_NEWS:
            if not self.dialogue_choice():
                self.save_notice="Não há novos assuntos por enquanto.";self.save_notice_timer=3
                self.dialogue=None;self.dialogue_original=None;self.dialogue_return=None
                self.settlement_resident=None
                self.state=continuation

    def open_dialogue(self, scene, continuation):
        stage=STAGE_INFO[self.stage_idx]["id"]
        if continuation=="CAMP" and self.level:stage=self.level["stage_id"]
        self.init_dialogue(scene,continuation,"DIALOGUE",stage)
        if scene:
            if scene.id in ("ending","finale"):
                prepare=getattr(self.sounds,"prepare_music",None)
                if prepare:prepare("ending")
            elif scene.recruit:self.play_motif(scene.recruit)
            elif scene.id=="intro":self.play_motif("happidoh")

    def dialogue_hero(self):
        hero=self.player.char_id if self.state=="FIELD_DIALOGUE" or self.dialogue_return=="CAMP" else CHAR_ORDER[self.selected_char_idx]
        if self.dialogue.id.startswith("personal:"):
            from personal_quests import BY_ID
            q=BY_ID.get(self.dialogue.id.split(":")[1])
            if q:hero=q.hero
        elif self.dialogue.id.startswith("arc:"):
            hero=self.dialogue.id.split(":")[1]
        return hero

    def dialogue_choice(self):
        if not self.dialogue or self.dialogue_index != len(self.dialogue.lines)-1 or getattr(self,"dialogue_closed",False):return None
        import narrative
        hero=self.dialogue_hero()
        stage=self.dialogue_stage
        original=self.dialogue_original
        # Cenas de roteiro sem interlocutor são reflexões, não entrevistas.
        result=narrative.choices(original,hero,stage,self.campaign,self.dialogue.lines[:self.dialogue_index+1])
        if result is None:return None
        npc,opts=result
        pending_field=self.state=="FIELD_DIALOGUE" and original.id.startswith("field:") and stage not in self.campaign.journal.accepted
        close=narrative.Choice("Aceitar missão e encerrar" if pending_field else "Encerrar conversa","",action="close")
        decline=narrative.Choice("Ainda não posso assumir essa missão.","",action="decline")
        # A fila de perguntas é finita: cada resposta consumida libera o próximo assunto.
        if pending_field:return npc,(*opts[:2],close,decline)
        if not opts:return None
        return npc,(*opts[:2],close)

    def select_dialogue_choice(self,index):
        result=self.dialogue_choice()
        if not result:return False
        from dataclasses import replace
        import narrative
        npc,options=result
        if not 0<=index<len(options):return False
        option=options[index]
        if option.action!="talk":
            self.dialogue_closed=True
            self.dialogue_declined=option.action=="decline"
            self.advance_dialogue()
            return True
        hero=self.dialogue_hero()
        scene=self.dialogue
        self.dialogue=replace(scene,lines=(*scene.lines,*self.dialogue_view.pages(Line(hero,option.label)),*self.dialogue_view.pages(Line(npc,option.reply))))
        self.dialogue_index+=1
        narrative.remember(self.campaign,self.dialogue_stage,dict(scene.cast).get(npc,npc),option.reply)
        if option.key:self.campaign.inventory.mark(self.dialogue_stage,option.key)
        if option.testimony>=0:
            self.campaign.inventory.mark(self.dialogue_stage,f"testimony:{dict(scene.cast).get(npc,npc)}:{option.testimony}")
        self.save_campaign()
        return True

    def next_dialogue(self):
        if self.dialogue_choice():self.select_dialogue_choice(0)
        else:self.advance_dialogue()

    def advance_dialogue(self):
        if self.state not in ("DIALOGUE", "FIELD_DIALOGUE", "SETTLEMENT_DIALOGUE") or self.dialogue is None:
            return
        self.sounds.play("select")
        import narrative
        line=self.dialogue.lines[self.dialogue_index]
        from compendium import observe_text
        observe_text(self.campaign,self.dialogue_stage,line.text,dict(self.dialogue.cast).get(line.speaker,line.speaker))
        original=getattr(self,"dialogue_original",self.dialogue)
        narrative.remember(self.campaign,self.dialogue_stage,dict(original.cast).get(line.speaker,line.speaker),original.id+":"+line.text)
        narrative.remember(self.campaign,self.dialogue_stage,dict(original.cast).get(line.speaker,line.speaker),line.text)
        if self.dialogue_index + 1 < len(self.dialogue.lines):
            self.dialogue_index += 1
            return
        scene = self.dialogue
        import narrative
        original=getattr(self,"dialogue_original",scene)
        self.campaign.inventory.mark(self.dialogue_stage,narrative.finished_event(original))
        for line in original.lines:
            narrative.remember(self.campaign,self.dialogue_stage,dict(original.cast).get(line.speaker,line.speaker),original.id+":"+line.text)
            narrative.remember(self.campaign,self.dialogue_stage,dict(original.cast).get(line.speaker,line.speaker),line.text)
        if self.state == "FIELD_DIALOGUE":
            stage = self.level["stage_id"]
            if scene.id.startswith("field:") and not getattr(self,"dialogue_declined",False):
                self.campaign.journal.accept(stage)
                self.check_quest()
        elif self.state == "SETTLEMENT_DIALOGUE":
            site=self.street.site
            if self.settlement_resident and not self.street.inside:self.campaign.inventory.mark(site.anchor,site.talk_event(self.settlement_resident))
            if scene.id.startswith(("arc:","recruit_","lead:","group:","house:")):
                import narrative
                notice=narrative.finish(self.campaign,site,scene)
            elif scene.id.startswith("bonus:"):
                e=expeditions.BY_ID[scene.id.split(":")[1]]
                expeditions.reveal(self.campaign,e)
                notice="Expedição assinalada no mapa • J"
            elif not scene.id.startswith("side:"):
                learn(self.campaign,site,self.settlement_resident,CHAR_ORDER[self.selected_char_idx])
                from personal_quests import BY_ID
                owner=BY_ID.get(scene.id.split(":")[1]) if scene.id.startswith("personal:") else None
                notice=finish_personal(self.campaign,site,self.settlement_resident,owner.hero if owner else CHAR_ORDER[self.selected_char_idx],scene)
            else:
                notice=field_quests.finish(self.campaign,site,self.settlement_resident,CHAR_ORDER[self.selected_char_idx],scene)
            if notice:self.save_notice=notice;self.save_notice_timer=5
            self.settlement_resident=None
        else:
            if not scene.id.startswith("group:"):
                self.campaign.story.finish(scene)
                self.campaign.progress.catch_up(self.campaign.story.party)
        if scene.id == "finale" and self.campaign.finished:self.open_epilogue()
        else:self.state=self.dialogue_return
        self.dialogue = None
        self.dialogue_original=None
        self.dialogue_closed=False
        self.dialogue_declined=False
        self.dialogue_return = None
        self.dialogue_index = 0
        self.save_campaign()

    def new_campaign(self):
        self.bonus_id=None
        controls=getattr(self.campaign,"control_scheme","modern")
        self.campaign = Campaign()
        self.campaign.control_scheme=controls
        self.total_score = 0
        self.stage_idx = self.selected_char_idx = 0
        self.checkpoint_snapshot = None
        self.room_return = None
        self.site_focus = self.street = self.settlement_resident = None
        self.level=self.player=None
        self.load_notice=""
        self.open_dialogue(None, "MAP")
        self.save_campaign(explicit=True,replace=True)

    def award_xp(self, event, amount, x=None, y=None):
        p = self.player
        result = self.campaign.progress.award(p.char_id, self.level["stage_id"], event, amount)
        if not result.amount:
            return result
        self.attempt_xp += result.amount
        if event!="clear":self.party_session.contributors.add(p.char_id)
        self.floating_texts.append(FloatingText(
            p.rect.centerx if x is None else x, p.rect.top - 40 if y is None else y,
            f"+{result.amount} XP", (145, 220, 214), 1.15))
        if result.new_level > result.old_level:
            p.apply_level(result.new_level)
            self.level_up_timer = 2.8
            self.sounds.play("level_up")
            self.spawn_burst(p.rect.centerx, p.rect.centery, GOLD, 28)
        return result

    def open_journal(self):
        self.journal_discoveries = False
        self.journal_return = self.state
        self.journal_focus = self.level["stage_id"] if self.state=="PLAY" or (self.state=="DOCUMENT" and getattr(self,"document_return","PLAY")=="PLAY") else self.street.site.anchor if self.state=="SETTLEMENT" or (self.state=="DOCUMENT" and getattr(self,"document_return","PLAY")=="SETTLEMENT") else self.campaign.nodes[self.campaign.focus].stage_id
        if self.journal_focus not in QUESTS:
            self.journal_focus = next(iter(QUESTS))
        self.journal_view.reset(self.journal_focus)
        self.state = "JOURNAL"
        self.sounds.set_rain_volume(0.0)

    def nearby_npc(self):
        npc = self.level.get("npc")
        return npc if npc and self.player.rect.inflate(132,54).colliderect(npc["rect"]) else None

    def nearby_exploration(self):
        p = self.player
        if p.attachment is not None:
            return p.attachment
        for obj in (*self.level.get("gear_caches",()), *(d for d in self.level.get("secret_doors",()) if d.secret.known(self.campaign)), *self.level.get("cavern_exits",()), *self.level.get("cavern_links",()), *self.level.get("springs",()), *self.level["portals"], *(h for h in self.level.get("hatches",()) if h.revealed(self.campaign,self.level["stage_id"])), *self.level.get("chests", ()), *self.level["ladders"], *self.level["vines"], *self.level.get("sky_vines",())):
            if obj.nearby(p):
                return obj
        return None

    def interact_exploration(self):
        p = self.player
        if p.hp <= 0:
            return False
        if p.attachment is not None:
            return release(p)
        stage=self.level["stage_id"];journal=self.campaign.journal
        for action in self.level.get("quest_actions",()):
            if stage not in journal.accepted or not action.nearby(p):continue
            if action.event=="action:contact" and "action:activate" not in journal.facts[stage]:
                self.quest_notice="Primeiro, ative o mecanismo indicado no Jornal";self.quest_notice_timer=4;return True
            if action.event not in journal.facts[stage]:
                if action.event=="action:activate":
                    if stage==11 and any(getattr(e,"quest_wolf",False) for e in self.level["enemies"]):
                        self.quest_notice="Afaste os lobos que guardam a catacumba";self.quest_notice_timer=4;return True
                    if stage==8:p.hp=min(p.max_hp,p.hp+20)
                    p.stamina=min(p.max_stamina,p.stamina+25)
                    self.spawn_burst(action.x,action.feet-36,GOLD,12)
                self.observe_quest(action.event)
                self.save_campaign()
            self.quest_notice=action.label.capitalize()+" • objetivo confirmado";self.quest_notice_timer=3
            return True
        contact=caverns.nearby_contact(self.level,p)
        if contact:
            message,reward=caverns.interact_contact(self.level,self.campaign,p)
            if reward:
                self.collect_resource(contact.event+":reward","coin",reward,p.rect.centerx,p.rect.top-35)
                self.award_xp(contact.event+":xp",45)
            self.quest_notice=message;self.quest_notice_timer=5
            self.save_campaign()
            return True
        result=field_quests.resolve(self.campaign,self.level,p)
        if result:
            self.quest_notice=result;self.quest_notice_timer=5
            self.save_campaign()
            return True
        obj = self.nearby_exploration()
        if isinstance(obj,hero_gear.GearCache):
            gear=obj.gear;inv=self.campaign.inventory
            if inv.claimed(gear.stage,gear.event):
                self.quest_notice="Equipamento já recolhido";self.quest_notice_timer=2
                return True
            if gear.hero not in self.campaign.story.party:
                self.quest_notice="Equipamento de um futuro companheiro";self.quest_notice_timer=4
                return True
            inv.mark(gear.stage,gear.event)
            # Novo achado equipado, sem remover a opção anterior do inventário.
            for slot in ("primary","secondary"):
                if any(k==slot+"_style" for k,_ in gear.profile):hero_gear.select(inv,gear.hero,slot,gear.id)
            if p.char_id==gear.hero:p.refresh_equipment(inv.stat_bonuses(p.char_id),inv.loadout(p.char_id))
            self.quest_notice=CHARACTERS[gear.hero]["name"]+" • "+gear.name+(" equipado!" if hero_gear.enabled(inv,gear.hero,gear) else " adquirido • I");self.quest_notice_timer=5
            self.award_xp(gear.event,30);self.save_campaign();self.sounds.play("checkpoint")
            return True
        if isinstance(obj,underworld.CaveLink):
            if not obj.nearby(p) or self.room_return is not None:return False
            test=pygame.Rect(0,0,p.rect.width,p.STAND_H);test.midbottom=(obj.dest_x,obj.dest_y)
            if any(test.colliderect(r) for r in self.collision_platforms()):return False
            self.reset_passage_motion(obj.dest_x,obj.dest_y)
            self.cam_x=max(0,min(self.level["width"]-WIDTH,p.rect.centerx-WIDTH/3))
            self.cam_y=p.rect.bottom-550;self.camera_look_y=0
            self.quest_notice="Passagem subterrânea • outra galeria";self.quest_notice_timer=3
            self.sounds.play("select")
            return True
        if isinstance(obj,underworld.Spring):
            if obj.launch(p,self.collision_platforms()):
                self.sounds.play("jump")
                self.quest_notice="Impulso! A/D para alcançar a borda";self.quest_notice_timer=3
                return True
            return False
        if isinstance(obj, Chest):
            self.open_treasure(obj)
            return True
        if isinstance(obj, HiddenDoor) and not obj.secret.ready(self.campaign,p.char_id):
            self.quest_notice=obj.secret.hint(self.campaign,p.char_id)
            self.quest_notice_timer=3.5
            return True
        if isinstance(obj,caverns.CaveExit):
            if not obj.unlocked(self.campaign,self.level["stage_id"]):
                self.quest_notice="Passagem selada • procure sua chave nas galerias";self.quest_notice_timer=4
                return True
            return self.discover_exit(obj)
        if isinstance(obj, Portal):
            if obj.id.startswith("site:"):return self.discover_exit(obj)
            return self.exit_room() if obj.id == "exit" else self.enter_room(obj)
        return bool(obj and attach(p, obj, self.collision_platforms()))

    def open_treasure(self, chest):
        stage = self.level["stage_id"]
        inv = self.campaign.inventory
        if self.state != "PLAY" or self.player.hp<=0 or not chest.nearby(self.player):
            return False
        from crafting import SUPPLY_LIMIT,SUPPLY_SURPLUS
        actual_loot=[(SUPPLY_SURPLUS[k] if k in SUPPLY_LIMIT and inv.supplies[k]>=SUPPLY_LIMIT[k] else k,n) for k,n in chest.loot]
        ok, message = inv.open_chest(stage, chest)
        if ok:
            self.attempt_coins += sum(n for kind,n in chest.loot if kind=="coin")
            from crafting import CLASS_SECRETS
            unlocked=next((name for hero,skills in CLASS_SECRETS.items() for sid,secret,name in skills if sid==stage and chest.id=="chest:"+secret),None)
            if unlocked:self.player.refresh_equipment(inv.stat_bonuses(self.player.char_id),inv.loadout(self.player.char_id))
            self.award_xp(chest.id, 20)
            self.spawn_burst(chest.x, chest.feet-30, GOLD, 12)
            self.sounds.play("checkpoint")
            message = "Baú: " + " • ".join(f"{n} {RESOURCE_NAMES[kind]}" for kind,n in actual_loot)
            if any(kind in ("chart","lore","map") for kind,_ in chest.loot):
                message += " (J: pistas/mapas)"
            if unlocked:message="Técnica descoberta: "+unlocked+" • I: ficha do herói"
            if chest.id=="chest:depth":
                q=field_quests.discover_note(self.campaign,stage)
                if q:message="Missão oculta descoberta: "+q.title+" • J"
            if any(kind=="dispatch" for kind,_ in chest.loot):
                from field_documents import dispatch
                self.queue_document(dispatch(stage))
            if any(kind=="lore" for kind,_ in chest.loot):
                from field_documents import regional
                self.queue_document(regional(stage))
            if any(kind in ("map","chart") for kind,_ in chest.loot):
                from field_documents import Document,map_title
                for kind,_ in chest.loot:
                    if kind in ("map","chart"):
                        self.queue_document(Document("Croqui" if kind=="chart" else "Mapa",map_title(chest.id+":"+kind),
                            "O caminho termina num abrigo selado. A chave está guardada em uma galeria da região. Consulte J > Mapas." if kind=="chart" else
                            "Este traçado registra uma seção da região. Consulte J > Mapas para ver este achado e os demais mapas recuperados."))
            self.save_campaign()
        self.quest_notice = message
        self.quest_notice_timer = 4.5
        return ok

    def unlock_mechanism(self,door):
        if self.campaign.inventory.claimed(door.secret.stage,door.secret.mechanism):return
        self.campaign.inventory.mark(door.secret.stage,door.secret.mechanism)
        self.quest_notice="Selo aberto! R para entrar."
        self.quest_notice_timer=3.5
        self.spawn_burst(door.x,door.feet-38,GOLD,12)
        self.sounds.play("checkpoint")
        self.save_campaign()

    def reset_passage_motion(self, x, feet):
        p = self.player
        position(p, x, feet)
        p.attachment = None
        p.spring_exit_y = None
        p.vx = p.vy = p.knockback_vx = 0.0
        p.on_ground = True
        p.jumps_left = p.cfg["max_jumps"]
        p.attack_timer = p.attack_active = p.dash_timer = 0.0
        p.bow_elapsed=None
        p.blocking = False
        p._reset_combo()
        p.melee_hitbox = None
        p.state, p.state_t = "idle", 0.0
        self.projectiles.clear()
        self.particles.clear()
        self.floating_texts.clear()
        self.hitstop_timer = self.shake_timer = 0.0
        self.shake_mag = 0
        self.fade_alpha = 180.0

    def discover_exit(self,portal,confirmed=False):
        site=SITE_BY_ID.get(portal.id.removeprefix("site:"))
        if not site or not site.secret or (self.level.get("room_id")!="inner" and portal not in self.level.get("cavern_exits",())) or site.anchor!=self.level["stage_id"] or not portal.nearby(self.player):return False
        inv=self.campaign.inventory
        if not inv.claimed(site.anchor,"cavern:exit:key"):
            self.quest_notice="Saída alternativa trancada • encontre a chave distante";self.quest_notice_timer=4
            return True
        if not confirmed:
            self.pending_exit=portal;self.state="EXIT_CONFIRM";return True
        inv.mark(site.anchor,"cavern:alternate")
        inv.mark(site.anchor,f"site:{site.id}:discover")
        self.award_xp(f"site:{site.id}:discover",50)
        self.room_return=None
        self.checkpoint_snapshot=None
        self.campaign.focus=self.campaign.node_for_stage(site.anchor)
        # Revelação no mapa; o destino só é visitado quando o jogador escolher.
        self.site_focus=site.id
        self.street=None
        self.state="MAP"
        self.map_view.reveal_site=site.id
        self.sounds.set_rain_volume(0.)
        self.save_campaign()
        return True

    def enter_room(self, portal):
        if not portal.nearby(self.player) or (self.room_return is not None and portal.id!="inner"):
            return False
        if isinstance(portal,HiddenDoor) and not portal.secret.ready(self.campaign,self.player.char_id):return False
        stage = self.level["stage_id"]
        self.room_return = (self.level, portal, self.cam_x, self.cam_y,self.room_return)
        self.level = (build_secret_room if isinstance(portal,HiddenDoor) else build_room)(stage, portal, self.level["seed"], STAGE_INFO[self.stage_idx]["theme"])
        if isinstance(portal,HiddenDoor):install_token(self.level,self.campaign,portal.id,self.player.char_id)
        field_quests.install_actor(self.level,self.campaign)
        from ambient_story import install as install_story_props
        install_story_props(self.level)
        for item in self.level["pickups"]:
            item.collected = self.campaign.inventory.claimed(stage, item.xp_key)
        sx, sy = self.level["spawn"]
        self.reset_passage_motion(sx+20, sy+self.player.STAND_H)
        self.cam_x = self.cam_y = 0.0
        self.camera_look_y = 0.0
        self.sounds.set_rain_volume(0.0)
        event = f"secret:{portal.id}:discovery"
        if self.collect_resource(event, "coin", 5, self.player.rect.centerx, self.player.rect.top-30):
            self.award_xp(event, 25)
            self.play_motif("discovery")
        self.quest_notice = portal.name
        self.quest_notice_timer = 3.0
        self.sounds.play("select")
        self.save_campaign()
        return True

    def exit_room(self):
        if self.room_return is None:
            return False
        self.level, portal, self.cam_x, self.cam_y, self.room_return = self.room_return
        self.camera_look_y = 0.0
        self.reset_passage_motion(portal.x, portal.feet)
        self.sounds.play("select")
        self.save_campaign()
        return True

    def inspect_landmark(self):
        from ambient_story import nearby_inspection
        from compendium import INSPECTIONS,mark
        from field_documents import Document
        obj=nearby_inspection(self.level,self.player)
        if not obj:return False
        sid=self.level["stage_id"]
        if obj.kind=="house_book":
            from culture import culture
            title="Caderno • "+self.level["room_name"];body=culture(sid)[1]+"\n\n"+culture(sid)[5]
        elif obj.kind=="culture":
            from culture import culture
            title="Costume local";body=culture(sid)[5]
        else:title,body=INSPECTIONS[obj.kind]
        mark(self.campaign,sid,"inspect:"+obj.kind)
        self.queue_document(Document("Inspeção",title,body))
        return True

    def read_sign(self):
        if self.state!="PLAY":return False
        from ambient_story import nearby_sign
        mark=nearby_sign(self.level,self.player)
        if mark is None:return False
        self.quest_notice="Placa • "+mark.label
        self.quest_notice_timer=4.5
        self.sounds.play("select")
        return True

    def interact_devotion(self):
        from ambient_story import nearby_devotion
        from devotion import interact
        mark=nearby_devotion(self.level,self.player)
        if not mark or self.state!="PLAY":return False
        sid=self.level["stage_id"]
        paired=all(any(m.kind==k for m in self.level.get("landmarks",())) for k in ("temple","altar"))
        doc,completed=interact(self.campaign.inventory,sid,mark.kind,paired)
        if completed:
            self.collect_resource("devotion:reward","coin",25,mark.x,mark.feet-70)
            self.award_xp("devotion:reward",50)
        self.queue_document(doc)
        return True

    def talk_to_civil(self):
        from ambient_story import nearby_civil
        from culture import culture
        mark=nearby_civil(self.level,self.player)
        if not mark:return False
        stage=self.level["stage_id"];hero=self.player.char_id
        lines=(Line(mark.label,culture(stage)[2]),Line(hero,"Obrigado por compartilhar isso comigo. Vou recordar o que ouvi."))
        self.init_dialogue(Scene(f"civil:{stage}:{mark.label}",npc_cast.name(npc_cast.civil(stage,mark.label)),STAGE_INFO[self.stage_idx]["name"],lines),"PLAY","FIELD_DIALOGUE",stage)
        return True

    def talk_to_npc(self):
        if self.state != "PLAY" or self.player.hp<=0 or not self.nearby_npc():
            return False
        stage = self.level["stage_id"]
        q = QUESTS[stage]
        journal = self.campaign.journal
        state = journal.status(stage)
        from human_dialogue import field_lines
        lines=field_lines(q,self.player.char_id,state,self.level)
        self.init_dialogue(Scene(f"field:{stage}",q.title,STAGE_INFO[self.stage_idx]["name"],lines),"PLAY","FIELD_DIALOGUE",stage)
        self.sounds.set_rain_volume(0.0)
        return True

    def check_quest(self):
        stage = self.level["stage_id"]
        if self.campaign.journal.finish(stage):
            q = QUESTS[stage]
            p = self.player
            self.collect_resource(f"quest:{stage}","coin",q.coins,p.rect.centerx,p.rect.top-62)
            self.award_xp(f"quest:{stage}",q.xp)
            self.floating_texts.append(FloatingText(p.rect.centerx,p.rect.top-84,"Missão concluída!",GOLD,2.2))
            self.sounds.play("checkpoint")
            self.quest_notice = f"Missão concluída: {q.title}"
            self.quest_notice_timer = 3.5

    def observe_quest(self,event):
        if self.level.get("bonus_id"):return
        if self.campaign.journal.observe(self.level["stage_id"],event):
            self.check_quest()

    def queue_document(self,doc):
        if not hasattr(self,"document_queue"):self.document_queue=[]
        from compendium import observe_text
        sid=self.street.site.anchor if self.street and (self.state=="SETTLEMENT" or getattr(self,"document_return","")=="SETTLEMENT") else self.level["stage_id"]
        observe_text(self.campaign,sid,doc.title+" "+doc.text)
        self.document_queue.append(doc)
        if self.state in ("PLAY","SETTLEMENT"):
            self.document_return=self.state
            self.state="DOCUMENT";self.sounds.set_rain_volume(0.0)
        self.save_campaign()

    def close_document(self):
        if self.document_queue:self.document_queue.pop(0)
        if not self.document_queue:self.state=getattr(self,"document_return","PLAY")

    def collect_resource(self, event, kind, amount, x, y):
        inv=self.campaign.inventory
        from crafting import SUPPLY_LIMIT,SUPPLY_SURPLUS
        # Mantém recompensas narrativas; provisões avulsas em excesso viram materiais.
        if event and kind in SUPPLY_LIMIT and inv.supplies[kind]>=SUPPLY_LIMIT[kind]:
            kind=SUPPLY_SURPLUS[kind]
        gained = inv.collect(self.level["stage_id"], event, kind, amount)
        if gained:
            if kind == "coin":
                self.attempt_coins += gained
            name = RESOURCE_NAMES[kind]
            if event.startswith("document:"):
                from field_documents import documents
                doc=documents(self.level["stage_id"]).get(event)
                if doc:
                    name=doc.kind+" • J";self.quest_notice=doc.title+" • J: ler documento";self.quest_notice_timer=4
                    self.queue_document(doc)
            elif kind=="dispatch":
                from field_documents import dispatch
                self.queue_document(dispatch(self.level["stage_id"]))
            elif kind in ("chart","map"):
                from field_documents import Document,map_title
                self.queue_document(Document("Croqui" if kind=="chart" else "Mapa",map_title(event if event.endswith(":"+kind) else event+":"+kind),
                    "Traçado registrado no Diário. Consulte J > Mapas para folhear os achados da região."))
            if kind=="key":
                from journal_entries import key_name
                name=key_name(event)
            self.floating_texts.append(FloatingText(x,y,f"+{gained} {name}",GOLD,1.25))
        return gained

    def use_supply(self, kind):
        if self.state != "PLAY" or self.player.hp <= 0:
            return False
        p = self.player
        if p.supply_cd[kind]>0:
            p._notice(f"Recarga: {p.supply_cd[kind]:.1f}s restantes");return False
        attr = CONSUMABLES[kind][0]
        amount = self.campaign.inventory.use(kind, getattr(p,attr),getattr(p,"max_"+attr))
        if amount:
            setattr(p,attr,getattr(p,attr)+amount)
            p.supply_cd[kind]=7. if kind=="bandage" else 5.
            if kind=="tonic":p.tonic_boost=5.;p.stamina_delay=0.
            self.save_campaign()
            self.sounds.play("pickup")
            self.spawn_burst(p.rect.centerx,p.rect.centery,GREEN if attr=="hp" else TEAL,12)
            self.floating_texts.append(FloatingText(p.rect.centerx,p.rect.top-30,
                f"+{round(amount)} {'HP' if attr=='hp' else 'stamina'}",GREEN if attr=="hp" else TEAL))
        else:
            p._notice("Sem provisão ou recurso já cheio")
        return bool(amount)

    def map_targets(self):
        targets={key:node.position for key,node in self.campaign.nodes.items() if self.campaign.available(key)}
        targets.update({site.id:project(site.position) for site in visible_sites(self.campaign)
                        if site.available(self.campaign) and any(n.stage_id==site.anchor for n in self.campaign.nodes.values())})
        return targets

    def select_map_target(self,key):
        if key in self.campaign.nodes and self.campaign.available(key):
            self.site_focus=None
            self.campaign.focus=key
        elif key in SITE_BY_ID and SITE_BY_ID[key].available(self.campaign):
            self.site_focus=key

    def cycle_map_target(self,step):
        keys=list(self.map_targets())
        focus=self.site_focus or self.campaign.focus
        self.select_map_target(keys[(keys.index(focus)+step)%len(keys)] if focus in keys else keys[0])

    def move_map_target(self,dx,dy):
        targets=self.map_targets()
        current=self.site_focus or self.campaign.focus
        x,y=targets.get(current,targets[self.campaign.start])
        candidates=[]
        for key,(px,py) in targets.items():
            ax,ay=px-x,py-y
            forward=ax*dx+ay*dy
            if forward>0:
                distance=math.hypot(ax,ay)
                candidates.append((distance/(forward/distance)**2,key))
        if candidates:self.select_map_target(min(candidates)[1])

    def enter_settlement(self,key):
        site=SITE_BY_ID.get(key)
        if not site or not site.available(self.campaign):
            return False
        self.ensure_selected_hero()
        if site.bonus:
            self.stage_idx=next(i for i,s in enumerate(STAGE_INFO) if s["id"]==site.anchor)
            self.start_stage(False,bonus=key);return True
        self.site_focus=key
        self.map_view.reveal_site=None
        self.street=Street(site)
        self.campaign.inventory.mark(site.anchor,f"site:{site.id}:visit")
        self.settlement_reward_notice=""
        if site.secret:
            inv=self.campaign.inventory
            if self.campaign.testing_all_places:inv.mark(site.anchor,f"site:{site.id}:discover")
            coins=90+site.anchor*4
            if inv.collect(site.anchor,f"site:{site.id}:reward:coin","coin",coins):
                inv.collect(site.anchor,f"site:{site.id}:reward:relic","relic",2)
                inv.collect(site.anchor,f"site:{site.id}:reward:artifact","artifact",1)
                self.settlement_reward_notice=f"Descoberta! {coins} moedas • 2 relíquias • artefato singular (J)"
        self.sounds.set_rain_volume(0.0)
        self.sounds.play("select")
        self.state="SETTLEMENT"
        self.save_campaign()
        return True

    def leave_settlement(self):
        self.street=None
        self.settlement_resident=None
        self.dialogue=None
        self.dialogue_return=None
        self.state="MAP"
        self.save_campaign()

    def interact_settlement(self):
        if self.state!="SETTLEMENT" or self.street is None:return False
        if self.street.inside and self.street.x<=225:
            return self.street.toggle_house()
        if not self.street.inside and self.street.door() is not None and not self.street.nearby():
            return self.street.toggle_house()
        if self.street.near_book():
            from house_culture import details
            from field_documents import Document
            site=self.street.site
            _,_,book,body=details(site,self.street.house_x)
            self.settlement_resident=None
            self.campaign.inventory.mark(site.anchor,f"house:{site.id}:{self.street.house_x}:ledger")
            self.queue_document(Document("Caderno",book,body))
            return True
        resident=self.street.nearby()
        if resident is None:
            if self.street.x<145:self.leave_settlement();return True
            return False
        site=self.street.site
        if resident.key==site.merchant and not getattr(self.street,"inside",False):
            self.open_shop(site)
            self.campaign.inventory.mark(site.anchor,site.talk_event(resident))
            self.save_campaign()
        else:
            self.settlement_resident=resident
            hero=CHAR_ORDER[self.selected_char_idx]
            from personal_quests import contact
            owner=next((h for h in self.campaign.story.party if contact(self.campaign,site,resident,h)),hero)
            if getattr(self.street,"inside",False):
                import narrative
                recruit=npc_cast.recruit_at(self.campaign,site.id,self.street.house_x)
                self.dialogue=narrative.recruit_scene(self.campaign,site,hero) if recruit else None
                if self.dialogue:self.settlement_resident=None
                else:self.dialogue=narrative.arc_scene(self.campaign,site,hero,resident.key)
                if self.dialogue is None:
                    from house_culture import scene
                    self.dialogue=scene(site,self.street.house_x,hero)
            else:
                self.dialogue=personal_dialogue(self.campaign,site,resident,owner,site.scene(self.campaign,resident,owner))
            self.init_dialogue(self.dialogue,"SETTLEMENT","SETTLEMENT_DIALOGUE",site.anchor)
        self.sounds.play("select")
        return True

    def talk_merchant(self):
        if self.state!="SETTLEMENT":return False
        resident=self.street.nearby()
        if not resident or resident.key!=self.street.site.merchant:return False
        self.settlement_resident=resident
        self.dialogue=self.street.site.scene(self.campaign,resident,CHAR_ORDER[self.selected_char_idx])
        self.init_dialogue(self.dialogue,"SETTLEMENT","SETTLEMENT_DIALOGUE",self.street.site.anchor)
        return True

    def group_dialogue(self):
        import narrative
        if self.state=="SETTLEMENT":
            hero=CHAR_ORDER[self.selected_char_idx];stage=self.street.site.anchor
            scene=narrative.group_scene(self.campaign,hero,stage)
            if not scene:
                self.save_notice="Ainda não há companheiros no grupo.";self.save_notice_timer=4
                return False
            self.settlement_resident=None
            self.init_dialogue(scene,"SETTLEMENT","SETTLEMENT_DIALOGUE",stage)
        elif self.state=="CAMP":
            scene=narrative.group_scene(self.campaign,self.player.char_id,self.level["stage_id"])
            if not scene:return False
            self.open_dialogue(scene,"CAMP")
        else:return False
        return True

    def interact_expedition(self):
        if self.state!="SETTLEMENT" or self.street is None:return False
        resident=self.street.nearby()
        if resident is None:return False
        e=expeditions.contact(self.campaign,self.street.site,resident)
        if e is None:return False
        if e.completed(self.campaign):
            self.expedition_choice=e.id;self.state="EXPEDITION_CHOICE";return True
        self.dialogue=expeditions.dialogue(self.campaign,e,CHAR_ORDER[self.selected_char_idx])
        self.settlement_resident=resident
        self.init_dialogue(self.dialogue,"SETTLEMENT","SETTLEMENT_DIALOGUE",self.street.site.anchor)
        return True

    def interact_community(self):
        if self.state!="SETTLEMENT" or self.street is None:return False
        resident=self.street.nearby()
        if resident is None:return False
        scene=field_quests.dialogue(self.campaign,self.street.site,resident,CHAR_ORDER[self.selected_char_idx])
        if scene is None:return False
        self.settlement_resident=resident
        self.init_dialogue(scene,"SETTLEMENT","SETTLEMENT_DIALOGUE",self.street.site.anchor);self.sounds.play("select")
        return True

    def open_shop(self, site=None):
        if site is None:
            focus=self.campaign.nodes[self.campaign.focus].stage_id
            if self.state=="SELECT":focus=STAGE_INFO[self.stage_idx]["id"]
            chosen=SITE_BY_ID.get(self.site_focus)
            if chosen and chosen.available(self.campaign):focus=chosen.anchor
            site=chosen if chosen and chosen.market and chosen.available(self.campaign) else nearest_market(self.campaign,focus)
        if site is None or not site.market or not site.available(self.campaign):
            return False
        self.shop_return = self.state
        self.shop_focus = 0
        self.shop_message = ""
        self.shop_confirm=None
        self.inventory_view.set_market(site)
        self.ensure_selected_hero()
        self.refresh_shop()
        self.inventory_view.greeting=site.scene(self.campaign,site.residents[0],CHAR_ORDER[self.selected_char_idx]).lines[0].text
        self.state = "SHOP"
        return True

    def refresh_shop(self):
        self.shop_focus=self.inventory_view.refresh(self.campaign,CHAR_ORDER[self.selected_char_idx],self.shop_focus)

    def shop_move(self,step):
        self.refresh_shop()
        self.shop_focus=(self.shop_focus+step)%len(self.inventory_view.rows)
        self.shop_confirm=None
        self.inventory_view.layout(self.shop_focus)

    def shop_hero(self,step):
        self.cycle_hero(step)
        self.shop_focus=0
        self.shop_confirm=None
        self.shop_message=""
        self.refresh_shop()

    def shop_action(self):
        self.refresh_shop()
        kind=self.inventory_view.rows[self.shop_focus]
        inv=self.campaign.inventory
        site=self.inventory_view.site
        if site is None or not site.available(self.campaign):return
        hero=CHAR_ORDER[self.selected_char_idx]
        party=self.campaign.story.party
        if kind.startswith("gear:"):
            key=kind[5:]
            status=inv.gear_sale_status(hero,key)
            if status not in ("Guardado","Equipado"):
                self.shop_confirm=None;self.shop_message="Equipamento indisponível.";return
            if self.shop_confirm!=(hero,key):
                self.shop_confirm=(hero,key)
                self.shop_message=("Em uso: vender remove seus bônus! " if status=="Equipado" else "Vender peça guardada? ")+"ENTER ou clique novamente para confirmar."
                return
            ok,self.shop_message=inv.sell_equipment(hero,key,party,release=True)
        elif kind.startswith("buyback:"):
            ok,self.shop_message=inv.buyback(hero,kind[8:],party)
        else:
            price=expeditions.price(self.campaign,site,kind,site.market.price(kind))
            if price is None:return
            if kind=="trade":ok,self.shop_message=inv.trade_scroll(price)
            elif kind.startswith("sell:"):ok,self.shop_message=inv.sell_good(kind[5:],price)
            else:ok,self.shop_message=inv.buy(kind,hero,party,price)
        self.shop_confirm=None
        if ok:
            if getattr(self,"player",None) and self.player.char_id==hero:
                self.player.refresh_equipment(inv.stat_bonuses(hero),inv.loadout(hero))
            self.sounds.play("pickup")
            self.save_campaign()
            self.refresh_shop()

    def capture_checkpoint(self):
        """Retrato consistente: cenário, itens, inimigos e pontuação."""
        self.checkpoint_snapshot = {
            "level": deepcopy(self.level),
            "pos": self.respawn_pos,
            "score": self.player.score,
            "scrolls": self.player.scrolls,
            "hero": self.player.char_id,
            "party_session": deepcopy(self.party_session),
            "training_kills": deepcopy(getattr(self,"training_kills",{})),
            "training_full":getattr(self,"training_full",False),
        }

    def activate_checkpoint(self):
        if self.room_return is not None or self.level["checkpoint_active"] or self.player.hp<=0:
            return False
        cp=self.level["checkpoint"]
        self.level["checkpoint_active"]=True
        self.respawn_pos=(cp.x,cp.bottom-self.player.STAND_H)
        self.capture_checkpoint()
        self.save_campaign()
        self.sounds.play("checkpoint")
        self.floating_texts.append(FloatingText(cp.centerx,cp.top-12,"ACAMPAMENTO!",GOLD,1.3))
        self.spawn_burst(cp.centerx,cp.centery,GOLD,14)
        return True

    def open_camp(self):
        if self.state!="PLAY" or self.room_return is not None or not in_camp(self.level,self.player):
            return False
        self.activate_checkpoint()
        self.camp_focus=self.player.char_id
        self.camp_lines=()
        self.player.safe_camp=True
        self.player.attack_buffered=False
        self.state="CAMP"
        self.sounds.set_rain_volume(0.)
        self.sounds.play("select")
        return True

    def cycle_camp(self,step):
        heroes=self.campaign.story.party
        self.camp_focus=heroes[(heroes.index(self.camp_focus)+step)%len(heroes)]
        self.camp_lines=()
        self.sounds.play("select")

    def talk_camp(self):
        if self.state!="CAMP" or self.camp_focus==self.player.char_id:return False
        h=self.camp_focus
        if h not in self.campaign.story.party:return False
        stage=self.level["stage_id"]
        event=f"camp:talk:{self.player.char_id}:{h}"
        if self.campaign.inventory.claimed(stage,event):
            import narrative
            scene=narrative.group_scene(self.campaign,self.player.char_id,stage,h)
            self.open_dialogue(scene,"CAMP")
            return True
        self.camp_lines=camp_conversation(self.player.char_id,h,stage)
        self.campaign.inventory.mark(stage,event)
        self.save_campaign()
        return True

    def swap_camp(self,hero):
        old=self.player
        if (self.state!="CAMP" or not in_camp(self.level,old) or self.room_return is not None
                or hero==old.char_id or hero not in self.campaign.story.party):return False
        self.party_session.remember(old)
        new=Player(hero,old.rect.x,camp_zone(self.level).bottom-old.STAND_H,self.campaign.progress.level(hero),
                   self.campaign.inventory.stat_bonuses(hero),self.campaign.inventory.loadout(hero))
        self.party_session.restore(new)
        new.control_scheme=getattr(self.campaign,"control_scheme","modern")
        new.score,new.scrolls=old.score,old.scrolls
        new.facing=old.facing
        new.on_ground=True
        new.safe_camp=True
        self.player=new
        self.selected_char_idx=CHAR_ORDER.index(hero)
        self.portrait=make_portrait(hero,52)
        self.camp_focus=hero
        self.camp_lines=(f"{new.cfg['name']} assume a viagem. {old.cfg['name']} fica na reserva.",)
        # A troca não cria outro checkpoint nem reintroduz inimigos/itens.
        self.party_session.effects.clear()
        if self.checkpoint_snapshot is not None:
            self.checkpoint_snapshot["hero"]=hero
            state=self.checkpoint_snapshot["party_session"]
            state.vitals=deepcopy(self.party_session.vitals)
            state.cooldowns=dict(self.party_session.cooldowns)
            state.shared_cd=self.party_session.shared_cd
        self.sounds.play("select")
        self.save_campaign()
        return True

    def close_camp(self):
        self.sounds.play("select")
        self.state="PLAY"
        self.camp_lines=()
        self.camp_focus=None

    def support_slots(self):
        return self.party_session.slots(self.campaign.story.party,self.player.char_id)

    def call_support(self,slot):
        p=self.player
        if self.state!="PLAY" or self.room_return is not None or not p or p.hp<=0:return False
        slots=self.support_slots()
        if not 0<=slot<len(slots):return False
        hero=slots[slot]
        spec=SUPPORT[hero]
        if in_camp(self.level,p) or p.attachment is not None or p.dash_timer>0:
            p._notice("Apoio indisponível durante travessia ou acampamento")
            return False
        if self.party_session.remaining(hero)>0:
            p._notice("Companheiro se recuperando")
            return False
        from party import support_position
        spot=support_position(p,self.collision_platforms())
        if spot is None:
            p._notice("Sem espaço seguro à frente para o apoio");return False
        if not self.party_session.activate(hero,p,spot):return False
        x,feet=spot
        if hero=="forty":
            p.assist_guard=4.
            p.assist_guard_used=False
            self.sounds.play("heavy")
        else:
            stats=self.campaign.inventory.stats(hero,self.campaign.progress.stats(hero))
            dmg=max(8,round(stats["attack_dmg"]*(.80 if hero=="happidoh" else .86)))
            # A origem coincide com o companheiro, não com a arma do líder.
            melee=hero in ("happidoh","neria")
            speed=10 if melee else 18 if hero=="liana" else 12
            life=.19 if hero=="happidoh" else .25 if hero=="neria" else .95 if hero=="liana" else .55
            radius=12 if hero=="neria" else 9 if melee else 5 if hero=="liana" else 6
            origin=x-p.facing*8
            pr=Projectile(origin,feet-(23 if p.crouching else 38),p.facing*speed,0,dmg,True,spec.color,life,radius)
            pr.support_hero=hero
            if hero=="liana":pr.visual_style="arrow"
            self.projectiles.append(pr)
            self.sounds.play("attack" if melee else "dart")
        p._notice(f"{CHARACTERS[hero]['name']}: {spec.name}")
        return True

    def credit_support(self,hero):
        if hero==self.player.char_id or hero not in self.campaign.story.party:return
        self.party_session.supported.add(hero)
        result=self.campaign.progress.award(hero,self.level["stage_id"],"support:use",SUPPORT_XP)
        if result.amount:
            self.attempt_xp+=result.amount
            self.floating_texts.append(FloatingText(self.player.rect.centerx,self.player.rect.top-60,
                f"{CHARACTERS[hero]['name']} +{result.amount} XP",SUPPORT[hero].color,1.3))

    def credit_cooperation(self):
        active=self.player.char_id
        self.party_session.contributors.add(active)
        others=self.party_session.contributors-{active}
        for hero in others:
            if hero in self.campaign.story.party:
                xp=self.campaign.progress.award(hero,self.level["stage_id"],"support:participation",PARTICIPATION_XP)
                self.attempt_xp+=xp.amount
        if others and self.party_session.supported:
            self.collect_resource("support:cooperation","coin",COOP_COINS,self.player.rect.centerx,self.player.rect.top-65)

    def collision_platforms(self):
        return solid_rects(self.level["platforms"], self.level["moving_plats"],
                           self.level["crumble_plats"])

    def trigger_hitfeel(self, hitstop=0.04, shake=0.14, mag=5):
        self.hitstop_timer = max(self.hitstop_timer, hitstop)
        self.shake_timer = max(self.shake_timer, shake)
        self.shake_mag = max(self.shake_mag, mag)

    def spawn_burst(self, x, y, color, count=10):
        for _ in range(max(1,count//2) if self.low_effects else count):
            self.particles.append(Particle(
                x, y, random.uniform(-3.5, 3.5), random.uniform(-4.5, 1.0), color, 0.4, 4
            ))

    def spawn_dust(self, x, y, count=4):
        for _ in range(max(1,count//2) if self.low_effects else count):
            self.particles.append(Particle(
                x + random.uniform(-10, 10), y,
                random.uniform(-1.6, 1.6), random.uniform(-1.8, -0.4),
                (176, 162, 134), 0.35, 3, gravity=0.05
            ))

    def handle_events(self):
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                if self.state not in ("TITLE","CONFIRM_NEW") or self.has_saved:self.save_campaign()
                pygame.quit()
                sys.exit()
            if self.state=="TEST_CONSOLE":
                if ev.type==pygame.KEYDOWN:
                    if ev.key==pygame.K_ESCAPE or (ev.key==pygame.K_t and ev.mod & pygame.KMOD_CTRL and ev.mod & pygame.KMOD_ALT):
                        self.state="MAP"
                        pygame.key.stop_text_input()
                    elif ev.key in (pygame.K_RETURN,pygame.K_KP_ENTER):
                        if self.test_console.submit(self.campaign):self.save_campaign()
                    elif ev.key==pygame.K_BACKSPACE:self.test_console.backspace()
                elif ev.type==pygame.TEXTINPUT:self.test_console.insert(ev.text)
                continue
            if self.state=="EPILOGUE":
                if ev.type==pygame.KEYDOWN:
                    if ev.key in (pygame.K_RETURN,pygame.K_KP_ENTER,pygame.K_SPACE,pygame.K_RIGHT):self.advance_epilogue()
                    elif ev.key==pygame.K_LEFT:self.epilogue_view.back()
                    elif ev.key==pygame.K_ESCAPE:self.state="SUMMARY"
                    elif ev.key==pygame.K_m:self.sounds.toggle_mute();self.save_campaign()
                elif ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
                    if self.epilogue_view.next_rect.collidepoint(ev.pos):self.advance_epilogue()
                    elif self.epilogue_view.back_rect.collidepoint(ev.pos):self.epilogue_view.back()
                continue
            if ev.type == pygame.KEYDOWN:
                if self.state=="MAP" and ev.key==pygame.K_t and ev.mod & pygame.KMOD_CTRL and ev.mod & pygame.KMOD_ALT:
                    self.test_console.reset()
                    self.state="TEST_CONSOLE"
                    pygame.key.start_text_input()
                    continue
                if ev.key == pygame.K_m:
                    self.sounds.toggle_mute()
                    if self.state!="CONFIRM_NEW":self.save_campaign()
                if ev.key == pygame.K_F3:
                    self.performance.toggle()
                    continue
                if ev.key == pygame.K_F2:
                    self.low_effects=not self.low_effects
                    if self.state!="CONFIRM_NEW":self.save_campaign()
                    self.save_notice="Gráficos econômicos • 30 FPS" if self.low_effects else "Gráficos completos • 60 FPS"
                    self.save_notice_timer=3
                    continue
                if ev.key == pygame.K_F5:
                    if self.state!="CONFIRM_NEW":self.save_campaign(explicit=True)
                    continue
                if self.state == "TITLE":
                    if ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.sounds.play("select")
                        self.continue_campaign()
                    elif ev.key == pygame.K_n and (self.has_saved or self.campaign.completed or self.campaign.story.seen or (self.save_store and self.save_store.blocked)):
                        if self.save_store:self.state="CONFIRM_NEW"
                        else:self.new_campaign()
                elif self.state=="CONFIRM_NEW":
                    if ev.key in (pygame.K_RETURN,pygame.K_s):
                        self.new_campaign()
                    elif ev.key in (pygame.K_ESCAPE,pygame.K_n):
                        self.state="TITLE"
                elif self.state=="REVISIT":
                    if ev.key in (pygame.K_1,pygame.K_RETURN,pygame.K_SPACE):
                        self.revisit_middle=False;self.state="SELECT"
                    elif ev.key==pygame.K_2:
                        self.revisit_middle=True;self.state="SELECT"
                    elif ev.key==pygame.K_ESCAPE:self.state="MAP"
                elif self.state == "MAP":
                    directions = {
                        pygame.K_LEFT: (-1,0), pygame.K_a: (-1,0),
                        pygame.K_RIGHT: (1,0), pygame.K_d: (1,0),
                        pygame.K_UP: (0,-1), pygame.K_w: (0,-1),
                        pygame.K_DOWN: (0,1), pygame.K_s: (0,1),
                    }
                    if ev.key in directions:
                        self.move_map_target(*directions[ev.key])
                        self.sounds.play("select")
                    elif ev.key == pygame.K_TAB:
                        self.cycle_map_target(-1 if ev.mod & pygame.KMOD_SHIFT else 1)
                    elif ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.enter_map_node()
                    elif ev.key == pygame.K_p:
                        self.state = "PARTY"
                    elif ev.key == pygame.K_i:
                        self.open_loadout()
                    elif ev.key == pygame.K_o:
                        self.open_shop()
                    elif ev.key == pygame.K_j:
                        self.open_journal()
                    elif ev.key == pygame.K_c:
                        self.state = "SUMMARY"
                    elif ev.key == pygame.K_ESCAPE:
                        self.save_campaign()
                        self.state = "TITLE"
                elif self.state == "SUMMARY":
                    if ev.key==pygame.K_v and self.campaign.finished:self.open_epilogue()
                    elif ev.key in (pygame.K_RETURN,pygame.K_ESCAPE,pygame.K_c,pygame.K_SPACE):
                        self.close_summary()
                elif self.state=="DOCUMENT":
                    if ev.key in (pygame.K_RETURN,pygame.K_KP_ENTER):self.close_document()
                elif self.state == "JOURNAL":
                    if ev.key==pygame.K_ESCAPE and self.journal_view.dropdown:self.journal_view.dropdown=None
                    elif ev.key in (pygame.K_ESCAPE,pygame.K_j):self.state=self.journal_return
                    else:
                        self.journal_view.handle_key(ev.key,self.campaign)
                        if ev.key==pygame.K_RETURN:self.save_campaign()
                elif self.state == "SHOP":
                    if ev.key in (pygame.K_ESCAPE, pygame.K_o):
                        self.shop_confirm=None
                        self.state=self.shop_return
                    elif ev.key==pygame.K_i:self.shop_confirm=None;self.open_loadout()
                    elif ev.key in (pygame.K_UP,pygame.K_w):self.shop_move(-1)
                    elif ev.key in (pygame.K_DOWN,pygame.K_s):self.shop_move(1)
                    elif ev.key in (pygame.K_LEFT,pygame.K_RIGHT,pygame.K_TAB):
                        self.refresh_shop()
                        direction=-1 if ev.key==pygame.K_LEFT else 1
                        if ev.key==pygame.K_TAB:direction=-1 if self.shop_focus>=len(self.inventory_view.buy_rows) else 1
                        self.shop_focus=self.inventory_view.switch_column(self.shop_focus,direction)
                        self.shop_confirm=None;self.inventory_view.layout(self.shop_focus)
                    elif ev.key==pygame.K_a:self.shop_hero(-1)
                    elif ev.key==pygame.K_d:self.shop_hero(1)
                    elif ev.key in (pygame.K_RETURN,pygame.K_SPACE):self.shop_action()
                elif self.state == "PARTY":
                    if ev.key in (pygame.K_LEFT,pygame.K_a):self.cycle_hero(-1);self.save_campaign()
                    elif ev.key in (pygame.K_RIGHT,pygame.K_d):self.cycle_hero(1);self.save_campaign()
                    elif ev.key == pygame.K_i:
                        self.open_loadout()
                    elif ev.key == pygame.K_o:
                        self.open_shop()
                    elif ev.key in (pygame.K_ESCAPE, pygame.K_p, pygame.K_RETURN):
                        self.state = "MAP"
                elif self.state == "SETTLEMENT":
                    if ev.key==pygame.K_r:self.interact_settlement()
                    elif ev.key==pygame.K_t:self.interact_community()
                    elif ev.key==pygame.K_g:self.group_dialogue()
                    elif ev.key==pygame.K_v:self.talk_merchant()
                    elif ev.key==pygame.K_h:self.street.toggle_house()
                    elif ev.key==pygame.K_ESCAPE and getattr(self.street,"inside",False):self.street.toggle_house()
                    elif ev.key==pygame.K_b:self.interact_expedition()
                    elif ev.key==pygame.K_TAB:self.cycle_hero(1);self.save_campaign()
                    elif ev.key==pygame.K_j:self.open_journal()
                    elif ev.key==pygame.K_i:self.open_loadout()
                    elif ev.key==pygame.K_o and self.street.site.market:self.open_shop(self.street.site)
                    elif ev.key==pygame.K_ESCAPE:self.leave_settlement()
                elif self.state in ("DIALOGUE","FIELD_DIALOGUE","SETTLEMENT_DIALOGUE"):
                    if ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.next_dialogue()
                    elif ev.key in (pygame.K_1,pygame.K_2,pygame.K_3,pygame.K_4):
                        self.select_dialogue_choice(ev.key-pygame.K_1)
                    elif ev.key==pygame.K_ESCAPE and self.state=="DIALOGUE" and self.dialogue_return=="CAMP":
                        self.state="CAMP";self.dialogue=None;self.dialogue_return=None;self.save_campaign()
                    elif self.state=="SETTLEMENT_DIALOGUE" and ev.key==pygame.K_ESCAPE:
                        self.state="SETTLEMENT"
                        self.dialogue=None
                        self.dialogue_return=None
                        self.settlement_resident=None
                        self.save_campaign()
                    elif self.state=="FIELD_DIALOGUE" and ev.key==pygame.K_ESCAPE:
                        self.state="PLAY"
                        self.dialogue=None
                        self.dialogue_return=None
                        self.dialogue_index=0
                        self.save_campaign()
                elif self.state == "SELECT":
                    if ev.key in (pygame.K_LEFT, pygame.K_a):
                        self.cycle_hero(-1)
                        self.sounds.play("select")
                    elif ev.key in (pygame.K_RIGHT, pygame.K_d):
                        self.cycle_hero(1)
                        self.sounds.play("select")
                    elif ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.sounds.play("select")
                        self.start_stage(False)
                    elif ev.key == pygame.K_i:
                        self.open_loadout()
                    elif ev.key == pygame.K_o:
                        self.open_shop()
                    elif ev.key == pygame.K_ESCAPE:
                        self.return_to_map()
                elif self.state == "CAMP":
                    if ev.key in (pygame.K_ESCAPE,pygame.K_r):self.close_camp()
                    elif ev.key in (pygame.K_LEFT,pygame.K_a):self.cycle_camp(-1)
                    elif ev.key in (pygame.K_RIGHT,pygame.K_d):self.cycle_camp(1)
                    elif ev.key in (pygame.K_RETURN,pygame.K_SPACE):self.swap_camp(self.camp_focus)
                    elif ev.key==pygame.K_t:self.talk_camp()
                    elif ev.key==pygame.K_g:self.group_dialogue()
                    elif ev.key==pygame.K_i:self.open_loadout()
                    elif ev.key==pygame.K_j:self.open_journal()
                elif self.state == "PLAY":
                    self.player.safe_camp=in_camp(self.level,self.player)
                    if ev.key in (pygame.K_UP, pygame.K_w, pygame.K_SPACE):
                        if ev.key != pygame.K_SPACE and self.player.attachment is None and contextual_attach(self.player,self.level,up=True,platforms=self.collision_platforms()):
                            continue
                        jump_direction=0
                        if ev.key==pygame.K_SPACE and isinstance(self.player.attachment,Ladder):
                            keys=pygame.key.get_pressed()
                            jump_direction=int(bool(keys[pygame.K_d] or keys[pygame.K_RIGHT]))-int(bool(keys[pygame.K_a] or keys[pygame.K_LEFT]))
                        if (ev.key == pygame.K_SPACE or not isinstance(self.player.attachment,Ladder)) and self.player.try_jump(self.sounds, self.collision_platforms(), direction=jump_direction):
                            self.spawn_dust(self.player.rect.centerx, self.player.rect.bottom - 2, 5)
                    elif ev.key == pygame.K_r:
                        if not self.open_camp() and not self.interact_exploration() and not self.talk_to_npc() and not self.talk_to_civil() and not self.interact_devotion():
                            if not self.inspect_landmark():self.read_sign()
                    elif ev.key == pygame.K_j:
                        self.open_journal()
                    elif ev.key == pygame.K_i:
                        self.open_loadout()
                    elif ev.key == pygame.K_1:
                        self.use_supply("bandage")
                    elif ev.key == pygame.K_2:
                        self.use_supply("tonic")
                    elif ev.key in (pygame.K_3,pygame.K_4,pygame.K_5,pygame.K_6,pygame.K_KP3,pygame.K_KP4):
                        self.call_support({pygame.K_3:0,pygame.K_4:1,pygame.K_5:2,pygame.K_6:3,pygame.K_KP3:0,pygame.K_KP4:1}[ev.key])
                    elif ev.key == pygame.K_f:
                        self.player.try_attack(self.projectiles, self.sounds)
                    elif ev.key == pygame.K_e:
                        if self.player.control_scheme=="modern":self.player.try_special(self.sounds)
                        else:self.player.try_secondary(self.projectiles,self.sounds)
                    elif ev.key == pygame.K_x:
                        if self.player.try_ultimate(self.projectiles,self.sounds):
                            self.spawn_burst(self.player.rect.centerx,self.player.rect.centery,GOLD,20)
                            self.trigger_hitfeel(.025,.13,5)
                    elif ev.key == pygame.K_q:
                        self.player.try_dodge(self.sounds)
                    elif ev.key == pygame.K_ESCAPE:
                        self.player.attack_buffered = False
                        self.pause_idx = 0
                        self.state = "PAUSE"
                        self.sounds.set_rain_volume(0.0)
                elif self.state == "EXPEDITION_CHOICE":
                    if ev.key==pygame.K_ESCAPE:self.state="SETTLEMENT"
                    elif ev.key in (pygame.K_1,pygame.K_2):
                        e=expeditions.BY_ID[self.expedition_choice]
                        choice="community" if ev.key==pygame.K_1 else "personal"
                        if expeditions.choose(self.campaign,e,choice):
                            self.settlement_reward_notice="Pacto firmado • desconto permanente e provisões" if choice=="community" else "Registro mantido • 180 moedas e 2 relíquias"
                            self.save_campaign()
                        self.state="SETTLEMENT"
                elif self.state == "BONUS_CLEAR":
                    if ev.key in (pygame.K_RETURN,pygame.K_SPACE,pygame.K_ESCAPE):self.return_to_map()
                elif self.state == "LOADOUT":
                    options=self.loadout_options()
                    if ev.key in (pygame.K_ESCAPE,pygame.K_i):self.state=self.loadout_return
                    elif ev.key==pygame.K_j:
                        self.open_journal();self.journal_view.category=5
                    elif ev.key==pygame.K_k:self.open_forge()
                    elif ev.key==pygame.K_TAB:self.loadout_chest=not self.loadout_chest;self.loadout_skills=False;self.loadout_reserve=False;self.loadout_idx=0
                    elif ev.key==pygame.K_t:self.loadout_skills=not self.loadout_skills;self.loadout_chest=False;self.loadout_reserve=False;self.loadout_idx=0
                    elif ev.key==pygame.K_r:self.loadout_reserve=not self.loadout_reserve;self.loadout_chest=False;self.loadout_skills=False;self.loadout_idx=0
                    elif ev.key in (pygame.K_UP,pygame.K_w) and not self.loadout_chest and not self.loadout_skills and options:self.loadout_idx=(self.loadout_idx-1)%len(options)
                    elif ev.key in (pygame.K_DOWN,pygame.K_s) and not self.loadout_chest and not self.loadout_skills and options:self.loadout_idx=(self.loadout_idx+1)%len(options)
                    elif ev.key in (pygame.K_LEFT,pygame.K_a,pygame.K_RIGHT,pygame.K_d):
                        party=self.campaign.story.party
                        self.loadout_hero=party[(party.index(self.loadout_hero)+(-1 if ev.key in (pygame.K_LEFT,pygame.K_a) else 1))%len(party)]
                        self.loadout_idx=0
                    elif ev.key in (pygame.K_RETURN,pygame.K_SPACE) and not self.loadout_chest and not self.loadout_skills:self.equip_loadout()
                elif self.state=="FORGE":
                    from forge_view import rows,PAGE
                    items=rows(self.campaign.inventory,self.loadout_hero)
                    if ev.key in (pygame.K_k,pygame.K_ESCAPE):self.state="LOADOUT"
                    elif ev.key in (pygame.K_w,pygame.K_UP):self.forge_idx=(self.forge_idx-1)%len(items);self.forge_message=""
                    elif ev.key in (pygame.K_s,pygame.K_DOWN):self.forge_idx=(self.forge_idx+1)%len(items);self.forge_message=""
                    elif ev.key in (pygame.K_a,pygame.K_LEFT,pygame.K_d,pygame.K_RIGHT):
                        self.forge_cycle(-1 if ev.key in (pygame.K_a,pygame.K_LEFT) else 1)
                    elif ev.key in (pygame.K_RETURN,pygame.K_SPACE):self.forge_action()
                elif self.state == "EXIT_CONFIRM":
                    if ev.key==pygame.K_ESCAPE:self.state="PLAY"
                    elif ev.key==pygame.K_RETURN:
                        self.state="PLAY"
                        self.discover_exit(self.pending_exit,confirmed=True)
                elif self.state == "PAUSE":
                    if ev.key == pygame.K_ESCAPE:
                        self.state = "PLAY"
                    elif ev.key in (pygame.K_UP, pygame.K_w):
                        self.pause_idx = (self.pause_idx - 1) % 4
                        self.sounds.play("select")
                    elif ev.key in (pygame.K_DOWN, pygame.K_s):
                        self.pause_idx = (self.pause_idx + 1) % 4
                        self.sounds.play("select")
                    elif ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.sounds.play("select")
                        if self.pause_idx == 0:
                            self.state = "PLAY"
                        elif self.pause_idx == 1:
                            self.start_stage(False,bonus=getattr(self,"bonus_id",None))
                        elif self.pause_idx==2:self.return_to_map()
                        else:
                            scheme="classic" if self.player.control_scheme=="modern" else "modern"
                            self.campaign.control_scheme=self.player.control_scheme=scheme
                            self.save_campaign()
                elif self.state == "STAGE_CLEAR":
                    if ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.sounds.play("select")
                        self.return_to_map(True)
                elif self.state == "GAME_OVER":
                    if ev.key == pygame.K_ESCAPE:
                        self.return_to_map()
                    elif ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.sounds.play("select")
                        if getattr(self,"bonus_id",None):
                            self.start_stage(False,bonus=self.bonus_id)
                        elif self.level and self.checkpoint_snapshot is not None:
                            self.start_stage(True)
                        else:
                            self.state = "SELECT"
            if ev.type==pygame.MOUSEWHEEL and self.state=="SHOP":
                self.shop_move(-ev.y);continue
            if ev.type==pygame.MOUSEWHEEL and self.state=="JOURNAL":
                self.journal_view.scroll_detail(-ev.y*55);continue
            if ev.type == pygame.MOUSEBUTTONDOWN and self.state in ("DIALOGUE","FIELD_DIALOGUE","SETTLEMENT_DIALOGUE") and ev.button == 1:
                result=self.dialogue_choice()
                if result:
                    for i,r in enumerate(self.dialogue_view.choice_rects):
                        if r.collidepoint(ev.pos):self.select_dialogue_choice(i);break
                elif self.dialogue_view.next_rect.collidepoint(ev.pos):self.advance_dialogue()
                continue
            elif ev.type == pygame.MOUSEBUTTONDOWN and self.state=="DOCUMENT":
                continue
            elif ev.type == pygame.MOUSEBUTTONDOWN and self.state == "SUMMARY" and ev.button==1:
                if self.journey_view.back.collidepoint(ev.pos):
                    self.close_summary()
                continue
            elif ev.type == pygame.MOUSEBUTTONDOWN and self.state == "JOURNAL" and ev.button==1:
                if self.journal_view.back.collidepoint(ev.pos):self.state=self.journal_return
                else:
                    before=(getattr(self.campaign,"tracked_stage",None),getattr(self.campaign,"tracked_entry",None))
                    self.journal_view.handle_click(ev.pos,self.campaign)
                    if before!=(getattr(self.campaign,"tracked_stage",None),getattr(self.campaign,"tracked_entry",None)):self.save_campaign()
            elif ev.type == pygame.MOUSEBUTTONDOWN and self.state == "LOADOUT" and ev.button==1:
                self.click_loadout(ev.pos)
            elif ev.type == pygame.MOUSEBUTTONDOWN and self.state=="FORGE" and ev.button==1:
                self.click_forge(ev.pos)
            elif ev.type == pygame.MOUSEBUTTONDOWN and self.state == "SHOP" and ev.button == 1:
                self.refresh_shop()
                if self.inventory_view.back_rect.collidepoint(ev.pos):
                    self.shop_confirm=None;self.state=self.shop_return
                elif self.inventory_view.left_rect.collidepoint(ev.pos):self.shop_hero(-1)
                elif self.inventory_view.right_rect.collidepoint(ev.pos):self.shop_hero(1)
                else:
                    page=next((i for i,r in enumerate(self.inventory_view.page_rects) if r.collidepoint(ev.pos)),None)
                    if page is not None:
                        self.shop_focus=self.inventory_view.page(self.shop_focus,page//2,-1 if page%2==0 else 1)
                        self.shop_confirm=None;self.inventory_view.layout(self.shop_focus)
                    else:
                        for i,rect in enumerate(self.inventory_view.row_rects):
                            if rect.collidepoint(ev.pos):
                                if self.shop_focus!=i:self.shop_confirm=None
                                self.shop_focus=i
                                self.shop_action()
                                break
            elif ev.type == pygame.MOUSEBUTTONDOWN and self.state == "CAMP" and ev.button==1:
                if self.camp_view.leave_rect.collidepoint(ev.pos):self.close_camp()
                else:
                    for hero,r in self.camp_view.cards.items():
                        if r.collidepoint(ev.pos):
                            if self.camp_focus==hero:self.swap_camp(hero)
                            else:self.camp_focus=hero;self.camp_lines=()
                            break
            elif ev.type == pygame.MOUSEBUTTONDOWN and self.state in ("SELECT","PARTY") and ev.button == 1:
                for i,card in self.hero_cards():
                    if i in self.available_hero_indices() and card.collidepoint(ev.pos):
                        self.selected_char_idx = i
                        self.sounds.play("select")
                        break
            elif ev.type == pygame.MOUSEBUTTONDOWN and self.state == "SETTLEMENT" and ev.button==1:
                if self.settlement_view.exit_rect.collidepoint(ev.pos):self.leave_settlement()
            elif ev.type == pygame.MOUSEBUTTONDOWN and self.state == "MAP" and ev.button == 1:
                site=self.map_view.hit_site(self.campaign,ev.pos)
                node = self.map_view.hit_node(self.campaign, ev.pos)
                if site is not None:
                    self.select_map_target(site)
                    self.sounds.play("select")
                elif node is not None:
                    self.select_map_target(node)
                    self.sounds.play("select")
                elif self.map_view.summary_rect.collidepoint(ev.pos):
                    self.state = "SUMMARY"
                elif self.map_view.journal_rect.collidepoint(ev.pos):
                    self.open_journal()
                elif self.map_view.shop_rect.collidepoint(ev.pos):
                    self.open_shop()
                elif self.map_view.inventory_rect.collidepoint(ev.pos):
                    self.open_loadout()
                elif self.map_view.party_rect.collidepoint(ev.pos):
                    self.state = "PARTY"
                elif self.map_view.start_rect.collidepoint(ev.pos):
                    self.enter_map_node()
            if ev.type == pygame.MOUSEBUTTONDOWN and self.state == "PLAY":
                self.player.safe_camp=in_camp(self.level,self.player)
                if ev.button == 1:
                    self.player.try_attack(self.projectiles, self.sounds)
                elif ev.button == 3:
                    if self.player.control_scheme=="modern":self.player.try_secondary(self.projectiles,self.sounds)
                    else:self.player.try_special(self.sounds)
                elif ev.button == 2:
                    self.player.try_secondary(self.projectiles, self.sounds)

    def observe_enemy_defeat(self,en):
        self.observe_quest(f"defeat:{en.kind}")
        base=getattr(en,"archetype",en.kind)
        if base!=en.kind:
            self.observe_quest(f"defeat:{base}")

    def record_training_kill(self,en):
        if not getattr(self,"training_full",False) or self.room_return is not None:return
        key=getattr(en,"xp_key",None)
        if key and en.kind!="nogard_boss":
            kills=self.training_kills.setdefault(self.player.char_id,set())
            before=len(kills);kills.add(key)
            if before<training_target(self.level["stage_id"])<=len(kills) and self.campaign.progress.training_available(self.player.char_id,self.level["stage_id"]):
                self.quest_notice="Treino de regresso • agora conclua a fase!"
                self.quest_notice_timer=4.

    def award_training(self):
        stage=self.level["stage_id"];hero=self.player.char_id
        progress=self.campaign.progress
        if not getattr(self,"training_full",False) or not progress.training_available(hero,stage):return 0
        if len(self.training_kills.get(hero,()))<training_target(stage):return 0
        self.training_reward=self.award_xp(TRAINING_EVENT,training_xp(stage,progress.level(hero))).amount
        if self.training_reward:
            self.collect_resource("training:material","ore",1,self.player.rect.centerx,self.player.rect.top-65)
        return self.training_reward

    def begin_stage_clear(self,alternate=False):
        if alternate or self.state != "PLAY" or self.room_return is not None:
            return
        p = self.player
        if self.level.get("bonus_id"):
            e=expeditions.BY_ID[self.level["bonus_id"]]
            if any(en.kind=="nogard_boss" for en in self.level["enemies"]):return
            self.bonus_first=expeditions.complete(self.campaign,e,p.char_id)
            p.apply_level(self.campaign.progress.level(p.char_id))
            p.refresh_equipment(self.campaign.inventory.stat_bonuses(p.char_id),self.campaign.inventory.loadout(p.char_id))
            self.sounds.set_rain_volume(0.0);self.play_motif("victory")
            self.state="BONUS_CLEAR";self.save_campaign();return
        key = self.campaign.node_for_stage(STAGE_INFO[self.stage_idx]["id"])
        self.last_reward = self.campaign.complete(key, max(0, p.score - self.attempt_base_score) + 500)
        self.total_score = self.campaign.total_score
        self.award_training()
        self.award_xp("clear", CLEAR_XP)
        self.credit_cooperation()
        self.mastery_rewards=mastery_awards(self.campaign)
        self.attempt_coins += sum(amount for _,amount in self.mastery_rewards)
        self.collect_resource("clear", "coin", CLEAR_COINS, p.rect.centerx, p.rect.top-60)
        self.campaign.progress.catch_up(self.campaign.story.party)
        self.campaign.focus=self.campaign.next_focus(key)
        self.save_campaign()
        if hasattr(self.sounds,"play_motif"):self.play_motif("victory")
        else:self.sounds.play("stage_clear")
        self.sounds.set_rain_volume(0.0)
        self.projectiles.clear()
        self.hitstop_timer = self.shake_timer = 0.0
        self.shake_mag = 0
        self.celebration_t = 0.0
        self.party_session.effects.clear()
        p.assist_guard=0.
        p.attack_timer = p.attack_active = p.dash_timer = p.invuln = p.guard_flash = 0.0
        p.bow_elapsed=None
        p.attack_buffered = p.blocking = p.crouching = False
        p.melee_hitbox = None
        p.combo_step = 0
        p.attachment = None
        feet = p.rect.bottom if alternate else self.level["goal"].bottom
        p.rect.height = p.STAND_H
        p.rect.bottom = feet
        p.pos_x = float(p.rect.x)
        p.pos_y = float(p.rect.y)
        p.facing = 1
        p.state = "walk"
        p.state_t = 0.0
        p.gait_moving = False
        p.gait_facing = 1
        p.landing_t = 0.0
        p.on_ground = True
        p.vx = p.vy = 0.0
        self.state = "STAGE_CLEAR" if alternate else "CELEBRATE"
        if alternate:p.state="idle"

    def follow_vertical(self, dt, look_down=False):
        # Zona neutra para que saltos curtos não agitem a câmera.
        screen_feet = self.player.rect.bottom-self.cam_y
        target = self.cam_y + (screen_feet-470 if screen_feet<470 else
                               screen_feet-570 if screen_feet>570 else 0)
        self.cam_y += (target-self.cam_y)*min(1,dt*9)
        # Offset visual independente da zona neutra: não acumula deriva e
        # volta ao enquadramento anterior ao soltar S, mesmo sob teto baixo.
        p = self.player
        looking = look_down and p.crouching and p.on_ground and p.attachment is None
        # Próximo a bordas de galerias, olhar alcança também o piso inferior.
        near_gallery=any(abs(p.rect.centerx-shaft)<=165
                         for tunnel in self.level.get("tunnels",())
                         for shaft in (tunnel["deck"].left,tunnel["deck"].right)) if looking else False
        near_cliff=looking and any(abs(p.rect.centerx-l.x)<=135 for l in self.level.get("cliffs",()))
        near_shaft=next((depth for x,y,depth in self.level.get("surface_shafts",()) if abs(p.rect.centerx-x)<=180 and abs(p.rect.bottom-y)<=55),None) if looking else None
        if looking and near_shaft is None and p.rect.centerx>=220:
            near_shaft=next((g["floors"][0][0] for g in self.level.get("caverns",()) if g.get("soil") and abs(p.rect.bottom-g["host"].top)<=5 and g["holes"][0].left-50<=p.rect.centerx<=g["holes"][0].right+50),None)
        offset = (min(440.,max(240.,near_shaft-p.rect.bottom+65)) if near_shaft is not None else 300.0 if near_cliff else 205.0 if near_gallery else 120.0) if looking else 0.0
        offset *= .5
        self.camera_look_y += (offset-self.camera_look_y)*min(1,dt*7)
        if abs(offset-self.camera_look_y)<.1:
            self.camera_look_y = offset

    def update_celebration(self, dt):
        p = self.player
        self.celebration_t += dt
        t = self.celebration_t
        old_x=p.pos_x
        if t < .35:
            target = self.level["goal"].centerx - p.rect.width/2
            p.pos_x = min(max(p.pos_x,target), p.pos_x + 180*dt)
            state = "walk"
        elif t < 1.85:
            state = "victory"
        else:
            state = "walk"
            p.pos_x += 190 * dt
        dx=p.pos_x-old_x
        p.gait_moving=state=="walk" and dx>0
        if p.gait_moving:
            p.gait_phase=advance_phase(p.char_id,"walk",p.gait_phase,dx,1,p.gait_facing)
            p.gait_facing=1
        p.rect.x = round(p.pos_x)
        p.anim_t += dt
        p.state_t = p.state_t + dt if p.state == state else 0.0
        p.state = state
        for m in self.motes:
            m.update(dt)
        for pt in list(self.particles):
            pt.update(dt)
            if pt.life <= 0:
                self.particles.remove(pt)
        self.cam_x += (max(0.0,min(self.level["width"]-WIDTH,p.pos_x-WIDTH/3))-self.cam_x)*min(1,dt*10)
        self.follow_vertical(dt)
        if t >= 1.85 and (p.rect.left > self.level["width"]+90 or t >= 4.2):
            self.state = "STAGE_CLEAR"

    def update(self, dt):
        self.time_s += dt
        if self.state in ("PLAY","SETTLEMENT"):
            self.campaign.journey.ticks += 1
        self.save_notice_timer=max(0,self.save_notice_timer-dt)
        if self.save_store and self.state not in ("TITLE","CONFIRM_NEW"):
            self.autosave_elapsed+=dt
            if self.autosave_elapsed>=2:
                self.autosave_elapsed=0
                self.save_campaign(periodic=True)
        scene,quiet,tension=music_context(self,dt)
        in_stage = self.level is not None and self.state in ("PLAY","CELEBRATE","PAUSE","FIELD_DIALOGUE","GAME_OVER","STAGE_CLEAR","CAMP")
        updater=getattr(self.sounds,"update_music",None)
        if updater:updater(scene,quiet,tension,dt)
        else:self.sounds.set_music(scene,quiet=quiet)
        ambient = None
        if in_stage and self.state == "PLAY" and self.room_return is None:
            theme=STAGE_INFO[self.stage_idx]["theme"]
            if theme in ("ships","desert","wetland"):
                ambient="surf" if theme in ("ships","wetland") else "wind"
        if self.state=="SETTLEMENT" and self.street:
            if self.street.site.theme in ("ships","wetland"):ambient="surf"
            elif self.street.site.theme=="desert":ambient="wind"
        self.sounds.set_ambient(ambient)
        if self.fade_alpha > 0:
            self.fade_alpha = max(0.0, self.fade_alpha - 420.0 * dt)

        if self.state == "SETTLEMENT":
            self.street.update(dt,pygame.key.get_pressed())
            return
        if self.state == "CELEBRATE":
            self.update_celebration(dt)
            return
        if self.state != "PLAY":
            return

        # Only encounters actually within the visible viewport enter the bestiary.
        from compendium import encounter
        viewport=pygame.Rect(round(self.cam_x),round(self.cam_y),WIDTH,HEIGHT)
        for enemy in self.level["enemies"]:
            if getattr(enemy,"targetable",True) and viewport.colliderect(enemy.rect):
                encounter(self.campaign,self.level["stage_id"],enemy)

        if self.hitstop_timer > 0:
            self.hitstop_timer -= dt
            return

        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)
            if self.shake_timer <= 0:
                self.shake_mag = 0

        if self.hint_timer > 0:
            self.hint_timer -= dt
        self.level_up_timer = max(0.0, self.level_up_timer - dt)
        self.quest_notice_timer = max(0.0,self.quest_notice_timer-dt)

        import challenges
        local_wind=challenges.prepare(self.level,self.player,dt)+expeditions.prepare(self.level,self.player,dt)
        import island
        island.prepare(self.level,self.player)
        import siege
        siege.update(self.level,self.player,dt,self.projectiles,self.sounds,self.cam_y+self.camera_look_y,HEIGHT)
        for mp in self.level["moving_plats"]:
            mp.update(dt)
        for cp in self.level["crumble_plats"]:
            cp.update(dt)
        for hz in self.level["hazards"]:
            hz.update(dt, self.player)

        for vine in (*self.level["vines"],*self.level.get("sky_vines",())):
            vine.update(dt)
        wind_push = self.weather.wind_push if self.weather and self.room_return is None and not active_tunnel(self.level,self.player.rect) and not caverns.active(self.level,self.player.rect) else 0.0
        keys = pygame.key.get_pressed()
        mouse_buttons = pygame.mouse.get_pressed()
        self.party_session.tick(dt)
        self.player.safe_camp=in_camp(self.level,self.player)
        contextual_attach(self.player,self.level,up=keys[pygame.K_w] or keys[pygame.K_UP],down=keys[pygame.K_s] or keys[pygame.K_DOWN],platforms=self.collision_platforms())
        self.player.update(
            dt, keys, mouse_buttons,
            self.level["platforms"], self.level["moving_plats"], self.level["crumble_plats"],
            wind_push+local_wind, self.sounds, self.projectiles
        )
        p=self.player
        p.safe_camp=in_camp(self.level,p)
        if p.crouching and p.on_ground:
            for hatch in self.level.get("hatches",()):
                if hatch.nearby(p) and not hatch.revealed(self.campaign,self.level["stage_id"]):
                    self.campaign.inventory.mark(self.level["stage_id"],"hatch:"+hatch.id)
                    self.quest_notice="Passagem oculta descoberta • R para descer"
                    self.quest_notice_timer=5
                    self.save_campaign()
        if p.char_id=="forty" and p.attack_kind=="secondary" and p.melee_hitbox:
            for door in self.level.get("secret_doors",()):
                if door.secret.hero=="forty" and p.melee_hitbox.colliderect(door.target):
                    self.unlock_mechanism(door)
        gallery=caverns.active(self.level,p.rect)
        if gallery and not self.campaign.inventory.claimed(self.level["stage_id"],"cavern:discover:"+gallery["id"]):
            event="cavern:discover:"+gallery["id"]
            self.campaign.inventory.mark(self.level["stage_id"],event)
            self.observe_quest("gallery")
            self.award_xp(event,15)
            self.quest_notice="Galeria subterrânea descoberta • J para consultar";self.quest_notice_timer=3.5
            self.save_campaign()
        tunnel = active_tunnel(self.level,self.player.rect)
        if tunnel and tunnel["deck"].left <= self.player.rect.centerx <= tunnel["deck"].right:
            discovered = self.level.setdefault("discovered_tunnels",set())
            if tunnel["index"] not in discovered:
                discovered.add(tunnel["index"])
                self.observe_quest("gallery")
                self.award_xp(f'tunnel:{tunnel["index"]}', TUNNEL_XP)
                self.collect_resource(f'tunnel:{tunnel["index"]}', "coin", 8, self.player.rect.centerx, self.player.rect.top-62)
                self.floating_texts.append(FloatingText(self.player.rect.centerx,self.player.rect.top-8,
                                                        tunnel["name"], GOLD, 1.6))
        for hz in self.level["hazards"]:
            if hz.state == "fall" and hz.rect.colliderect(self.player.rect):
                # Rochas/cargas que caem não são bloqueáveis pela guarda frontal.
                if self.player.take_damage(hz.dmg, self.sounds, hz.rect.centerx, blockable=False):
                    self.trigger_hitfeel(0.04, 0.18, 6)
                    self.spawn_burst(self.player.rect.centerx, self.player.rect.centery, RED, 10)

        expeditions.aftermath(self.level,self.player,self.sounds,dt)
        island.aftermath(self.level,self.player,self.sounds,dt)
        if challenges.damage(self.level,self.player,self.sounds):
            self.trigger_hitfeel(.035,.14,5)
        if self.player.just_landed:
            self.spawn_dust(self.player.rect.centerx, self.player.rect.bottom - 2, 6)
        elif self.player.state == "walk" and self.player.step_dust_cd <= 0:
            self.spawn_dust(self.player.rect.centerx - self.player.facing * 8, self.player.rect.bottom - 2,
                            self.player.cfg["step_dust"])
            self.player.step_dust_cd = self.player.cfg["step_interval"]

        if self.player.rect.right > self.level["width"]:
            self.player.rect.right = self.level["width"]
            self.player.pos_x = float(self.player.rect.x)
        if self.player.rect.top > self.level["fall_limit"]:
            self.player.hp = 0

        # Checkpoint
        cp_rect = self.level["checkpoint"]
        if not self.level["checkpoint_active"] and (self.player.rect.colliderect(cp_rect) or in_camp(self.level,self.player)):
            self.activate_checkpoint()

        for m in self.motes:
            m.update(dt)
        if self.weather and self.room_return is None:
            self.weather.update(dt, self.sounds)

        for pk in self.level["pickups"]:
            if not pk.collected:
                pk.update(dt)
                if self.player.hp > 0 and self.player.rect.colliderect(pk.rect):
                    # Guardar a maçã para voltar a ela se nenhum HP foi perdido.
                    if pk.kind == "berry" and self.player.hp >= self.player.max_hp:
                        continue
                    pk.collected = True
                    self.sounds.play("pickup")
                    if pk.kind == "scroll":
                        self.player.scrolls += 1
                        self.player.score += 100
                        self.award_xp(getattr(pk, "xp_key", None), SCROLL_XP, pk.rect.centerx, pk.rect.top-28)
                        self.collect_resource(getattr(pk, "xp_key", None), "scroll", 1, pk.rect.centerx, pk.rect.top-50)
                        self.spawn_burst(pk.rect.centerx, pk.rect.centery, GOLD, 8)
                        self.floating_texts.append(FloatingText(pk.rect.centerx, pk.rect.top - 6, "+100", GOLD))
                    elif pk.kind == "record":
                        event=f"record:{pk.record_index}"
                        if self.campaign.journal.observe(self.level["stage_id"],event):
                            title=QUESTS[self.level["stage_id"]].records[pk.record_index][0]
                            self.quest_notice=f"Registro: {title}"
                            self.quest_notice_timer=3.5
                            self.spawn_burst(pk.rect.centerx,pk.rect.centery,TEAL,12)
                            self.check_quest()
                            from field_documents import Document
                            self.queue_document(Document("Registro",title,QUESTS[self.level["stage_id"]].records[pk.record_index][1]))
                    elif pk.kind == "key":
                        if self.collect_resource(pk.xp_key,"key",1,pk.rect.centerx,pk.rect.top-12):
                            self.quest_notice = ("Chave subterrânea recuperada • procure o selo correspondente." if pk.xp_key.startswith("cavern:") else "Chave de passagem recuperada! Consulte J → Descobertas." if pk.xp_key.startswith("route:key:") else "Chave recuperada! Abre o baú do abrigo desta fase.")
                            self.quest_notice_timer = 4.5
                            self.save_campaign()
                    elif pk.kind=="keepsake":
                        if self.collect_resource(pk.xp_key,"keepsake",1,pk.rect.centerx,pk.rect.top-30):
                            self.quest_notice="Objeto pessoal recuperado! Volte ao contato • J / TAB"
                            self.quest_notice_timer=5
                            self.save_campaign()
                    elif pk.kind in PERSISTENT_PICKUPS:
                        self.collect_resource(getattr(pk, "xp_key", None), pk.kind, POUCH_COINS if pk.kind=="coin" else 1, pk.rect.centerx, pk.rect.top-12)
                        self.spawn_burst(pk.rect.centerx, pk.rect.centery, GOLD, 8)
                    elif pk.kind == "berry":
                        healed = min(30,self.player.max_hp-self.player.hp)
                        self.player.hp += healed
                        self.spawn_burst(pk.rect.centerx, pk.rect.centery, GREEN, 8)
                        self.floating_texts.append(FloatingText(pk.rect.centerx, pk.rect.top - 6, f"Maçã +{healed} HP", GREEN))

        if self.state=="DOCUMENT":return
        collision_platforms = self.collision_platforms()
        for pr in list(self.projectiles):
            pr.update(dt, collision_platforms)
            if pr.life <= 0:
                self.projectiles.remove(pr)
                continue
            if pr.from_player:
                if self.player.char_id=="form" and getattr(pr,"piercing",False):
                    for door in self.level.get("secret_doors",()):
                        if door.secret.hero=="form" and pr.rect.colliderect(door.target):
                            self.unlock_mechanism(door)
                for en in list(self.level["enemies"]):
                    if getattr(en,"targetable",True) and en not in pr.hit_targets and pr.rect.colliderect(en.rect):
                        kdir = 1 if pr.vx >= 0 else -1
                        hp_before = en.hp
                        dead = en.take_damage(pr.dmg, kdir)
                        actual_dmg = hp_before - en.hp
                        if getattr(pr,"slow_seconds",0) and not dead and en.kind!="nogard_boss":
                            en.slow_timer=max(en.slow_timer,pr.slow_seconds)
                        if getattr(pr,"support_hero",None) and actual_dmg>0:self.credit_support(pr.support_hero)
                        self.sounds.play("hit")
                        self.trigger_hitfeel(0.025, 0.08, 3)
                        self.spawn_burst(pr.rect.centerx, pr.rect.centery, pr.color, 6)
                        self.floating_texts.append(FloatingText(en.rect.centerx, en.rect.top - 10, f"-{actual_dmg}", WHITE, 0.55))
                        pr.hit_targets.add(en)
                        pr.hits_left -= 1
                        if pr.hits_left <= 0:
                            pr.life = 0
                        if dead:
                            self.record_training_kill(en)
                            self.player.score += en.pts
                            self.award_xp(getattr(en, "xp_key", None), max(5, en.pts//10), en.rect.centerx, en.rect.top-44)
                            self.collect_resource(getattr(en, "xp_key", None), "coin", max(2,en.pts//38), en.rect.centerx, en.rect.top-65)
                            self.observe_enemy_defeat(en)
                            self.sounds.play("kill")
                            self.spawn_burst(en.rect.centerx, en.rect.centery, RED, 14)
                            self.floating_texts.append(FloatingText(en.rect.centerx, en.rect.top - 22, f"+{en.pts}", GOLD, 0.85))
                            self.level["enemies"].remove(en)
                        if pr.life <= 0:
                            break
            else:
                if self.player.parry_projectile(pr,self.sounds):
                    pr.life=0;self.spawn_burst(pr.rect.centerx,pr.rect.centery,GOLD,8);continue
                if pr.rect.colliderect(self.player.rect):
                    # Direção de chegada, mesmo se o projétil já cruzou o centro.
                    source_x = self.player.rect.centerx - (1 if pr.vx >= 0 else -1)
                    if self.player.take_damage(pr.dmg, self.sounds, source_x):
                        self.trigger_hitfeel(0.04, 0.14, 5)
                        self.spawn_burst(self.player.rect.centerx, self.player.rect.centery, RED, 8)
                    pr.life = 0

        for en in list(self.level["enemies"]):
            if abs(en.rect.centerx - self.player.rect.centerx) > 1500 and en.kind != "nogard_boss":
                continue
            en.update(dt, self.player, self.projectiles, self.sounds)
            challenges.coordinate(self.level,en,self.player)
            if getattr(en,"targetable",True) and not self.player.safe_camp and self.player.claim_melee_hit(en):
                dmg = self.player.attack_damage
                hp_before = en.hp
                secondary=self.player.attack_kind=="secondary"
                style=self.player.cfg.get("secondary_style") if secondary else None
                bash = secondary and self.player.char_id == "forty"
                direction=(1 if en.rect.centerx>=self.player.rect.centerx else -1) if style in ("staff_spin","shield_sweep") else self.player.attack_facing
                dead = en.take_damage(dmg,direction,10.5 if style=="staff_push" else 9.0 if bash else 4.5,break_guard=style=="shield_break")
                actual_dmg = hp_before - en.hp
                self.sounds.play("hit")
                is_heavy = self.player.cfg["attack_type"] == "melee_heavy" or self.player.attack_kind == "secondary" or self.player.combo_step == 3
                self.trigger_hitfeel(0.05 if is_heavy else 0.032, 0.16 if is_heavy else 0.10, 6 if is_heavy else 4)
                self.spawn_burst(en.rect.centerx, en.rect.centery, GOLD, 10)
                self.floating_texts.append(FloatingText(en.rect.centerx, en.rect.top - 10, f"-{actual_dmg}", WHITE, 0.55))
                if dead:
                    self.record_training_kill(en)
                    self.player.score += en.pts
                    self.award_xp(getattr(en, "xp_key", None), max(5, en.pts//10), en.rect.centerx, en.rect.top-44)
                    self.collect_resource(getattr(en, "xp_key", None), "coin", max(2,en.pts//38), en.rect.centerx, en.rect.top-65)
                    self.observe_enemy_defeat(en)
                    self.sounds.play("kill")
                    self.spawn_burst(en.rect.centerx, en.rect.centery, RED, 16)
                    self.floating_texts.append(FloatingText(en.rect.centerx, en.rect.top - 22, f"+{en.pts}", GOLD, 0.85))
                    self.level["enemies"].remove(en)
                    continue
            if en.claim_player_hit(self.player):
                if self.player.take_damage(en.dmg, self.sounds, en.rect.centerx):
                    self.trigger_hitfeel(0.045, 0.16, 6)
                    self.spawn_burst(self.player.rect.centerx, self.player.rect.centery, RED, 8)

        if p.assist_guard_used:
            p.assist_guard_used=False
            self.credit_support("forty")
        for pt in list(self.particles):
            pt.update(dt)
            if pt.life <= 0:
                self.particles.remove(pt)
        for ft in list(self.floating_texts):
            ft.update(dt)
            if ft.life <= 0:
                self.floating_texts.remove(ft)

        target_cam = max(0.0, min(float(self.level["width"] - WIDTH), self.player.pos_x - WIDTH / 3.0))
        target_cam=max(target_cam,min(self.level["width"]-WIDTH,self.level.get("scroll_front",0.)))
        self.cam_x += (target_cam - self.cam_x) * min(1.0, dt * 10.0)

        self.follow_vertical(dt, look_down=bool(keys[pygame.K_s] or keys[pygame.K_DOWN]))

        boss_alive = any(e.kind == "nogard_boss" for e in self.level["enemies"])
        if self.player.hp > 0 and self.player.rect.colliderect(self.level["goal"]) and not boss_alive:
            self.begin_stage_clear()

        if self.player.hp <= 0:
            self.sounds.set_rain_volume(0.0)
            self.state = "GAME_OVER"
            self.campaign.journey.defeats += 1
            self.save_campaign()

    def draw_title(self):
        if not forest_art.draw_background(self.screen, self.time_s*12, self.time_s):
            self.screen.fill((18, 26, 36))
        veil=pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA)
        veil.fill((13,22,30,180))
        self.screen.blit(veil,(0,0))
        pygame.draw.rect(self.screen, UI_BORDER, (40, 40, WIDTH - 80, HEIGHT - 80), 3, border_radius=12)
        t = self.f_title.render("Coelho Happidoh: A Crise Naval de Nogard", True, GOLD)
        s = self.f_sub.render("Crônicas de Virtude  •  III Era, Ano 786", True, WHITE)
        modern=getattr(self.campaign,"control_scheme","modern")=="modern"
        d = self.f_sm.render("WASD mover/pular/agachar • Mouse Esq./F atacar • "+("Mouse Dir. secundário • E especial" if modern else "Mouse Dir. especial • E secundário")+" • Q esquiva • Shift guarda", True, (205, 200, 185))
        saved=self.has_saved or self.campaign.completed or self.campaign.story.seen
        blocked=self.save_store and self.save_store.blocked
        prompt=("N: iniciar nova campanha" if blocked else ("ENTER continuar campanha • N: nova campanha" if saved else "ENTER iniciar campanha"))
        p = self.f_ui.render(prompt, True, WHITE)
        self.screen.blit(t, (WIDTH // 2 - t.get_width() // 2, 195))
        self.screen.blit(s, (WIDTH // 2 - s.get_width() // 2, 275))
        self.screen.blit(d, (WIDTH // 2 - d.get_width() // 2, 330))
        self.screen.blit(p, (WIDTH // 2 - p.get_width() // 2, 415))
        options=self.f_sm.render(f"F2 gráficos: {'econômicos (30 FPS)' if self.low_effects else 'completos (60 FPS)'} • F3 diagnóstico • F5 salvar • M som",True,WHITE)
        self.screen.blit(options,options.get_rect(center=(WIDTH//2,465)))
        if saved or blocked:
            status=self.f_sm.render(self.load_notice if blocked or self.load_notice.startswith("Cópia") else f"{len(self.campaign.completed)}/{len(self.campaign.nodes)} fases • {self.total_score} pontos",True,GOLD)
            self.screen.blit(status,status.get_rect(center=(WIDTH//2,385)))
        if self.art_preview:
            notice = self.f_sm.render("Comparação técnica — protótipo de Happidoh (v0.08.1)", True, GOLD)
            self.screen.blit(notice, (WIDTH // 2 - notice.get_width() // 2, 635))
        party = self.campaign.story.party
        for i, cid in enumerate(party):
            spr = get_assets().scaled_hero(cid, 1, "idle_front", self.time_s + i * 0.7, (140, 122))
            self.screen.blit(spr, (WIDTH // 2 - (len(party)-1)*175//2 - 70 + i*175, 495))

    def hero_cards(self):
        ids=[i for i,cid in enumerate(CHAR_ORDER) if i<3 or cid in self.campaign.story.party]
        # Janela de três cartas, sempre centrada em um líder disponível.
        if len(ids)>3:
            start=max(0,min(ids.index(self.selected_char_idx)-1,len(ids)-3))
            ids=ids[start:start+3]
        return [(i,pygame.Rect(95+j*372,155,345,465)) for j,i in enumerate(ids)]

    def draw_select(self, party_only=False):
        st = STAGE_INFO[self.stage_idx]
        self.screen.fill((20, 24, 32))
        hdr = self.f_sub.render("Evolução do grupo" if party_only else f"Fase {st['id']}/{len(STAGE_INFO)}: {st['name']} — {st['subtitle']}", True, GOLD)
        self.screen.blit(hdr, (WIDTH // 2 - hdr.get_width() // 2, 48))
        self.ensure_selected_hero()
        sub = self.f_ui.render("← / → escolher líder • I: inventário • O: comércio • ESC ou P voltar" if party_only else "Escolha um herói (← / → ou clique) • I: inventário • O: comércio • ENTER jogar • ESC mapa", True, WHITE)
        self.screen.blit(sub, (WIDTH // 2 - sub.get_width() // 2, 92))
        for i, card in self.hero_cards():
            cid=CHAR_ORDER[i]
            c = self.campaign.inventory.stats(cid,self.campaign.progress.stats(cid))
            unlocked = cid in self.campaign.story.party
            selected = unlocked and (i == self.selected_char_idx)
            pygame.draw.rect(self.screen, (34, 40, 52) if selected else UI_BG, card, border_radius=12)
            pygame.draw.rect(self.screen, GOLD if selected else (96, 88, 72), card, 4 if selected else 2, border_radius=12)
            spr = get_assets().profile(cid, (148, 128), closeup=True)
            if not unlocked:
                spr = spr.copy()
                spr.set_alpha(90)
            self.screen.blit(spr, (card.centerx - 74, card.y + 18))
            nm = self.f_sub.render(c["name"], True, GOLD if selected else WHITE)
            rl = self.f_sm.render(c["role"], True, (186, 206, 224))
            self.screen.blit(nm, (card.centerx - nm.get_width() // 2, card.y + 158))
            self.screen.blit(rl, (card.centerx - rl.get_width() // 2, card.y + 188))
            if not unlocked:
                for j, value in enumerate(("Ainda não recrutado", "Encontre este herói durante a jornada.")):
                    label = self.f_sm.render(value, True, (157, 159, 164))
                    self.screen.blit(label, (card.centerx-label.get_width()//2, card.y+260+j*30))
                continue
            level = self.campaign.progress.level(cid)
            xp, target = self.campaign.progress.bar(cid)
            label = f"Nível {level} • XP {xp}/{target}" if level < MAX_LEVEL else f"Nível {level} • Máximo"
            self.screen.blit(self.f_sm.render(label, True, GOLD), (card.x+28,card.y+214))
            bar = pygame.Rect(card.x+28,card.y+236,card.width-56,8)
            pygame.draw.rect(self.screen,(58,59,65),bar,border_radius=4)
            if xp:
                pygame.draw.rect(self.screen,TEAL,(bar.x,bar.y,round(bar.width*xp/target),bar.height),border_radius=4)
            for j, ln in enumerate([
                f"Vida: {c['hp']}",
                f"Velocidade: {c['speed']}",
                f"Ataque: {c['attack_dmg']} • Defesa: {int(c['defense']*100)}%",
                f"Pulos: {c['max_jumps']} • Stamina: {c['stamina']}",
            ]):
                self.screen.blit(self.f_sm.render(ln, True, WHITE), (card.x + 28, card.y + 254 + j * 24))
            if party_only:
                inv=self.campaign.inventory
                discoveries=hero_gear.owned(inv,cid)
                if discoveries:
                    self.screen.blit(self.f_sm.render(f"Achados de classe: {len(discoveries)}",True,GOLD),(card.x+18,card.y+348))
                    for j,gear in enumerate(discoveries[:5]):
                        self.screen.blit(self.f_sm.render(gear.name,True,WHITE),(card.x+18,card.y+368+j*15))
                else:
                    for j,basic in enumerate(("weapon","armor","charm","technique")):
                        kind=inv.equipped_for(cid,CATALOG[basic].stat)
                        name=article_for(cid,kind).name if kind else base_article(cid,basic)
                        self.screen.blit(self.f_sm.render(name,True,GOLD if kind else WHITE),(card.x+18,card.y+355+j*24))
            else:
                primary_cost = f"{c['guard_cost']} por bloqueio" if cid == "forty" else f"{c['dodge_cost']} stamina"
                for j, ln in enumerate([f"{'E' if getattr(self.campaign,'control_scheme','modern')=='modern' else 'Dir.'}  {c['special_name']}",primary_cost,f"{'Dir.' if getattr(self.campaign,'control_scheme','modern')=='modern' else 'E'}  {c['secondary_name']} ({c['secondary_cost']})"]):
                    self.screen.blit(self.f_sm.render(ln, True, (148, 212, 168)), (card.x + 18, card.y + 360 + j * 25))
                weapon=self.campaign.inventory.equipped_for(cid,"attack_dmg")
                name=c.get("primary_name") or (article_for(cid,weapon).name if weapon else base_article(cid,"weapon"))
                self.screen.blit(self.f_sm.render(name,True,GOLD),(card.x+18,card.y+437))
        if party_only:
            training=self.f_sm.render("Ao recrutar ou vencer uma fase, o treino aproxima os membros até três níveis do líder.",True,WHITE)
            self.screen.blit(training,training.get_rect(center=(WIDTH//2,660)))
        else:
            from stage_catalog import readiness
            h=CHAR_ORDER[self.selected_char_idx];level=self.campaign.progress.level(h)
            rec=st["recommended_level"];label=f"Recomendado: Nv. {rec} • {CHARACTERS[h]['name']} Nv. {level} • {readiness(st['id'],level)}"
            prompt=self.f_sm.render(label,True,(237,164,107) if level<rec else (149,213,173))
            self.screen.blit(prompt,prompt.get_rect(center=(WIDTH//2,126)))

    def draw_play(self):
        st = STAGE_INFO[self.stage_idx]
        shake_ox = random.randint(-self.shake_mag, self.shake_mag) if self.shake_timer > 0 else 0
        shake_cam = self.cam_x + shake_ox
        cam_y = self.cam_y + self.camera_look_y

        if self.room_return is not None:
            if self.level.get("field_house"):
                from field_houses import room_decor
                room_decor(self.screen,cam_y)
            else:draw_room_background(self.screen, cam_y, st["theme"])
        else:
            if self.level.get("bonus_mode")=="storm":
                from maritime_art import draw_sea
                draw_sea(self.screen,shake_cam,self.time_s,23)
            else:draw_background(self.screen, st["theme"], shake_cam, WIDTH, HEIGHT, self.level["width"], self.time_s, st["id"])
        sea_decks=set()
        if self.room_return is None and self.level.get("maritime"):
            from maritime_art import draw_ship
            sea_decks={id(r) for r in self.level["ground"]}
            poroes={id(t["deck"]) for t in self.level["tunnels"]}
            for deck in self.level["ground"]:
                draw_ship(self.screen,deck,shake_cam,cam_y,self.time_s,st["id"],id(deck) in poroes)
        import siege
        siege.draw_background(self.screen,self.level,shake_cam,cam_y)
        sheltered = draw_tunnel_backdrops(self.screen,self.level,st["theme"],shake_cam,self.time_s,cam_y)
        sheltered.extend(r.move(-round(shake_cam),-round(cam_y)) for r in self.level.get("interior_zones",()) if r.move(-round(shake_cam),-round(cam_y)).colliderect(self.screen.get_rect()))
        draw_structures(self.screen,self.level,st["theme"],shake_cam,cam_y)
        tints = tunnel_platform_tints(self.level)
        for p in self.level["platforms"]:
            display_rect=pygame.Rect(p.x,p.y,p.w,min(22,p.h)) if id(p) in sea_decks else p
            draw_platform(self.screen, display_rect, st["theme"], shake_cam, tint="lower" if self.room_return is not None else tints.get(id(p)),cam_y=cam_y)
        for mp in self.level["moving_plats"]:
            draw_platform(self.screen, mp.rect, st["theme"], shake_cam, tint="moving",cam_y=cam_y)
        for cp in self.level["crumble_plats"]:
            if cp.state != "gone":
                r = cp.rect.move(cp.shake_x, 0)
                draw_platform(self.screen, r, st["theme"], shake_cam, tint="crumble",cam_y=cam_y)

        draw_props(self.screen, self.level["props"], st["theme"], shake_cam,cam_y)

        from ambient_story import draw as draw_story_props
        draw_story_props(self.screen,self.level,shake_cam,cam_y,self.time_s)
        draw_objects(self.screen, self.level, shake_cam, cam_y)
        from quest_actions import draw as draw_quest_actions
        draw_quest_actions(self.screen,self.level,self.campaign,shake_cam,cam_y)
        underworld.draw(self.screen,self.level,st["theme"],shake_cam,cam_y)
        for hatch in self.level.get("hatches",()):
            hatch.draw(self.screen,shake_cam,cam_y,hatch.revealed(self.campaign,self.level["stage_id"]))
        for ident,rect in self.level.get("field_actors",()):
            q=field_quests.BY_ID[ident]
            status=q.status(self.campaign)
            if status not in ("active","ready"):continue
            r=rect.move(-round(shake_cam),-round(cam_y))
            if -80<r.centerx<WIDTH+80:
                image=npc_sprite("carrier" if q.kind=="rescue" else "refuge",world_size("carrier" if q.kind=="rescue" else "refuge"),self.time_s)
                self.screen.blit(image,image.get_rect(midbottom=r.midbottom))
                if q.kind=="rescue" and status=="active":
                    pygame.draw.rect(self.screen,(71,61,52),r.inflate(16,4),3)
                    for xx in range(r.left-5,r.right+8,12):pygame.draw.line(self.screen,(99,92,84),(xx,r.top),(xx,r.bottom),3)
                label=self.f_sm.render(q.target,True,GOLD);self.screen.blit(label,label.get_rect(midbottom=(r.centerx,r.bottom-109)))
        for contact in self.level.get("cavern_contacts",()):
            r=contact.rect.move(-round(shake_cam),-round(cam_y))
            if not r.colliderect(self.screen.get_rect().inflate(100,100)):continue
            status=contact.status(self.campaign,self.level["stage_id"])
            image=npc_sprite("carrier" if contact.kind=="rescue" else "refuge",world_size("carrier" if contact.kind=="rescue" else "refuge"),self.time_s)
            self.screen.blit(image,image.get_rect(midbottom=r.midbottom))
            if contact.kind=="rescue" and status!="complete":
                pygame.draw.rect(self.screen,(99,92,84),r.inflate(12,4),3)
                for xx in range(r.left-4,r.right+8,12):pygame.draw.line(self.screen,(99,92,84),(xx,r.top),(xx,r.bottom),3)
            label=self.f_sm.render(("! " if status=="open" else "✓ " if status=="complete" else "… ")+caverns.CONTACTS[contact.kind],True,GOLD)
            self.screen.blit(label,label.get_rect(midbottom=(r.centerx,r.bottom-109)))
        for door in self.level.get("secret_doors",()):door.draw(self.screen,shake_cam,cam_y,self.campaign)
        for chest in self.level.get("chests", ()):
            chest.draw(self.screen,shake_cam,cam_y,self.campaign.inventory.claimed(self.level["stage_id"],chest.id))
        for cache in self.level.get("gear_caches",()):
            cache.draw(self.screen,shake_cam,cam_y,self.campaign.inventory.claimed(cache.gear.stage,cache.gear.event))
        draw_camp(self.screen,self.level,self.campaign.story.party,self.player.char_id,shake_cam,cam_y,self.time_s)
        # Checkpoint
        cp = self.level["checkpoint"]
        cpx = cp.x - int(round(shake_cam))
        fcol = GREEN if self.level["checkpoint_active"] else (120, 118, 128)
        if self.room_return is None and -100<cpx<WIDTH+100:
            world_art.flag(self.screen,cpx+10,cp.y-round(cam_y),cp.height,fcol,self.time_s)

        g = self.level["goal"]
        gx = g.x - int(round(shake_cam))
        if self.room_return is None and -100<gx<WIDTH+100:
            world_art.flag(self.screen,gx+22,g.y-round(cam_y),g.height,GOLD,self.time_s,goal=True)

        def visible(rect,margin=80):
            return (rect.right>=shake_cam-margin and rect.left<=shake_cam+WIDTH+margin
                    and rect.bottom>=cam_y-margin and rect.top<=cam_y+HEIGHT+margin)
        from challenges import draw as draw_challenges
        draw_challenges(self.screen,self.level,shake_cam,cam_y)
        siege.draw(self.screen,self.level,shake_cam,cam_y)
        expeditions.draw(self.screen,self.level,shake_cam,cam_y)
        import island
        island.draw(self.screen,self.level,shake_cam,cam_y)
        for hz in self.level["hazards"]:
            if visible(hz.rect):hz.draw(self.screen,shake_cam,cam_y)
        for pk in self.level["pickups"]:
            if not pk.collected and visible(pk.rect):pk.draw(self.screen,shake_cam,cam_y)
        npc=self.level.get("npc")
        if npc:
            r=npc["rect"].move(-round(shake_cam),-round(cam_y))
            if -100<r.centerx<WIDTH+100:
                # Pequena lanterna de acampamento e personagem sem colisão.
                pygame.draw.ellipse(self.screen,(43,39,33),(r.x-20,r.bottom-6,r.width+40,12))
                identity=npc_cast.field(self.level["stage_id"])
                image=npc_sprite(identity,world_size(identity),self.time_s,self.nearby_npc())
                self.screen.blit(image,image.get_rect(midbottom=(r.centerx,r.bottom)))
                state=self.campaign.journal.status(self.level["stage_id"])
                marker=self.f_ui.render("!" if state=="open" else "✓" if state=="complete" else "…",True,GOLD)
                self.screen.blit(marker,(r.centerx-marker.get_width()//2,r.top-28))
                if self.nearby_npc() and self.state=="PLAY":
                    label=self.f_sm.render("R • "+npc_cast.name(identity),True,WHITE)
                    box=label.get_rect(midbottom=(r.centerx,r.top-30)).inflate(14,8)
                    pygame.draw.rect(self.screen,UI_BG,box,border_radius=5)
                    self.screen.blit(label,label.get_rect(center=box.center))
        for en in self.level["enemies"]:
            if visible(en.rect):
                en.draw(self.screen, shake_cam,cam_y)
        for pr in self.projectiles:
            if visible(pr.rect):pr.draw(self.screen,shake_cam,cam_y)
        draw_appearances(self.screen,self.party_session,shake_cam,cam_y,self.player)
        if getattr(self.player,"gliding",False):
            x=self.player.rect.centerx-round(shake_cam);y=self.player.rect.top-round(cam_y)
            pygame.draw.polygon(self.screen,(78,126,141),[(x-44,y+12),(x,y-19),(x+44,y+12),(x,y+1)])
            pygame.draw.lines(self.screen,(202,183,112),False,[(x-44,y+12),(x,y-19),(x+44,y+12)],3)
            pygame.draw.line(self.screen,(145,114,71),(x-31,y+8),(x+31,y+8),3)
        self.player.draw(self.screen, shake_cam,cam_y)
        for pt in self.particles:
            if shake_cam-20<=pt.x<=shake_cam+WIDTH+20:pt.draw(self.screen,shake_cam,cam_y)

        if self.room_return is None and not self.low_effects and st["theme"] == "deep_forest":
            forest_art.draw_foreground(self.screen,shake_cam,sheltered)
        elif self.room_return is None and not self.low_effects:
            world_art.foreground(self.screen,st["theme"],shake_cam,self.time_s,sheltered)
        if self.room_return is None:
            for m in self.motes[::3] if self.low_effects else self.motes:
                m.draw(self.screen)
        if self.weather and self.room_return is None:
            self.weather.draw(self.screen,sheltered,low_effects=self.low_effects)
        if self.state != "CELEBRATE":
            for ft in self.floating_texts:
                ft.draw(self.screen, self.f_pop, shake_cam,cam_y)
        else:
            # Sem HUD ou avisos sobrepostos à pequena cena de saída.
            return

        # HUD: recursos e habilidades legíveis sem sobrepor o cenário.
        p = self.player
        hud_rect = pygame.Rect(16, 14, 454, 186 if p.cfg.get("primary_name") else 164)
        pygame.draw.rect(self.screen, UI_BG, hud_rect, border_radius=10)
        pygame.draw.rect(self.screen, UI_BORDER, hud_rect, 2, border_radius=10)
        pbox = pygame.Rect(26, 29, 56, 56)
        pygame.draw.rect(self.screen, (36, 42, 54), pbox, border_radius=8)
        pygame.draw.rect(self.screen, GOLD, pbox, 1, border_radius=8)
        if self.portrait:
            self.screen.blit(self.portrait, (28, 31))
        pct = max(0,min(100,int(100 * p.rect.centerx / self.level["width"])))
        location = "Expedição" if self.level.get("bonus_id") else "Subterrâneo" if self.room_return else f"Fase {st['id']}/{len(STAGE_INFO)} ({pct}%)"
        self.screen.blit(self.f_ui.render(f"{p.cfg['name']} Nv.{p.level} • {location}", True, GOLD), (92, 22))

        def gauge(y, value, maximum, col, label):
            r = pygame.Rect(92, y, 205, 19)
            pygame.draw.rect(self.screen, (42, 43, 49), r, border_radius=4)
            fill = r.copy()
            fill.width = round(r.width * max(0, min(1, value/maximum)))
            if fill.width:
                pygame.draw.rect(self.screen, col, fill, border_radius=4)
            pygame.draw.rect(self.screen, (80, 80, 78), r, 1, border_radius=4)
            txt = self.f_sm.render(f"{label} {int(value)}/{int(maximum)}", True, WHITE)
            self.screen.blit(txt, (r.centerx-txt.get_width()//2, r.centery-txt.get_height()//2))
        gauge(49, p.hp, p.max_hp, GREEN if p.hp/p.max_hp > .3 else RED, "Vida")
        gauge(74, p.stamina, p.max_stamina, TEAL if p.stamina >= p.cfg["dodge_cost"] else (155, 108, 50), "Stamina")
        xp, xp_target = self.campaign.progress.bar(p.char_id)
        if p.level < MAX_LEVEL:
            gauge(99, xp, xp_target, (63, 124, 145), "XP")
        else:
            self.screen.blit(self.f_sm.render("Nível máximo", True, GOLD), (92, 99))
        inv = self.campaign.inventory
        for kind, value, x, y in (
            ("coin",f"{inv.coins} moedas",307,48),
            ("scroll",f"{inv.scrolls} relatos",307,73),
            ("bandage",f"1: {inv.supplies['bandage']}",307,98),
            ("tonic",f"2: {inv.supplies['tonic']}",386,98),
        ):
            self.screen.blit(item_symbol(kind,23),(x,y))
            self.screen.blit(self.f_sm.render(value,True,WHITE),(x+24,y+3))
        remaining=p.supply_cd["bandage"]
        ratio=max(0.,min(1.,1-remaining/7.))
        pygame.draw.rect(self.screen,(49,53,60),(307,123,145,7),border_radius=3)
        if ratio:pygame.draw.rect(self.screen, GREEN if remaining<=0 else GOLD,(307,123,max(1,round(145*ratio)),7),border_radius=3)
        self.screen.blit(self.f_sm.render(f"Kit: {remaining:.1f}s" if remaining>0 else "Kit: pronto" if inv.supplies["bandage"] else "Kit: vazio", True, GOLD if remaining>0 else GREEN if inv.supplies["bandage"] else WHITE),(307,131))
        self.screen.blit(self.f_sm.render(f"Pontos: {p.score}", True, WHITE), (310, 149))
        if inv.has_key(self.level["stage_id"]):
            self.screen.blit(item_symbol("key",24),(29,124))
            self.screen.blit(self.f_sm.render("1",True,GOLD),(57,128))
        for i in range(3):
            pygame.draw.circle(self.screen, GOLD if i < p.combo_step else (67, 70, 80),
                               (37+i*15, 106), 5)

        def ability(label, ready, x, y):
            self.screen.blit(self.f_sm.render(label, True, (154, 215, 181) if ready else (164, 158, 145)), (x, y))

        dodge_ready = p.dash_cd <= 0 and p.stamina >= p.cfg["dodge_cost"]
        defense_key="E" if p.control_scheme=="modern" else "Dir."
        attack_key="Dir." if p.control_scheme=="modern" else "E"
        if p.char_id == "forty":
            primary = defense_key+" Guarda" if not p.blocking else defense_key+" Guardando"
            primary_ready = not p.guard_locked and p.stamina >= p.cfg["guard_cost"]
        else:
            primary = f"Q/{defense_key} Esquiva ({p.cfg['dodge_cost']})"
            primary_ready = dodge_ready
            if p.dash_cd > 0:
                primary += f" {p.dash_cd:.1f}s"
        ability(primary, primary_ready, 92, 126)
        secondary = f"{attack_key} {p.cfg['secondary_name']}"
        secondary += f" {p.secondary_cd:.1f}s" if p.secondary_cd > 0 else f" ({p.cfg['secondary_cost']})"
        ability(secondary, p.secondary_cd <= 0 and p.stamina >= p.cfg["secondary_cost"], 92, 148)
        if p.cfg.get("primary_name"):
            ability("F • "+p.cfg["primary_name"],p.attack_timer<=0,92,170)
        if p.cfg.get("ultimate_unlocked"):
            from crafting import ULTIMATE_COST
            ability("X Ultimate"+(f" {p.ultimate_cd:.0f}s" if p.ultimate_cd>0 else ""),p.ultimate_cd<=0 and p.stamina>=ULTIMATE_COST[p.char_id],305,170)
        if p.char_id == "forty":
            ability(f"Q Esquiva ({p.cfg['dodge_cost']})", dodge_ready, 305, 126)
        boss = next((enemy for enemy in self.level["enemies"] if enemy.kind=="nogard_boss"
                     and abs(enemy.rect.centerx-p.rect.centerx)<850),None)
        if boss:
            bar = pygame.Rect(495,140,410,21)
            pygame.draw.rect(self.screen,UI_BG,bar,border_radius=5)
            fill = bar.copy()
            fill.width = round(bar.width*max(0,boss.hp/boss.max_hp))
            if fill.width:pygame.draw.rect(self.screen,RED,fill,border_radius=5)
            pygame.draw.rect(self.screen,UI_BORDER,bar,1,border_radius=5)
            phase = boss.boss_phase
            count=3 if boss.boss_spec and boss.boss_spec.phase3_patterns else 2
            label = self.f_sm.render(f"{boss.boss_name} • {phase}/{count}",True,GOLD)
            self.screen.blit(label,(bar.centerx-label.get_width()//2,bar.y-21))
            if boss.ai_state=="windup":
                pattern = {"sweep":"Varredura","charge":"Investida","volley":"Rajada","shockwave":"Onda rasteira • salte","crossfire":"Onda e rajada • salte, depois abaixe"}.get(boss.attack_pattern,"")
                hint = self.f_sm.render(pattern,True,GOLD)
                self.screen.blit(hint,(bar.centerx-hint.get_width()//2,bar.bottom+5))
        if p.notice_timer > 0:
            notice = self.f_ui.render(p.combat_notice, True, GOLD)
            self.screen.blit(notice, (16, 210 if p.cfg.get("primary_name") else 188))
        if self.level_up_timer > 0:
            toast = self.f_ui.render(f"NÍVEL {p.level}! Vida, ataque e stamina +", True, GOLD)
            self.screen.blit(toast, (16, 236 if p.cfg.get("primary_name") else 214))
        stage=self.level["stage_id"]
        journal=self.campaign.journal
        tracked=getattr(self.campaign,"tracked_stage",None)
        tracked=tracked if tracked in journal.accepted and tracked not in journal.completed else stage
        pin=getattr(self.campaign,"tracked_entry",None)
        pinned=None
        if pin and self.state=="PLAY":
            from journal_entries import entries
            # Resolva o registro somente quando o inventário ou diário mudar.
            signature=(tuple(pin),len(self.campaign.inventory._claimed),sum(len(v) for v in journal.facts.values()),len(journal.completed),len(self.campaign.completed))
            cached=getattr(self,"_pin_cache",None)
            if not cached or cached[0]!=signature:
                cached=(signature,next((r for r in entries(self.campaign) if r.identity==pin and r.pinnable),None))
                self._pin_cache=cached
            pinned=cached[1]
            if pinned and pinned.kind!="local":
                box=pygame.Rect(WIDTH-358,106,340,106)
                pygame.draw.rect(self.screen,UI_BG,box,border_radius=7);pygame.draw.rect(self.screen,UI_BORDER,box,1,border_radius=7)
                self.screen.blit(self.f_sm.render(f"Fixada • Fase {pinned.stage} • J",True,GOLD),(box.x+10,box.y+8))
                for i,line in enumerate((pinned.title,"Retorne ao contato" if pinned.status=="ready" else "Consulte os objetivos no Diário")):
                    while self.f_sm.size(line)[0]>box.w-20:line=line[:-4]+"..."
                    self.screen.blit(self.f_sm.render(line,True,WHITE),(box.x+10,box.y+34+i*24))
        if not (pinned and pinned.kind!="local") and not self.level.get("bonus_id") and tracked in journal.accepted and tracked not in journal.completed:
            q=QUESTS[tracked]
            box=pygame.Rect(WIDTH-318,106,300,88)
            pygame.draw.rect(self.screen,UI_BG,box,border_radius=7)
            pygame.draw.rect(self.screen,UI_BORDER,box,1,border_radius=7)
            self.screen.blit(self.f_sm.render(f"{'Fixada' if getattr(self.campaign,'tracked_stage',None)==tracked else 'Secundária'} • Fase {tracked} • J",True,GOLD),(box.x+10,box.y+8))
            for i,(event,label) in enumerate(q.objectives):
                done=event in journal.facts[tracked]
                self.screen.blit(self.f_sm.render(("OK • " if done else "— ")+label,True,GREEN if done else WHITE),(box.x+10,box.y+32+i*22))
        if self.room_return is None:
            from quests import main_objective
            main_label=("CONCLUÍDA • " if self.campaign.node_for_stage(stage) in self.campaign.completed else "PRINCIPAL • ")+main_objective(stage)
            if self.level.get("bonus_id"):
                e=expeditions.BY_ID[self.level["bonus_id"]]
                main_label="EXPEDIÇÃO • "+e.name
                extra={"cart":"Embarque e espere o carrinho chegar à margem","flood":f"Fôlego: {self.level['breath']:.1f}s • suba!","glide":f"ESPAÇO no ar • planagem {getattr(p,'glide_meter',8.):.1f}s","storm":"Avance com a tempestade • não fique para trás"}[e.mode]
                info=self.f_sm.render(extra,True,WHITE);self.screen.blit(info,(WIDTH-info.get_width()-18,108))
            if not self.level.get("bonus_id"):
                extra=island.hint(self.level,p)
                if extra:
                    info=self.f_sm.render(extra,True,WHITE);self.screen.blit(info,(WIDTH-info.get_width()-18,108))
            label=self.f_sm.render(main_label,True,GOLD)
            self.screen.blit(label,(WIDTH-label.get_width()-18,84))
        if self.quest_notice_timer>0:
            toast=self.f_sm.render(self.quest_notice,True,GOLD) if self.level.get("bonus_id") else self.f_ui.render(self.quest_notice,True,GOLD)
            if self.quest_notice.startswith("Placa • "):
                box=toast.get_rect(midtop=(WIDTH//2,209)).inflate(26,16)
                pygame.draw.rect(self.screen,UI_BG,box,border_radius=8)
                pygame.draw.rect(self.screen,UI_BORDER,box,1,border_radius=8)
            self.screen.blit(toast,(WIDTH//2-toast.get_width()//2,209))
        if self.hint_timer > 0:
            alpha = min(255, int(255 * min(1.0, self.hint_timer / 2.0)))
            for i, text in enumerate(("WASD mover • Mouse Esq./F atacar • Mouse Dir. "+("secundário" if p.control_scheme=="modern" else "especial"),
                                      ("E especial" if p.control_scheme=="modern" else "E secundário")+" • Q esquiva • Shift guarda • ESC pausa • M som",
                                      "S observar passagens baixas • R interagir • J diário • I inventário")):
                ctrl = self.f_sm.render(text, True, WHITE)
                ctrl.set_alpha(alpha)
                self.screen.blit(ctrl, (WIDTH - ctrl.get_width() - 18, 18 + 23*i))

        if self.state == "PLAY":
            slots=self.support_slots()
            if slots:
                from party_hud import draw_support_hud
                blocked=(p.hp<=0 or self.room_return is not None or in_camp(self.level,p)
                         or p.attachment is not None or p.dash_timer>0)
                draw_support_hud(self.screen,self.f_sm,make_portrait,slots,self.party_session,p,
                                 pygame.mouse.get_pos(),blocked)
            obj = self.nearby_exploration()
            hint = None
            if p.attachment is not None:
                if isinstance(obj,Ladder):
                    hint = ("W+A/D • desembarcar ou saltar • ESPAÇO+A/D • salto" if p.rect.bottom<=obj.top else
                            "W/S subir/descer • A/D soltar • ESPAÇO+A/D saltar")
                else:
                    hint = "ESPAÇO saltar • R soltar"
            elif isinstance(obj,hero_gear.GearCache):
                hint="Achado recolhido" if self.campaign.inventory.claimed(obj.gear.stage,obj.gear.event) else "R • "+obj.gear.name+" ("+CHARACTERS[obj.gear.hero]["name"]+")"
            elif isinstance(obj, Chest):
                inv = self.campaign.inventory
                stage = self.level["stage_id"]
                if inv.claimed(stage,obj.id):
                    hint = "Baú vazio"
                elif obj.locked and not (inv.claimed(stage,obj.key_event) if obj.key_event else inv.has_key(stage)):
                    hint = "R • Baú trancado (chave desta fase)"
                else:
                    hint = "R • Abrir baú" + (" com chave" if obj.locked else "")
            elif isinstance(obj, HiddenDoor):
                hint=obj.secret.hint(self.campaign,p.char_id)
            elif isinstance(obj,caverns.CaveExit):
                hint="R • Saída alternativa" if obj.unlocked(self.campaign,self.level["stage_id"]) else "R • Saída alternativa trancada"
            elif isinstance(obj,underworld.Spring):
                hint="R • Impulsionar até a superfície"
            elif isinstance(obj, Portal):
                hint = ("R • Saída alternativa" if inv.claimed(stage,"cavern:exit:key") else "R • Saída alternativa trancada") if obj.id.startswith("site:") else "R • "+obj.name
            elif obj is not None:
                hint = "W/S • Subir/descer" if isinstance(obj, Ladder) else "Pule para agarrar • W/Espaço para soltar"
            action=next((a for a in self.level.get("quest_actions",()) if stage in self.campaign.journal.accepted and a.nearby(p)),None)
            if action:hint="R • "+("Investigar " if stage==11 and action.event=="action:activate" else "Ativar " if action.event=="action:activate" else "Falar com ")+action.label
            actor=field_quests.nearby_actor(self.level,p,self.campaign)
            if actor:hint="R • "+actor[0].target+" (missão secundária)"
            contact=caverns.nearby_contact(self.level,p)
            if contact and p.attachment is None:hint="R • "+caverns.CONTACTS[contact.kind]+" (missão secundária)"
            if in_camp(self.level,p):hint="R • Acampamento do grupo"
            if not hint and not self.nearby_npc():
                from ambient_story import nearby_sign,nearby_civil,nearby_devotion,nearby_inspection
                if nearby_devotion(self.level,p):hint="R • Visitar "+nearby_devotion(self.level,p).label
                elif (civil:=nearby_civil(self.level,p)):hint="R • Conversar com "+npc_cast.name(npc_cast.civil(stage,civil.label))
                elif nearby_inspection(self.level,p):
                    mark=nearby_inspection(self.level,p);hint="R • Inspecionar "+(mark.label[:55] or "reserva")
                elif nearby_sign(self.level,p):hint="R • Ler placa"
            if hint:
                label = self.f_ui.render(hint, True, GOLD)
                box = label.get_rect(center=(WIDTH//2, HEIGHT-52)).inflate(24,14)
                pygame.draw.rect(self.screen, UI_BG, box, border_radius=8)
                pygame.draw.rect(self.screen, UI_BORDER, box, 1, border_radius=8)
                self.screen.blit(label, label.get_rect(center=box.center))
        if self.fade_alpha > 0:
            fv = self.overlay_surface
            fv.fill((12, 14, 18, int(self.fade_alpha)))
            self.screen.blit(fv, (0, 0))

    def open_loadout(self):
        self.loadout_return=self.state
        self.loadout_hero=self.player.char_id if self.state in ("PLAY","CAMP") else CHAR_ORDER[self.selected_char_idx]
        self.loadout_idx=0
        self.loadout_chest=False
        self.loadout_skills=False
        self.loadout_reserve=False
        self.loadout_notice=""
        if self.state in ("PLAY","CAMP"):self.player.attack_buffered=False
        self.state="LOADOUT"
        self.sounds.set_rain_volume(0.)

    def loadout_options(self):
        from equipment_view import options
        return options(self.campaign.inventory,self.loadout_hero,getattr(self,"loadout_reserve",False))

    def equip_loadout(self):
        if getattr(self,"loadout_skills",False):return
        from equipment_view import equip
        inv=self.campaign.inventory
        rows=self.loadout_options()
        if not rows:return
        equip(inv,self.loadout_hero,rows[min(self.loadout_idx,len(rows)-1)])
        self.loadout_idx=max(0,min(self.loadout_idx,len(self.loadout_options())-1))
        if self.loadout_return in ("PLAY","CAMP") and self.player.char_id==self.loadout_hero:
            self.player.refresh_equipment(inv.stat_bonuses(self.loadout_hero),inv.loadout(self.loadout_hero))
        self.save_campaign()

    def click_loadout(self,pos):
        from equipment_view import click_target,slot_row,PAGE_SIZE
        rows=self.loadout_options()
        action,value=click_target(pos,self.loadout_idx,len(rows))
        if action=="back":self.state=self.loadout_return
        elif action in ("prev_hero","next_hero"):
            party=self.campaign.story.party
            self.loadout_hero=party[(party.index(self.loadout_hero)+(-1 if action=="prev_hero" else 1))%len(party)]
            self.loadout_idx=0
        elif action=="forge":self.open_forge()
        elif action in ("equipment","chest","skills","reserve"):
            self.loadout_chest=action=="chest";self.loadout_skills=action=="skills";self.loadout_reserve=action=="reserve";self.loadout_idx=0
        elif action=="slot":
            self.loadout_reserve=False;rows=self.loadout_options()
            row=slot_row(self.campaign.inventory,self.loadout_hero,value)
            slot=row[0]
            self.loadout_idx=next((i for i,r in enumerate(rows) if r[:2]==row[:2]),next((i for i,r in enumerate(rows) if r[0]==slot),0))
            self.loadout_chest=False;self.loadout_skills=False
        elif not self.loadout_chest and not self.loadout_skills:
            if action=="row":self.loadout_idx=value
            elif action=="prev_page":self.loadout_idx=max(0,self.loadout_idx-PAGE_SIZE)
            elif action=="next_page":self.loadout_idx=max(0,min(len(rows)-1,self.loadout_idx+PAGE_SIZE))
            elif action=="equip":self.equip_loadout()

    def draw_loadout(self):
        from equipment_view import draw
        draw(self.screen,self.campaign,self.loadout_hero,self.loadout_idx,self.f_ui,self.f_sm,self.loadout_chest,self.loadout_notice,self.loadout_skills,getattr(self,"loadout_reserve",False))

    def open_forge(self):
        if self.loadout_return=="PLAY" and not in_camp(self.level,self.player):
            self.loadout_notice="Oficina disponível no acampamento ou fora da fase."
            return False
        self.forge_idx=0;self.forge_message="";self.state="FORGE"
        return True

    def forge_cycle(self,step):
        party=self.campaign.story.party
        self.loadout_hero=party[(party.index(self.loadout_hero)+step)%len(party)]
        self.forge_idx=self.loadout_idx=0;self.forge_message=""

    def forge_action(self):
        from forge_view import rows,perform
        items=rows(self.campaign.inventory,self.loadout_hero)
        ok,self.forge_message=perform(self.campaign,self.loadout_hero,items[self.forge_idx%len(items)])
        if ok:
            inv=self.campaign.inventory
            if self.loadout_return in ("PLAY","CAMP") and self.player.char_id==self.loadout_hero:self.player.refresh_equipment(inv.stat_bonuses(self.loadout_hero),inv.loadout(self.loadout_hero))
            self.save_campaign();self.sounds.play("pickup")
        return ok

    def click_forge(self,pos):
        from forge_view import rows,click,PAGE
        items=rows(self.campaign.inventory,self.loadout_hero)
        action,value=click(pos,self.forge_idx,len(items))
        if action=="back":self.state="LOADOUT"
        elif action=="prev":self.forge_cycle(-1)
        elif action=="next":self.forge_cycle(1)
        elif action=="confirm":self.forge_action()
        elif action=="row":self.forge_idx=value;self.forge_message=""
        elif action=="prev_page":self.forge_idx=max(0,self.forge_idx-PAGE)
        elif action=="next_page":self.forge_idx=min(len(items)-1,self.forge_idx+PAGE)

    def draw_pause(self):
        ov = self.overlay_surface
        ov.fill((10, 12, 18, 185))
        self.screen.blit(ov, (0, 0))
        t = self.f_title.render("PAUSA", True, GOLD)
        self.screen.blit(t, (WIDTH // 2 - t.get_width() // 2, 210))
        for i, opt in enumerate(["Continuar", "Reiniciar Fase", "Voltar ao mapa", "Controles: "+("Ação (mouse dir. secundário)" if self.player.control_scheme=="modern" else "Clássico (E secundário)")]):
            col = GOLD if i == self.pause_idx else WHITE
            lbl = self.f_sub.render(("> " if i == self.pause_idx else "  ") + opt, True, col)
            self.screen.blit(lbl, (WIDTH // 2 - lbl.get_width() // 2, 310 + i * 54))
        hint=self.f_sm.render("F5 salva a campanha • F2 alterna gráficos • retomada pelo mapa",True,WHITE)
        self.screen.blit(hint,hint.get_rect(center=(WIDTH//2,570)))

    def draw_overlay(self, title, subtitle, prompt):
        ov = self.overlay_surface
        ov.fill((12, 14, 20, 190))
        self.screen.blit(ov, (0, 0))
        t = self.f_title.render(title, True, GOLD)
        s = self.f_sub.render(subtitle, True, WHITE)
        p = self.f_ui.render(prompt, True, (220, 212, 188))
        self.screen.blit(t, (WIDTH // 2 - t.get_width() // 2, 250))
        self.screen.blit(s, (WIDTH // 2 - s.get_width() // 2, 330))
        self.screen.blit(p, (WIDTH // 2 - p.get_width() // 2, 415))

    def run(self):
        step = 1.0 / FPS
        accumulator = 0.0
        while True:
            elapsed = self.clock.tick(30 if self.low_effects else FPS)
            self.performance.record(elapsed)
            accumulator += min(0.10, elapsed / 1000.0)
            self.handle_events()
            while accumulator >= step:
                self.update(step)
                accumulator -= step

            if self.state == "TITLE":
                self.draw_title()
            elif self.state=="CONFIRM_NEW":
                self.draw_title()
                self.draw_overlay("NOVA CAMPANHA?", "O progresso do espaço atual será substituído.", "ENTER confirmar • ESC cancelar")
            elif self.state in ("MAP","REVISIT"):
                self.map_view.draw(self.screen,self.campaign,self.site_focus,CHAR_ORDER[self.selected_char_idx])
                if self.state=="REVISIT":self.draw_overlay("REVISITAR FASE","Escolha o ponto de partida","1 / ENTER • Início   |   2 • Acampamento central   |   ESC • Voltar")
            elif self.state == "TEST_CONSOLE":
                self.map_view.draw(self.screen,self.campaign,self.site_focus,CHAR_ORDER[self.selected_char_idx])
                self.test_console.draw(self.screen,self.campaign,self.time_s)
            elif self.state == "EPILOGUE":
                self.epilogue_view.draw(self.screen,self.time_s)
            elif self.state == "SUMMARY":
                self.journey_view.draw(self.screen,self.campaign,self.time_s)
            elif self.state == "DIALOGUE":
                if self.dialogue_return=="CAMP":self.draw_play()
                else:self.map_view.draw(self.screen,self.campaign,self.site_focus,CHAR_ORDER[self.selected_char_idx])
                self.dialogue_view.draw(self.screen, self.dialogue, self.dialogue_index, self.time_s,self.dialogue_choice())
            elif self.state in ("SETTLEMENT","SETTLEMENT_DIALOGUE"):
                self.settlement_view.draw(self.screen,self.street,CHAR_ORDER[self.selected_char_idx],self.campaign,self.time_s)
                if self.state=="SETTLEMENT" and getattr(self,"settlement_reward_notice",""):
                    label=self.f_sm.render(self.settlement_reward_notice,True,GOLD)
                    self.screen.blit(label,(WIDTH//2-label.get_width()//2,105))
                if self.state=="SETTLEMENT_DIALOGUE":
                    self.dialogue_view.draw(self.screen,self.dialogue,self.dialogue_index,self.time_s,self.dialogue_choice())
            elif self.state == "FIELD_DIALOGUE":
                self.draw_play()
                self.dialogue_view.draw(self.screen,self.dialogue,self.dialogue_index,self.time_s,self.dialogue_choice())
            elif self.state=="DOCUMENT":
                if getattr(self,"document_return","PLAY")=="SETTLEMENT":
                    self.settlement_view.draw(self.screen,self.street,CHAR_ORDER[self.selected_char_idx],self.campaign,self.time_s)
                else:self.draw_play()
                from document_view import draw
                draw(self.screen,self.document_queue[0])
            elif self.state == "JOURNAL":
                self.journal_view.draw(self.screen,self.campaign,self.journal_focus,self.journal_discoveries)
            elif self.state == "SELECT":
                self.draw_select()
            elif self.state == "PARTY":
                self.draw_select(party_only=True)
            elif self.state == "SHOP":
                self.refresh_shop()
                self.inventory_view.draw(self.screen,self.campaign,CHAR_ORDER[self.selected_char_idx],self.shop_focus,self.shop_message)
            elif self.state in ("PLAY","CELEBRATE"):
                self.draw_play()
            elif self.state == "CAMP":
                self.draw_play()
                self.camp_view.draw(self.screen,self.campaign,self.player,self.party_session,self.camp_focus,self.camp_lines)
            elif self.state == "EXPEDITION_CHOICE":
                self.settlement_view.draw(self.screen,self.street,CHAR_ORDER[self.selected_char_idx],self.campaign,self.time_s)
                e=expeditions.BY_ID[self.expedition_choice]
                self.draw_overlay("DESTINO DO REGISTRO",f"1 • Pacto: 15% em {SITE_BY_ID[e.market].name} + provisões","2 • Guardar: 180 moedas e 2 relíquias • ESC adiar")
            elif self.state == "BONUS_CLEAR":
                self.draw_play()
                e=expeditions.BY_ID[self.level["bonus_id"]]
                self.draw_overlay("EXPEDIÇÃO CONCLUÍDA",hero_gear.BY_ID[e.gear].name+" • volte ao contato" if self.bonus_first else "Local revisitado • recompensas já recebidas","ENTER • mapa")
            elif self.state == "LOADOUT":
                self.draw_loadout()
            elif self.state=="FORGE":
                from forge_view import draw
                draw(self.screen,self.campaign,self.loadout_hero,self.forge_idx,self.forge_message,self.f_ui,self.f_sm)
            elif self.state == "EXIT_CONFIRM":
                self.draw_play()
                self.draw_overlay("SAÍDA ALTERNATIVA", "Descobrir um local secreto sem concluir a fase?", "ENTER atravessar • ESC continuar explorando")
            elif self.state == "PAUSE":
                self.draw_play()
                self.draw_pause()
            elif self.state == "STAGE_CLEAR":
                self.draw_play()
                st = STAGE_INFO[self.stage_idx]
                self.draw_overlay(
                    "FASE CONCLUÍDA",
                    f"+{self.last_reward} pontos • +{self.attempt_xp} XP do grupo • +{self.attempt_coins} moedas",
                    "ENTER para continuar" if self.campaign.story.clear_scene(st["id"]) else "ENTER para voltar ao mapa"
                )
                if getattr(self,"training_reward",0):
                    txt=self.f_sm.render(f"Treino de regresso: +{self.training_reward} XP (incluídos acima)",True,GOLD)
                    self.screen.blit(txt,txt.get_rect(center=(WIDTH//2,402)))
                if self.mastery_rewards:
                    amount=sum(n for _,n in self.mastery_rewards)
                    txt=self.f_sm.render(f"Marcos de domínio alcançados • +{amount} moedas (incluídas acima) • J / TAB",True,GOLD)
                    self.screen.blit(txt,txt.get_rect(center=(WIDTH//2,375)))
            elif self.state == "GAME_OVER":
                self.draw_play()
                sub = "Voltando ao Checkpoint!" if (self.level and self.level["checkpoint_active"]) else "A linha de defesa caiu neste trecho."
                self.draw_overlay("DERROTA", sub, "ENTER tentar novamente • ESC mapa")

            if self.save_notice_timer>0 and self.save_notice:
                label=self.f_sm.render(self.save_notice,True,GOLD)
                box=label.get_rect(midbottom=(WIDTH//2,HEIGHT-6)).inflate(18,8)
                pygame.draw.rect(self.screen,UI_BG,box,border_radius=5)
                self.screen.blit(label,label.get_rect(center=box.center))
            if self.performance.enabled:
                diagnostic=self.f_sm.render(self.performance.label(),True,WHITE)
                box=diagnostic.get_rect(bottomleft=(8,HEIGHT-8)).inflate(12,8)
                pygame.draw.rect(self.screen,UI_BG,box,border_radius=4)
                self.screen.blit(diagnostic,diagnostic.get_rect(center=box.center))
            pygame.display.flip()


if __name__ == "__main__":
    Game(art_preview="--art-preview" in sys.argv[1:],save_path=default_path()).run()
