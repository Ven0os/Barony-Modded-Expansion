	// Gritted Seven : le sept entre les dents. dents1 : Gambler ; dents2 : une classe du jeu
	void scenarioDents()
	{
		static Item* card = nullptr; static Uint32 foe = 0; static int hpBefore, mpBefore; static std::string log_;
		clearFloor();
		once([]() {
			corridor(7); keepAlive();
			Item* made = newItem(MASK_GRASS_SPRIG, EXCELLENT, 0, 1, ModClasses::testRelic(MASK_GRASS_SPRIG) + STAT_DEX, false, nullptr);
			itemPickup(0, made); free(made);
			for ( int k = 0; Item* x = find(MASK_GRASS_SPRIG, k); ++k ) { if ( ModClasses::isTeethCard(x) ) { card = x; } }
			check(card != nullptr, "la carte est dans le sac");
			card->identified = true;
		});
		once([]() { // chaque attribut, chaque benediction ; et le brin d'herbe du jeu ne change pas
			int base[NUMSTATS]; const auto all = [](int* to) { Stat* s = st(); to[0] = statGetSTR(s, me()); to[1] = statGetDEX(s, me()); to[2] = statGetCON(s, me()); to[3] = statGetINT(s, me()); to[4] = statGetPER(s, me()); to[5] = statGetCHR(s, me()); };
			Item* const kept = st()->mask; st()->mask = nullptr; all(base); st()->mask = card;
			const Uint32 look = card->appearance; bool good = true; std::string seen;
			for ( int which = 0; which < NUMSTATS; ++which )
			{
				card->appearance = ModClasses::testRelic(MASK_GRASS_SPRIG) + which;
				for ( int bless : { -2, 0, 1, 2, 3, 5 } )
				{
					card->beatitude = bless; int now[NUMSTATS]; all(now); const int due = bless < 0 ? bless : std::max(1, bless);
					for ( int k = 0; k < NUMSTATS; ++k ) { good = good && now[k] - base[k] == (k == which ? due : 0); }
					seen += f("%d%+d:%+d ", which, bless, now[which] - base[which]);
				}
			}
			check(good, "un seul attribut, +0 et +1 : 1, puis +2 : 2, jusqu'a +5 : 5", seen);
			card->beatitude = -1; card->appearance = ModClasses::testRelic(MASK_GRASS_SPRIG) + STAT_PER; st()->mask = nullptr;
			Item pure = *card; const int job = client_classes[0]; client_classes[0] = CLASS_SANCTIFIER; ModClasses::sanctify(0, card); client_classes[0] = job; int now[NUMSTATS]; st()->mask = card; all(now); 
			check(ModClasses::isTeethCard(card) && now[STAT_PER] - base[STAT_PER] >= 1, "purifiee, elle garde son attribut", f("Perception %+d, benediction %+d", now[STAT_PER] - base[STAT_PER], card->beatitude));
			*card = pure; card->beatitude = 0; card->appearance = look; st()->mask = kept;
			ModClasses::relicName(card);
		});
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); }); wait(30);
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = false; });
		hoverBag(MASK_GRASS_SPRIG, "dents_sac");
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = true; });
		hoverBag(MASK_GRASS_SPRIG, "dents_details");
		once([]() { card->beatitude = 2; }); hoverBag(MASK_GRASS_SPRIG, "dents_benie");
		once([]() { card->beatitude = -1; }); hoverBag(MASK_GRASS_SPRIG, "dents_maudite");
		if ( duoNumber() != 2 ) { hover(185, 182, "dents_arc_sac"); once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = true; }); hover(185, 182, "dents_arc_details"); once([]() { client_classes[0] = CLASS_BARBARIAN; }); hover(185, 182, "dents_arc_details_warrior"); once([]() { client_classes[0] = CLASS_CARDSHARP; players[0]->inventoryUI.itemTooltipDisplay.expanded = false; }); }
		once([]() { card->beatitude = 0; players[0]->inventoryUI.itemTooltipDisplay.expanded = false; useItem(card, 0); });
		wait(40);
		once([]() { check(st()->mask && ModClasses::isTeethCard(st()->mask), "elle se porte sur le visage"); card = st()->mask; });
		shot("dents_portee");
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		wait(20);
		outside(true, 1.0);
		once([]() { players[0]->camera().z = -1.0; players[0]->camera().vang = 0.0; }); wait(6); shot("dents_visage");
		once([]() { auto& cam = players[0]->camera(); cam.x = me()->x / 16 + 0.8 * cos(me()->yaw + 0.8); cam.y = me()->y / 16 + 0.8 * sin(me()->yaw + 0.8); cam.ang = me()->yaw + 0.8 + PI; }); wait(6); shot("dents_visage_cote");
		{ // de pres, sans chapeau : la rose du jeu, puis la carte
			static Item* hat = nullptr; static Item* rose = nullptr;
			const auto near_ = [](double turn) { auto& cam = players[0]->camera(); cam.x = me()->x / 16 + 0.42 * cos(me()->yaw + turn); cam.y = me()->y / 16 + 0.42 * sin(me()->yaw + turn); cam.z = -4.5; cam.ang = me()->yaw + turn + PI; cam.vang = 0.0; };
			once([=]() { hat = st()->helmet; st()->helmet = nullptr; rose = newItem(MASK_MOUTH_ROSE, EXCELLENT, 0, 1, 0, true, nullptr); st()->mask = rose; near_(0.0); }); wait(20); shot("dents_rose");
			once([=]() { near_(0.8); }); wait(6); shot("dents_rose_cote");
			once([=]() { st()->mask = card; near_(0.0); }); wait(20); shot("dents_pres"); once([=]() { near_(0.8); }); wait(6); shot("dents_pres_cote");
			once([]() { st()->helmet = hat; });
		}
		outside(false);
		// de vrais coups : sept a la suite, a chaque fois sur le meme ennemi
		once([]() {
			Entity* e = spawn(GOBLIN, (long)(me()->x + 14 * cos(me()->yaw)), (long)(me()->y + 14 * sin(me()->yaw))); foe = e ? e->getUID() : 0; check(e != nullptr, "une cible"); if ( !e ) { return; }
			e->setEffect(EFF_PARALYZED, true, 5000, false); Stat* s = e->getStats(); for ( Item** one : { &s->helmet, &s->breastplate, &s->gloves, &s->shoes, &s->shield, &s->cloak, &s->ring, &s->amulet, &s->mask } ) { *one = nullptr; } s->CON = 0; s->MAXHP = s->HP = 30000;
			const int most = st()->MAXMP, life = st()->MAXHP; std::string seen; bool good = true; int extra = 0, healed = 0;
			for ( int i = 1; i <= 21; ++i )
			{
				++ticks; st()->MP = 0; st()->HP = 1; const double bonus = ModClasses::hitBonus(e, me(), DAMAGE_TABLE_SWORD, nullptr, SPELL_NONE);
				const bool seventh = i % 7 == 0; good = good && fabs(bonus - (seventh ? 0.07 : 0.0)) < 1e-6 && st()->MP == (seventh ? std::max(1, (int)std::lround(most * 0.07)) : 0) && st()->HP == 1 + (seventh ? std::max(1, (int)std::lround(life * 0.07)) : 0) && ModClasses::testSevens(0) == i % 7;
				if ( seventh ) { extra = st()->MP; healed = st()->HP - 1; }
			}
			st()->HP = life; check(good, "un coup sur sept : +7 % de degats, 7 % de la vie et du mana", f("%d PV sur %d, %d PM sur %d", healed, life, extra, most));
			ModClasses::hitBonus(e, me(), DAMAGE_TABLE_SWORD, nullptr, SPELL_NONE); const int one = ModClasses::testSevens(0); ModClasses::hitBonus(e, me(), DAMAGE_TABLE_SWORD, nullptr, SPELL_NONE);
			check(ModClasses::testSevens(0) == one, "un meme coup ne compte qu'une fois par ennemi");
			card->beatitude = -1; bool never = true; for ( int i = 0; i < 20; ++i ) { ++ticks; never = never && ModClasses::hitBonus(e, me(), DAMAGE_TABLE_SWORD, nullptr, SPELL_NONE) == 0.0; } check(never, "maudite, jamais de septieme coup"); card->beatitude = 0;
			// de vrais coups de melee : les septiemes, a cote des autres
			Item* const held = st()->weapon; st()->weapon = nullptr; const int kept = st()->STR; st()->STR = 200; st()->setProficiency(PRO_UNARMED, 100);
			double lucky = 0, usual = 0; int sevenths = 0, others = 0; for ( int i = 0; i < 700; ++i ) { const bool seventh = ModClasses::testSevens(0) == 6; s->HP = 30000; ++ticks; me()->attack(1, 0, e); const int lost = 30000 - s->HP; if ( lost <= 0 ) { continue; } if ( seventh ) { lucky += lost; ++sevenths; } else { usual += lost; ++others; } }
			st()->STR = kept; st()->weapon = held; const double gain = lucky / std::max(1, sevenths) / (usual / std::max(1, others));
			check(sevenths > 60 && gain > 1.04 && gain < 1.10, "en melee : le septieme coup fait +7 %", f("%.1f sur %d septiemes, %.1f sur %d autres : x%.3f", lucky / std::max(1, sevenths), sevenths, usual / std::max(1, others), others, gain));
		});
		if ( duoNumber() != 2 )
		{
			once([]() { while ( ModClasses::testSevens(0) != 0 ) { ++ticks; ModClasses::hitBonus(uidToEntity(foe), me(), DAMAGE_TABLE_SWORD, nullptr, SPELL_NONE); } });
			for ( int i = 0; i < 3; ++i ) { once([]() { Input::keys[SDLK_r] = true; }); wait(3); once([]() { Input::keys[SDLK_r] = false; }); wait(12); }
			once([]() { check(ModClasses::testSevens(0) >= 2 && ModClasses::testSevens(0) <= 3, "piocher avance le compte", f("%d apres trois pioches", ModClasses::testSevens(0))); });
		}
		once([]() { while ( ModClasses::testSevens(0) != 6 ) { ++ticks; ModClasses::hitBonus(uidToEntity(foe), me(), DAMAGE_TABLE_SWORD, nullptr, SPELL_NONE); } });
		wait(12); shot("dents_sixieme");
		once([]() { ++ticks; Item* const held = st()->weapon; st()->weapon = nullptr; me()->attack(1, 0, uidToEntity(foe)); st()->weapon = held; check(ModClasses::testSevens(0) == 0, "le septieme coup remet le compte a zero"); });
		wait(10); shot("dents_septieme");
	}
