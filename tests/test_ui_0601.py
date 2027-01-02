import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from unittest.mock import patch
import pygame
from main import Game
from campaign import Campaign
from equipment_view import options,equip,slot_row,equipped,row_state,SLOT_RECTS,ACTION,CHEST_TAB
from test_regressions import SilentSounds
from savegame import snapshot,restore

class Ui0601(unittest.TestCase):
    def test_real_slots_and_optional_removal(self):
        c=Campaign();i=c.inventory;h="happidoh";i.coins=500
        self.assertEqual(slot_row(i,h,"primary")[2],"Adaga do batedor")
        self.assertEqual(slot_row(i,h,"hp")[2],"Traje leve")
        self.assertEqual(slot_row(i,h,"stamina")[2],"Vazio")
        self.assertEqual(sum(r[2]=="Adaga do batedor" for r in options(i,h)),1)
        self.assertTrue(i.buy("weapon",h,c.story.party)[0])
        self.assertTrue(i.buy("armor",h,c.story.party)[0])
        self.assertTrue(i.buy("charm",h,c.story.party)[0])
        i.mark(4,"gear:h_bow")
        bow=next(r for r in options(i,h) if r[1]=="h_bow")
        self.assertTrue(equip(i,h,bow))
        self.assertEqual(slot_row(i,h,"primary")[2],"Arco do Batedor")
        reinforced=next(r for r in options(i,h) if r[1]=="weapon")
        self.assertEqual(row_state(i,h,reinforced),"Guardado • vendável")
        self.assertTrue(equip(i,h,reinforced))
        self.assertEqual(slot_row(i,h,"primary")[2],"Adaga reforçada")
        self.assertFalse(equipped(i,h,bow))
        for stat,key,expected in (("hp","armor","Traje leve"),("stamina","charm","Vazio")):
            self.assertTrue(equip(i,h,next(r for r in options(i,h) if r[1]==key)))
            self.assertEqual(slot_row(i,h,stat)[2],expected)
            self.assertIn(key,i.owned_catalog(h))
        self.assertEqual(slot_row(restore(snapshot(c,h))[0].inventory,h,"primary")[2],"Adaga reforçada")

    def test_journal_direct_filters_and_map_navigation(self):
        with patch("main.SoundManager",return_value=SilentSounds()):g=Game()
        try:
            c=g.campaign;c.journal.accept(1);c.inventory.mark(1,"chest:upper:map");c.inventory.mark(2,"chest:upper:map")
            g.state="MAP";g.open_journal();j=g.journal_view
            j.handle_click(dict(j.category_buttons())[2].center,c)
            self.assertTrue(j.filtered(c));self.assertTrue(all(r.category=="Secundárias" for r in j.filtered(c)))
            j.handle_click(j.filters["status"].center,c)
            j.handle_click(dict(j.dropdown_rects(c,"status"))[3].center,c)
            self.assertEqual(j.filtered(c),[])
            j.handle_click(j.clear.center,c)
            self.assertTrue(all(r.category!="Mapas" for r in j.filtered(c)))
            j.handle_click(j.filters["stage"].center,c)
            j.handle_click(dict(j.dropdown_rects(c,"stage"))[1].center,c)
            self.assertTrue(all(r.stage==1 for r in j.filtered(c)))
            j.handle_click(j.tabs["maps"].center,c)
            self.assertEqual(j.page,"maps")
            j.handle_key(pygame.K_RIGHT,c);self.assertEqual(j.map_index,1)
            j.draw(g.screen,c)
            j.handle_click(j.tabs["records"].center,c)
            self.assertEqual(j.stage_filter,1)
            j.draw(g.screen,c)
        finally:pygame.quit()

    def test_loadout_mouse_and_live_refresh(self):
        with patch("main.SoundManager",return_value=SilentSounds()):g=Game()
        try:
            g.start_stage();i=g.campaign.inventory;i.coins=500
            i.buy("armor","happidoh",g.campaign.story.party)
            g.open_loadout()
            g.click_loadout(SLOT_RECTS["hp"].center)
            g.click_loadout(ACTION.center)
            self.assertIsNone(i.equipped_for("happidoh","hp"))
            g.click_loadout(CHEST_TAB.center);self.assertTrue(g.loadout_chest)
            g.draw_loadout()
            g.click_loadout(SLOT_RECTS["primary"].center);self.assertFalse(g.loadout_chest)
            g.draw_loadout()
        finally:pygame.quit()
