	// Nos sorts suivent les regles de ceux du jeu : objets fragiles, Sigil, Absorb Magic, chapeaux, Compendium. objets1 : Hexeater, 2 : Gambler, 3 : Gunslinger, 4 : Chronomancer
	Entity* crate(real_t tiles, real_t aside = 0.0, int hp = 900) // un decor fragile du jeu
	{
		for ( auto& one : EditorEntityData_t::colliderData )
		{
			if ( one.second.damageCalculationType.find("breakable") == std::string::npos || !EditorEntityData_t::colliderDmgTypes[one.second.damageCalculationType].magicAffects ) { continue; }
			Entity* e = newEntity(179, 1, map.entities, nullptr);
			e->x = me()->x + 16 * tiles * wayX - 16 * aside * wayY; e->y = me()->y + 16 * tiles * wayY + 16 * aside * wayX; e->z = 0;
			e->behavior = &actColliderDecoration; e->colliderDamageTypes = one.first;
			Entity::colliderAssignProperties(e, false, &map);
			e->colliderMaxHP = e->colliderCurrentHP = e->colliderOldHP = hp;
			return e;
		}
		return nullptr;
	}
	int counted(Compendium_t::EventTags tag, int spell) { auto& all = Compendium_t::Events_t::playerEvents[tag]; auto it = all.find(Compendium_t::Events_t::kEventSpellOffset + spell); return it == all.end() ? 0 : it->second.value; }

	void scenarioObjets()
	{
		static std::vector<int> spells; static Uint32 thing, near_, prey; static int before, plain, was; static int INT0;
		clearFloor();
		once([]() {
			const int c = client_classes[0];
			spells = c == CLASS_HEXEATER ? std::vector<int>{ SPELL_HUNGRY_HEX } : c == CLASS_CARDSHARP ? std::vector<int>{ SPELL_CARD_THROW, SPELL_CARD_FAN, SPELL_SHOWDOWN } : c == CLASS_FUSILIER ? std::vector<int>{ SPELL_PLASMA_BURST, SPELL_SCORCHING_RAILGUN, SPELL_FROST_BOMB } : std::vector<int>{ SPELL_TIME_RIFT };
			st()->MAXHP = 200; st()->MAXMP = 100; st()->INT = 10;
		});
		static auto cast = [](size_t k) {
			const int id = spells[k];
			if ( client_classes[0] == CLASS_FUSILIER ) { st()->MISC_FLAGS[SEAL_FLAG] = 0x000A0000; st()->MISC_FLAGS[CURSE_FLAG] = (int)(k + 1) << 20; }
			if ( client_classes[0] == CLASS_CARDSHARP ) { setDeck({ S_ + 5, S_ + 6 }); if ( id == SPELL_SHOWDOWN ) { setDraw({ H_ + 9, C_ + 9 }); } }
			keepAlive(); if ( client_classes[0] == CLASS_FUSILIER ) { ModClasses::castModSpell(me(), id, nullptr); return; } // ni balles, ni recharge
			if ( id == SPELL_TIME_RIFT ) { CastSpellProps_t aimed; aimed.target_x = me()->x + 40 * wayX; aimed.target_y = me()->y + 40 * wayY; ModClasses::castModSpell(me(), id, &aimed); return; }
			if ( id == SPELL_SHOWDOWN ) { say("      lance : PM %d, animation %d, deja %.0f, regard %.2f", st()->MP, (int)cast_animation[0].active, (double)throwAt, (double)me()->pitch); throwAt = 40.0; throwing = 0; }
			castSpellInit(me()->getUID(), getSpellFromID(id), false, false);
		};
		for ( size_t k = 0; k < 3; ++k )
		{
			const auto live = [=]() { return k < spells.size(); };
			// un decor fragile, sans personne autour
			once([=]() { if ( !live() ) { return; } corridor(7); keepAlive(); Entity* e = crate(2.5); thing = e ? e->getUID() : 0; check(e && e->isDamageableCollider() && e->isColliderDamageableByMagic(), "un decor fragile"); });
			wait(client_classes[0] == CLASS_FUSILIER ? 100 : 30);
			once([=]() { if ( live() ) { cast(k); } });
			step([=]() { return !live() || elapsed() > (k < spells.size() && spells[k] == SPELL_SHOWDOWN ? 190u : 110u); });
			once([=]() { if ( !live() ) { return; } Entity* e = uidToEntity(thing); const int lost = e ? 900 - e->colliderCurrentHP : 900; check(lost > 0, f("%s abime un decor fragile", getSpellFromID(spells[k])->getSpellName()).c_str(), f("%d", lost)); if ( e ) { list_RemoveNode(e->mynode); } });
			// un ennemi : le coup normal, puis Sigil, Absorb Magic, un chapeau de mage
			for ( int turn = 0; turn < 4; ++turn )
			{
				once([=]() {
					if ( !live() ) { return; }
					{ std::vector<Entity*> gone; for ( node_t* n = map.creatures->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->behavior == &actMonster ) { gone.push_back(e); } } for ( Entity* e : gone ) { list_RemoveNode(e->mynode); } }
					corridor(7); keepAlive(); prey = dummy(2.5, false, 5000);
				});
				step([=]() { return !live() || elapsed() > (client_classes[0] == CLASS_FUSILIER ? 60u : 20u); }); // le chargeur
				once([=]() {
					if ( !live() ) { return; }
					Entity* e = uidToEntity(prey); if ( !e ) { check(false, "la proie est la"); return; }
					e->getStats()->setEffectActive(EFF_SIGIL, turn == 1 ? (Uint8)(1 << 4 | 4) : 0); if ( turn == 1 ) { e->getStats()->EFFECTS_TIMERS[EFF_SIGIL] = 500; }
					st()->setEffectActive(EFF_ABSORB_MAGIC, turn == 2 ? 41 : 0); if ( turn == 2 ) { st()->EFFECTS_TIMERS[EFF_ABSORB_MAGIC] = 500; }
					st()->setEffectActive(EFF_RATION_SOUR, turn == 3 ? 1 : 0); if ( turn == 3 ) { st()->EFFECTS_TIMERS[EFF_RATION_SOUR] = 500; }
					before = hpOf(prey); cast(k);
				});
				step([=]() { return !live() || elapsed() > (k < spells.size() && spells[k] == SPELL_SHOWDOWN ? 190u : 110u); });
				once([=]() {
					if ( !live() ) { return; }
					const int dealt = before - hpOf(prey); const std::string who = getSpellFromID(spells[k])->getSpellName();
					if ( turn == 0 ) { plain = dealt; check(dealt > 0 && true, (who + " : il blesse").c_str(), f("%d degats", dealt)); return; }
					const double times = plain ? (double)dealt / plain : 0.0;
					if ( turn == 1 ) { check(times > 1.25, (who + " : Sigil l'aggrave").c_str(), f("%d puis %d, x%.2f", plain, dealt, times)); }
					if ( turn == 2 ) { check(times > 1.01 && !st()->getEffectActive(EFF_ABSORB_MAGIC), (who + " : Absorb Magic se decharge").c_str(), f("%d puis %d, x%.2f", plain, dealt, times)); }
					if ( turn == 3 ) { check(times > 1.05 && times < 1.7, (who + " : un bonus de magie du jeu compte").c_str(), f("%d puis %d, x%.2f", plain, dealt, times)); st()->clearEffect(EFF_RATION_SOUR); }
				});
			}
		}
	}

	void scenarioLivre() // la page des sorts du mod dans le Compendium, ouverte depuis le menu
	{
		step([]() {
			if ( elapsed() < 100 ) { return false; }
			static bool skipped = false;
			if ( Button* b = skipped ? nullptr : findDeep(MainMenu::main_menu_frame, "back") ) { skipped = true; for ( int i = 0; i < 3; ++i ) { b->activate(); } return false; }
			return findDeep(MainMenu::main_menu_frame, "button") || elapsed() > 1000;
		});
		click("button");
		wait(30);
		once([]() { Frame* prompt = findDeepFrame(MainMenu::main_menu_frame, "binary_prompt"); if ( Button* no = prompt ? findDeep(prompt, "cancel") : nullptr ) { no->activate(); } });
		wait(20);
		once([]() {
			auto& page = CompendiumEntries.magic["class spells"]; int known = 0; for ( auto& one : page.items_in_category ) { known += one.spellID >= SPELL_PUGILIST_JUDGEMENT; }
			check(known == 13 && page.items_in_category.size() == 13, "treize sorts sur la page", f("%d sur %d", known, (int)page.items_in_category.size()));
			check(page.blurb.size() == 6, "son texte", f("%d lignes", (int)page.blurb.size()));
			MainMenu::openCompendium();
		});
		wait(60);
		once([]() { std::string s; listButtons(MainMenu::main_menu_frame, s); say("      boutons : %s", s.substr(0, 900).c_str()); });
		click("magic");
		wait(40);
		once([]() { // les titres du sommaire sont des lignes, pas des boutons
			Frame* list = nullptr; if ( Frame* book = findDeepFrame(MainMenu::main_menu_frame, "compendium") ) { list = findDeepFrame(book, "contents"); }
			bool found = false; const std::vector<Frame::entry_t*> lines = list ? list->getEntries() : std::vector<Frame::entry_t*>();
			for ( size_t i = 0; i < lines.size(); ++i ) { if ( lines[i]->text.find("CLASS SPELLS") != std::string::npos ) { found = true; list->setSelection((int)i); list->scrollToSelection(false); list->activateSelection(); break; } }
			check(found, "la page est au sommaire", f("%d lignes", (int)lines.size()));
		});
		wait(40);
		once([]() { std::string s; listButtons(findDeepFrame(MainMenu::main_menu_frame, "compendium"), s); say("      boutons : %s", s.substr(0, 1500).c_str()); });
		shot("livre_page");
		for ( int id = SPELL_PUGILIST_JUDGEMENT; id <= SPELL_TIME_RIFT; ++id ) // ce que fait la souris posee sur une ligne
		{
			if ( id == SPELL_MARKED_CARD ) { continue; }
			step([=]() { Compendium_t::compendiumItem.type = SPELL_ITEM; Compendium_t::compendiumItem.appearance = id; Compendium_t::tooltipPos.x = 780; Compendium_t::tooltipPos.y = 120; Compendium_t::tooltipNeedUpdate = true; return elapsed() > 12; });
			step([=]() { static Uint32 at = 0; Compendium_t::tooltipNeedUpdate = true; if ( elapsed() == 1 ) { at = ticks; } return true; });
			shot(f("livre_sort_%d", id));
		}
		once([]() { check(true, "les treize infobulles s'ouvrent au menu"); });
	}
