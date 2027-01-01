// Tests automatiques en jeu. Seulement dans barony_test.exe : la version normale ne contient pas ce fichier.
// Choix du scenario par la variable d'environnement MODTEST (sanct, thana, temoin, menu).
#include "ui/Font.hpp"
#include "ui/GameUI.hpp"
#include "main.hpp"
#include "game.hpp"
#include "stat.hpp"
#include "entity.hpp"
#include "items.hpp"
#include "monster.hpp"
#include "net.hpp"
#include "player.hpp"
#include "menu.hpp"
#include "scores.hpp"
#include "shops.hpp"
#include "collision.hpp"
#include "magic/magic.hpp"
#include "interface/interface.hpp"
#include "ui/Frame.hpp"
#include "ui/Button.hpp"
#include "ui/Field.hpp"
#include "ui/MainMenu.hpp"
#include "mod_classes.hpp"
#include "book.hpp"
#include "files.hpp"
#include "mod_tools.hpp"
#include "engine/audio/sound.hpp"
#include <sstream>
#include <functional>
#include <map>
#include <memory>
#include <cmath>
#include "input.hpp"
#include "interface/ui.hpp"
#include <SDL_image.h>

extern std::string isolationReport, pendingShot; // isolation.cpp
int boulderCheckAgainstEntity(Entity* my, Entity* entity, bool ignoreInsideEntity);
void takePendingShot()
{
	glReadBuffer(GL_BACK);
	takeScreenshot(pendingShot.c_str());
}

void startFilm(const std::string& file, int w, int h); void stopFilm();
static void (*eachFilmFrame)() = nullptr; // la galerie y releve les sons
void grabFrame(std::string& pixels) { if ( eachFilmFrame ) { eachFilmFrame(); } pixels.resize((size_t)xres * yres * 3); glReadBuffer(GL_BACK); glPixelStorei(GL_PACK_ALIGNMENT, 1); glReadPixels(0, 0, xres, yres, GL_RGB, GL_UNSIGNED_BYTE, &pixels[0]); }

namespace
{
	FILE* out = nullptr;
	int passed = 0, failed = 0;
	std::vector<std::function<bool()>> steps;
	size_t current = 0;
	Uint32 stepStart = 0;
	bool stepNew = true;

	void say(const char* fmt, ...)
	{
		char buf[1024];
		va_list a;
		va_start(a, fmt);
		vsnprintf(buf, sizeof(buf), fmt, a);
		va_end(a);
		fprintf(out, "%s\n", buf);
		fflush(out);
	}
	void check(bool ok, const char* what, const std::string& detail = "")
	{
		(ok ? passed : failed)++;
		say("%s  %s%s%s  (%d s)", ok ? "OK   " : "ECHEC", what, detail.empty() ? "" : "  -> ", detail.c_str(), (int)(SDL_GetTicks() / 1000));
	}
	std::string f(const char* fmt, ...)
	{
		char buf[512];
		va_list a;
		va_start(a, fmt);
		vsnprintf(buf, sizeof(buf), fmt, a);
		va_end(a);
		return buf;
	}
	Uint32 elapsed() { return ticks - stepStart; }
	bool newTick() { static Uint32 last = 0; const bool fresh = ticks != last; last = ticks; return fresh; } // les etapes sont relues a chaque image : une seule fois par tic
	void step(std::function<bool()> fn) { steps.push_back(fn); }
	void wait(int t) { step([t]() { return elapsed() >= (Uint32)t; }); }
	void once(std::function<void()> fn) { step([fn]() { fn(); return true; }); }
	void overflows(Frame* frame, bool ours, const std::string& shot) // un texte du mod plus large que sa place serait coupe a l'ecran
	{
		static std::set<std::string> told;
		if ( !frame || frame->isDisabled() ) { return; }
		ours = ours || !strncmp(frame->getName(), "mod ", 4);
		for ( Field* field : frame->getFields() )
		{
			if ( !field || field->isDisabled() || !field->getText() || !(ours || !strncmp(field->getName(), "mod ", 4)) ) { continue; }
			Font* font = Font::get(field->getFont()); std::istringstream lines(field->getText()); std::string line;
			while ( font && std::getline(lines, line) )
			{
				int wide = 0; font->sizeText(line.c_str(), &wide, nullptr);
				if ( wide > field->getSize().w + 2 && told.insert(line).second ) { say("      DEBORDE %s : %d > %d, %s / %s : %s", shot.c_str(), wide, field->getSize().w, frame->getName(), field->getName(), line.c_str()); }
			}
		}
		for ( Frame* one : frame->getFrames() ) { overflows(one, ours, shot); }
	}
	void shot(const std::string& name)
	{
		once([name]() { pendingShot = "test_" + name + ".png"; overflows(gui, false, name); });
		step([]() { return pendingShot.empty() || elapsed() > 100; });
	}
	Entity* me() { return players[clientnum]->entity; }
	int shades() // silhouettes de la traine d'ombre visibles a cet instant
	{
		int count = 0;
		for ( node_t* n = map.entities->first; n; n = n->next )
		{
			const Entity* e = (Entity*)n->element;
			count += e->mistformGLRender > 3.9 && e->flags[INVISIBLE_DITHER] && e->ditheringOverride > 0 && e->parent != 0;
		}
		return count;
	}
	real_t kick() { return 2.0 * atan(1.0 / cameras[0].proj.y.y) * 180.0 / PI - (real_t)::fov; } // degres ajoutes au champ de vision, lus sur l'image
	Stat* st() { return stats[clientnum]; }

	Entity* spawn(Monster kind, long x, long y) // sans les variantes mini-boss, rares, qui fausseraient un test
	{
		Entity* e = summonMonster(kind, x, y);
		if ( e && e->getStats() ) { e->getStats()->MISC_FLAGS[STAT_FLAG_DISABLE_MINIBOSS] = 1; }
		return e;
	}
	Item* find(ItemType type, int nth = 0)
	{
		for ( node_t* n = st()->inventory.first; n; n = n->next )
		{
			Item* item = (Item*)n->element;
			if ( item && item->type == type && nth-- == 0 )
			{
				return item;
			}
		}
		return nullptr;
	}
	std::string desc(Item* i)
	{
		return i ? f("%s beatitude %+d, identifie %d, sanctifie %d", i->getName(), i->beatitude, i->identified, ModClasses::isSanctified(i)) : "absent";
	}
	// pose un objet au sol et le ramasse par le vrai code du jeu (actItem)
	void pickup(ItemType type, int beatitude, Uint32 appearance)
	{
		static Entity* ground;
		once([=]() {
			Item* item = newItem(type, WORN, beatitude, 1, appearance, false, nullptr);
			ground = dropItemMonster(item, me(), st());
		});
		wait(5);
		once([=]() { client_selected[0] = ground; inrange[0] = true; });
		wait(5);
	}
	std::vector<Entity*> summons()
	{
		std::vector<Entity*> v;
		for ( node_t* n = st()->FOLLOWERS.first; n; n = n->next )
		{
			Entity* e = uidToEntity(*(Uint32*)n->element);
			if ( e && e->monsterAllySummonRank != 0 && e->getStats() && e->getStats()->HP > 0 )
			{
				v.push_back(e);
			}
		}
		return v;
	}
	bool bless(Item* item) { return ModClasses::sanctify(clientnum, item); }
	Item* chosen(ItemType type) { Item* item = find(type); if ( item ) { bless(item); } return find(type); } // choisi dans le sac
	int part(int whole, int percent) { return std::max(1, (int)std::lround(whole * percent / 100.0)); } // un passif en %, un point au moins
	SDL_Rect slotOf(Item* item) // centre de la case d'un objet du sac
	{
		Frame* slot = item ? players[clientnum]->inventoryUI.getInventorySlotFrame(item->x, item->y) : nullptr;
		SDL_Rect pos = slot ? slot->getAbsoluteSize() : SDL_Rect{ 0, 0, 0, 0 };
		return SDL_Rect{ pos.x + pos.w / 2, pos.y + pos.h / 2, pos.w, pos.h };
	}
	int cost() { return getCostOfSpell(getSpellFromID(SPELL_SUMMON), me()); }
	void clearFloor()
	{
		once([]() {
			std::vector<Entity*> kill;
			for ( node_t* n = map.creatures->first; n; n = n->next )
			{
				Entity* e = (Entity*)n->element;
				if ( e && e->behavior == &actMonster && !e->monsterAllyGetPlayerLeader() )
				{
					kill.push_back(e);
				}
			}
			for ( Entity* e : kill )
			{
				list_RemoveNode(e->mynode);
			}
			say("      (etage vide de %d monstres pour le test)", (int)kill.size());
		});
	}
	void nextFloor()
	{
		static int from;
		once([]() { from = currentlevel; loadnextlevel = true; });
		step([]() { return currentlevel != from && me() && elapsed() > 100; });
		clearFloor();
	}
	void punch(int hp, int charge, int* healed, int* dealt, Monster type = TROLL)
	{
		static Entity* mob;
		once([=]() {
			mob = spawn(type, (long)me()->x + 16, (long)me()->y);
		});
		wait(8);
		once([=]() {
			if ( !mob ) { say("      cible non creee"); return; }
			Stat* s = mob->getStats();
			s->MAXHP = 500; s->HP = 500;
			mob->monsterReleaseAttackTarget(true);
			st()->HP = hp;
			me()->attack(1, charge, mob);
			*healed = st()->HP - hp;
			*dealt = 500 - s->HP;
			list_RemoveNode(mob->mynode);
			mob = nullptr;
		});
	}

	const int SEAL_FLAG = 31, CURSE_FLAG = 30;

	float light0 = 0;
	Uint32 mark(int power) { return 0x5A4C0000u | ((Uint32)power << 10); }	// apparence d'un objet purifie qui porte ce pouvoir
	void force(Item* item, int power) { if ( item ) { item->appearance = (item->appearance & ~(31u << 10)) | ((Uint32)power << 10); } }
	Frame* shown(const char* name) { Frame* fr = players[clientnum]->hud.hudFrame ? players[clientnum]->hud.hudFrame->findFrame(name) : nullptr; return fr && !fr->isDisabled() ? fr : nullptr; }
	std::string popup(const char* start) // texte de l'annonce affichee qui commence ainsi
	{
		for ( int i = 0; i < 4; ++i ) { if ( Frame* fr = shown(f("mod popup %d", i).c_str()) ) { const char* t = fr->findField("text")->getText(); if ( !strncmp(t, start, strlen(start)) ) { return t; } } }
		return "";
	}
	std::string golden(Frame* frame, const std::string& id) // mot ecrit en lettres d'or animees
	{
		std::string s; for ( int i = 0; i < 30; ++i ) { Field* l = frame ? frame->findField((id + std::to_string(i)).c_str()) : nullptr; if ( l && !l->isDisabled() ) { s += l->getText(); } } return s;
	}
	Frame* tooltip() { Frame* box = players[0]->inventoryUI.tooltipFrame; return box; }
	float light() { const int x = me()->x / 16, y = me()->y / 16; const auto& d = lightmaps[1][y + x * map.height]; return d.x + d.y + d.z; }
	void hover(int x, int y, const std::string& picture) // souris (simulee) posee sur une case du sac
	{
		auto point = [=]() { mousex = x; mousey = y; omousex = x; omousey = y; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; };
		step([=]() { point(); return elapsed() > 60; });
		once([=]() { pendingShot = "test_" + picture + ".png"; });
		step([=]() { point(); return pendingShot.empty() || elapsed() > 100; });
	}
	void sweep() // apres des milliers de purifications d'affilee : leurs etincelles ralentiraient la suite du test, pas le resultat
	{
		once([]() {
			std::vector<Entity*> gone; std::map<std::pair<void*, int>, int> kinds;
			for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; ++kinds[std::make_pair((void*)e->behavior, (int)e->sprite)]; if ( e->getUID() == 0 || (e->flags[NOUPDATE] && e->flags[PASSABLE] && !e->flags[OVERDRAW] && !e->getStats() && std::find(me()->bodyparts.begin(), me()->bodyparts.end(), e) == me()->bodyparts.end() && (e->sprite >= 2411 || e->behavior == &actMagicParticle || e->behavior == &actGib || e->behavior == &actSprite)) ) { gone.push_back(e); } }
			for ( auto& k : kinds ) { if ( k.second > 2000 ) { say("      %d fois le modele %d", k.second, k.first.second); } }
			for ( Entity* e : gone ) { list_RemoveNode(e->mynode); }
			say("      %d etincelles balayees, %d entites restantes", (int)gone.size(), (int)list_Size(map.entities));
		});
	}
	std::string statusDesc(const std::string& name) // description d'un effet sanctifie de la rangee en bas a gauche, vide s'il n'y est pas
	{
		for ( auto& e : StatusEffectQueue[clientnum].effectQueue ) { if ( e.effect < -100 ) { auto& d = StatusEffectQueue_t::StatusEffectDefinitions_t::allEffects[e.effect]; if ( d.name == name ) { return d.desc; } } }
		return "";
	}
	void hoverStatus(const std::string& name, const std::string& picture) // souris (simulee) posee sur l'icone de cet effet
	{
		auto point = [=]() {
			Frame* row = StatusEffectQueue[0].getStatusEffectFrame();
			for ( auto& e : StatusEffectQueue[0].effectQueue )
			{
				if ( !row || (e.effect >= -100 && e.effect != EFF_AFTERSHOCK) || StatusEffectQueue_t::StatusEffectDefinitions_t::allEffects[e.effect].name != name ) { continue; }
				const SDL_Rect at = row->getAbsoluteSize();
				mousex = omousex = (at.x + e.pos.x + e.pos.w / 2) * xres / Frame::virtualScreenX; mousey = omousey = (at.y + e.pos.y + e.pos.h / 2) * yres / Frame::virtualScreenY;
				mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false;
			}
		};
		step([=]() { point(); return elapsed() > 60; });
		once([=]() { pendingShot = "test_" + picture + ".png"; });
		step([=]() { point(); return pendingShot.empty() || elapsed() > 100; });
	}
	std::vector<std::array<int, 5>> blazing(Frame* tip) // braises et bords d'une infobulle Giga : place, taille, couleur
	{
		std::vector<std::array<int, 5>> all;
		for ( int i = 0; tip && i < 26; ++i ) { Frame::image_t* x = tip->findImage(f("mod blaze %d", i).c_str()); if ( x && !x->disabled ) { all.push_back({ x->pos.x, x->pos.y, x->pos.w, x->pos.h, (int)x->color }); } }
		return all;
	}
	std::vector<std::array<int, 5>> embers;
	void armMana() { me()->setEffect(EFF_MANA_ARROW, true, 30 * TICKS_PER_SECOND, true); }
	Entity* limb(Entity* body, int part)
	{
		node_t* n = body ? list_Node(&body->children, part) : nullptr;
		return n ? (Entity*)n->element : nullptr;
	}
	// un vrai combat : le monstre meurt d'un coup du joueur
	void kill(Monster type = GOBLIN)
	{
		static Entity* prey; static Uint32 uid;
		once([=]() {
			prey = spawn(type, (long)me()->x + 16, (long)me()->y);
			uid = prey ? prey->getUID() : 0;
		});
		wait(6);
		once([]() {
			if ( !prey ) { say("      cible non creee"); return; }
			prey->getStats()->HP = 1;
			me()->attack(1, Stat::getMaxAttackCharge(st()), prey);
		});
		step([]() { return !uidToEntity(uid) || elapsed() > 100; });
	}
	// duree d'un coup de poing, mesuree sur la vraie animation
	void punchTime(int* result)
	{
		once([]() { if ( Entity* hand = players[0]->hud.weapon ) { hand->skill[0] = 7; hand->skill[3] = 0; } });
		static Uint32 t0;
		once([]() { t0 = ticks; });
		step([=]() { Entity* hand = players[0]->hud.weapon; if ( hand && hand->skill[0] != 0 && elapsed() < 150 ) { return false; } *result = (int)(ticks - t0); return true; });
	}
	// vue exterieure : le joueur vu de face
	void outside(bool on, double far_ = 1.7)
	{
		once([=]() {
			for ( node_t* n = map.entities->first; on && n; ) // sol propre pour l'image
			{
				Entity* e = (Entity*)n->element; n = n->next;
				if ( e->behavior == &actGib || e->behavior == &actItem || e->behavior == &actGoldBag ) { list_RemoveNode(e->mynode); }
			}
			me()->skill[3] = on ? 1 : 0;
			if ( !on ) { return; }
			auto& cam = players[0]->camera();
			cam.x = me()->x / 16 + far_ * cos(me()->yaw); cam.y = me()->y / 16 + far_ * sin(me()->yaw);
			cam.z = me()->z * 2 - 2; cam.ang = me()->yaw + PI; cam.vang = 0.1;
		});
		wait(12);
	}
	void castJudgement()
	{
		once([]() { st()->MP = st()->MAXMP; castSpellInit(me()->getUID(), getSpellFromID(SPELL_PUGILIST_JUDGEMENT), false, false); });
		wait(110);
	}

	// armure du Sanctificateur : cuirasse, jambieres droite et gauche, diademe
	void checkArmor(Entity* body, const char* what)
	{
		std::string seen; int worn = 0;
		for ( int part = 1; part <= 10; ++part ) { Entity* e = limb(body, part); if ( e ) { seen += f("%d ", e->sprite); worn += e->sprite == 2442 || e->sprite == 2451 || e->sprite == 2452 || e->sprite == 2455; } }
		check(worn == 4, what, seen);
	}
	void scenarioSanct()
	{
		static int heal, dmg, heal0, dmg0, healU, healM, dmgM, slow, fast;
		once([]() {
			check(client_classes[0] == CLASS_SANCTIFIER, "classe choisie", playerClassLangEntry(client_classes[0], 0));
			check(st()->STR == 2 && st()->CON == 2 && st()->MAXHP == 40, "profil tanky", f("PV %d PM %d FOR %d CON %d", st()->MAXHP, st()->MAXMP, st()->STR, st()->CON));
			check(!st()->weapon && st()->gloves && st()->breastplate && st()->helmet && st()->shoes && !st()->cloak && !st()->shield && AC(st()) <= 7, "equipement de depart modeste", f("CA %d, attaque %d", AC(st()), Entity::getAttack(me(), st(), true)));
			check(st()->gloves && !strcmp(st()->gloves->getName(), "Hallowed Wraps") && st()->breastplate && !strcmp(st()->breastplate->getName(), "Sanctifier's Cuirass") && !strcmp(st()->shoes->getName(), "Sanctifier's Boots") && !strcmp(st()->helmet->getName(), "Hallowed Diadem"), "reliques nommees", f("%s, %s, %s, %s", st()->gloves->getName(), st()->breastplate->getName(), st()->shoes->getName(), st()->helmet->getName()));
			int total = 0; bool same = true; std::string each;
			for ( Item* i : { st()->helmet, st()->breastplate, st()->gloves, st()->shoes } ) { Item* plain = newItem(i->type, i->status, 0, 1, 0, true, nullptr); const int own = i->armorGetAC(st()); same = same && own == plain->armorGetAC(st()) && i->beatitude == 0; total += own; each += f("%d ", own); free(plain); }
			check(same && total == 4, "armure : memes stats que le cuir du jeu, 4 au total", each);
			check(ModClasses::legModel(st(), 0, true) == 2453 && ModClasses::legModel(st(), 2, true) == 2454, "jambieres courtes pour les petites races");
			check(!ModClasses::isSanctified(st()->gloves) && st()->gloves->canUnequip(st()), "une relique n'est pas un objet purifie");
			int known = 0, others = 0;
			for ( node_t* n = players[0]->magic.spellList.first; n; n = n->next ) { ((spell_t*)n->element)->ID == SPELL_PUGILIST_JUDGEMENT ? ++known : ++others; }
			check(known == 1, "Jugement de Pugiliste connu", f("%s, %d autre(s) sort(s)", getSpellFromID(SPELL_PUGILIST_JUDGEMENT)->getSpellName(), others));
			std::string bar;
			for ( int i = 0; i < NUM_HOTBAR_SLOTS; ++i ) { Item* it = uidToItem(players[0]->hotbar.slots()[i].item); bar += f("[%s] ", it ? it->getName() : "-"); }
			say("      barre : %s", bar.c_str());
			check(ModClasses::seals(0) == 0 && ModClasses::canPurify(0), "zero sceau, premiere malediction offerte");
		});
		wait(10);
		once([]() {
			Entity* torso = limb(me(), 1); Entity* arm = limb(me(), 4);
			check(torso && torso->sprite == 2442 && arm && arm->sprite >= 2432 && arm->sprite < 2436, "tenue et bandages portes", f("torse %d, bras %d", torso ? torso->sprite : 0, arm ? arm->sprite : 0));
			checkArmor(me(), "cuirasse, jambieres et diademe portes");
			check(players[0]->hud.arm && players[0]->hud.arm->sprite == 2436, "bandages en premiere personne", f("%d", players[0]->hud.arm ? players[0]->hud.arm->sprite : 0));
		});
		clearFloor();
		shot("sanct_depart");
		outside(true);
		shot("sanct_exterieur");
		once([]() { st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS; });
		outside(true, 1.0);
		wait(20);
		shot("sanct_portrait");
		once([]() { st()->MISC_FLAGS[SEAL_FLAG] = 0; });
		outside(false);
		punch(20, 0, &heal0, &dmg0);
		punch(20, Stat::getMaxAttackCharge(stats[0]), &heal, &dmg);
		punch(20, Stat::getMaxAttackCharge(stats[0]), &healU, &dmgM, SKELETON);
		once([]() {
			check(dmg > 0 && heal == 2, "coup charge a mains nues : degats et soin", f("%d degats, +%d PV", dmg, heal));
			check(dmg0 > 0 && heal0 == 0, "coup non charge : pas de soin", f("%d degats, +%d PV", dmg0, heal0));
			check(healU == 4, "soin double contre un mort-vivant", f("+%d PV", healU));
			check(ModClasses::seals(0) == 0, "frapper ne suffit pas : zero sceau");
		});
		// premiere malediction de la partie : offerte, mais seulement sur un equipement
		static int maxhp0;
		once([]() { maxhp0 = st()->MAXHP; st()->HP = st()->MAXHP; });
		pickup(POTION_WATER, -2, 0);
		pickup(LEATHER_HELM, 1, 0);
		pickup(IRON_HELM, -1, 0);
		once([]() {
			check(find(IRON_HELM) && find(IRON_HELM)->beatitude == -1 && !ModClasses::isSanctified(find(IRON_HELM)) && ModClasses::canPurify(0), "ramasser ne sanctifie plus rien : le joueur choisit", desc(find(IRON_HELM)));
			players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM);
		});
		wait(30);
		shot("sanct_bouton");
		once([]() {	// le Jugement oublie (un livre le permet) : le menu doit marcher quand meme
			for ( node_t* n = players[0]->magic.spellList.first; n; n = n->next )
			{
				if ( ((spell_t*)n->element)->ID == SPELL_PUGILIST_JUDGEMENT ) { players[0]->magic.equipSpell(nullptr); list_RemoveNode(n); break; }
			}
			std::vector<Item*> gone;
			for ( node_t* n = st()->inventory.first; n; n = n->next )
			{
				Item* it = (Item*)n->element;
				if ( it->type == SPELL_ITEM && it->appearance == SPELL_PUGILIST_JUDGEMENT ) { gone.push_back(it); }
			}
			for ( Item* it : gone ) { list_RemoveNode(it->node); }
			players[0]->GUI.dropdownMenu.open("paper_doll");
			auto& options = players[0]->GUI.dropdownMenu.allDropDowns["paper_doll"].options;
			check(!options.empty() && options.front().text == "Sanctify an Item", "menu Options : Sanctify an Item en tete");
			players[0]->GUI.dropdownMenu.activateSelection("paper_doll", 0);
			players[0]->GUI.dropdownMenu.close();
			check(GenericGUI[0].itemfxGUI.bOpen && GenericGUI[0].itemfxGUI.currentMode == GenericGUIMenu::ItemEffectGUI_t::ITEMFX_MODE_MOD_SANCTIFY,
				"sort oublie : Sanctify an Item (menu Options) ouvre la fenetre");
		});
		wait(20);
		once([]() { check(GenericGUI[0].itemfxGUI.bOpen, "sort oublie : la fenetre reste ouverte"); GenericGUI[0].closeGUI(); players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
		wait(20);
		step([]() {
			Frame* bag = players[0]->inventoryUI.frame ? players[0]->inventoryUI.frame->findFrame("mod sanctify") : nullptr;
			Button* button = bag ? bag->findButton("sanctify button") : nullptr;
			if ( button )
			{
				const SDL_Rect at = button->getAbsoluteSize();
				mousex = omousex = at.x + at.w / 2; mousey = omousey = at.y + at.h / 2; mousexrel = 1;
				inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false;
			}
			mousestatus[SDL_BUTTON_LEFT] = elapsed() > 15 && elapsed() < 22; // les boutons lisent mousestatus
			return elapsed() > 45;
		});
		once([]() {
			check(GenericGUI[0].itemfxGUI.bOpen && GenericGUI[0].itemfxGUI.currentMode == GenericGUIMenu::ItemEffectGUI_t::ITEMFX_MODE_MOD_SANCTIFY, "sort oublie : vrai clic sur le bouton du portrait");
			Frame* frame = players[0]->inventoryUI.frame;
			Frame* mine = frame->findFrame("mod sanctify");
			Frame* sort = frame->findFrame("autosort frame");
			Button* a = mine ? mine->findButton("sanctify button") : nullptr;
			Button* b = sort ? sort->findButton("autosort button") : nullptr;
			if ( a && b )
			{
				const SDL_Rect one = a->getAbsoluteSize(), two = b->getAbsoluteSize();
				check(one.x + one.w <= two.x || two.x + two.w <= one.x, "le bouton ne chevauche pas le tri automatique", f("sanctify %d..%d, tri %d..%d", one.x, one.x + one.w, two.x, two.x + two.w));
			}
			GenericGUI[0].closeGUI(); players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM);
		});
		wait(20);
		once([]() {
			Frame* bag = players[0]->inventoryUI.frame ? players[0]->inventoryUI.frame->findFrame("mod sanctify") : nullptr;
			Button* button = bag ? bag->findButton("sanctify button") : nullptr;
			check(button && !bag->isDisabled() && !button->isDisabled(), "bouton dore du sac allume");
			if ( button ) { button->activate(); }
			check(GenericGUI[0].itemfxGUI.bOpen && GenericGUI[0].itemfxGUI.currentMode == GenericGUIMenu::ItemEffectGUI_t::ITEMFX_MODE_MOD_SANCTIFY, "le bouton ouvre la fenetre de choix");
		});
		wait(30);
		shot("sanct_fenetre_vide");
		static const ItemType rows[] = { IRON_HELM, LEATHER_HELM, POTION_WATER };
		static std::string lines[3];
		for ( int k = 0; k < 3; ++k )
		{
			step([k]() { const SDL_Rect at = slotOf(find(rows[k])); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; return elapsed() > 30; });
			once([k]() { if ( k == 0 ) { find(rows[k])->identified = true; } });
			step([k]() { const SDL_Rect at = slotOf(find(rows[k])); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; return elapsed() > 10; });
			shot(f("sanct_fenetre_%d", k));
			once([k]() { Frame* base = GenericGUI[0].itemfxGUI.itemEffectFrame ? GenericGUI[0].itemfxGUI.itemEffectFrame->findFrame("itemfx base") : nullptr;
				if ( base && base->findField("mod odds 0") ) { lines[k] = std::string(base->findField("mod odds 0")->getText()) + " / " + base->findField("mod odds 1")->getText() + " / " + golden(base, "mod title "); } });
		}
		once([]() {
			check(lines[0].find("-1 > +0") != std::string::npos && lines[0].find("Giga: 3% > +4") != std::string::npos && lines[0].find("Sanctify") != std::string::npos, "fenetre : objet maudit, resultat et 3 % de Giga", lines[0]);
			check(lines[1].find("Giga: 1.5%, 3% if cursed") != std::string::npos && lines[2].find("No Giga") != std::string::npos, "fenetre : 1,5 % sinon, aucun Giga pour une potion", lines[1] + " | " + lines[2]);
			int odds[4]; int k = 0; for ( int b : { -4, -1, 0, 3 } ) { Item* x = newItem(IRON_SWORD, EXCELLENT, b, 1, 0, true, nullptr); odds[k++] = ModClasses::gigaOdds(x); free(x); }
			check(odds[0] == 30 && odds[1] == 30 && odds[2] == 15 && odds[3] == 15, "chances : 3 % maudit, 1,5 % normal ou beni");
			GenericGUI[0].executeOnItemClick(find(IRON_HELM));
			check(!GenericGUI[0].itemfxGUI.bOpen, "la fenetre se ferme apres le choix");
			mousex = mousey = omousex = omousey = 0;
			players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL);
			check(find(LEATHER_HELM) && find(LEATHER_HELM)->beatitude == 1 && !ModClasses::isSanctified(find(LEATHER_HELM)), "objet deja beni laisse tel quel", desc(find(LEATHER_HELM)));
			Item* i = find(IRON_HELM);
			check(i && (i->beatitude == 0 || i->beatitude == 4) && i->identified && ModClasses::isSanctified(i), "1er objet de la partie sanctifie sans aucun sceau (-1 -> +0)", desc(i));
			check(ModClasses::cursesBroken(0) == 1 && st()->MAXHP == maxhp0 && !ModClasses::canPurify(0), "le cadeau est utilise, PV max inchanges");
			int kept = 0, plain = 0;
			for ( int k = 0; k < 30000; ++k )
			{
				kept += i && me()->spellEffectPreserveItem(i) ? 1 : 0;
				plain += me()->spellEffectPreserveItem(find(LEATHER_HELM)) ? 1 : 0;
			}
			check(ModClasses::isGiga(i) ? kept == 30000 : kept > 9500 && kept < 10500, "usure : un objet sanctifie en ignore une sur trois (+50 %)", f("%d / 30000", kept));
			check(plain == 0, "usure : un objet normal s'use comme avant", f("%d", plain));
			if ( i ) { say("      infobulle : %s", ModClasses::itemRows(i).c_str()); }
			check(ModClasses::itemText(st()->gloves) == "Sanctifier's relic" && ModClasses::itemText(find(LEATHER_HELM)).empty(), "infobulle : relique signalee, objet normal inchange", ModClasses::itemText(st()->gloves));
		});
		wait(4);
		shot("sanct_bandeau_debut");
		wait(45);
		once([]() {
			Frame* banner = shown("mod purified");
			check(banner && golden(banner, "title ").find("Sanctified") != std::string::npos && strstr(banner->findField("name")->getText(), " armor") && (strstr(banner->findField("name")->getText(), " armor, +1 ") || strstr(banner->findField("stats 0")->getText(), "+1 ") || strstr(banner->findField("stats 0")->getText(), "+2 ")), "bandeau Sanctified : le total et la statistique", banner ? banner->findField("name")->getText() : "absent");
			Item* i = find(IRON_HELM);
			const std::string text = ModClasses::itemRows(i), power = ModClasses::sanctifiedText(i), name = power.substr(0, power.find(':'));
			check(text.find(ModClasses::isGiga(i) ? "+" : "+1 ") == 0 && text.find("\nApplies [" + name + "]") != std::string::npos && power.size() > 10 && text.find(power.substr(power.find(':') + 2)) == std::string::npos, "infobulle : +1 dans une statistique, puis « Applies [Pouvoir] »", text);
			{
				std::string wide; Item* x = newItem(IRON_HELM, EXCELLENT, 1, 1, 0, true, nullptr);
				const ItemType kinds[] = { IRON_SWORD, IRON_HELM, IRON_BREASTPIECE, CLOAK, IRON_BOOTS, RING_STRENGTH };
				std::map<int, std::string> texts;
				for ( ItemType k : kinds ) { x->type = k; for ( int p = 1; p <= 12; ++p ) { x->appearance = mark(p) | (2 << 7); texts[ModClasses::sanctifiedEffect(x)] = ModClasses::sanctifiedText(x);
					if ( ModClasses::sanctifiedText(x).size() > 60 ) { wide += ModClasses::sanctifiedText(x) + " | "; } } }
				free(x);
				for ( auto& t : texts ) { say("      %s", t.second.c_str()); }
				check(texts.size() == 12 && wide.empty(), "les douze pouvoirs tiennent sur deux lignes au plus", wide);
			}
			force(i, ModClasses::SANCT_HALO);
			check(ModClasses::isSanctified(i) && ModClasses::sanctifiedEffect(i) == ModClasses::SANCT_HALO, "le pouvoir est inscrit dans l'objet", desc(i));
		});
		shot("sanct_message");
		once([]() {
			Item* x = newItem(AMULET_WATERBREATHING, WORN, 2, 1, mark(ModClasses::SANCT_CLARITY), true, nullptr);
			SDL_Surface* bulle = players[0]->worldUI.worldTooltipItem.blitItemWorldTooltip(x);
			check(bulle && IMG_SavePNG(bulle, "test_bulle_sol.png") == 0, "bulle au sol d'un objet purifie");
			x->appearance |= 1u << 14;
			check(ModClasses::isGiga(x) && ModClasses::sellValue(x, 100) == 375, "Giga Blessed : 150 % de plus qu'un beni", f("%d", ModClasses::sellValue(x, 100)));
			bulle = players[0]->worldUI.worldTooltipItem.blitItemWorldTooltip(x);
			check(bulle && IMG_SavePNG(bulle, "test_bulle_giga.png") == 0, "bulle au sol Giga Blessed");
			free(x);
		});
		pickup(IRON_BOOTS, -1, 0);
		once([]() { Item* i = chosen(IRON_BOOTS); check(i && i->beatitude == -1 && !ModClasses::isSanctified(i), "sans sceaux, l'objet suivant reste maudit", desc(i)); });
		// les sceaux : un par monstre tue
		for ( int k = 1; k < ModClasses::MAX_SEALS; ++k )
		{
			kill();
			once([=]() { check(ModClasses::seals(0) == k, "un monstre tue = un sceau", f("%d sur 10", ModClasses::seals(0))); });
		}
		shot("sanct_six_sceaux");
		pickup(STEEL_BOOTS, -1, 0);
		once([]() { Item* i = chosen(STEEL_BOOTS); check(i && i->beatitude == -1, "a quatre sceaux, rien n'est purifie", desc(i)); });
		kill();
		once([]() { check(ModClasses::seals(0) == ModClasses::MAX_SEALS && ModClasses::canPurify(0), "cinq morts : les sceaux sont pleins"); });
		kill();
		once([]() { check(ModClasses::seals(0) == ModClasses::MAX_SEALS, "la reserve ne depasse pas cinq"); });
		outside(true);
		once([]() {
			int turning = 0;
			for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; turning += e && e->sprite == 2448 && hypot(e->x - me()->x, e->y - me()->y) < 10; }
			check(turning == ModClasses::MAX_SEALS, "cinq sceaux tournent autour du personnage", f("%d", turning));
		});
		shot("sanct_orbite");
		outside(false);
		pickup(STEEL_HELM, -1, 0);
		once([]() {
			Item* i = chosen(STEEL_HELM);
			check(i && i->beatitude >= 0 && ModClasses::isSanctified(i), "sceaux pleins : objet maudit purifie", desc(i));
			check(ModClasses::seals(0) == 0 && ModClasses::cursesBroken(0) == 2, "les sceaux sont consommes");
		});
		pickup(CRYSTAL_HELM, -1, 0);
		once([]() { Item* i = chosen(CRYSTAL_HELM); check(i && i->beatitude == -1, "le suivant demande cinq nouveaux morts", desc(i)); });

		// Jugement de Pugiliste
		punchTime(&slow);
		once([]() { useItem(newItem(IRON_SWORD, EXCELLENT, 0, 1, 0, true, &st()->inventory), 0); });
		wait(10);
		once([]() { check(st()->weapon && st()->weapon->type == IRON_SWORD, "epee en main avant le sort"); st()->HP = st()->MAXHP; });
		castJudgement();
		shot("sanct_jugement");
		once([]() { int extra = 0; for ( Uint32 t = 0; t < 1000; ++t ) { const Uint32 now = ticks; ticks = t; extra += ModClasses::extraPunchTick(0); ticks = now; } check(extra == 150, "vitesse : exactement +15 %", f("%d ticks de plus sur 1000", extra)); });
		once([]() {
			check(ModClasses::judgementActive(st()), "Jugement actif", f("%.0f s restantes", st()->EFFECTS_TIMERS[EFF_PUGILIST_JUDGEMENT] / 50.0));
			check(st()->EFFECTS_TIMERS[EFF_PUGILIST_JUDGEMENT] > 10 * 50 && st()->EFFECTS_TIMERS[EFF_PUGILIST_JUDGEMENT] <= 12 * 50, "il dure 12 s");
			check(st()->MP <= st()->MAXMP - 10 && getCostOfSpell(getSpellFromID(SPELL_PUGILIST_JUDGEMENT), me()) == 12, "il coute 12 PM", f("%d sur %d", st()->MP, st()->MAXMP));
			check(!st()->weapon && find(IRON_SWORD), "l'arme est rangee toute seule");
			Entity* arm = limb(me(), 4);
			check(arm && ModClasses::isBlazing(arm->sprite) && players[0]->hud.arm && players[0]->hud.arm->sprite == 2441, "poings en feu, vus des deux facons", f("bras %d, main %d", arm ? arm->sprite : 0, players[0]->hud.arm ? players[0]->hud.arm->sprite : 0));
			int big = 0, small = 0;
			for ( int i = 0; i < 20; ++i ) { st()->HP = 30; me()->modHP(-10); big += 30 - st()->HP; }
			for ( int i = 0; i < 100; ++i ) { st()->HP = 30; me()->modHP(-1); small += 30 - st()->HP; }
			check(abs(big - 180) <= 1 && abs(small - 90) <= 1, "degats subis -10 %, meme sur de petits coups", f("200 -> %d, 100 x 1 -> %d", big, small));
			const int str0 = st()->STR; double got[3]; int k = 0;
			for ( int str : { 5, 20, -3 } ) { st()->STR += str - (int)statGetSTR(st(), me()); int sum = 0; for ( int i = 0; i < 20000; ++i ) { sum += ModClasses::meleeDamage(st(), nullptr, 7, true); } got[k++] = sum / 20000.0; }
			check(fabs(got[0] - 9.5) < 0.05 && fabs(got[1] - 14) < 0.01 && fabs(got[2] - 8) < 0.01, "poings : 1 + 30 % de la Force en degats", f("coup de 7 : %.2f a 5 de Force, %.2f a 20, %.2f a -3", got[0], got[1], got[2]));
			st()->STR = str0;
			st()->HP = st()->MAXHP;
		});
		outside(true);
		shot("sanct_jugement_exterieur");
		outside(true, 1.0);
		shot("sanct_portrait_jugement");
		outside(false);
		punchTime(&fast);
		once([]() { check(slow > 0 && fast > 0 && slow / (double)fast > 1.06 && slow / (double)fast < 1.27, "poings 15 % plus rapides", f("%d ticks -> %d ticks, x %.2f", slow, fast, slow / (double)fast)); });
		once([]() {
			Item* w = find(IRON_SWORD); st()->weapon = w;
			check(!ModClasses::extraPunchTick(0) && !ModClasses::isBlazing(ModClasses::armModel(st(), 0)), "aucun bonus de vitesse une arme en main");
			st()->weapon = nullptr; list_RemoveNode(w->node);
			st()->EFFECTS_TIMERS[EFF_PUGILIST_JUDGEMENT] = 1; st()->HP = st()->MAXHP;
		});
		wait(10);
		once([]() { check(!ModClasses::judgementActive(st()) && st()->MAXHP - st()->HP == part(st()->MAXHP, 10), "a la fin du Jugement, le contrecoup prend 10 % des PV max", f("%d / %d, %s", st()->HP, st()->MAXHP, popup("Judgement").c_str())); });
		shot("sanct_contrecoup");
		once([]() { me()->setEffect(EFF_PUGILIST_JUDGEMENT, true, 5, false); });
		wait(2);
		once([]() { st()->HP = 2; });
		wait(12);
		once([]() { check(!ModClasses::judgementActive(st()) && st()->HP >= 1 && st()->HP <= 2, "presque mort, le contrecoup laisse 1 PV", f("%d", st()->HP)); });
		once([]() {
			st()->HP = 30; me()->modHP(-10);
			check(!ModClasses::judgementActive(st()) && st()->HP == 20 && ModClasses::meleeDamage(st(), nullptr, 7, true) == 7, "le Jugement s'arrete et ses bonus aussi");
			st()->HP = st()->MAXHP;
		});

		// pouvoirs des objets purifies
		static int ac;
		once([]() { ac = AC(st()); useItem(find(IRON_HELM), 0); });
		wait(3);
		once([]() {
			check(st()->helmet && st()->helmet->type == IRON_HELM && AC(st()) >= ac + 2, "casque purifie porte : plus d'armure", f("CA %d -> %d", ac, AC(st())));
			Entity* p = me();
			const Uint32 t = p->ticks;
			p->ticks = 6 * TICKS_PER_SECOND; st()->HP = 10;
			ModClasses::updateSanctifiedGear(p, st());
			const int worn = st()->HP - 10;
			Item* h = st()->helmet; st()->helmet = nullptr; st()->HP = 10;
			ModClasses::updateSanctifiedGear(p, st());
			const int bare = st()->HP - 10;
			st()->helmet = h; p->ticks = t; st()->HP = st()->MAXHP;
			check(worn == part(st()->MAXHP, 2) && bare == 0, "Aureole : +2 % des PV toutes les 6 s, seulement portee", f("porte %+d, retire %+d, sur %d PV max", worn, bare, st()->MAXHP));
		});
		once([]() {
			Item* w = newItem(IRON_SWORD, EXCELLENT, 2, 1, 0x5A4C0000, true, &st()->inventory);
			Item* ring = newItem(RING_STRENGTH, EXCELLENT, 2, 1, 0x5A4C0000, true, &st()->inventory);
			check(ModClasses::sanctifiedEffect(w) == ModClasses::SANCT_FERVOR && ModClasses::sanctifiedEffect(ring) == ModClasses::SANCT_CLARITY, "un pouvoir par type d'objet");
			list_RemoveNode(ring->node);
			force(w, ModClasses::SANCT_FERVOR);
			st()->weapon = w;
		});
		punch(20, Stat::getMaxAttackCharge(stats[0]), &healM, &dmgM);
		once([]() {
			check(healM == part(st()->MAXHP, 6), "Ferveur : +6 % des PV max au coup charge", f("+%d PV sur %d, %d degats", healM, st()->MAXHP, dmgM));
			Item* w = st()->weapon; st()->weapon = nullptr; list_RemoveNode(w->node);
		});
		once([]() {
			auto mk = [](ItemType t) { return newItem(t, EXCELLENT, 2, 1, 0x5A4C0000, true, &st()->inventory); };
			Item* old = st()->breastplate; Item* oldCloak = st()->cloak;
			Item* plate = mk(IRON_BREASTPIECE); Item* cloak = mk(CLOAK);
			st()->breastplate = plate;
			st()->HP = 40; me()->modHP(-10);
			const int first = 40 - st()->HP; st()->HP = 40; me()->modHP(-10);
			check(first == 7 && st()->HP == 30, "Rempart : un coup -30 %, pas le suivant", f("-%d puis -%d", first, 40 - st()->HP));
			st()->breastplate = old; st()->cloak = cloak;
			int healthy = 0, hurt = 0;
			for ( int i = 0; i < 20; ++i ) { st()->HP = 40; me()->modHP(-4); healthy += 40 - st()->HP; }
			for ( int i = 0; i < 20; ++i ) { st()->HP = 8; me()->modHP(-4); hurt += 8 - st()->HP; }
			check(healthy == 80 && abs(hurt - 68) <= 1, "Suaire : -15 % de degats sous 30 % de PV seulement", f("80 -> %d, puis %d", healthy, hurt));
			st()->HP = 5; me()->modHP(-50);
			check(st()->HP <= 0 || st()->HP == 5 - 42, "aucun objet ne rend immortel", f("%d PV apres un coup de 50", st()->HP));
			st()->HP = st()->MAXHP;
			st()->cloak = oldCloak;
			list_RemoveNode(plate->node); list_RemoveNode(cloak->node);
		});
		// +1 dans une statistique au hasard
		static real_t low0, high0, low1; // les torches vacillent : on compare les minimums sur deux secondes
		once([]() { low0 = low1 = 1e9; high0 = 0; });
		step([]() { low0 = std::min(low0, (real_t)light()); high0 = std::max(high0, (real_t)light()); return elapsed() > 100; });
		once([]() {
			auto all = []() { Stat* s = st(); Entity* p = me(); return std::vector<int>{ statGetSTR(s, p), statGetDEX(s, p), statGetCON(s, p), statGetINT(s, p), statGetPER(s, p), statGetCHR(s, p) }; };
			Item* old = st()->shoes; st()->shoes = nullptr;
			const std::vector<int> bare = all();
			std::string got; bool exact = true;
			for ( int s = 0; s < 6; ++s )
			{
				Item* x = newItem(IRON_BOOTS, EXCELLENT, 1, 1, mark(ModClasses::SANCT_PURITY) | (s << 7), true, &st()->inventory);
				st()->shoes = x;
				const std::vector<int> now = all();
				for ( int k = 0; k < 6; ++k ) { exact = exact && now[k] - bare[k] == (k == s ? 1 : 0); }
				got += ModClasses::itemRows(x).substr(0, ModClasses::itemRows(x).find('\n')) + " / ";
				st()->shoes = nullptr; list_RemoveNode(x->node);
			}
			st()->shoes = old;
			check(exact, "objet purifie porte : +1 dans la statistique ecrite, et elle seule", got);
			std::map<std::string, int> drawn;
			for ( int i = 0; i < 300; ++i ) { st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS; Item* x = newItem(IRON_BOOTS, WORN, -1, 1, i, false, nullptr); bless(x); const std::string t = ModClasses::itemRows(x); ++drawn[t.substr(0, t.find('\n'))]; free(x); }
			int low = 300; for ( auto& d : drawn ) { low = std::min(low, d.second); }
			check(drawn.size() >= 6, "les six statistiques sortent au hasard", f("%d statistiques, la plus rare %d fois sur 300", (int)drawn.size(), low));
		});
		// nouveaux pouvoirs
		once([]() {
			std::map<int, std::map<int, int>> drawn;
			const ItemType kinds[] = { IRON_SWORD, GLOVES, IRON_HELM, IRON_BREASTPIECE, STEEL_SHIELD, CLOAK, IRON_BOOTS, RING_STRENGTH, AMULET_WATERBREATHING, SHORTBOW, MAGICSTAFF_LIGHT };
			std::map<int, int> all;
			std::map<Item*, Uint32> aside; // sans objet purifie dans le sac, tous les pouvoirs sont possibles
			for ( node_t* n = st()->inventory.first; n; n = n->next ) { Item* x = (Item*)n->element; if ( ModClasses::isSanctified(x) ) { aside[x] = x->appearance; x->appearance = 0; } }
			for ( ItemType kind : kinds ) { for ( int i = 0; i < 80; ++i ) {
				st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS;
				Item* x = newItem(kind, WORN, -1, 1, i, false, nullptr);
				bless(x);
				++drawn[kind][ModClasses::sanctifiedEffect(x)]; ++all[ModClasses::sanctifiedEffect(x)];
				free(x);
			} }
			std::string s; bool varied = true;
			for ( auto& k : drawn ) { varied = varied && k.second.size() >= 2 && !k.second.count(0); s += f("%d ", (int)k.second.size()); }
			for ( auto& x : aside ) { x.first->appearance = x.second; }
			check(varied && all.size() == 14, "douze pouvoirs, plusieurs possibles par type d'objet", f("%d pouvoirs ; par type : %s", (int)all.size(), s.c_str()));
			// de preference un pouvoir que le joueur n'a pas encore
			Item* owned = newItem(IRON_BREASTPIECE, EXCELLENT, 2, 1, mark(ModClasses::SANCT_AEGIS), true, &st()->inventory);
			int again = 0;
			for ( int i = 0; i < 60; ++i ) { st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS; Item* x = newItem(STEEL_SHIELD, WORN, -1, 1, i, false, nullptr); bless(x); again += ModClasses::sanctifiedEffect(x) == ModClasses::SANCT_AEGIS; free(x); }
			check(again == 0, "un pouvoir deja possede n'est pas retire tant qu'il en reste d'autres", f("%d fois sur 60", again));
			list_RemoveNode(owned->node);
		});
		step([]() { return elapsed() > 300; }); // laisse s'eteindre les lumieres de ces 900 purifications d'affilee
		step([]() { low1 = std::min(low1, (real_t)light()); return elapsed() > 100; });
		once([]() { check(low1 - low0 < 10, "les lumieres des effets s'eteignent (1200 purifications)", f("minimum %.1f -> %.1f ; les torches seules varient de %.1f a %.1f", low0, low1, low0, high0)); });
		// Egide : un bouclier de 10 % des PV max, au-dessus de la barre de vie, qui se remplit apres 8 s sans degats
		static Item* oldPlate; static Item* aegis; static int full_; static int iconsLow;
		auto gauge = []() { Frame* fr = shown("mod aegis bar"); return fr ? std::string(fr->findField("aegis text")->getText()) : std::string("absente"); };
		auto later = [](real_t seconds) { once([=]() { ticks += (Uint32)(seconds * TICKS_PER_SECOND); stepStart = ticks; }); wait(3); };
		once([=]() {
			check(gauge() == "absente", "Egide : pas de jauge sans le pouvoir", gauge());
			iconsLow = StatusEffectQueue[0].getStatusEffectFrame()->getSize().y;
			oldPlate = st()->breastplate; aegis = newItem(IRON_BREASTPIECE, EXCELLENT, 2, 1, mark(ModClasses::SANCT_AEGIS), true, &st()->inventory);
			st()->breastplate = aegis; full_ = (int)std::lround(st()->MAXHP * 0.10);
		});
		wait(5);
		once([=]() {
			const std::string now = gauge(); st()->HP = 40; me()->modHP(-5);
			check(now == "0" && st()->HP == 35, "Egide : vide quand on vient de la mettre", now + f(", %d PV", st()->HP));
			st()->HP = 40;
		});
		later(8.1); wait(130);
		once([=]() {
			const std::string d = statusDesc("Aegis"); Frame* fr = shown("mod aegis bar"); const SDL_Rect hp = players[0]->hud.hpFrame->getSize();
			check(gauge() == std::to_string(full_) && full_ >= 2, "Egide : pleine a 10 % des PV max apres 8 s sans degats", gauge() + f(" sur %d PV max", st()->MAXHP));
			check(fr && fr->getSize().x == hp.x && fr->getSize().y + fr->getSize().h <= hp.y + 4 && fr->getSize().y + fr->getSize().h >= hp.y - 4, "Egide : sa jauge est posee sur la barre de vie");
			check(StatusEffectQueue[0].getStatusEffectFrame()->getSize().y == iconsLow - 24, "Egide : les icones d'effets montent pour lui laisser la place");
			check(d.find("+10% Max HP as a Shield\nRefills after 8s without Damage") == 0 && d.find(f("Shield: %d/%d", full_, full_)) != std::string::npos, "Egide : sa description", d);
		});
		shot("sanct_egide_pleine");
		once([=]() {
			st()->HP = 40; me()->modHP(-2); const int small = st()->HP;
			me()->modHP(-25);
			check(small == 40 && st()->HP == 40 - 27 + full_, "Egide : absorbe d'abord, le reste touche les PV", f("%d puis %d PV", small, st()->HP));
			me()->modHP(-3); check(st()->HP == 40 - 30 + full_, "Egide : vide, tout passe", f("%d PV", st()->HP));
		});
		wait(3);
		once([=]() { const std::string d = statusDesc("Aegis"); check(gauge() == "0" && d.find("Recharging: 8s") != std::string::npos, "Egide : jauge a zero et compte a rebours", gauge() + " / " + d); });
		later(6);
		once([=]() { st()->HP = 40; { const ModClasses::EffectTicks poison; me()->modHP(-1); } check(st()->HP == 39, "Egide vide : un poison passe"); });
		later(6);
		once([=]() { check(gauge() == "0", "Egide : des degats entre-temps repoussent la recharge", gauge()); });
		later(2.1); wait(50);
		once([=]() { const int half = atoi(gauge().c_str()); check(half > 0 && half < full_, "Egide : se remplit peu a peu", f("%d sur %d", half, full_)); });
		shot("sanct_egide");
		wait(80);
		once([=]() {
			check(gauge() == std::to_string(full_), "Egide : de nouveau pleine", gauge());
			// deux Egides ne se cumulent pas, un nouvel etage ne la vide pas
			Item* second = newItem(IRON_HELM, EXCELLENT, 2, 1, mark(ModClasses::SANCT_AEGIS), true, &st()->inventory);
			Item* helm = st()->helmet; st()->helmet = second;
			ModClasses::onMapLoaded();
			st()->HP = 40; me()->modHP(-20);
			check(st()->HP == 20 + full_, "Egide : deux ne se cumulent pas, un etage ne change rien", f("%d PV", st()->HP));
			st()->helmet = helm; list_RemoveNode(second->node);
			st()->HP = st()->MAXHP; st()->breastplate = oldPlate; list_RemoveNode(aegis->node);
		});
		wait(5);
		once([=]() { check(gauge() == "absente", "Egide retiree : la jauge disparait", gauge()); });
		static Item* blade; static Item* plain;
		once([]() { // Chatiment et Verdict
			blade = newItem(IRON_SWORD, EXCELLENT, 2, 1, mark(ModClasses::SANCT_SMITE), true, &st()->inventory);
			st()->weapon = blade;
			Entity* bones = spawn(SKELETON, (long)me()->x + 32, (long)me()->y); Entity* flesh = spawn(TROLL, (long)me()->x + 32, (long)me()->y + 16);
			auto mean = [](Entity* e) { int sum = 0; for ( int i = 0; i < 20000; ++i ) { sum += ModClasses::meleeDamage(st(), e, 10, false); } return sum / 200000.0; };
			const double undead = mean(bones), living = mean(flesh);
			check(fabs(undead - 1.2) < 0.01 && living == 1.0, "Chatiment : +20 % contre un mort-vivant seulement", f("x %.2f, x %.2f", undead, living));
			force(blade, ModClasses::SANCT_EXECUTE);
			const double healthy = mean(flesh); flesh->getStats()->HP = flesh->getStats()->MAXHP / 5; const double dying = mean(flesh);
			check(healthy == 1.0 && fabs(dying - 1.2) < 0.01, "Verdict : +20 % sous 30 % de PV seulement", f("x %.2f, x %.2f", healthy, dying));
			list_RemoveNode(bones->mynode); list_RemoveNode(flesh->mynode);
			force(blade, ModClasses::SANCT_HARVEST);
			st()->EXP = 0; // une montee de niveau soignerait aussi
			st()->HP = 20; st()->MP = 10; st()->MISC_FLAGS[SEAL_FLAG] = 0;
		});
		kill();
		once([]() { check(abs(st()->HP - 20 - part(st()->MAXHP, 4)) <= 1 && abs(st()->MP - 10 - part(st()->MAXMP, 4)) <= 1, "Moisson : un ennemi tue rend 4 % des PV et des PM", f("20 -> %d PV, 10 -> %d PM", st()->HP, st()->MP)); });
		wait(5);
		shot("sanct_moisson");
		once([]() { check(popup("Harvest") == f("Harvest +%d HP +%d MP", part(st()->MAXHP, 4), part(st()->MAXMP, 4)), "Moisson : annonce a l'ecran", popup("Harvest")); st()->weapon = nullptr; list_RemoveNode(blade->node); });
		static Entity* brute; static int bruteHP;
		once([]() { // Epines : un vrai coup de monstre
			plain = newItem(IRON_BREASTPIECE, EXCELLENT, 2, 1, mark(ModClasses::SANCT_THORNS), true, &st()->inventory);
			st()->breastplate = plain; st()->HP = st()->MAXHP;
			brute = spawn(TROLL, (long)me()->x + 16, (long)me()->y); bruteHP = brute->getStats()->HP;
			brute->yaw = atan2(me()->y - brute->y, me()->x - brute->x);
			int taken = 0;
			for ( int i = 0; i < 12 && brute->getStats()->HP == bruteHP; ++i ) { st()->HP = st()->MAXHP; brute->attack(1, 0, me()); taken = st()->MAXHP - st()->HP; }
			check(taken > 0 && bruteHP - brute->getStats()->HP == part(taken, 20), "Epines : 20 % du coup renvoyes", f("coup de %d, renvoi de %d", taken, bruteHP - brute->getStats()->HP));
			list_RemoveNode(brute->mynode);
			force(plain, ModClasses::SANCT_RAMPART);
			st()->breastplate = oldPlate; list_RemoveNode(plain->node);
			// Purete
			Item* boots = newItem(IRON_BOOTS, EXCELLENT, 2, 1, mark(ModClasses::SANCT_PURITY), true, &st()->inventory);
			Item* before = st()->shoes; st()->shoes = boots;
			me()->setEffect(EFF_SLOW, true, 1000, false); const int t0 = st()->EFFECTS_TIMERS[EFF_SLOW];
			for ( int i = 0; i < 100; ++i ) { ModClasses::updateSanctifiedGear(me(), st()); }
			check(t0 - st()->EFFECTS_TIMERS[EFF_SLOW] == 100, "Purete : un malus s'ecoule deux fois plus vite", f("%d ticks de moins en 100 ticks", t0 - st()->EFFECTS_TIMERS[EFF_SLOW]));
			st()->EFFECTS_TIMERS[EFF_SLOW] = 1; st()->shoes = before; list_RemoveNode(boots->node); st()->HP = st()->MAXHP;
		});
		wait(5);
		// une malediction levee autrement que par les sceaux : jamais neutre, toujours beni
		once([]() {
			st()->MISC_FLAGS[SEAL_FLAG] = 0;
			Item* x = newItem(IRON_BOOTS, WORN, -3, 1, 0, true, &st()->inventory);
			GenericGUI[0].openGUI(GUI_TYPE_ITEMFX, nullptr, 0, SCROLL_REMOVECURSE, SPELL_NONE);
			GenericGUI[0].uncurseItem(x);
			check(x->beatitude == 1 && !ModClasses::isSanctified(x), "parchemin : malediction -3 retiree, objet beni +1", f("%+d", x->beatitude));
			list_RemoveNode(x->node);
			Item* y = newItem(IRON_BOOTS, WORN, 0, 1, 0, true, &st()->inventory);
			ModClasses::liftCurse(0, y); check(y->beatitude == 1, "objet ramene a zero : beni", f("%+d", y->beatitude)); list_RemoveNode(y->node);
		});
		wait(5);
		once([]() { check(popup("Curse lifted") != "", "annonce de la malediction levee", popup("Curse")); });
		// vol de vie du Jugement
		once([]() {
			me()->setEffect(EFF_PUGILIST_JUDGEMENT, true, 500, false);
			Entity* foe = spawn(TROLL, (long)me()->x + 32, (long)me()->y);
			st()->HP = 10;
			for ( int i = 0; i < 100; ++i ) { ModClasses::onPunchLanded(me(), st(), foe, 8); }
			const int want = (int)std::lround(800 * ModClasses::judgementLifesteal);
			check(abs(st()->HP - std::min(10 + want, (int)st()->MAXHP)) <= 1, "Jugement : vol de vie exact sur 800 degats", f("+%d PV pour %.0f %%", st()->HP - 10, 100 * ModClasses::judgementLifesteal));
			st()->EFFECTS_TIMERS[EFF_PUGILIST_JUDGEMENT] = 1; list_RemoveNode(foe->mynode);
		});
		wait(5);
		once([]() { const int hp = st()->HP = 10; Entity* foe = spawn(TROLL, (long)me()->x + 32, (long)me()->y); for ( int i = 0; i < 100; ++i ) { ModClasses::onPunchLanded(me(), st(), foe, 8); } check(st()->HP == hp, "aucun vol de vie sans le Jugement"); list_RemoveNode(foe->mynode); st()->HP = st()->MAXHP; });
		once([]() { // l'aspect d'origine est conserve, et une relique purifiee reste une relique
			bool same = true;
			for ( int v = 0; v < items[CLOAK].variations; ++v )
			{
				st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS;
				Item* i = newItem(CLOAK, WORN, -1, 1, 5000 + v, false, nullptr);
				const int before = i->appearance % items[CLOAK].variations;
				same = same && bless(i) && (int)(i->appearance % items[CLOAK].variations) == before && ModClasses::isSanctified(i) && !ModClasses::relicName(i);
				free(i);
			}
			check(same && items[CLOAK].variations > 1, "l'aspect de l'objet est conserve", f("%d variantes", items[CLOAK].variations));
			st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS;
			Item* i = newItem(GLOVES, WORN, -1, 1, st()->gloves->appearance, true, nullptr);
			check(bless(i) && ModClasses::isSanctified(i) && ModClasses::relicName(i), "relique maudite puis purifiee : reste une relique", desc(i));
			free(i);
			st()->MISC_FLAGS[SEAL_FLAG] = 3;
		});
		once([]() {
			const auto seals = st()->MISC_FLAGS[SEAL_FLAG]; st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS;
			Item* x = newItem(IRON_PAULDRONS, DECREPIT, -1, 1, 0, true, nullptr); Item* mine = itemPickup(0, x); free(x);
			do { mine->beatitude = -1; mine->appearance = 0; st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS; bless(mine); } while ( ModClasses::isGiga(mine) );
			check(mine->beatitude == 0 && ModClasses::isSanctified(mine), "maudit purifie : +0", f("%+d", mine->beatitude)); st()->MISC_FLAGS[SEAL_FLAG] = seals;
			players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM);
		});
		wait(40);
		shot("sanct_cadre_zero");
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); if ( Item* x = find(IRON_PAULDRONS) ) { list_RemoveNode(x->node); } });
		once([]() {
			savegameCurrentFileIndex = 9;
			const int res = saveGame(9);
			SaveGameInfo info = getSaveGameInfo(true, 9);
			const bool ok = res == 0 && !info.players.empty();
			bool found = false, relic = false;
			if ( ok )
			{
				for ( auto& i : info.players[0].stats.inventory )
				{
					Item* x = newItem((ItemType)i.type, (Status)i.status, i.beatitude, i.count, i.appearance, i.identified, nullptr);
					found = found || (i.type == IRON_HELM && ModClasses::isSanctified(x) && x->beatitude >= 0 && ModClasses::sanctifiedEffect(x) == ModClasses::SANCT_HALO);
					relic = relic || (i.type == GLOVES && ModClasses::relicName(x));
					free(x);
				}
			}
			check(ok && info.players[0].char_class == CLASS_SANCTIFIER, "sauvegarde ecrite et relue avec la bonne classe");
			check(found && relic, "objet purifie et relique survivent a la sauvegarde");
			check(ok && info.players[0].stats.MISC_FLAGS.size() > 31 && info.players[0].stats.MISC_FLAGS[SEAL_FLAG] == 3 && info.players[0].stats.MISC_FLAGS[CURSE_FLAG] == ModClasses::cursesBroken(0), "sceaux et maledictions brisees sont sauvegardes");
			deleteSaveGame(SINGLE, 9);
		});
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
		once([]() { force(st()->helmet, ModClasses::SANCT_AEGIS); });
		wait(40);
		shot("sanct_inventaire");
		hover(185, 22, "sanct_infobulle");
		once([]() {
			const auto& t = players[0]->inventoryUI.itemTooltipDisplay;
			Frame* tip = tooltip();
			Frame* values = tip ? tip->findFrame("inventory mouse tooltip value frame") : nullptr;
			(void)t; check(golden(values, "mod gold ") == "Sanctified", "infobulle : Sanctified en or anime", golden(values, "mod gold "));
			Frame* attributes = tip ? tip->findFrame("inventory mouse tooltip attributes frame") : nullptr; std::string lines; bool gold_ = false;
			for ( int i = 0; attributes && i < 14; ++i ) { const std::string n = i ? f(" %d", i) : ""; Field* x = attributes->findField(("mod perk value" + n).c_str()); Frame::image_t* icon = attributes->findImage(("mod perk icon" + n).c_str());
				if ( x && !x->isDisabled() ) { lines += std::string(x->getText()) + " / "; if ( strstr(x->getText(), "Applies [Aegis]") ) { gold_ = icon && icon->path.find("effet_egide.png") != std::string::npos && x->getWordsToHighlight().size() == 1 && x->getWordsToHighlight().begin()->second == ModClasses::statusTitleColor(-101, 0); } } }
			check(gold_ && lines.find("+1 ") == 0, "infobulle : statistique puis Applies [Aegis], avec son bouclier et en or", lines);
			auto path = [](Frame* f, const char* n) { Frame::image_t* i = f ? f->findImage(n) : nullptr; return i ? i->path : std::string("absent"); };
			check(path(tip, "tooltip middle background").find("mod/or_C00") != std::string::npos && path(tip, "tooltip top left").find("mod/or_TL00") != std::string::npos && path(tip, "tooltip bottom right").find("mod/or_BR01") != std::string::npos, "infobulle : fond dore", path(tip, "tooltip middle background"));
			Field* title = tip ? tip->findField("inventory mouse tooltip header") : nullptr;
			Field* desc = nullptr;
			if ( tip ) { for ( auto fr : tip->getFrames() ) { if ( auto x = fr->findField("inventory mouse tooltip description") ) { desc = x; } } }
			check(title && strstr(title->getText(), "(+") && (desc || !desc), "infobulle courte : bonus dans le titre, sans detail du calcul", f("%s / %s", title ? title->getText() : "?", desc ? desc->getText() : "?"));
		});
		step([]() { return elapsed() > 22; });
		hover(185, 22, "sanct_infobulle_b");
		hover(185, 62, "sanct_infobulle_relique");
		once([]() { addSpell(SPELL_PUGILIST_JUDGEMENT, 0, true); players[0]->inventory_mode = INVENTORY_MODE_SPELL; });
		wait(30);
		hover(45, 262, "sanct_infobulle_sort");
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = true; });
		hover(45, 262, "sanct_infobulle_sort_details");
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = false; });
		once([]() { players[0]->inventory_mode = INVENTORY_MODE_ITEM; });
		wait(5);
		hover(185, 62, "sanct_infobulle_relique");
		once([]() { check(!players[0]->inventoryUI.itemTooltipDisplay.expanded, "les autres objets restent replies comme avant"); });
		once([]() { Frame* tip = tooltip(); Frame::image_t* i = tip ? tip->findImage("tooltip middle background") : nullptr; check(i && i->path.find("Hover_C00") != std::string::npos, "les autres objets gardent leur fond normal", i ? i->path : "absent"); });
		// l'effet en bas a gauche, comme ceux du jeu : la souris dessus montre ce qu'il fait
		once([]() { force(st()->helmet, ModClasses::SANCT_AEGIS); });
		wait(260);
		hoverStatus("Aegis", "sanct_effet_souris");
		once([]() {
			Frame* tip = StatusEffectQueue[0].statusEffectTooltipFrame; std::string all;
			if ( tip && !tip->isDisabled() ) { for ( Field* x : tip->getFields() ) { if ( !x->isDisabled() ) { all += std::string(x->getText()) + " / "; } } }
			check(all.find("AEGIS") != std::string::npos && all.find("Max HP") != std::string::npos && all.find("Shield: ") != std::string::npos, "effet sanctifie : sa description sous la souris", all);
		});
		// une rangee bien remplie, pour la page du mod
		static Item* worn[6]; static std::vector<Item*> lent;
		once([]() {
			auto lend = [](Item*& slot, Item*& was, ItemType type, int power) { was = slot; slot = newItem(type, EXCELLENT, 1, 1, mark(power), true, &st()->inventory); lent.push_back(slot); };
			lend(st()->breastplate, worn[0], IRON_BREASTPIECE, ModClasses::SANCT_THORNS); lend(st()->cloak, worn[1], CLOAK, ModClasses::SANCT_SHROUD); lend(st()->gloves, worn[2], GAUNTLETS, ModClasses::SANCT_FERVOR);
			lend(st()->shoes, worn[3], IRON_BOOTS, ModClasses::SANCT_PILGRIM); lend(st()->ring, worn[4], RING_STRENGTH, ModClasses::SANCT_CLARITY); lend(st()->amulet, worn[5], AMULET_WATERBREATHING, ModClasses::SANCT_TITHE);
		});
		wait(700); // les annonces defilent, puis se rangent
		hoverStatus("Aegis", "sanct_effets");
		once([]() {
			int icons = 0; for ( auto& e : StatusEffectQueue[0].effectQueue ) { icons += e.effect < -100; }
			check(icons == 7, "sept pouvoirs portes, sept icones", f("%d", icons));
			st()->breastplate = worn[0]; st()->cloak = worn[1]; st()->gloves = worn[2]; st()->shoes = worn[3]; st()->ring = worn[4]; st()->amulet = worn[5];
			for ( Item* x : lent ) { list_RemoveNode(x->node); }
		});
		once([]() { force(st()->helmet, ModClasses::SANCT_HALO); mousex = mousey = 0; });
		wait(8);
		once([]() { check(statusDesc("Aegis").empty() && statusDesc("Heal Aura").find("HP every 6s") != std::string::npos, "l'icone suit l'objet porte", statusDesc("Heal Aura")); });
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		nextFloor();
		once([]() {
			check(ModClasses::seals(0) == 3 && !ModClasses::canPurify(0), "les sceaux suivent a l'etage suivant", f("etage %d, %d sceaux", currentlevel, ModClasses::seals(0)));
			check(st()->helmet && ModClasses::isSanctified(st()->helmet), "le casque purifie a suivi");
		});
		once([]() {
			Entity* chest = newEntity(188, 1, map.entities, nullptr);
			chest->behavior = &actChest;
			chest->x = me()->x; chest->y = me()->y; chest->flags[PASSABLE] = true;
			node_t* n = list_AddNodeFirst(&chest->children);
			list_t* inv = (list_t*)malloc(sizeof(list_t)); inv->first = inv->last = nullptr;
			n->element = inv; n->deconstructor = &emptyDeconstructor; n->size = sizeof(list_t);
			openedChest[0] = chest;
			list_t* l = chest->getChestInventoryList();
			check(l != nullptr, "coffre de test ouvert");
			if ( l )
			{
				st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS;
				Item* got = takeItemFromChest(0, newItem(BRACERS, WORN, -1, 1, 0, false, l), 1, nullptr, false);
				check(got && got->beatitude == -1 && !ModClasses::isSanctified(got), "objet pris dans un coffre : inchange", desc(got));
				bless(got);
				check(got && (got->beatitude == 0 || got->beatitude == 4) && ModClasses::isSanctified(got), "puis choisi : gants -1 -> +0", desc(got));
				got = takeItemFromChest(0, newItem(CHAIN_HAUBERK, WORN, -3, 1, 0, false, l), 1, nullptr, false);
				check(got && got->beatitude == -3 && !ModClasses::isSanctified(got), "2e objet du coffre : inchange", desc(got));
			}
			openedChest[0] = nullptr;
			list_RemoveNode(chest->mynode);
		});
		once([]() {
			st()->GOLD = 5000; st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS;
			list_t shop; shop.first = shop.last = nullptr;
			Item* it = newItem(STEEL_SHIELD, WORN, -1, 1, 0, true, &shop);
			bool all = false;
			players[0]->shopGUI.itemUnknownPreventPurchase = false;
			const bool ok = buyItemFromShop(0, it, all);
			Item* got = find(STEEL_SHIELD);
			check(ok && got && got->beatitude == -1 && !ModClasses::isSanctified(got) && st()->GOLD < 5000, "objet achete en boutique : inchange", desc(got));
			if ( got ) { bless(got); check(ModClasses::isSanctified(got) && !bless(got), "puis sanctifie, une seule fois", desc(got)); }
		});
		once([]() {
			const int s0 = st()->STR + st()->CON + st()->DEX + st()->INT + st()->PER + st()->CHR, h0 = st()->MAXHP;
			for ( int i = 0; i < 8; ++i ) { st()->EXP += 100; me()->handleEffects(st()); }
			const int s1 = st()->STR + st()->CON + st()->DEX + st()->INT + st()->PER + st()->CHR;
			check(st()->LVL >= 9 && s1 > s0 && st()->MAXHP > h0, "montee de niveau normale", f("niveau %d, PV %d -> %d, stats %+d", st()->LVL, h0, st()->MAXHP, s1 - s0));
		});
	}

	static int mpBefore;
	void cast(bool full)
	{
		once([=]() {
			st()->MP = full ? st()->MAXMP : st()->MP;
			mpBefore = st()->MP;
			castSpellInit(me()->getUID(), getSpellFromID(SPELL_SUMMON), false, false); // vraie incantation, mana compris
		});
		wait(200);
	}

	// une case de sol libre, loin du joueur mais bien dans la carte
	void sendFar(Entity* e)
	{
		for ( int x = 1; x < (int)map.width - 1; ++x )
		{
			for ( int y = 1; y < (int)map.height - 1; ++y )
			{
				const int i = y * MAPLAYERS + x * MAPLAYERS * map.height;
				if ( map.tiles[i] && !map.tiles[OBSTACLELAYER + i] && hypot(x * 16 + 8 - me()->x, y * 16 + 8 - me()->y) > 12 * 16 )
				{
					e->x = x * 16 + 8; e->y = y * 16 + 8;
					return;
				}
			}
		}
	}
	std::string soulState(Entity* prey, Uint32 uid)
	{
		Entity* p = uidToEntity(uid);
		std::string s = f("ames %d, maitre %d PV, serviteurs", ModClasses::souls(0), st()->HP);
		for ( auto e : summons() ) { s += f(" %d", e->getStats()->HP); }
		return s + (uid == 0 ? ", proie non apparue" : !p ? ", proie disparue" : f(", proie %d PV, tick %d, a %.0f", p->getStats() ? p->getStats()->HP : -1, (int)p->ticks, hypot(p->x - me()->x, p->y - me()->y)));
	}

	void poseSummons() // cote a cote devant le joueur, immobiles
	{
		int i = 0;
		for ( auto e : summons() ) { e->x = me()->x + 30 * cos(me()->yaw) + (i ? 9 : -9) * sin(me()->yaw); e->y = me()->y + 30 * sin(me()->yaw) - (i ? 9 : -9) * cos(me()->yaw); e->yaw = me()->yaw + PI; e->setEffect(EFF_STUNNED, true, 40, false); e->new_x = e->x; e->new_y = e->y; ++i; }
	}

	void scenarioThana()
	{
		once([]() {
			check(client_classes[0] == CLASS_THANATURGE, "classe choisie", playerClassLangEntry(client_classes[0], 0));
			check(st()->weapon && st()->weapon->type == BONE_SHORTBOW && st()->shield && st()->shield->type == QUIVER_BONE, "arc et carquois en main", f("PV %d PM %d, attaque a distance %d", st()->MAXHP, st()->MAXMP, me()->getRangedAttack(st()->shield ? st()->shield->weaponGetAttack(st()) : 0)));
			check(find(POTION_RESTOREMAGIC) && find(QUIVER_LIGHTWEIGHT), "sac de depart");
			check(st()->INT == 2 && st()->CON == 0 && st()->DEX == 1 && st()->CHR == 1 && st()->STR == -1, "caracteristiques : +2 Intellect, 0 Constitution", f("INT %d CON %d", st()->INT, st()->CON));
			check(st()->weapon && !strcmp(st()->weapon->getName(), "Soulstring Bow") && st()->helmet && ModClasses::relicName(st()->helmet) && st()->cloak && ModClasses::relicName(st()->cloak), "reliques nommees", st()->weapon ? st()->weapon->getName() : "");
			check(players[0]->hud.weapon && players[0]->hud.weapon->sprite == 2445, "arc des ames en premiere personne", f("%d", players[0]->hud.weapon ? players[0]->hud.weapon->sprite : 0));
			int worn = 0;
			for ( node_t* n = me()->children.first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( n != me()->children.first ) { worn += e->sprite == 2444 || e->sprite == 2446 || e->sprite == 2447; } }
			check(worn == 3, "arc, capuche et linceul portes", f("%d sur 3", worn));
			check(cost() == 18, "invocation 5 % plus chere (17 -> 18 PM)", f("%d PM sur %d", cost(), st()->MAXMP));
			std::string bar;
			for ( int i = 0; i < NUM_HOTBAR_SLOTS; ++i ) { Item* it = uidToItem(players[0]->hotbar.slots()[i].item); bar += f("[%s] ", it ? it->getName() : "-"); }
			say("      barre : %s", bar.c_str());
		});
		clearFloor();
		shot("thana_depart");
		outside(true);
		shot("thana_exterieur");
		outside(true, 1.0);
		shot("thana_portrait");
		outside(false);
		cast(true);
		once([]() { check(mpBefore - st()->MP >= 16 && mpBefore - st()->MP <= 18, "PM depenses", f("%d -> %d", mpBefore, st()->MP)); });
		wait(40);
		static int hp3, str3;
		once([]() {
			auto v = summons();
			check(v.size() == 1 && ModClasses::summonPortrait(v[0]->getStats()), "au depart, un seul serviteur : le Gardien", f("%d, INT %d", (int)v.size(), me()->getINT()));
			if ( v.size() ) { hp3 = v[0]->getStats()->MAXHP; str3 = v[0]->getSTR(); check(hp3 == 60 + 9 && v[0]->getStats()->HP == hp3, "INT 3 : +9 PV", f("%d/%d PV, FOR %d, CON %d", v[0]->getStats()->HP, hp3, str3, v[0]->getCON())); }
			st()->INT = 7; // 8 avec le linceul
		});
		shot("thana_un_serviteur");
		cast(true);
		once([]() { check(me()->getINT() == 8 && summons().size() == 1, "INT 8 : toujours un seul", f("INT %d, %d", me()->getINT(), (int)summons().size())); st()->INT = 8; });
		wait(80);
		once([]() { check(popup("2nd servant") != "", "INT 9 : annonce du 2e serviteur", popup("2nd")); });
		cast(true);
		wait(30);
		once([]() {
			auto v = summons();
			if ( v.size() == 2 )
			{
				check(v[0]->getStats()->MAXHP == 60 + 27 && v[1]->getStats()->MAXHP == 45 + 18 && v[0]->getSTR() == str3 + 2, "INT 9 : plus de PV et de force", f("Gardien %d PV FOR %d, Veilleur %d PV DEX %d", v[0]->getStats()->MAXHP, v[0]->getSTR(), v[1]->getStats()->MAXHP, v[1]->getDEX()));
				v[0]->getStats()->HP = 40; st()->INT = 17;
			}
		});
		wait(30);
		once([]() {
			auto v = summons(); if ( v.empty() ) { return; }
			check(v[0]->getStats()->MAXHP == 60 + 54 && v[0]->getStats()->HP < 60, "INT 18 : PV max montent sans soigner", f("%d/%d PV", v[0]->getStats()->HP, v[0]->getStats()->MAXHP));
			st()->INT = 8;
		});
		wait(30);
		once([]() {
			auto v = summons(); if ( v.empty() ) { return; }
			check(v[0]->getStats()->MAXHP == 87 && v[0]->getStats()->HP <= 40, "retour a INT 9 : pas de cumul", f("%d/%d PV", v[0]->getStats()->HP, v[0]->getStats()->MAXHP));
			for ( auto e : v ) { e->getStats()->HP = e->getStats()->MAXHP; }
		});
		once([]() {
			auto v = summons();
			check(v.size() == 2, "deux serviteurs a 9 INT", f("%d : %s, %s", (int)v.size(), v.size() > 0 ? v[0]->getStats()->name : "-", v.size() > 1 ? v[1]->getStats()->name : "-"));
			say("      PV des serviteurs : %d et %d", v.size() > 0 ? v[0]->getStats()->HP : 0, v.size() > 1 ? v[1]->getStats()->HP : 0);
		});
		shot("thana_invocations");
		once([]() {
			auto v = summons();
			bool dressed = v.size() == 2;
			for ( auto e : v )
			{
				node_t* torso = list_Node(&e->children, LIMB_HUMANOID_TORSO);
				dressed = dressed && e->sprite >= 2417 && torso && ((Entity*)torso->element)->sprite == e->sprite + 1 && e->getMonsterTypeFromSprite() == SKELETON;
			}
			check(dressed, "corps sculptes du Gardien et du Veilleur", v.size() == 2 ? f("%s %d, %s %d", v[0]->getStats()->name, v[0]->sprite, v[1]->getStats()->name, v[1]->sprite) : "");
			poseSummons();
		});
		wait(4);
		shot("thana_serviteurs");
		static int hp0, tot0;
		once([]() { // proche de ses serviteurs, blesse a 50 %
			for ( auto e : summons() ) { e->x = me()->x; e->y = me()->y; }
			st()->HP = st()->MAXHP / 2; hp0 = st()->HP; tot0 = 0;
			for ( auto e : summons() ) { tot0 += e->getStats()->HP; }
		});
		wait(35);
		once([]() {
			int tot = 0; for ( auto e : summons() ) { tot += e->getStats()->HP; }
			check(st()->HP > hp0 && tot < tot0 && (st()->HP - hp0) <= (tot0 - tot) + 1, "ils soignent leur maitre avec leurs propres PV", f("maitre %d -> %d, serviteurs %d -> %d", hp0, st()->HP, tot0, tot));
			st()->HP = st()->MAXHP;
		});
		shot("thana_soin");
		// ames
		static Entity* prey; static Uint32 preyUid = 0;
		once([]() {
			for ( auto e : summons() ) { e->getStats()->HP = e->getStats()->MAXHP; }
			check(ModClasses::souls(0) == 0, "aucune ame au depart");
			prey = spawn(GOBLIN, (long)me()->x + 60, (long)me()->y);
			preyUid = prey ? prey->getUID() : 0;
			if ( prey ) { prey->setHP(0); }
			say("      depart : %s", soulState(prey, preyUid).c_str());
		});
		wait(22);
		once([]() { say("      22 ticks : %s", soulState(prey, preyUid).c_str()); });
		shot("thana_ame");
		wait(30);
		once([]() { check(ModClasses::souls(0) == 1, "ame d'un ennemi mort recoltee", soulState(prey, preyUid)); });
		static int wounded;
		once([]() { auto v = summons(); if ( v.size() ) { v[0]->getStats()->HP = v[0]->getStats()->MAXHP * 2 / 5; wounded = v[0]->getStats()->HP; } });
		wait(40);
		once([]() { auto v = summons(); check(v.size() && v[0]->getStats()->HP > wounded && ModClasses::souls(0) == 0, "l'ame soigne un serviteur blesse", f("%d -> %d PV", wounded, v.size() ? v[0]->getStats()->HP : 0)); });
		wait(160);
		once([]() { say("      avant la 2e : %s", soulState(prey, preyUid).c_str()); prey = spawn(GOBLIN, (long)me()->x + 60, (long)me()->y); preyUid = prey ? prey->getUID() : 0; if ( prey ) { prey->setHP(0); } });
		wait(20);
		once([]() {
			check(ModClasses::souls(0) == 1, "nouvelle ame recoltee");
			for ( auto e : summons() ) { sendFar(e); e->getStats()->HP = e->getStats()->MAXHP; } // loin : il est seul
			st()->HP = st()->MAXHP / 5; hp0 = st()->HP;
		});
		wait(60);
		once([]() { check(st()->HP <= hp0 + 1 && ModClasses::souls(0) == 1, "seul et mourant, aucune ame ne le sauve", f("%d -> %d PV, %d ame", hp0, st()->HP, ModClasses::souls(0))); st()->HP = st()->MAXHP; for ( auto e : summons() ) { e->x = me()->x; e->y = me()->y; } });
		wait(200);
		once([]() {
			say("      apres : %s", soulState(prey, preyUid).c_str());
			tot0 = 0; for ( auto e : summons() ) { tot0 += e->getStats()->HP; }
		});
		wait(60);
		once([]() {
			int tot = 0; for ( auto e : summons() ) { tot += e->getStats()->HP; }
			check(tot >= tot0, "maitre en pleine forme : aucun PV depense", f("%d -> %d", tot0, tot));
			// reserve : blesse mais pas mourant, le serviteur garde un quart de sa vie
			for ( auto e : summons() ) { e->getStats()->HP = e->getStats()->MAXHP / 4; }
			st()->HP = st()->MAXHP / 2; hp0 = st()->HP;
			ModClasses::onMapLoaded();
		});
		wait(35);
		once([]() {
			check((int)summons().size() == 2, "a un quart de vie ils ne se tuent pas pour une blessure legere");
			// maitre mourant : ils ne se sacrifient plus
			for ( auto e : summons() ) { e->getStats()->HP = 3; }
			st()->HP = 2; ModClasses::onMapLoaded();
		});
		wait(45);
		once([]() {
			check(summons().size() == 2, "maitre mourant : ils ne se sacrifient pas pour le sauver", f("maitre a %d PV, %d serviteurs debout", st()->HP, (int)summons().size()));
			st()->HP = st()->MAXHP;
			auto v = summons(); if ( v.size() ) { v[0]->setMP(0); v[0]->setHP(0); }
		});
		wait(20);
		once([]() { check(summons().size() == 1 && ModClasses::summonIsDead(st()) && cost() == 36, "serviteur mort : le double, plus 5 % (36 PM)", f("%d PM", cost())); check(popup("Servant") == "Servant fallen: 36 MP", "annonce du serviteur tombe", popup("Servant")); });
		wait(20);
		shot("thana_mort");
		// le drapeau survit a la montee de niveau d'un serviteur et a la sauvegarde
		once([]() {
			savegameCurrentFileIndex = 9;
			const int r = saveGame(9);
			SaveGameInfo info = getSaveGameInfo(true, 9);
			const bool ok = !info.players.empty() && info.players[0].stats.MISC_FLAGS.size() > 8;
			const bool dead = ok && (info.players[0].stats.MISC_FLAGS[8] & 1);
			check(r == 0 && dead, "l'etat « serviteur mort » est sauvegarde");
			deleteSaveGame(SINGLE, 9);
		});
		cast(true);
		once([]() {
			check(summons().size() == 2, "les deux sont releves");
			check(mpBefore - st()->MP >= 32 && mpBefore - st()->MP <= 36, "la reinvocation a coute cher", f("%d -> %d PM", mpBefore, st()->MP));
			check(!ModClasses::summonIsDead(st()) && cost() == 18, "le cout redevient normal", f("%d PM", cost()));
		});
		// relancer avec les deux en vie n'est pas une mort
		cast(true);
		once([]() {
			check(summons().size() == 2 && !ModClasses::summonIsDead(st()) && cost() == 18, "les rappeler vivants ne compte pas comme une mort", f("%d serviteurs, %d PM", (int)summons().size(), cost()));
		});
		// rappel volontaire par ordre
		once([]() { auto v = summons(); if ( v.size() ) { v[0]->monsterAllySendCommand(ALLY_CMD_RETURN_SOUL, 0, 0); } });
		wait(20);
		once([]() { check(summons().size() == 1 && !ModClasses::summonIsDead(st()), "rendre l'ame d'un serviteur ne penalise pas"); });
		cast(true);
		nextFloor();
		wait(50);
		once([]() { check(summons().size() == 2, "les serviteurs suivent a l'etage suivant", f("etage %d, %d serviteurs", currentlevel, (int)summons().size())); });
		// les serviteurs ont le niveau et l'experience de leur maitre, sans gonfler les PV enregistres
		static int savedLvl;
		once([]() { savedLvl = st()->LVL; for ( auto e : summons() ) { check(e->getStats()->LVL == st()->LVL && e->getStats()->EXP == st()->EXP, "serviteur : niveau et experience du maitre", f("%d / %d, %d / %d XP", e->getStats()->LVL, st()->LVL, e->getStats()->EXP, st()->EXP)); } st()->LVL = 8; st()->EXP = 42; });
		wait(260);
		once([]() {
			auto v = summons();
			for ( auto e : v )
			{
				const bool first = !strcmp(e->getStats()->name, "Guardian") || strstr(e->getStats()->name, "Guardian");
				const int saved = first ? st()->playerSummonLVLHP : st()->playerSummon2LVLHP;
				check(e->getStats()->LVL == 8 && e->getStats()->EXP == 42 && (saved >> 16) == e->getStats()->LVL && e->getStats()->MAXHP == (saved & 0xFFFF) + 9 * (first ? 3 : 2), "serviteur rattrape son maitre", f("%s niveau %d, %d PV dont %d de base", e->getStats()->name, e->getStats()->LVL, e->getStats()->MAXHP, saved & 0xFFFF));
			}
			st()->LVL = savedLvl; st()->EXP = 0;
		});
		shot("thana_niveau8");
		// ils se battent vraiment
		static Entity* mob; static Uint32 mobUid;
		once([]() {
			for ( auto e : summons() ) { e->x = me()->x; e->y = me()->y; }
			mob = spawn(GOBLIN, (long)me()->x + 32, (long)me()->y);
			mobUid = mob ? mob->getUID() : 0;
			if ( mob ) { mob->getStats()->HP = 60; mob->getStats()->MAXHP = 60; }
			buddhamode = true;
		});
		step([]() { Entity* e = uidToEntity(mobUid); return !e || !e->getStats() || e->getStats()->HP < 60 || elapsed() > 600; });
		once([]() {
			Entity* e = uidToEntity(mobUid);
			check(!e || e->getStats()->HP < 60, "ils attaquent les ennemis sans aide", f("gobelin a %d PV sur 60", e ? e->getStats()->HP : 0));
			buddhamode = false;
		});
		shot("thana_combat");
		// Arc des ames : une ame pleine donne aussi du mana, on compare donc a un arc ordinaire
		clearFloor();
		static int mp0, lvl0; static Entity* target; static Uint32 targetUid; static Item* plainBow; static Item* soulBow; static Item* cowlBack;
		auto fire = [](bool relicBow) {
			once([relicBow]() {
				if ( !soulBow ) { soulBow = st()->weapon; plainBow = newItem(BONE_SHORTBOW, EXCELLENT, 0, 1, 0, true, &st()->inventory); }
				st()->weapon = relicBow ? soulBow : plainBow;
				cowlBack = st()->helmet; st()->helmet = nullptr; // sa regeneration fausserait le compte
				for ( auto e : summons() ) { sendFar(e); } // rien entre l'arc et la cible
				target = spawn(GOBLIN, (long)(me()->x + 40 * cos(me()->yaw)), (long)(me()->y + 40 * sin(me()->yaw)));
				if ( target ) { target->setHP(1); target->setEffect(EFF_STUNNED, true, 500, false); }
				targetUid = target ? target->getUID() : 0;
				me()->yaw = target ? atan2(target->y - me()->y, target->x - me()->x) : me()->yaw;
				st()->INT = 2; // l'INT accelere aussi le retour du mana
				st()->EXP = 0; lvl0 = st()->LVL; st()->HP = st()->MAXHP; st()->MP = 20; mp0 = 20;
				me()->attack(0, Stat::getMaxAttackCharge(st()), nullptr);
			});
			step([]() { return !uidToEntity(targetUid) || elapsed() > 90; });
			once([]() { st()->helmet = cowlBack; });
			once([]() { say("      %d ames, niveau %d, cible %s", ModClasses::souls(0), st()->LVL, target && uidToEntity(targetUid) ? "debout" : "morte"); });
		};
		once([]() {
			Item* helm = st()->helmet;
			check(helm && ModClasses::relicName(helm) && st()->cloak && ModClasses::statBonus(st(), me(), STAT_INT) >= 1, "linceul : +1 Intelligence");
			st()->MISC_FLAGS[SEAL_FLAG] = 0; st()->MP = st()->MAXMP; st()->HP = std::max(1, st()->MAXHP / 10); // un test precedent a pu user le voile
		});
		wait(20);
		once([]() {
			check(st()->HP > st()->MAXHP / 10 && st()->MP < st()->MAXMP, "capuche : sous 20 % PV, des PM soignent", f("%d PV, %d PM", st()->HP, st()->MP));
			const int con = ModClasses::statBonus(st(), me(), STAT_CON);
			check(con >= 1, "voile utilise : +1 Constitution", f("%d", con));
			st()->MP = st()->MAXMP; st()->HP = 1;
		});
		wait(20);
		once([]() {
			check(st()->MP == st()->MAXMP, "le voile ne sert qu'une fois", f("%d PM", st()->MP));
			st()->HP = st()->MAXHP; st()->MP = st()->MAXMP;
		});
		fire(true);
		once([]() { check(st()->MP - mp0 == 2, "Arc des ames : +2 PM par ennemi tue", f("%d -> %d PM", mp0, st()->MP)); });
		shot("thana_arc");
		wait(60);
		fire(false);
		once([]() { check(st()->LVL == lvl0 && st()->MP >= mp0 && st()->MP <= mp0 + 1 /* regeneration naturelle */, "arc ordinaire : aucun mana rendu, aucun mana pris", f("%d -> %d PM", mp0, st()->MP)); st()->weapon = soulBow; list_RemoveNode(plainBow->node); st()->MP = st()->MAXMP; });
		wait(60);
		clearFloor();
	}

	// --- Giga Sanctified : de vraies purifications jusqu'au critique ---
	void scenarioGiga()
	{
		static Item* giga; static Item* plain; static int tries;
		clearFloor();
		once([]() {
			tries = 0;
			for ( ItemType type : { IRON_HELM, IRON_SWORD } )
			{
				Item* got = nullptr; Item* usual = nullptr;
				for ( int i = 0; i < 400 && !(got && usual); ++i )
				{
					++tries;
					st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS;
					Item* x = newItem(type, EXCELLENT, -1, 1, 0, true, nullptr);
					const bool ok = bless(x);
					Item*& keep = ModClasses::isGiga(x) ? got : usual;
					if ( ok && !keep ) { keep = x; } else { free(x); }
				}
				check(got && usual && got->beatitude == 4 && usual->beatitude == 0, type == IRON_HELM ? "casque -1 : Giga +4, sinon +0" : "epee -1 : Giga +4, sinon +0", desc(got) + " / " + desc(usual));
				st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS;
				for ( int bad : { -2, -5 } )
				{
					Item* x = nullptr;
					do { free(x); st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS; x = newItem(type, EXCELLENT, bad, 1, 0, true, nullptr); bless(x); } while ( ModClasses::isGiga(x) );
					check(x->beatitude == 0 && ModClasses::isSanctified(x) && ModClasses::seals(0) == 0, "-2 ou pire : +0 avec son pouvoir, sceaux consommes", desc(x)); free(x);
				}
				{ // Giga : toujours +5, sans limite ; ordinaire : +5 au plus, sans jamais baisser
					std::string all; bool exact = true;
					for ( int was : { -2, -9, 0, 3, 5, 12 } )
					{
						int giga = 99, low = 99, high = -99;
						for ( int i = 0; i < 900 && (giga == 99 || i < 150); ++i ) { st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS; Item* x = newItem(type, EXCELLENT, was, 1, i, true, nullptr); bless(x); if ( ModClasses::isGiga(x) ) { giga = x->beatitude; } else { low = std::min(low, (int)x->beatitude); high = std::max(high, (int)x->beatitude); } free(x); }
						exact = exact && giga == std::max(1, was + 5) && low == (was < 0 ? 0 : was >= 5 ? was : was + 1) && high == low;
						all += f("%+d : Giga %+d, sinon %+d a %+d ; ", was, giga, low, high);
					}
					check(exact, "Giga = +5 sans plafond", all);
					int widest = 0; std::string longest; // chaque effet tient dans l'infobulle sans etre coupe
					for ( int power = 1; power <= 14; ++power ) { Item* x = newItem(type, EXCELLENT, 1, 1, mark(power), true, nullptr); const int w = ModClasses::tooltipWidth(x); if ( w > widest ) { widest = w; longest = ModClasses::itemRows(x); } free(x); }
					check(widest > 100 && widest < 400, "les 14 effets tiennent en largeur", f("%d ; ", widest) + longest);
				}
				{
					std::map<int, int> points, luck; int normal = 0;
					for ( int i = 0; i < 4000; ++i )
					{
						st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS;
						Item* x = newItem(type, EXCELLENT, -1, 1, i, true, nullptr);
						bless(x); ++luck[x->beatitude];
						const std::string rows = ModClasses::itemRows(x), line = rows.substr(0, std::min(rows.find("Applies ["), rows.find("Applique [")));
						int sum = 0; for ( size_t c = 0; c + 1 < line.size(); ++c ) { if ( line[c] == '+' ) { sum += line[c + 1] - '0'; } }
						if ( ModClasses::isGiga(x) ) { ++points[sum]; } else { normal += sum != 1; }
						free(x);
					}
					check(points.size() == 2 && points[3] > points[4] && points[4] > 10 && points[3] + points[4] > 85 && points[3] + points[4] < 155 && normal == 0, "Giga : 3 points de stats, parfois 4 ; ordinaire : 1", f("%d a 3 points, %d a 4", points[3], points[4]));
					check(luck.size() == 2 && luck[0] > 3800 && luck[4] > 80, "-1 : +0, ou +4 en Giga", f("%d a +0, %d a +4", luck[0], luck[4]));
				}
				if ( got && usual ) { const int base = usual->getGoldValue(), a = ModClasses::shownValue(usual), b = ModClasses::shownValue(got);
					check(b >= a * 5 / 2 - 2 && a > base, "prix affiche : Giga = Sanctified +150 %", f("base %d, Sanctified %d, Giga %d", base, a, b));
					check(got->sellValue(0) > usual->sellValue(0) * 2, "prix de vente", f("Sanctified %d, Giga %d", usual->sellValue(0), got->sellValue(0))); }
				if ( got && usual ) { const int full = items[type].weight; check(usual->getWeight() == full && got->getWeight() == (full * 4 + 2) / 5, "poids : Giga 20 % plus leger", f("%d -> %d", usual->getWeight(), got->getWeight())); 
					std::string t = ModClasses::itemRows(got); check(t.find("STR") == std::string::npos && t.find(", +") == std::string::npos && std::count(t.begin(), t.end(), '\n') >= 1, "Giga : noms complets, une statistique par ligne", t); }
				if ( got && usual ) { // usure : porte, un Giga ne s'abime pas
					Item* before = st()->helmet; st()->helmet = got; const Status full = got->status;
					for ( int i = 0; i < 200; ++i ) { if ( me()->spellEffectPreserveItem(got) ) { continue; } got->status = (Status)std::max((int)BROKEN, got->status - 1); }
					const bool kept = got->status == full; me()->degradeArmor(*st(), *got, 4); st()->helmet = usual;
					int sometimes = 0; for ( int i = 0; i < 300; ++i ) { sometimes += me()->spellEffectPreserveItem(usual) ? 1 : 0; }
					check(kept && got->status == full && sometimes < 300, "Giga incassable, les autres s'usent encore", desc(got) + f(" ; l'autre : %d / 300", sometimes)); st()->helmet = before; }
				if ( type == IRON_HELM ) { giga = got; plain = usual; }
			}
			for ( int k = 0; k < 2; ++k )
			{
				SDL_Surface* bulle = players[0]->worldUI.worldTooltipItem.blitItemWorldTooltip(k ? giga : plain);
				check(bulle && IMG_SavePNG(bulle, k ? "test_giga_bulle.png" : "test_giga_bulle_normal.png") == 0, "bulle au sol");
			}
			for ( int i = 0; i < 400; ++i ) // le bandeau doit etre celui d'un Giga
			{
				st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS;
				Item* x = newItem(IRON_HELM, EXCELLENT, -1, 1, 0, true, nullptr);
				bless(x);
				const bool done = ModClasses::isGiga(x); free(x);
				if ( done ) { break; }
			}
		});
		wait(50);
		once([]() { Frame* banner = shown("mod purified"); check(banner && golden(banner, "title ").find("Giga Sanctifi") == 0, "bandeau Giga"); });
		shot("giga_bandeau");
		wait(20);
		once([]() { // chances mesurees sur 10000 tirages
			auto rate = [](ItemType type, int was) { int n = 0; for ( int i = 0; i < 10000; ++i ) { st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS; Item* x = newItem(type, EXCELLENT, was, 1, i, true, nullptr); bless(x); n += ModClasses::isGiga(x); free(x); } return n / 100.0; };
			const double normal = rate(IRON_HELM, 0), blessed = rate(IRON_HELM, 2), cursed = rate(IRON_HELM, -3), potion = rate(POTION_HEALING, -1);
			check(fabs(normal - 1.5) < 0.5 && fabs(blessed - 1.5) < 0.5 && fabs(cursed - 3) < 0.7 && potion == 0, "Giga : 1,5 % normal ou beni, 3 % maudit", f("%.2f %%, %.2f %%, %.2f %%, potion %.0f %%", normal, blessed, cursed, potion));
			std::string no, yes; int bad = 0;
			for ( int t = 0; t < NUMITEMS; ++t )
			{
				st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS;
				Item* x = newItem((ItemType)t, EXCELLENT, 0, 3, 7, true, nullptr);
				const int looks = std::max(1, (int)items[t].variations), look = 7 % looks, titles = itemCategory(x) == BOOK ? std::max(1, numbooks) : 1;
				if ( !ModClasses::canBeSanctified(*x) ) { no += f("%s, ", items[t].getIdentifiedName()); }
				else { bless(x); bad += !ModClasses::isSanctified(x) || (int)(x->appearance % looks) != look || x->appearance % titles != 7u % titles || ModClasses::sanctifiedText(x).empty() || x->count != 3; }
				free(x);
			}
			say("      refuses : %s", no.c_str());
			check(bad == 0, "chaque type d'objet accepte garde son aspect, son texte et son nombre", f("%d en defaut", bad));
			st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS;
			auto drink = [](ItemType type) { st()->MP = 0; Item* x = newItem(type, EXCELLENT, 0, 1, 0, true, &st()->inventory); st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS; bless(x); useItem(x, 0); return (int)st()->MP; };
			const int a = drink(POTION_WATER), b = drink(SCROLL_LIGHT); st()->MP = 0; useItem(newItem(POTION_WATER, EXCELLENT, 0, 1, 0, true, &st()->inventory), 0); const int c = st()->MP;
			const int fifth = std::max(1, (int)std::lround(st()->MAXMP * 0.20)); check(a == fifth && b == fifth && c == 0, "potion bue et parchemin lu : +20 % des PM", f("%d, %d, ordinaire %d", a, b, c));
			// les passifs d'origine s'arretent, la statistique d'armure non
			Item* was = st()->helmet; std::string all; bool capped = true;
			for ( int b : { 1, 3, 12 } )
			{
				Item* x = newItem(HAT_CHEF, EXCELLENT, b, 1, mark(ModClasses::SANCT_HALO) | (1u << 14), true, nullptr); Item* y = newItem(HAT_CHEF, EXCELLENT, b, 1, 0, true, nullptr);
				capped = capped && ModClasses::passiveBless(x, b, 3) == std::min(b, 3) && ModClasses::passiveBless(y, b, 3) == b;
				all += f("%+d : %d et %d ; ", b, ModClasses::passiveBless(x, b, 3), ModClasses::passiveBless(y, b, 3)); free(x); free(y);
			}
			st()->helmet = was;
			check(capped, "passifs d'origine plafonnes pour les objets sanctifies seulement", all);
		});
		static Item* perked[ModClasses::PERKS];
		once([]() { // les six bonus des Giga
			int left = ModClasses::PERKS;
			for ( int n = 0; n < 20000 && left; ++n )
			{
				st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS;
				Item* y = newItem(n % 2 ? IRON_HELM : IRON_SWORD, EXCELLENT, -1, 1, 0, true, nullptr);
				bless(y);
				const int p = ModClasses::gigaPerk(y);
				if ( p >= 0 && !perked[p] ) { perked[p] = y; --left; } else { free(y); }
			}
			check(!left, "Giga : les sept bonus sortent", f("%d manquants", left));
			if ( left ) { return; }
			bool shown = true; for ( int p = 0; p < ModClasses::PERKS; ++p ) { shown = shown && ModClasses::perkText(p) != "" && ModClasses::itemRows(perked[p]).find(ModClasses::perkText(p)) != std::string::npos && ModClasses::itemText(perked[p]).empty(); }
			check(shown, "Giga : le bonus est une ligne comme les autres", ModClasses::itemRows(perked[0]));
			Item* before = st()->helmet; const int hp = st()->HP, mp = st()->MP;
			auto wear = [](int p) { st()->helmet = perked[p]; };
			wear(ModClasses::PERK_FOOD); check(fabs(ModClasses::foodBonus(0) - 0.2) < 0.01, "bonus : +20 % de satiete");
			wear(ModClasses::PERK_THORNS); const int with = ModClasses::thorns(me(), st(), 50); st()->helmet = nullptr; check(with - ModClasses::thorns(me(), st(), 50) == 10, "bonus : riposte +20 % des degats recus", f("%d", with));
			st()->HP = st()->MAXHP; int bare = -ModClasses::onPlayerDamaged(me(), st(), -40); wear(ModClasses::PERK_RESIST); int less = 0; for ( int i = 0; i < 10; ++i ) { less += -ModClasses::onPlayerDamaged(me(), st(), -40); } check(bare > 0 && less < 10 * bare && less >= 9 * bare, "bonus : resistance +5 %", f("%d contre %d", less, 10 * bare));
			wear(ModClasses::PERK_MEAL); st()->HP = 5; ModClasses::onFoodEaten(0, nullptr); check(st()->HP == 5 + std::max(1, (int)std::lround(st()->MAXHP * 0.10)), "bonus : +10 % des PV en mangeant", f("%d", st()->HP));
			st()->helmet = before; st()->HP = hp; st()->MP = mp;
		});
		sweep();
		once([]() { if ( perked[ModClasses::PERK_MP] ) { st()->helmet = perked[ModClasses::PERK_MP]; st()->MP = 0; } });
		wait(320);
		once([]() { check(st()->MP >= 1, "bonus : +1 PM toutes les 6 s", f("%d PM", st()->MP)); st()->helmet = nullptr; });
		once([]() { // un Giga a quatre statistiques differentes, pour voir les quatre lignes
			for ( int n = 0; n < 6000; ++n )
			{
				st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS;
				Item* y = newItem(IRON_HELM, EXCELLENT, -1, 1, 0, true, nullptr);
				bless(y);
				const std::string rows = ModClasses::itemRows(y), t = "\n" + rows.substr(0, rows.find("Applies ["));
				int lines = 0; if ( ModClasses::gigaPerk(y) != ModClasses::PERK_MEAT ) { free(y); continue; } for ( size_t at = t.find("\n+"); at != std::string::npos; at = t.find("\n+", at + 1) ) { ++lines; }
				if ( lines == 4 && ModClasses::isGiga(y) ) { giga = y; break; }
				free(y);
			}
		});
		wait(5);
		sweep();
		once([]() { giga->node = nullptr; Item* x = newItem(giga->type, giga->status, giga->beatitude, 1, giga->appearance, true, &st()->inventory); st()->helmet = x; players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
		wait(40);
		hover(185, 22, "giga_inventaire");
		once([]() {
			Frame* tip = tooltip();
			Frame::image_t* i = tip ? tip->findImage("tooltip middle background") : nullptr;
			check(i && i->path.find("mod/giga_C00") != std::string::npos, "infobulle : cadre rouge", i ? i->path : "absent");
			Frame* rows = tip ? tip->findFrame("inventory mouse tooltip attributes frame") : nullptr; Field* mine = rows ? rows->findField("mod perk value") : nullptr;
			int wide = 0; if ( Font* face = mine ? Font::get(mine->getFont()) : nullptr ) { face->sizeText(mine->getText(), &wide, nullptr); }
			for ( int k = 13; k > 0 && rows; --k ) { Field* x = rows->findField(f("mod perk value %d", k).c_str()); if ( x && !x->isDisabled() ) { mine = x; break; } } // le bonus : la derniere ligne
			if ( Font* face = mine ? Font::get(mine->getFont()) : nullptr ) { wide = 0; std::stringstream all(mine->getText()); for ( std::string one; std::getline(all, one); ) { int w = 0; face->sizeText(one.c_str(), &w, nullptr); wide = std::max(wide, w); } }
			check(mine && !mine->isDisabled() && wide > 0 && mine->getSize().w >= wide && 40 + wide <= rows->getSize().w, "bonus lisible des la premiere ouverture", f("texte %d, champ %d, cadre %d", wide, mine ? mine->getSize().w : -1, rows ? rows->getSize().w : -1));
			Field* label = tip ? tip->findField("mod unbreakable") : nullptr; Frame::image_t* button = tip ? tip->findImage("inventory mouse tooltip prompt img") : nullptr;
			check(label && !label->isDisabled() && button && !button->disabled && label->getSize().x + 90 < button->pos.x, "Unbreakable a gauche du bouton", f("%d, bouton %d", label ? label->getSize().x : -1, button ? button->pos.x : -1));
			Field* title = tip ? tip->findField("inventory mouse tooltip header") : nullptr;
			check(title && strstr(title->getText(), "(+") && golden(tip, "mod title ") == title->getText(), "infobulle : le bonus est dans le titre, en lettres animees", golden(tip, "mod title "));
			embers = blazing(tip);
			check(embers.size() == 26, "infobulle Giga : braises et bords allumes", f("%d", (int)embers.size()));
		});
		wait(18);
		once([]() { const auto now = blazing(tooltip()); int moved = 0; for ( size_t i = 0; i < std::min(now.size(), embers.size()); ++i ) { moved += now[i] != embers[i]; } check(moved >= 20, "infobulle Giga : l'animation avance", f("%d elements sur %d ont change", moved, (int)now.size())); });
		shot("giga_inventaire_2");
		wait(18);
		shot("giga_inventaire_3");
		once([]() { force(st()->helmet, ModClasses::SANCT_AEGIS); });
		hover(185, 22, "giga_inventaire_normal");
		once([]() { Frame* tip = tooltip(); Frame::image_t* i = tip ? tip->findImage("tooltip middle background") : nullptr; check(i && i->path.find("mod/or_C00") != std::string::npos && blazing(tip).empty(), "un Sanctified ordinaire reste dore, sans braises", i ? i->path : "absent"); });
		for ( int want = 0; want < 4; ++want ) // 2 et 3 : le bonus est un passif que la toque a deja, une seule ligne
		{
			static Item* chef[4];
			once([want]() {
				for ( int n = 0; n < 9000; ++n )
				{
					st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS;
					Item* y = newItem(HAT_CHEF, EXCELLENT, -1, 1, 0, true, &st()->inventory);
					bless(y);
					const int perk = ModClasses::gigaPerk(y); const bool base = perk == ModClasses::PERK_MEAT || perk == ModClasses::PERK_FOOD;
					if ( want < 2 ? ModClasses::isGiga(y) == (want == 1) && !base : perk == (want == 2 ? ModClasses::PERK_MEAT : ModClasses::PERK_FOOD) ) { chef[want] = y; st()->helmet = y; break; }
					list_RemoveNode(y->node);
				}
			});
			wait(40);
			sweep();
			hover(185, 22, want == 3 ? "toque_satiete" : want == 2 ? "toque_viande" : want ? "toque_giga" : "toque_sanctified");
			once([want]() {
				std::string all;
				std::function<void(Frame*)> read = [&](Frame* fr) { for ( auto x : fr->getFields() ) { if ( !x->isDisabled() ) { all += x->getText(); all += "\n"; } } for ( auto c : fr->getFrames() ) { if ( !c->isDisabled() ) { read(c); } } };
				if ( Frame* tip = tooltip() ) { read(tip); }
				check(chef[want] && all.find("Food Satiation") != std::string::npos && all.find("meat from") != std::string::npos, want ? "toque de chef Giga : passifs d'origine affiches" : "toque de chef Sanctified : passifs d'origine affiches", all);
				Frame* rows = tooltip() ? tooltip()->findFrame("inventory mouse tooltip attributes frame") : nullptr;
				Field* mine = nullptr; Frame::image_t* icon = nullptr; for ( int k = 0; rows && k < 14; ++k ) { const std::string n = k ? f(" %d", k) : ""; Field* x = rows->findField(("mod perk value" + n).c_str()); if ( x && !x->isDisabled() && ModClasses::perkText(ModClasses::gigaPerk(chef[want])) == x->getText() && ModClasses::gigaPerk(chef[want]) >= 0 ) { mine = x; icon = rows->findImage(("mod perk icon" + n).c_str()); } } Field* meat = rows ? rows->findField("inventory mouse tooltip third value") : nullptr;
				Frame::image_t* above = rows ? rows->findImage("inventory mouse tooltip third image") : nullptr;
				const bool on = mine && !mine->isDisabled() && icon && !icon->disabled;
				size_t meats = 0, foods = 0; for ( size_t at = 0; (at = all.find("meat from", at)) != std::string::npos; ++at ) { ++meats; } for ( size_t at = 0; (at = all.find("[Food Satiation]", at)) != std::string::npos; ++at ) { ++foods; }
				if ( !want ) { check(rows && !on, "toque Sanctified : pas de ligne de bonus"); }
				else if ( want >= 2 ) { check(!on && meats == 1 && foods == 1 && all.find(want == 2 ? "+15% chance to receive" : "+70% [Food Satiation]") != std::string::npos && all.find(want == 2 ? "+50% [Food Satiation]" : "+10% chance to receive") != std::string::npos, "toque Giga : meme passif, une seule ligne avec le total", all); }
				else { check(on && meat && above && !above->disabled && mine->getTextColor() == meat->getTextColor() && abs((icon->pos.x + icon->pos.w / 2) - (above->pos.x + above->pos.w / 2)) <= 2 && icon->pos.y > above->pos.y + above->pos.h && icon->pos.y + icon->pos.h <= rows->getSize().h && ModClasses::perkText(ModClasses::gigaPerk(chef[1])) == mine->getText(),
					"toque Giga : bonus sous la viande, meme couleur", on ? f("%s ; icone y %d apres %d, cadre %d", mine->getText(), icon->pos.y, above ? above->pos.y : -1, rows->getSize().h) : "absent"); }
				st()->helmet = nullptr; if ( chef[want] ) { list_RemoveNode(chef[want]->node); chef[want] = nullptr; }
			});
		}
		once([]() { // les jauges passent au-dessus des icones d'etat
			players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL);
			me()->setEffect(EFF_POISONED, true, 2000, false); me()->setEffect(EFF_SLOW, true, 2000, false); me()->setEffect(EFF_BLEEDING, true, 2000, false); st()->HUNGER = 100;
		});
		wait(150);
		shot("jauge_etats");
		once([]() {
			Frame* gauge = shown("mod class gauge"); Frame* icons = StatusEffectQueue[0].getStatusEffectFrame();
			int top = 100000; if ( icons ) { for ( auto& e : StatusEffectQueue[0].effectQueue ) { if ( e.pos.h > 0 ) { top = std::min(top, (int)(icons->getSize().y + e.pos.y)); } } }
			check(gauge && top < 100000 && gauge->getSize().y + gauge->getSize().h <= top, "jauge au-dessus des icones d'etat", f("bas de la jauge %d, haut des icones %d", gauge ? gauge->getSize().y + gauge->getSize().h : -1, top));
			me()->setEffect(EFF_POISONED, false, 0, false); me()->setEffect(EFF_SLOW, false, 0, false); me()->setEffect(EFF_BLEEDING, false, 0, false); st()->HUNGER = 900;
		});
	}

	// --- effets de la fleche de mana : vrai clic (simule), captures a chaque etape ---
	bool wall(int x, int y) { return x < 1 || y < 1 || x >= (int)map.width - 1 || y >= (int)map.height - 1 || map.tiles[OBSTACLELAYER + y * MAPLAYERS + x * MAPLAYERS * map.height] != 0; }
	bool ground(int x, int y) { if ( wall(x, y) ) { return false; } const int tile = map.tiles[y * MAPLAYERS + x * MAPLAYERS * map.height]; return tile && !swimmingtiles[tile] && !lavatiles[tile]; }
	bool clicking = false;
	real_t throwAt = 0.0; int throwing = 0; bool holdAim = false; // un sort pose au sol : a cette distance ; holdAim : vise sans attaquer
	void scenarioVfx()
	{
		static Entity* prey[2]; static Uint32 uid[2]; static int mp0, dx, dy; static bool found; static Uint32 arrowSeen; static int arrowSprite; static int hurtPlain;
		// un couloir de "open" cases libres, puis (si demande) un mur et du sol derriere
		auto place = [](int open, bool behind)
		{
			found = false;
			for ( int x = 2; x < (int)map.width - 2 && !found; ++x ) { for ( int y = 2; y < (int)map.height - 2 && !found; ++y ) { for ( int d = 0; d < 4 && !found; ++d )
			{
				dx = d == 0 ? 1 : d == 1 ? -1 : 0; dy = d == 2 ? 1 : d == 3 ? -1 : 0;
				bool ok = true;
				for ( int i = 0; i < open && ok; ++i ) { ok = ground(x + dx * i, y + dy * i) && (behind || (ground(x + dx * i + dy, y + dy * i + dx) && (ground(x + dx * i - dy, y + dy * i - dx)))); }
				if ( ok && behind ) { ok = wall(x + dx * open, y + dy * open) && ground(x + dx * (open + 1), y + dy * (open + 1)) && ground(x + dx * (open + 2), y + dy * (open + 2)); }
				if ( ok ) { found = true; me()->x = x * 16 + 8; me()->y = y * 16 + 8; me()->yaw = atan2(dy, dx); me()->pitch = 0; me()->skill[3] = 0; }
			} } }
			std::vector<Entity*> gone;
			for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e != me() && !e->getStats() && !e->flags[OVERDRAW] && entityDist(e, me()) < 140 && (e->behavior == &actGib || e->behavior == &actItem || e->behavior == &actGoldBag || e->behavior == &actFurniture || e->behavior == &actGate || e->behavior == &actDoor || e->behavior == &actDoorFrame) ) { gone.push_back(e); } }
			for ( Entity* e : gone ) { list_RemoveNode(e->mynode); }
			check(found, behind ? "un mur avec du sol derriere" : "une salle degagee", f("%d,%d vers %d,%d", (int)me()->x / 16, (int)me()->y / 16, dx, dy));
		};
		auto put = [](int i, int tiles)
		{
			prey[i] = spawn(GOBLIN, (long)(me()->x + 16 * tiles * dx), (long)(me()->y + 16 * tiles * dy));
			uid[i] = prey[i] ? prey[i]->getUID() : 0;
			if ( prey[i] ) { prey[i]->getStats()->MAXHP = prey[i]->getStats()->HP = 300; prey[i]->setEffect(EFF_PARALYZED, true, 3000, false); prey[i]->setEffect(EFF_STUNNED, true, 3000, false); prey[i]->yaw = atan2(-dy, -dx); }
		};
		auto shots = []() { int n = 0; for ( node_t* a = map.entities->first; a; a = a->next ) { Entity* e = (Entity*)a->element; if ( e->behavior == &actArrow ) { ++n; arrowSprite = e->sprite; arrowSeen = e->getUID(); } } return n; };
		clearFloor();
		once([=]() { place(8, false); put(0, 4); put(1, 6); st()->MP = st()->MAXMP = 60; mp0 = 60; check(st()->weapon && ModClasses::relicName(st()->weapon), "arc des ames en main"); });
		wait(40);
		shot("vfx_0_repos");
		// sans le sort, une fleche comme les autres
		once([]() { arrowSprite = 0; clicking = true; });
		step([=]() { return shots() > 0 || elapsed() > 250; });
		once([]() { clicking = false; });
		once([=]() { check(arrowSprite != 0 && arrowSprite < 2411 && st()->MP == mp0, "sans le sort : fleche ordinaire, aucun mana", f("modele %d, %d PM", arrowSprite, st()->MP)); });
		wait(30);
		once([]() { hurtPlain = 300 - (uidToEntity(uid[0]) ? uidToEntity(uid[0])->getStats()->HP : 300); for ( int i = 0; i < 2; ++i ) { if ( Entity* e = uidToEntity(uid[i]) ) { e->getStats()->HP = 300; } } });
		// refus sans arc
		once([]() { Item* bow = st()->weapon; st()->weapon = nullptr; check(ModClasses::refusesCast(0, SPELL_MANA_ARROW), "sans arc, le sort refuse et ne coute rien"); st()->weapon = bow; check(!ModClasses::refusesCast(0, SPELL_MANA_ARROW) && ModClasses::isInnateSpell(0, SPELL_MANA_ARROW), "avec un arc, le sort est connu des le depart"); });
		once([]() { st()->MP = mp0 = 60; castSpellInit(me()->getUID(), getSpellFromID(SPELL_MANA_ARROW), false, false); });
		step([]() { return st()->getEffectActive(EFF_MANA_ARROW) || elapsed() > 250; });
		wait(30);
		once([]() { check(st()->getEffectActive(EFF_MANA_ARROW) && abs(mp0 - st()->MP - 11) <= 1, "Fleche de mana lancee : 11 PM, tir arme", f("%d -> %d PM", mp0, st()->MP)); check(ModClasses::refusesCast(0, SPELL_MANA_ARROW), "deja arme : pas de second lancer"); });
		shot("vfx_1_arme");
		once([]() { arrowSprite = 0; clicking = true; });
		step([]() { return players[0]->hud.bowIsBeingDrawn || elapsed() > 60; });
		wait(26);
		once([=]() { check(shots() == 0 && ModClasses::hudArrowModel(0), "arc bande : la fleche encochee est de mana"); });
		once([]() { for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->behavior == &actHudArrowModel ) { say("      fleche en main : modele %d, cachee %d, attendu %d, arc %d", e->sprite, (int)e->flags[INVISIBLE], ModClasses::hudArrowModel(0), players[0]->hud.weapon ? players[0]->hud.weapon->skill[7] : -1); } } });
		shot("vfx_2_pleine");
		once([]() { for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->behavior == &actHudArrowModel ) { say("      apres : modele %d, attendu %d", e->sprite, ModClasses::hudArrowModel(0)); } } });
		step([=]() { return shots() > 0 || elapsed() > 250; });
		once([]() { clicking = false; });
		once([=]() { check(arrowSprite == 2457 - 1 || arrowSprite == ModClasses::hudArrowModel(0), "la fleche est une fleche de mana", f("modele %d", arrowSprite)); check(!st()->getEffectActive(EFF_MANA_ARROW) && !ModClasses::hudArrowModel(0), "un seul tir : l'arc redevient ordinaire"); });
		shot("vfx_3_tir");
		step([=]() { return ModClasses::manaShredded(uidToEntity(uid[0])) || elapsed() > 60; });
		shot("vfx_4_impact");
		wait(14);
		once([=]() {
			for ( int i = 0; i < 2; ++i ) { Entity* e = uidToEntity(uid[i]); check(e && e->getStats()->HP < 300 && ModClasses::manaShredded(e), i ? "elle perce : la 2e cible est touchee aussi" : "1re cible touchee, defenses magiques brisees", f("%d PV sur 300", e ? (int)e->getStats()->HP : -1)); }
			Entity* e = uidToEntity(uid[0]); Entity* plain = e; (void)plain;
			const real_t with = Entity::getDamageTableMultiplier(e, *e->getStats(), DAMAGE_TABLE_MAGIC), without = Entity::getDamageTableMultiplier(nullptr, *e->getStats(), DAMAGE_TABLE_MAGIC);
			check(with - without > 0.2 && with - without < 0.3, "+25 % de degats de sorts recus", f("x %.2f au lieu de x %.2f", with, without));
			check(popup("Mana Shred") != "" || popup("Brèche de mana") != "", "annonce", popup("Mana"));
		});
		once([=]() { me()->x += 34 * dx; me()->y += 34 * dy; });
		wait(6);
		shot("vfx_5_brisure");
		once([=]() { me()->x -= 34 * dx; me()->y -= 34 * dy; });
		wait(20);
		// vue de cote, fleche en vol
		once([=]() {
			me()->skill[3] = 1; auto& cam = players[0]->camera();
			cam.x = me()->x / 16 + 2.4 * dx + 1.35 * dy; cam.y = me()->y / 16 + 2.4 * dy + 1.35 * dx;
			cam.z = me()->z * 2; cam.ang = atan2(-dx * 1.0, -dy * 1.0); cam.vang = 0.05;
			for ( int i = 0; i < 2; ++i ) { if ( Entity* e = uidToEntity(uid[i]) ) { list_RemoveNode(e->mynode); } }
			armMana();
			me()->attack(MONSTER_POSE_RANGED_SHOOT1, Stat::getMaxAttackCharge(st()), nullptr);
		});
		step([=]() { Entity* e = shots() ? uidToEntity(arrowSeen) : nullptr; return (e && fabs((e->x - me()->x) * dx + (e->y - me()->y) * dy) > 36) || elapsed() > 30; });
		shot("vfx_6_cote");
		wait(100);
		once([=]() { me()->skill[3] = 0; st()->MP = 60; });
		// la puissance suit l'INT : +5 % par point, 75 % au plus
		static int power[5];
		for ( int k = 0; k < 5; ++k )
		{
			once([=]() {
				static const int MIND[5] = { 0, 0, 10, 15, 40 };
				st()->INT = MIND[k]; me()->yaw = atan2(dy, dx); power[k] = 0;
				for ( int n = 0; n < 40; ++n ) // la force d'une fleche varie un peu : on compare des moyennes
				{
					if ( st()->shield ) { st()->shield->count = 50; } st()->weapon->status = EXCELLENT; st()->setProficiency(PRO_RANGED, 40);
					if ( k ) { armMana(); }
					me()->attack(MONSTER_POSE_RANGED_SHOOT1, Stat::getMaxAttackCharge(st()), nullptr);
					shots();
					Entity* e = nullptr;
					for ( node_t* a = map.entities->first; a; a = a->next ) { Entity* x = (Entity*)a->element; if ( x->behavior == &actArrow && x->ticks == 0 ) { e = x; } }
					if ( e ) { power[k] += e->arrowPower; list_RemoveNode(e->mynode); }
				}
			});
			wait(10);
		}
		once([]() { const double base = std::max(1, power[0]); check(power[0] > 0 && fabs(power[1] / base - 1) < 0.15 && fabs(power[2] / base - 1.5) < 0.12 && fabs(power[3] / base - 1.75) < 0.13 && fabs(power[4] / base - 1.75) < 0.13, "plus d'INT, plus de force : +50 % a 10, +75 % au plus", f("40 tirs : %d ; %d, %d, %d, %d", power[0], power[1], power[2], power[3], power[4])); });
		wait(160);
		once([]() { st()->weapon->status = EXCELLENT; });
		// a travers un mur
		static bool solid;
		for ( int smart = 0; smart < 3; ++smart )
		{
			once([=]() { place(3, true); put(0, 5); st()->INT = smart == 2 ? 20 : smart ? 8 : 5; st()->MP = 60; solid = wall((int)me()->x / 16 + dx * 3, (int)me()->y / 16 + dy * 3); });
			wait(20);
			once([=]() {
				if ( smart == 2 ) // vue depuis l'autre cote du mur
				{
					me()->skill[3] = 1; auto& cam = players[0]->camera();
					cam.x = me()->x / 16 + 4.75 * dx + 0.38 * dy; cam.y = me()->y / 16 + 4.75 * dy + 0.38 * dx;
					cam.z = me()->z * 2; cam.ang = atan2(-dy * 1.0 - 0.2 * dx, -dx * 1.0 - 0.2 * dy); cam.vang = 0;
				}
				armMana(); me()->attack(MONSTER_POSE_RANGED_SHOOT1, Stat::getMaxAttackCharge(st()), nullptr);
			});
			step([=]() { Entity* e = shots() ? uidToEntity(arrowSeen) : nullptr; return (e && fabs((e->x - me()->x) * dx + (e->y - me()->y) * dy) > (smart ? 58 : 44)) || elapsed() > 14; });
			shot(smart == 2 ? "vfx_7_mur" : smart ? "vfx_7c_mur_8" : "vfx_7b_mur_bloque");
			wait(50);
			once([=]() { Entity* e = uidToEntity(uid[0]); const bool hurt = e && e->getStats()->HP < 300; const bool still = wall((int)me()->x / 16 + dx * 3, (int)me()->y / 16 + dy * 3); check(hurt == (smart != 0) && solid && still == !smart, smart == 2 ? "INT 20 : le mur est casse, la cible touchee" : smart ? "INT 8 : le mur est casse, la cible touchee" : "INT 5 : le mur arrete la fleche et reste debout", f("%d PV, mur %s", e ? (int)e->getStats()->HP : -1, still ? "debout" : "casse")); if ( e ) { list_RemoveNode(e->mynode); } int mana = 0, plain = 0;
				for ( node_t* a = map.entities->first; a; a = a->next ) { Entity* s = (Entity*)a->element; if ( s->behavior == &actArrow ) { if ( s->sprite == 2456 ) { ++mana; say("      oubliee : %.1f,%.1f,%.1f etat %d vitesse %.2f age %d, carte %dx%d", s->x / 16, s->y / 16, s->z, s->skill[0], hypot(s->vel_x, s->vel_y), (int)s->ticks, (int)map.width, (int)map.height); } else { ++plain; } } }
				check(mana == 0, "aucune fleche de mana oubliee", f("%d de mana, %d ordinaires plantees", mana, plain)); });
		}
		// annonces et infobulle
		once([=]() {
			place(8, false);
			Item* cape = newItem(CLOAK, EXCELLENT, 1, 1, mark(ModClasses::SANCT_FEAST), true, &st()->inventory); st()->cloak = cape;
			Item* ring = newItem(RING_STRENGTH, EXCELLENT, 1, 1, mark(ModClasses::SANCT_TITHE), true, &st()->inventory); st()->ring = ring;
			st()->HUNGER = 300; st()->INT = 5; st()->MP = 60; put(0, 4); if ( prey[0] ) { prey[0]->getStats()->HP = 1; }
		});
		wait(10);
		once([=]() { me()->attack(MONSTER_POSE_RANGED_SHOOT1, Stat::getMaxAttackCharge(st()), nullptr); });
		step([=]() { return !uidToEntity(uid[0]) || elapsed() > 60; });
		wait(10);
		once([]() { { Entity* e = uidToEntity(uid[0]); say("      cible : %d PV ; annonces %s / %s", e ? (int)e->getStats()->HP : 0, popup("Feast").c_str(), popup("Tithe").c_str()); } check((popup("Feast") != "" || popup("Festin") != "") && (popup("Tithe") != "" || popup("Dîme") != "") && st()->HUNGER > 300 && st()->HUNGER <= 310, "Festin (tres peu) et Dime a la mort", f("faim %d", (int)st()->HUNGER)); });
		shot("vfx_8_annonces");
		once([]() {
			for ( Item* x : { st()->weapon, st()->helmet } ) { say("      infobulle : %s", ModClasses::itemRows(x).c_str()); }
			st()->INT = 13; players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_SPELL);
		});
		wait(40);
		static bool read; once([]() { read = false; });
		for ( int slot = 0; slot < 4; ++slot ) // l'infobulle du sort, avec ses chiffres du moment
		{
			hover(45 + 40 * slot, 262, f("vfx_sort_%d", slot));
			once([]() {
				Frame* tip = tooltip(); std::string all; Frame* rows = tip ? tip->findFrame("inventory mouse tooltip attributes frame") : nullptr;
				std::function<void(Frame*)> walk = [&](Frame* fr) { for ( auto x : fr->getFields() ) { if ( !x->isDisabled() ) { all += std::string(x->getText()) + "\n"; } } for ( auto c : fr->getFrames() ) { if ( !c->isDisabled() ) { walk(c); } } };
				if ( tip ) { walk(tip); }
				if ( all.find("Mana Arrow") == std::string::npos && all.find("Flèche de mana") == std::string::npos ) { return; }
				read = true; say("      %s", all.c_str());
				check(rows && (all.find("+65% ") != std::string::npos || all.find("+70% ") != std::string::npos) && (all.find("Breaks 1 wall") != std::string::npos || all.find("Casse 1 mur") != std::string::npos) && all.find("Intelligence") != std::string::npos, "infobulle de la Fleche de mana : degats et murs du moment");
			});
		}
		once([]() { check(read, "infobulle de la Fleche de mana trouvee"); });
	}

	void scenarioWitness() // une classe d'origine doit garder son comportement
	{
		once([]() {
			check(client_classes[0] == CLASS_CONJURER, "classe d'origine", playerClassLangEntry(client_classes[0], 0));
			check(cost() == 17 && st()->MAXMP == 45 && st()->MAXHP == 30, "stats d'origine", f("PV %d PM %d", st()->MAXHP, st()->MAXMP));
			check(ModClasses::seals(0) == 0 && !ModClasses::isModClass(client_classes[0]), "aucune jauge du mod");
			check(!ModClasses::judgementActive(st()) && !ModClasses::isInnateSpell(0, SPELL_PUGILIST_JUDGEMENT) && ModClasses::armModel(st(), 0) == 0, "aucun bonus ni visuel du mod");
		});
		clearFloor();
		pickup(IRON_HELM, -2, 0);
		once([]() { Item* i = find(IRON_HELM); check(i && i->beatitude == -2 && !ModClasses::isSanctified(i), "objet maudit reste maudit", desc(i)); });
		cast(true);
		once([]() { check(summons().size() == 1 && summons()[0]->sprite < 2411, "un seul squelette, comme dans le jeu d'origine", f("%d", (int)summons().size())); });
		static int hp;
		once([]() { for ( auto e : summons() ) { e->x = me()->x; e->y = me()->y; hp = e->getStats()->HP; } st()->HP = 5; });
		wait(60);
		once([]() {
			for ( auto e : summons() ) { check(e->getStats()->HP >= hp && st()->HP <= 6, "son squelette ne se vide pas pour soigner", f("maitre %d PV", st()->HP)); e->setMP(0); e->setHP(0); }
		});
		wait(20);
		once([]() { check(summons().empty() && cost() == 17, "mort du squelette : cout inchange", f("%d PM", cost())); });
	}

	// traduction francaise installee, mais polices d'origine sans accents : tout reste en anglais
	void scenarioFrenchNoAccents()
	{
		once([]() {
			int hits = 0; for ( int l = 1; l < 1500; ++l ) { const char* t = Language::get(l); hits += t && strstr(t, " vous ") ? 1 : 0; }
			const std::string t = ModClasses::sanctifiedText(st()->gloves) + ModClasses::className(CLASS_THANATURGE, true) + st()->gloves->getName();
			check(hits >= 3 && !ModClasses::french() && !strcmp(ModClasses::className(client_classes[0], true), "Sanctifier"), "traduction francaise installee : le mod reste en anglais", f("%d phrases, %s", hits, st()->gloves->getName()));
			check(t.find("\xC3") == std::string::npos, "aucune lettre accentuee affichee", t);
		});
	}
	Button* findDeep(Frame* frame, const char* name)
	{
		if ( !frame || frame->isDisabled() ) { return nullptr; }
		for ( auto b : frame->getButtons() ) { if ( b && !b->isDisabled() && !strcmp(b->getName(), name) ) { return b; } }
		for ( auto fr : frame->getFrames() ) { if ( auto b = findDeep(fr, name) ) { return b; } }
		return nullptr;
	}
	Frame* findDeepFrame(Frame* frame, const char* name)
	{
		if ( !frame || !strcmp(frame->getName(), name) ) { return frame; }
		for ( auto fr : frame->getFrames() ) { if ( auto found = findDeepFrame(fr, name) ) { return found; } }
		return nullptr;
	}
	void listButtons(Frame* frame, std::string& s)
	{
		if ( !frame || frame->isDisabled() ) { return; }
		for ( auto b : frame->getButtons() ) { if ( b && !b->isDisabled() ) { s += f("%s/%s ", frame->getName(), b->getName()); } }
		for ( auto fr : frame->getFrames() ) { listButtons(fr, s); }
	}
	void click(const char* name, int timeout = 400)
	{
		static std::map<std::string, bool> done;
		const std::string n = name;
		step([=]() {
			if ( Button* b = findDeep(MainMenu::main_menu_frame, n.c_str()) )
			{
				if ( elapsed() < 25 ) { return false; }
				say("      clic %s", n.c_str());
				b->activate();
				return true;
			}
			if ( elapsed() > (Uint32)timeout )
			{
				std::string s; listButtons(MainMenu::main_menu_frame, s);
				check(false, ("bouton introuvable : " + n).c_str(), s);
				return true;
			}
			return false;
		});
		wait(40);
	}
	const SDL_Keycode MODTEST_LOGIN_KEY = SDLK_SPACE;
	SDL_Event keyUp;
	void login()
	{
		once([]() { // appuyer sur Entree pour prendre la place du joueur 1
			for ( int down : { 1, 0 } )
			{
				SDL_Event e; memset(&e, 0, sizeof(e));
				e.type = down ? SDL_KEYDOWN : SDL_KEYUP;
				e.key.state = down ? SDL_PRESSED : SDL_RELEASED;
				e.key.keysym.sym = MODTEST_LOGIN_KEY;
				e.key.keysym.scancode = SDL_GetScancodeFromKey(MODTEST_LOGIN_KEY);
				if ( down ) { SDL_PushEvent(&e); } else { keyUp = e; }
			}
		});
		wait(8);
		once([]() { SDL_PushEvent(&keyUp); });
		wait(60);
	}
	// prises de vue pour les fiches des classes : aucun controle, seulement des images
	// position exacte de chaque piece affichee, pour l'illustration de la page (moddev/illustration)
	void dumpScene(const char* name)
	{
		once([name]() {
			FILE* fp = fopen(f("scene_%s.csv", name).c_str(), "w"); if ( !fp || !me() ) { return; }
			fprintf(fp, "sprite,behavior,x,y,z,yaw,pitch,roll,fx,fy,fz,sx,sy,sz,invisible,parent\n");
			fprintf(fp, "-1,camera,%f,%f,%f,%f,%f,0,0,0,0,1,1,1,0,0\n", cameras[0].x * 16, cameras[0].y * 16, cameras[0].z, cameras[0].ang, cameras[0].vang);
			for ( node_t* n = map.entities->first; n; n = n->next )
			{
				Entity* e = (Entity*)n->element;
				if ( !e || e->flags[SPRITE] || hypot(e->x - me()->x, e->y - me()->y) > 90 ) { continue; }
				fprintf(fp, "%d,%s,%f,%f,%f,%f,%f,%f,%f,%f,%f,%f,%f,%f,%d,%u\n", e->sprite, e == me() ? "player" : e->behavior == &actMonster ? "monster" : "limb", e->x, e->y, e->z, e->yaw, e->pitch, e->roll, e->focalx, e->focaly, e->focalz, e->scalex, e->scaley, e->scalez, e->flags[INVISIBLE] ? 1 : 0, e->parent);
			}
			fclose(fp);
		});
	}

	void scenarioPictures()
	{
		clearFloor();
		once([]() { st()->name[0] = '\0'; st()->sex = MALE; st()->stat_appearance = client_classes[0] == CLASS_SANCTIFIER ? 7 : 5; });
		if ( client_classes[0] == CLASS_SANCTIFIER )
		{
			once([]() { st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS; });
			outside(true, 1.0);
			for ( const char* pose : { "a", "b", "c" } ) { wait(9); shot(std::string("fiche_sceaux_") + pose); if ( *pose == 'a' ) { dumpScene("sceaux"); } }
			outside(false);
			castJudgement();
			once([]() { st()->MISC_FLAGS[SEAL_FLAG] = 0; });
			outside(true, 0.9);
			wait(30);
			for ( const char* pose : { "a", "b" } ) { wait(9); shot(std::string("fiche_jugement_") + pose); if ( *pose == 'a' ) { dumpScene("jugement"); } }
			return;
		}
		once([]() { st()->INT = 8; });
		cast(true);
		wait(60);
		for ( const char* pose : { "a", "b", "c" } ) { once([]() { poseSummons(); }); wait(6); shot(std::string("fiche_serviteurs_") + pose); if ( *pose == 'a' ) { dumpScene("serviteurs"); } wait(20); }
		for ( int k = 0; k < 3; ++k ) { once([]() { st()->HP = st()->MAXHP; }); kill(); }
		once([]() { st()->HP = st()->MAXHP; for ( auto e : summons() ) { e->x = me()->x - 40 * cos(me()->yaw); e->y = me()->y - 40 * sin(me()->yaw); } });
		wait(100);
		outside(true, 1.0);
		for ( const char* pose : { "a", "b", "c" } ) {
			wait(9);
			once([]() { for ( auto e : summons() ) { e->x = me()->x + 70 * cos(me()->yaw); e->y = me()->y + 70 * sin(me()->yaw); e->new_x = e->x; e->new_y = e->y; } }); // derriere l'objectif
			wait(2);
			shot(std::string("fiche_ames_") + pose); if ( *pose == 'a' ) { dumpScene("ames"); }
		}
	}

	void scenarioMenu()
	{
		once([]() {
			check(!ModClasses::french() && !strcmp(ModClasses::className(CLASS_SANCTIFIER, true), "Sanctifier"), "jeu en anglais : textes anglais", ModClasses::className(CLASS_SANCTIFIER, true));
		});
		step([]() { // au tout premier lancement, le jeu raconte d'abord son histoire : la passer, comme un joueur
			if ( elapsed() < 100 ) { return false; }
			static bool skipped = false;
			if ( Button* b = skipped ? nullptr : findDeep(MainMenu::main_menu_frame, "back") ) { say("      histoire passee"); skipped = true; for ( int i = 0; i < 3; ++i ) { b->activate(); } return false; }
			return findDeep(MainMenu::main_menu_frame, "button") || elapsed() > 1000;
		});
		once([]() { std::string s; listButtons(MainMenu::main_menu_frame, s); say("      boutons : %s", s.c_str()); });
		shot("menu_titre");
		click("button");
		wait(30);
		once([]() { // premier lancement : le jeu propose son tutoriel, repondre non
			Frame* prompt = findDeepFrame(MainMenu::main_menu_frame, "binary_prompt");
			if ( Button* no = prompt ? findDeep(prompt, "cancel") : nullptr ) { say("      tutoriel refuse"); no->activate(); }
		});
		wait(20);
		once([]() { Button* b = findDeep(MainMenu::main_menu_frame, "banner1"); check(b && strstr(b->getBackground(), "ui/mod/banniere_en.png"), "banniere du mod a l'ecran titre", b ? b->getBackground() : ""); });
		shot("menu_banniere");
		click("banner1");
		wait(20);
		shot("menu_a_propos");
		click("okay");
		wait(20);
		click("Play Game");
		once([]() { std::string s; listButtons(MainMenu::main_menu_frame, s); say("      boutons : %s", s.c_str()); });
		step([]() { for ( auto n : { "new", "local", "create", "Single Player", "singleplayer", "hall_of_trials" } ) { if ( findDeep(MainMenu::main_menu_frame, n) ) { return true; } } return elapsed() > 100; });
		once([]() { if ( Button* b = findDeep(MainMenu::main_menu_frame, "singleplayer") ) { b->activate(); } });
		wait(60);
		once([]() { if ( Button* b = findDeep(MainMenu::main_menu_frame, "create") ) { b->activate(); } });
		wait(120);
		once([]() { std::string s; listButtons(MainMenu::main_menu_frame, s); say("      boutons : %s", s.c_str()); });
		once([]() { if ( Button* b = findDeep(MainMenu::main_menu_frame, "new") ) { b->activate(); } });
		wait(80);
		once([]() { std::string s; listButtons(MainMenu::main_menu_frame, s); say("      boutons : %s", s.c_str()); });
		once([]() { for ( auto n : { "local", "singleplayer" } ) { if ( Button* b = findDeep(MainMenu::main_menu_frame, n) ) { say("      clic %s", n); b->activate(); break; } } });
		wait(120);
		login();
		once([]() { std::string s; listButtons(MainMenu::main_menu_frame, s); say("      boutons : %s", s.c_str()); });
		click("class");
		for ( auto cls : { "sanctifier", "thanaturge", "fusilier", "assassin", "chronomancer", "colossus", "hexeater", "cardsharp" } )
		{
			const std::string c = cls;
			click(cls);
			once([=]() { if ( Button* b = findDeep(MainMenu::main_menu_frame, c.c_str()) ) { b->select(); b->scrollParent(); } });
			wait(10);
			once([=]() {
				const int want = c == "sanctifier" ? CLASS_SANCTIFIER : c == "thanaturge" ? CLASS_THANATURGE : c == "fusilier" ? CLASS_FUSILIER : c == "assassin" ? CLASS_ASSASSIN : c == "chronomancer" ? CLASS_CHRONOMANCER : c == "colossus" ? CLASS_COLOSSUS : c == "hexeater" ? CLASS_HEXEATER : CLASS_CARDSHARP;
				check(client_classes[0] == want, ("choix au menu : " + c).c_str(), playerClassLangEntry(client_classes[0], 0));
			});
			shot("menu_" + c);
			once([]() { if ( Button* b = findDeep(MainMenu::main_menu_frame, "class_info") ) { b->activate(); } else { std::string s; listButtons(MainMenu::main_menu_frame, s); say("      boutons : %s", s.c_str()); } });
			wait(40);
			once([=]() { if ( Button* b = findDeep(MainMenu::main_menu_frame, c.c_str()) ) { b->select(); b->scrollParent(); check(b->getSize().y + b->getSize().h <= static_cast<Frame*>(b->getParent())->getActualSize().h, ("case visible en defilant : " + c).c_str(), ""); } });
			wait(10);
			shot("menu_" + c + "_details");
			once([]() { if ( Button* b = findDeep(MainMenu::main_menu_frame, "class_info") ) { b->activate(); } });
			wait(40);
		}
		// race du Fusilier : le drapeau du DLC n'est leve que pour verifier le choix fait au menu
		static bool owned = false; static Uint32 look = 0;
		once([]() { owned = enabledDLCPack2; enabledDLCPack2 = false; stats[0]->playerRace = RACE_HUMAN; look = stats[0]->stat_appearance = 7; });
		click("fusilier");
		wait(5);
		once([]() { check(client_classes[0] == CLASS_FUSILIER && stats[0]->playerRace == RACE_HUMAN && stats[0]->stat_appearance == look, "Fusilier sans le DLC : humain", f("race %d", (int)stats[0]->playerRace)); });
		click("assassin");
		once([]() { enabledDLCPack2 = true; });
		click("fusilier");
		wait(5);
		once([]() { check(stats[0]->playerRace == RACE_AUTOMATON && stats[0]->stat_appearance == 0, "Fusilier avec le DLC : Automate", f("race %d", (int)stats[0]->playerRace)); });
		click("assassin");
		wait(5);
		once([]() { check(stats[0]->playerRace == RACE_HUMAN && stats[0]->stat_appearance == look, "autre classe : la race d'avant revient", f("race %d", (int)stats[0]->playerRace)); enabledDLCPack2 = owned; });
		click("colossus");
		wait(5);
		once([]() { check(stats[0]->playerRace == RACE_STONE_GOLEM && stats[0]->stat_appearance == 0 && stats[0]->MAXHP == 59, "Colosse : Stone Golem", f("race %d, %d PV", (int)stats[0]->playerRace, stats[0]->MAXHP)); });
		once([]() { Frame* card = findDeepFrame(MainMenu::main_menu_frame, "card0"); if ( Button* back = card ? findDeep(card, "back_button") : nullptr ) { back->activate(); } });
		wait(20);
		shot("menu_golem_carte");
		click("race");
		wait(20);
		once([]() { Button* b = findDeep(MainMenu::main_menu_frame, "Stone Golem"); check(b != nullptr, "Stone Golem dans la liste des races"); if ( b ) { b->select(); b->scrollParent(); } });
		wait(10);
		shot("menu_golem_race");
		once([]() { if ( Button* b = findDeep(MainMenu::main_menu_frame, "show_race_info") ) { b->activate(); } });
		wait(30);
		shot("menu_golem_fiche");
		once([]() { Button* b = findDeep(MainMenu::main_menu_frame, "Card Soldier"); check(b != nullptr, "Card Soldier dans la liste des races"); if ( b ) { b->activate(); b->select(); b->scrollParent(); } });
		wait(20);
		once([]() { check(stats[0]->playerRace == RACE_CARD_SOLDIER && stats[0]->stat_appearance == 0, "la race choisie", f("%d", (int)stats[0]->playerRace)); });
		shot("menu_soldat_fiche");
	}

	// --- partie a deux joueurs : l'hote est Thanaturge, l'invite Sanctificateur ; chacun ecrit son rapport
	void chooseClass(const char* cls)
	{
		login(); // prendre sa place dans le salon
		step([]() { return findDeep(MainMenu::main_menu_frame, "class") || elapsed() > 300; });
		click("class");
		click(cls);
		wait(20);
		once([]() { // refermer la liste des classes
			Frame* card = findDeepFrame(MainMenu::main_menu_frame, clientnum == 0 ? "card0" : "card1");
			if ( Button* back = card ? findDeep(card, "back_button") : nullptr ) { back->activate(); }
		});
		step([]() { return findDeep(MainMenu::main_menu_frame, "ready") || elapsed() > 200; });
		click("ready");
	}
	void waitGame()
	{
		step([]() { return (!intro && players[0]->entity && players[1]->entity && me() && me()->ticks > 100) || elapsed() > 3000; });
		once([]() { check(!intro && players[0]->entity && players[1]->entity, "les deux joueurs sont en jeu", f("role %d, joueur %d, classes %d et %d", multiplayer, clientnum, client_classes[0], client_classes[1]));
			if ( intro || !me() ) { current = steps.size(); } // inutile de continuer sans partie
		});
	}
	int turning(int sprite, int player)
	{
		int count = 0;
		Entity* body = players[player]->entity;
		for ( node_t* n = map.entities->first; body && n; n = n->next ) { Entity* e = (Entity*)n->element; count += e && e->sprite == sprite && hypot(e->x - body->x, e->y - body->y) < 11 && !e->flags[INVISIBLE]; }
		return count;
	}
	void openLobby(const char* first)
	{
		step([]() { return MainMenu::main_menu_frame != nullptr && elapsed() > 100; });
		click("button");
		click("Play Game");
		wait(40);
		click(first);
	}
	void scenarioHost()
	{
		openLobby("new");
		click("host_lan");
		wait(100);
		once([]() { std::string s; listButtons(MainMenu::main_menu_frame, s); say("      boutons : %s", s.c_str()); });
		step([]() { return !client_disconnected[1] || elapsed() > 2500; });
		once([]() { check(!client_disconnected[1], "l'invite a rejoint le salon"); });
		wait(100);
		chooseClass("thanaturge");
		waitGame();
		clearFloor();
		once([]() { // premier objet maudit de l'invite
			if ( players[1]->entity ) { dropItemMonster(newItem(IRON_HELM, WORN, -1, 1, 0, false, nullptr), players[1]->entity, stats[1]); }
		});
		step([]() { return ModClasses::cursesBroken(1) == 1 || elapsed() > 600; });
		once([]() { check(ModClasses::cursesBroken(1) == 1 && ModClasses::seals(1) == 0, "l'hote enregistre la purification de l'invite"); });
		for ( int k = 1; k <= 3; ++k )
		{
			static Entity* prey; static Uint32 uid;
			once([]() { prey = players[1]->entity ? spawn(GOBLIN, (long)players[1]->entity->x + 16, (long)players[1]->entity->y) : nullptr; uid = prey ? prey->getUID() : 0; });
			wait(6);
			once([]() { if ( prey && uidToEntity(uid) ) { prey->getStats()->HP = 1; players[1]->entity->attack(1, Stat::getMaxAttackCharge(stats[1]), prey); } });
			step([]() { return !uidToEntity(uid) || elapsed() > 100; });
		}
		once([]() { check(ModClasses::seals(1) == 3, "trois monstres tues par l'invite = trois sceaux", f("%d", ModClasses::seals(1))); });
		wait(20);
		once([]() {
			check(turning(2448, 1) == 3, "l'hote voit trois sceaux tourner autour de l'invite", f("%d", turning(2448, 1)));
			check(ModClasses::souls(0) > 0, "le Thanaturge recolte les ames de ces morts", f("%d", ModClasses::souls(0)));
		});
		once([]() { st()->INT = 8; });
		cast(true);
		once([]() { check(summons().size() == 2, "l'hote invoque ses deux serviteurs"); });
		step([]() { return ModClasses::judgementActive(stats[1]) || elapsed() > 1200; });
		wait(30);
		once([]() {
			check(ModClasses::judgementActive(stats[1]), "l'hote applique le Jugement de l'invite");
			checkArmor(players[1]->entity, "l'hote voit l'armure de l'invite");
			Entity* arm = limb(players[1]->entity, 4);
			check(arm && ModClasses::isBlazing(arm->sprite), "l'hote voit les poings en feu de l'invite", f("%d", arm ? arm->sprite : 0));
			int lost = 0;
			for ( int i = 0; i < 20; ++i ) { stats[1]->HP = 30; players[1]->entity->modHP(-10); lost += 30 - stats[1]->HP; }
			check(abs(lost - 180) <= 1, "l'invite subit 10 % de degats en moins", f("200 -> %d", lost));
			stats[1]->HP = stats[1]->MAXHP;
		});
		wait(200);
		once([]() { stats[1]->HP = stats[1]->MAXHP; stats[1]->EFFECTS_TIMERS[EFF_PUGILIST_JUDGEMENT] = 1; });
		wait(8);
		once([]() { check(!ModClasses::judgementActive(stats[1]) && stats[1]->MAXHP - stats[1]->HP == part(stats[1]->MAXHP, 10), "le contrecoup touche aussi l'invite", f("%d / %d", stats[1]->HP, stats[1]->MAXHP)); });
		wait(40);
		static int from;
		once([]() { from = currentlevel; loadnextlevel = true; });
		step([]() { return (currentlevel != from && players[1]->entity && me() && me()->ticks > 150) || elapsed() > 1500; });
		once([]() { check(currentlevel != from && players[1]->entity && ModClasses::seals(1) == 3, "etage suivant a deux, sceaux conserves", f("etage %d, %d sceaux", currentlevel, ModClasses::seals(1))); });
		wait(400);
	}
	void scenarioClient()
	{
		wait(500); // laisse le salon s'ouvrir
		openLobby("new");
		wait(40);
		click("join");
		wait(60);
		click("lan_tab");
		click("enter_code");
		once([]() {
			Frame* prompt = MainMenu::main_menu_frame->findFrame("text_field_prompt");
			Field* field = prompt ? prompt->findField("field") : nullptr;
			check(field != nullptr, "saisie de l'adresse");
			if ( field ) { field->setText("127.0.0.1"); }
		});
		click("okay");
		step([]() { return multiplayer == CLIENT && clientnum == 1 && findDeep(MainMenu::main_menu_frame, "class") ? true : elapsed() > 1500; });
		once([]() { std::string s; listButtons(MainMenu::main_menu_frame, s); say("      boutons : %s", s.c_str()); check(multiplayer == CLIENT && clientnum == 1, "connecte au salon de l'hote", f("role %d, joueur %d", multiplayer, clientnum)); });
		chooseClass("sanctifier");
		waitGame();
		once([]() { check(client_classes[1] == CLASS_SANCTIFIER && st()->gloves && ModClasses::relicName(st()->gloves), "l'invite a ses reliques"); });
		wait(60);
		once([]() { checkArmor(me(), "l'invite voit sa propre armure"); });
		static Entity* helm;
		step([]() {
			for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e && e->behavior == &actItem && e->skill[10] == IRON_HELM && me() && hypot(e->x - me()->x, e->y - me()->y) < 48 ) { helm = e; return elapsed() > 20; } }
			return elapsed() > 900;
		});
		once([]() { check(helm != nullptr, "l'invite voit l'objet au sol"); if ( helm ) { client_selected[clientnum] = helm; selectedEntity[clientnum] = helm; inrange[clientnum] = true; strcpy((char*)net_packet->data, "CKIR"); net_packet->data[4] = clientnum; SDLNet_Write32(helm->getUID(), &net_packet->data[5]); net_packet->address.host = net_server.host; net_packet->address.port = net_server.port; net_packet->len = 9; sendPacketSafe(net_sock, -1, net_packet, 0); } });
		step([]() { return find(IRON_HELM) || elapsed() > 300; });
		once([]() { Item* i = find(IRON_HELM); check(i && i->beatitude == -1 && ModClasses::canPurify(1), "l'invite ramasse l'objet tel quel", desc(i)); chosen(IRON_HELM); });
		step([]() { return ModClasses::cursesBroken(1) == 1 || elapsed() > 300; });
		once([]() { Item* i = find(IRON_HELM); check(i && i->beatitude >= 0 && ModClasses::isSanctified(i) && ModClasses::cursesBroken(1) == 1, "premier objet maudit de l'invite purifie", desc(i)); });
		step([]() { return ModClasses::seals(1) == 3 || elapsed() > 900; });
		once([]() { check(ModClasses::seals(1) == 3, "l'invite recoit ses trois sceaux", f("%d", ModClasses::seals(1))); });
		step([]() { return ModClasses::souls(0) > 0 || elapsed() > 300; });
		wait(90); // les ames en vol vers l'hote ont le meme modele : attendre leur arrivee
		once([]() { check(ModClasses::souls(0) > 0 && turning(2541, 0) == ModClasses::souls(0), "l'invite voit les ames tourner autour de l'hote", f("%d ames, %d visibles", ModClasses::souls(0), turning(2541, 0))); });
		step([]() { int k = 0; for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; k += e && (e->sprite == 2417 || e->sprite == 2424); } return k >= 2 || elapsed() > 900; });
		wait(40);
		once([]() {
			std::string s; int dressed = 0;
			for ( node_t* n = map.entities->first; n; n = n->next )
			{
				Entity* e = (Entity*)n->element;
				if ( e && (e->sprite == 2417 || e->sprite == 2424) ) { Entity* torso = limb(e, LIMB_HUMANOID_TORSO); dressed += torso && torso->sprite == e->sprite + 1; s += f("%d/%d ", e->sprite, torso ? torso->sprite : 0); }
			}
			check(dressed == 2, "l'invite voit les serviteurs sculptes", s);
		});
		once([]() { st()->MP = st()->MAXMP; castSpellInit(me()->getUID(), getSpellFromID(SPELL_PUGILIST_JUDGEMENT), false, false); });
		step([]() { return popup("Pugilist") != "" || elapsed() > 250; });
		once([]() { check(popup("Pugilist") != "", "l'annonce animee arrive chez l'invite", popup("Pugilist")); });
		wait(60);
		once([]() { check(ModClasses::judgementActive(st()) && !st()->weapon && players[clientnum]->hud.arm && players[clientnum]->hud.arm->sprite == 2441, "Jugement actif chez l'invite, poings en feu"); });
		shot("client_jugement");
		static int from;
		once([]() { from = currentlevel; });
		step([]() { return (currentlevel != from && me() && me()->ticks > 100) || elapsed() > 2000; });
		wait(60);
		once([]() { check(currentlevel != from && ModClasses::seals(1) == 3, "etage suivant chez l'invite, sceaux conserves", f("etage %d, %d sceaux", currentlevel, ModClasses::seals(1))); });
	}

	// --- duels chronometres contre de vrais squelettes : leur comportement, leurs armes, et nos coups par la commande d'attaque
	struct Style { const char* label; int fights; bool judgement; double steal; bool charged; int foes; bool late = false; Monster type = SKELETON; }; // late : niveau 12, +12 FOR, +9 CON, +40 PV, comme avec de bons objets
	int turbo = 0;	// ticks de jeu supplementaires par image : les regles restent les memes, seul le temps passe plus vite
	std::string blows; // coups recus pendant le combat en cours : moment et degats
	std::string effects() { std::string s = "effets"; for ( int e = 0; e < NUMEFFECTS; ++e ) { if ( st()->getEffectActive(e) ) { s += f(" %d", e); } } return s; }
	void duel(const Style& style)
	{
		struct Score { double all = 0, allDealt = 0, allLost = 0, allHealed = 0; int allHits = 0; double seconds = 0, worst = 0, best = 1e9; int hits = 0, dealt = 0, lost = 0, healed = 0, dead = 0, stuck = 0, done = 0, left = 0, low = 999, bosses = 0, bossWon = 0; };
		auto score = std::make_shared<Score>();
		static std::vector<Uint32> foes, bossUids; static std::map<Uint32, int> foeHP; static Uint32 firstHit; static int hp, lost, healed, hits, dealt, low; static real_t x0, y0, yaw0; static int fists = -1;
		for ( int n = 0; n < style.fights; ++n )
		{
			once([=]() {
				if ( fists < 0 ) { fists = st()->getProficiency(PRO_UNARMED); x0 = me()->x; y0 = me()->y; yaw0 = me()->yaw; }
				for ( node_t* node = map.entities->first; node; ) { Entity* e = (Entity*)node->element; node = node->next; if ( e->behavior == &actMonster || e->behavior == &actItem || e->behavior == &actGoldBag ) { list_RemoveNode(e->mynode); } }
				me()->x = x0; me()->y = y0; me()->yaw = yaw0; me()->vel_x = me()->vel_y = 0;
				st()->LVL = style.late ? 12 : 1; st()->EXP = 0; st()->HUNGER = 900; st()->setProficiency(PRO_UNARMED, fists);
				for ( int e = 0; e < NUMEFFECTS; ++e ) { if ( st()->getEffectActive(e) ) { me()->setEffect(e, false, 0, false); } }
				if ( style.judgement ) { me()->setEffect(EFF_PUGILIST_JUDGEMENT, true, 45 * TICKS_PER_SECOND, false); }
				ModClasses::judgementLifesteal = style.steal;
				ModClasses::onMapLoaded();
				st()->HP = st()->MAXHP; st()->MP = st()->MAXMP; hp = st()->HP; lost = healed = hits = dealt = 0; low = hp; firstHit = 0; blows.clear(); bossUids.clear(); foes.clear(); foeHP.clear();
				for ( int k = 0; k < style.foes; ++k )
				{
					Entity* e = spawn(style.type, (long)(x0 + 48 * cos(yaw0) - (k * 24 - 12 * (style.foes - 1)) * sin(yaw0)), (long)(y0 + 48 * sin(yaw0) + (k * 24 - 12 * (style.foes - 1)) * cos(yaw0)));
					if ( e ) { foes.push_back(e->getUID()); e->monsterAcquireAttackTarget(*me(), MONSTER_STATE_ATTACK); }
				}
				buddhamode = true; players[0]->shootmode = true;
			});
			wait(3);
			once([=]() { for ( Uint32 u : foes ) { Entity* e = uidToEntity(u); if ( e && e->getStats() ) { foeHP[u] = e->getStats()->HP; if ( e->getStats()->MAXHP >= 100 && style.type == SKELETON ) { bossUids.push_back(u); } if ( n == 0 ) { say("      squelette : %d PV, armure %d, attaque %d, arme %s", e->getStats()->HP, AC(e->getStats()), Entity::getAttack(e, e->getStats(), false), e->getStats()->weapon ? e->getStats()->weapon->getName() : "aucune"); } } } });
			step([=]() {
				Entity* near_ = nullptr; double best = 1e9;
				for ( auto& foe : foeHP )
				{
					Entity* e = uidToEntity(foe.first); const int now = e && e->getStats() ? std::max(0, (int)e->getStats()->HP) : 0;
					if ( now < foe.second ) { ++hits; dealt += foe.second - now; if ( !firstHit ) { firstHit = ticks; } }
					foe.second = now;
					if ( now > 0 ) { const double d = hypot(e->x - me()->x, e->y - me()->y); if ( d < best ) { best = d; near_ = e; } }
				}
				const int now = st()->HP; if ( now < hp ) { lost += hp - now; blows += f("%.1fs-%d ", elapsed() / 50.0, hp - now); } else { healed += now - hp; } hp = now; low = std::min(low, now);
				Entity* hand = players[0]->hud.weapon;
				if ( firstHit && near_ && best < 32 ) { score->all += 0.02; }
				if ( !near_ || now <= 1 || elapsed() > (style.late ? 600 : 1200) )
				{
					score->allDealt += dealt; score->allLost += lost; score->allHealed += healed; score->allHits += hits;
					Input::mouseButtons[SDL_BUTTON_LEFT] = false; Input::keys[SDLK_w] = false;
					bool boss = false; for ( Uint32 u : bossUids ) { boss = boss || foeHP.count(u); }
					if ( boss ) { ++score->bosses; score->bossWon += !near_; return true; } // mini-boss « Funny Bones » (100 PV) : compte a part
					Score& s = *score; const double t = firstHit ? (ticks - firstHit) / 50.0 : 0;
					if ( near_ && now <= 1 ) { ++s.dead; s.low = 0; say("      defaite en %.1f s, %d coups portes | squelette %d PV, arme %s, distance %.0f (x %.0f y %.0f) | joueur %s | main : coup %d, charge %d, bouton %d, arret %d | journal : %s", elapsed() / 50.0, hits, near_->getStats()->HP, near_->getStats()->weapon ? near_->getStats()->weapon->getName() : "aucune", best, near_->x - me()->x, near_->y - me()->y, effects().c_str(), hand ? hand->skill[0] : -1, hand ? hand->skill[3] : -1, players[0]->shootmode, me()->isMobile(), blows.c_str()); }
					else if ( near_ ) { ++s.stuck; say("      sans resultat : squelette a %d PV, distance %.0f, etat %d, %d coups portes, joueur a %d PV", near_->getStats()->HP, best, near_->monsterState, hits, now); }
					else { ++s.done; s.seconds += t; s.worst = std::max(s.worst, t); s.best = std::min(s.best, t); s.hits += hits; s.dealt += dealt; s.lost += lost; s.healed += healed; s.left += now; s.low = std::min(s.low, low); }
					return true;
				}
				me()->yaw = atan2(near_->y - me()->y, near_->x - me()->x); me()->pitch = 0;
				Input::keys[SDLK_w] = best > 19;
				const int charge = hand ? hand->skill[3] : 0;
				Input::mouseButtons[SDL_BUTTON_LEFT] = style.charged ? !(charge >= Stat::getMaxAttackCharge(st()) - 2 && best < 23) : best < 24 && ticks % 4 < 2;
				return false;
			});
		}
		once([=]() {
			const Score& s = *score; const double n = std::max(1, s.done), sec = std::max(0.02, s.all);
			if ( style.late ) { say("DEBIT %-30s | %.0f s au contact | degats %5.1f /s (%.1f par coup) | soins %4.2f /s | PV perdus %4.2f /s | %d perdus sur %d", style.label, s.all, s.allDealt / sec, s.allDealt / std::max(1, s.allHits), s.allHealed / sec, s.allLost / sec, s.dead, style.fights); check(s.all > 20, "assez de combat pour mesurer", f("%.0f s", s.all)); return; }
			say("DUEL  %-34s | %2d gagnes, %d perdus, %d sans resultat | mort en %4.1f s (%.1f a %.1f) | %4.1f coups de %.1f | PV perdus %4.1f, rendus %4.1f, restants %4.1f sur %d, au plus bas %d | mini-boss %d, battus %d", style.label, s.done, s.dead, s.stuck, s.seconds / n, s.best, s.worst, s.hits / n, s.dealt / (double)std::max(1, s.hits), s.lost / n, s.healed / n, s.left / n, st()->MAXHP, s.low, s.bosses, s.bossWon);
			check(s.done + s.dead + s.stuck + s.bosses == style.fights, "tous les combats termines");
		});
	}
	void scenarioDuel(const char* mode)
	{
		turbo = 7;
		if ( strstr(mode, "tard") ) // loin dans la partie : ce que valent la classe et son sort une fois bien equipee
		{
			const bool holy = client_classes[0] == CLASS_SANCTIFIER;
			once([]() { st()->STR += 12; st()->CON += 9; st()->MAXHP += 40; st()->HP = st()->MAXHP; say("      %s bien equipe : PV %d, CA %d, attaque %d", playerClassLangEntry(client_classes[0], 0), st()->MAXHP, AC(st()), Entity::getAttack(me(), st(), true)); });
			duel({ "2 trolls, rapides, sans sort", 14, false, ModClasses::judgementLifesteal, false, 2, true, TROLL });
			duel({ "2 trolls, charges, sans sort", 14, false, ModClasses::judgementLifesteal, true, 2, true, TROLL });
			if ( holy ) { duel({ "2 trolls, rapides, Jugement", 14, true, ModClasses::judgementLifesteal, false, 2, true, TROLL }); duel({ "2 trolls, charges, Jugement", 14, true, ModClasses::judgementLifesteal, true, 2, true, TROLL }); }
			return;
		}
		once([]() { say("      %s : PV %d, CA %d, attaque %d, vol de vie prevu %.0f %%", playerClassLangEntry(client_classes[0], 0), st()->MAXHP, AC(st()), Entity::getAttack(me(), st(), true), 100 * ModClasses::judgementLifesteal); });
		if ( client_classes[0] == CLASS_SANCTIFIER )
		{
			const bool charged = !strcmp(mode, "duelcharge");
			if ( !strcmp(mode, "duelpaire") )
			{
				for ( double steal : { 0.0, 0.03, 0.06 } ) { static std::map<double, std::string> names; names[steal] = f("2 squelettes, Jugement, vol %.0f %%", steal * 100); duel({ names[steal].c_str(), 16, true, steal, true, 2 }); }
				return;
			}
			duel({ charged ? "charges, sans Jugement" : "rapides, sans Jugement", 24, false, 0, charged, 1 });
			duel({ charged ? "charges, Jugement, vol 0 %" : "rapides, Jugement, vol 0 %", 24, true, 0, charged, 1 });
			duel({ charged ? "charges, Jugement, vol 5 %" : "rapides, Jugement, vol 3 %", 24, true, 0.03, charged, 1 });
			duel({ charged ? "charges, Jugement, vol 10 %" : "rapides, Jugement, vol 6 %", 24, true, 0.06, charged, 1 });
			return;
		}
		if ( strstr(mode, "paire") ) { duel({ "2 squelettes, rapides", 16, false, 0, false, 2 }); duel({ "2 squelettes, charges", 16, false, 0, true, 2 }); return; }
		duel({ "rapides", 24, false, 0, false, 1 });
		duel({ "charges", 24, false, 0, true, 1 });
	}

	#include "mod_tests_neuves.inl"
	#include "mod_tests_echo.inl"
	#include "mod_tests_duo.inl"
	#include "mod_tests_colosse.inl"
	#include "mod_tests_hexeater.inl"
	#include "mod_tests_cartes.inl"
	#include "mod_tests_maison.inl"
	#include "mod_tests_zone.inl"
#include "mod_tests_endless.inl"
#include "mod_tests_dents.inl"
#include "mod_tests_anneau.inl"
	#include "mod_tests_golem.inl"
	#include "mod_tests_objets.inl"
	#include "mod_tests_legendes.inl"
	#include "mod_tests_tease.inl"
	#include "mod_tests_galerie.inl"
	#include "mod_tests_slime.inl"

	void tick()
	{
		if ( rig ) { onSet(); }
		static bool held = false;
		if ( sneaking || held ) { Input::keys[SDLK_SPACE] = sneaking; held = sneaking; }
		static bool walked = false;
		if ( walking || walked ) { static const bool aside = getenv("MODTEST_COTE") != nullptr; Input::keys[SDLK_w] = Input::keys[SDLK_z] = walking && !aside; Input::keys[SDLK_d] = walking && aside; walked = walking; } // clavier QWERTY ou AZERTY ; de cote sur demande
		if ( throwAt > 0.0 && players[clientnum] && players[clientnum]->entity ) // le vrai geste : regarder le sol pendant l'incantation, puis attaquer
		{
			Entity* self = players[clientnum]->entity;
			self->pitch = atan((7.5 - self->z) / throwAt);
			throwing = cast_animation[clientnum].spellWaitingAttackInput() && !holdAim ? throwing + 1 : throwing > 6 ? throwing + 1 : 0;
			if ( throwing == 5 ) { const auto& c = cast_animation[clientnum]; say("      vise : a %.0f (voulu %.0f), regard %.2f, sort %d", hypot(c.target_x - self->x, c.target_y - self->y), (double)throwAt, (double)self->pitch, c.spell ? c.spell->ID : 0); }
			if ( throwing == 6 ) { clicking = true; }
			if ( throwing == 12 ) { clicking = false; throwAt = 0.0; throwing = 0; self->pitch = 0; }
		}
		if ( clicking ) { Input::mouseButtons[SDL_BUTTON_LEFT] = true; } else if ( current > 0 && steps.size() && getenv("MODTEST") && (!strncmp(getenv("MODTEST"), "vfx", 3) || !strncmp(getenv("MODTEST"), "objets", 6) || !strncmp(getenv("MODTEST"), "galerie", 7) || !strncmp(getenv("MODTEST"), "colosse", 7) || !strncmp(getenv("MODTEST"), "hex", 3) || !strncmp(getenv("MODTEST"), "endless", 7) || !strncmp(getenv("MODTEST"), "cartes", 6) || !strncmp(getenv("MODTEST"), "maison", 6) || !strncmp(getenv("MODTEST"), "fusil", 5) || !strncmp(getenv("MODTEST"), "assassin", 8) || !strncmp(getenv("MODTEST"), "tenue", 5) || !strncmp(getenv("MODTEST"), "slime", 5) || !strncmp(getenv("MODTEST"), "chrono", 6) || (!strncmp(getenv("MODTEST"), "client", 6) && !intro)) ) { Input::mouseButtons[SDL_BUTTON_LEFT] = false; }
		static bool init = false, over = false;
		if ( over ) { return; }
		const char* wanted = getenv("MODTEST");
		if ( !wanted ) { return; }
		static std::string name;
		if ( name.empty() ) { for ( const char* c = wanted; *c && !isdigit(*c); ++c ) { name += *c; } } // thana2 = thana dans son dossier
		const char* mode = name.c_str();
		const bool menuMode = !strcmp(mode, "menu") || !strcmp(mode, "hote") || !strcmp(mode, "client") || !strcmp(mode, "livre") || !strcmp(mode, "slimemenu");
		if ( intro && !strcmp(mode, "fusilrobot") && stats[0] ) { stats[0]->playerRace = RACE_AUTOMATON; } // comme le menu avec le DLC
		if ( intro && !strcmp(mode, "golem") && stats[0] ) { stats[0]->playerRace = RACE_STONE_GOLEM; stats[0]->stat_appearance = 0; }
		if ( intro && (!strcmp(mode, "slimeclasse") || !strncmp(mode, "slimetenue", 10) || !strcmp(mode, "slimehair") || !strcmp(mode, "slimeui") || !strcmp(mode, "slimelieu")) && stats[0] ) { stats[0]->playerRace = RACE_SLIME; stats[0]->stat_appearance = 0; }
		if ( intro && !strcmp(getenv("MODTEST"), "galerie11") && stats[0] ) { stats[0]->playerRace = RACE_SLIME; stats[0]->stat_appearance = 0; }
		if ( intro && !strcmp(mode, "slime") && stats[0] ) { stats[0]->playerRace = RACE_SLIME; stats[0]->stat_appearance = 0; }
		if ( intro && !strcmp(mode, "soldat") && stats[0] ) { stats[0]->playerRace = RACE_CARD_SOLDIER; stats[0]->stat_appearance = 0; stats[0]->sex = strstr(wanted, "2") ? FEMALE : MALE; }
		if ( !init )
		{
			if ( menuMode ? (!intro || !MainMenu::main_menu_frame) : (intro || !me() || !stats[0] || me()->ticks < 50) ) { return; }
			init = true;
			out = fopen(f("modtest_%s.txt", wanted).c_str(), "w");
			say("      isolation : %s", isolationReport.c_str());
			check(isolationReport.find("VISIBLE") == std::string::npos && isolationReport.find("ACTIVE") == std::string::npos && isolationReport.find("NON ISOLE") == std::string::npos && SDL_WasInit(SDL_INIT_JOYSTICK | SDL_INIT_GAMECONTROLLER) == 0, "test invisible, muet, sans manette");
			if ( !strcmp(mode, "sanct") ) { scenarioSanct(); }
			else if ( !strcmp(mode, "thana") ) { scenarioThana(); }
			else if ( !strcmp(mode, "giga") ) { scenarioGiga(); }
			else if ( !strcmp(mode, "vfx") ) { scenarioVfx(); }
			else if ( !strcmp(mode, "fusil") ) { scenarioFusilier(); }
			else if ( !strcmp(mode, "fusilrobot") ) { once([]() { check(st()->playerRace == RACE_AUTOMATON && st()->type == AUTOMATON, "Fusilier Automate en jeu", f("race %d, type %d", (int)st()->playerRace, (int)st()->type)); }); scenarioFusilier(); }
			else if ( !strcmp(mode, "fusilportes") ) { scenarioFusilierPortes(); }
			else if ( !strcmp(mode, "fusilmurs") ) { scenarioFusilierMurs(); }
			else if ( !strcmp(mode, "fusileffets") ) { scenarioFusilierEffets(); }
			else if ( !strcmp(mode, "fusilsorts") ) { scenarioFusilierSorts(); }
			else if ( !strcmp(mode, "fusilrecharge") ) { scenarioFusilierRecharge(); }
			else if ( !strcmp(mode, "fusiltete") ) { scenarioFusilTete(); }
			else if ( !strcmp(mode, "fusilvue") ) { scenarioFusilVue(); }
			else if ( !strcmp(mode, "chronotir") ) { scenarioChronoTir(); } else if ( !strcmp(mode, "chronotenue") ) { scenarioChronoTenue(); }
			else if ( !strcmp(mode, "assassinpiege") ) { scenarioAssassinPiege(); }
			else if ( !strncmp(mode, "chrono", 6) ) { scenarioChronomancien(); }
			else if ( !strcmp(mode, "serviteurs") ) { scenarioServiteurs(); }
			else if ( !strcmp(mode, "golem") ) { scenarioGolem(); }
			else if ( !strcmp(mode, "slime") ) { scenarioSlime(); }
			else if ( !strcmp(mode, "slimeclasse") ) { scenarioSlimeClasse(); }
			else if ( !strcmp(mode, "slimehair") ) { scenarioSlimeHair(); }
			else if ( !strcmp(mode, "slimemenu") ) { scenarioSlimeMenu(); }
			else if ( !strcmp(mode, "slimetenue") ) { scenarioSlimeTenue(); }
			else if ( !strcmp(mode, "slimelieu") ) { scenarioSlimeLieu(); }
			else if ( !strcmp(mode, "slimeui") ) { scenarioSlimeUI(); }
			else if ( !strcmp(mode, "soldat") ) { scenarioSoldat(strstr(wanted, "2") != nullptr); }
			else if ( !strcmp(mode, "colosse") ) { scenarioColosse(); }
			else if ( !strcmp(mode, "colossevue") ) { scenarioColosseVue(); }
			else if ( !strcmp(mode, "hex") ) { scenarioHexeater(); }
			else if ( !strcmp(mode, "hexvue") ) { scenarioHexeaterVue(); }
			else if ( !strcmp(mode, "cartes") ) { scenarioCartes(); }
			else if ( !strcmp(mode, "cartesorts") ) { scenarioCartesSorts(); }
			else if ( !strcmp(mode, "cartesvue") ) { scenarioCartesVue(); }
			else if ( !strcmp(mode, "dents") ) { scenarioDents(); }
			else if ( !strcmp(mode, "anneau") ) { scenarioAnneau(); }
			else if ( !strcmp(mode, "maison") ) { scenarioMaison(); }
			else if ( !strcmp(mode, "endless") ) { scenarioEndless(); }
			else if ( !strcmp(mode, "saigne") ) { scenarioGigaSaigne(); }
			else if ( !strcmp(mode, "tenue") ) { scenarioTenue(); }
			else if ( !strcmp(mode, "tease") ) { scenarioTease(); }
			else if ( !strcmp(mode, "galerie") ) { scenarioGalerie(); }
			else if ( !strcmp(mode, "baton") ) { scenarioBaton(); }
			else if ( !strncmp(mode, "legendes", 8) ) { scenarioLegendes(); }
			else if ( !strncmp(mode, "assassin", 8) ) { scenarioAssassin(); }
			else if ( !strcmp(mode, "temoin") ) { scenarioWitness(); }
			else if ( !strcmp(mode, "fr") ) { scenarioFrenchNoAccents(); }
			else if ( !strcmp(mode, "frsans") ) { scenarioFrenchNoAccents(); }
			else if ( !strcmp(mode, "hote") ) { const int n = duoNumber(); n == 11 ? scenarioHost11() : n == 10 ? scenarioHost10() : n == 1 ? scenarioHost1() : n == 2 ? scenarioHost2() : n == 3 ? scenarioHost3() : n == 4 ? scenarioHost4() : n == 9 ? scenarioHost9() : n == 8 ? scenarioHost8() : n == 7 ? scenarioHost7() : n == 6 ? scenarioHost6() : n == 5 ? scenarioHost5() : scenarioHost(); }
			else if ( !strcmp(mode, "client") ) { const int n = duoNumber(); n == 11 ? scenarioClient11() : n == 10 ? scenarioClient10() : n == 1 ? scenarioClient1() : n == 2 ? scenarioClient2() : n == 3 ? scenarioClient3() : n == 4 ? scenarioClient4() : n == 9 ? scenarioClient9() : n == 8 ? scenarioClient8() : n == 7 ? scenarioClient7() : n == 6 ? scenarioClient6() : n == 5 ? scenarioClient5() : scenarioClient(); }
			else if ( !strcmp(mode, "livre") ) { scenarioLivre(); }
			else if ( !strcmp(mode, "objets") ) { scenarioObjets(); }
			else if ( menuMode ) { scenarioMenu(); }
			else if ( !strncmp(mode, "fiche", 5) ) { scenarioPictures(); }
			else if ( !strncmp(mode, "duel", 4) ) { scenarioDuel(mode); }
			stepStart = ticks;
		}
		if ( current < steps.size() )
		{
			if ( steps[current]() ) { ++current; stepStart = ticks; }
			for ( int extra = 0; extra < turbo && current < steps.size(); ++extra )
			{
				gameLogic(); ++ticks;
				if ( steps[current]() ) { ++current; stepStart = ticks; }
			}
			return;
		}
		over = true;
		say("BILAN %s : %d reussis, %d echecs", mode, passed, failed);
		fclose(out);
		mainloop = 0;
	}

	struct Install { Install() { ModClasses::testHook = &tick; } } install;
}
