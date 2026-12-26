"""Regressões de recrutamento: visibilidade, progresso e saves antigos."""
import unittest
from campaign import Campaign
from narrative import RECRUITS,finish,journal,recruit_scene
from settlements import SITE_BY_ID
from story import FORM,forty_scene
from savegame import snapshot,restore

class RecruitmentJournal(unittest.TestCase):
    def setUp(self):
        self.c=Campaign()
        self.c.story.finish(forty_scene(2))
        self.c.story.finish(FORM)

    def entry(self,c,title):
        rows=[r for r in journal(c) if r.title==title]
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0].category,"Secundárias")
        self.assertEqual(rows[0].kind,"recruit")
        return rows[0]

    def test_both_recruitments_progress_and_legacy_save(self):
        c=self.c
        for h,(site,a,st,event,title,*_) in RECRUITS.items():
            with self.subTest(hero=h):
                local=SITE_BY_ID[site]
                c.inventory.mark(a,"site:"+site+":discover")
                self.assertFalse(any(r.title==title for r in journal(c)))
                lead=recruit_scene(c,local,"happidoh")
                self.assertEqual(lead.id,"lead:"+h)
                self.assertIn("Missão secundária",finish(c,local,lead))
                r=self.entry(c,title)
                self.assertEqual(r.status,"active")
                self.assertTrue(r.pinnable)
                self.assertIn(local.name,r.body)
                self.assertEqual(r.stage,st)
                self.assertIn("Fase "+str(st),r.body)
                c.tracked_entry=r.identity
                saved=restore(snapshot(c,"happidoh"))[0]
                self.assertEqual(self.entry(saved,title),r)
                self.assertEqual(saved.tracked_entry,r.identity)
                c.inventory.mark(st,event)
                ready=self.entry(c,title)
                self.assertEqual(ready.status,"ready")
                self.assertEqual(ready.identity,r.identity)
                self.assertTrue(ready.pinnable)
                self.assertIn("Livro encontrado",ready.body)
                finish(c,local,recruit_scene(c,local,"happidoh"))
                self.assertIn(h,c.story.party)
                done=self.entry(c,title)
                self.assertEqual(done.status,"complete")
                self.assertFalse(done.pinnable)
                self.assertEqual(done.identity,r.identity)
                self.assertEqual(self.entry(restore(snapshot(c,"happidoh"))[0],title),done)

    def test_book_before_contact_and_direct_recruit(self):
        c=self.c
        for h,(site,a,st,event,title,*_) in RECRUITS.items():
            with self.subTest(hero=h):
                c.inventory.mark(a,"site:"+site+":discover")
                c.inventory.mark(st,event)
                self.assertFalse(any(r.title==title for r in journal(c)))
                local=SITE_BY_ID[site]
                scene=recruit_scene(c,local,"happidoh")
                self.assertEqual(scene.recruit,h)
                finish(c,local,scene)
                self.assertEqual(self.entry(c,title).status,"complete")
