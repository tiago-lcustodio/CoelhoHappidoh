"""Identidades locais independentes das chaves de missões e recrutamentos."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
import npc_cast as cast
from campaign import Campaign
from constants import CHARACTERS
from settlements import SITES,SECRET_SITES,SITE_BY_ID
from house_culture import details
from quests import QUESTS
from narrative import RECRUITS,recruit_scene,finish,choices,remember
from story import FORM,forty_scene,Scene,Line
from compendium import articles,observe_text
from savegame import snapshot,restore

class Cast0912(unittest.TestCase):
    def test_cast_coverage_and_roles(self):
        self.assertEqual(len(set(cast.FIELD.values())),30)
        names=[]
        for stage,q in QUESTS.items():
            self.assertEqual(cast.role_of(cast.field(stage)),q.npc)
            names.append(cast.name(cast.field(stage)))
        self.assertEqual(len(names),len(set(names)))
        for s in (*SITES,*SECRET_SITES):
            for r in s.residents:
                self.assertEqual(cast.role_of(cast.street(s.id,r.key)),r.key)
            for x in (310,840,1490):
                self.assertEqual(cast.role_of(cast.house(s.id,x)),details(s,x)[1])
        self.assertNotEqual(cast.street("posto_leste","merchant_east"),cast.street("posto_brejo","merchant_east"))
        self.assertNotEqual(cast.house("posto_bosque",310),cast.house("tocas_bosque",310))
        self.assertGreater(len(cast.PEOPLE),90)

    def test_recruit_house_consistency(self):
        c=Campaign()
        self.assertEqual(CHARACTERS["neria"]["role"],"Guardatrilhas")
        self.assertEqual(CHARACTERS["liana"]["role"],"Ranger de Thaelorien")
        self.assertIsNone(cast.recruit_at(c,"posto_arenito",310))
        c.story.finish(forty_scene(2));c.story.finish(FORM)
        for h,(site,anchor,stage,event,*_) in RECRUITS.items():
            s=SITE_BY_ID[site]
            self.assertEqual(cast.recruit_at(c,site,310),h)
            self.assertIsNone(cast.recruit_at(c,site,840))
            self.assertIsNone(cast.recruit_at(c,site,1490))
            self.assertEqual(recruit_scene(c,s,"happidoh").lines[0].speaker,h)
            c.inventory.mark(stage,event)
            finish(c,s,recruit_scene(c,s,"happidoh"))
            self.assertIsNone(cast.recruit_at(c,site,310))

    def test_all_new_portraits_and_world_sprites(self):
        import pygame
        from portrait_view import cast_manifest,cast_photo,bust
        from npc_art import npc_sprite,world_size
        from hashlib import sha256
        pygame.init()
        try:
            pygame.display.set_mode((1280,720))
            ids={k for k in cast.PEOPLE if k.startswith("npc_")}
            self.assertEqual(set(cast_manifest()),ids)
            digests=set()
            for key in sorted(ids):
                with self.subTest(key=key):
                    pic=cast_photo(key)
                    self.assertIsNotNone(pic)
                    self.assertGreaterEqual(min(pic.get_size()),180)
                    img=bust(key,(160,194))
                    self.assertEqual(img.get_size(),(160,194))
                    digests.add(sha256(pygame.image.tobytes(img,"RGB")).hexdigest())
                    self.assertIsNotNone(npc_sprite(key,world_size(key),0))
            self.assertEqual(len(digests),len(ids))
        finally:pygame.quit()

    def test_individual_memory_and_codex(self):
        c=Campaign();a=cast.field(4);b=cast.field(10)
        self.assertNotEqual(a,b)
        sa=Scene("field:4","Contato","Local",(Line("lookout","Olá"),),cast=(("lookout",a),))
        sb=Scene("field:10","Contato","Local",(Line("lookout","Olá"),),cast=(("lookout",b),))
        _,opts=choices(sa,"happidoh",4,c)
        option=opts[0];remember(c,4,a,option.reply);c.inventory.mark(4,option.key)
        self.assertNotIn(option.label,[o.label for o in choices(sa,"happidoh",4,c)[1]])
        self.assertIn(option.label,[o.label for o in choices(sb,"happidoh",10,c)[1]])
        for st,i in ((4,a),(10,b)):observe_text(c,st,"Olá",i)
        c=restore(snapshot(c,"happidoh"))[0]
        titles={r.title for r in articles(c)}
        self.assertIn(cast.name(a),titles);self.assertIn(cast.name(b),titles)
        self.assertNotIn("Néria",titles);self.assertNotIn("Liana Meywood",titles)

if __name__=="__main__":unittest.main()
