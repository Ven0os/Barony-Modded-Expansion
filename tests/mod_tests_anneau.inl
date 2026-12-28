	// Ring of Wealth, un Warrior : le butin, la Force, ni armure ni [Push], la resistance qui suit l'or, l'infobulle, l'objet au sol
	void scenarioAnneau()
	{
		static Item* ring = nullptr;
		clearFloor();
		once([]() {
			corridor(7); keepAlive();
			BaronyRNG draw; Uint32 seed = 4242; draw.seedBytes(&seed, sizeof(seed)); int ours = 0; const int many = 20000; bool clean = true;
			for ( int i = 0; i < many; ++i )
			{
				Item* one = newItem(itemLevelCurve(RING, 0, 25, draw), WORN, 0, 1, draw.rand(), false, nullptr); const ItemType was = one->type; const Uint32 look = one->appearance;
				itemLevelCurvePostProcess(nullptr, one, draw, 25);
				if ( ModClasses::isWealthRing(one) ) { ++ours; } else { clean = clean && one->type == was && one->appearance == look; }
				free(one);
			}
			check(ours > many * 0.08 && ours < many * 0.12 && clean, "butin : un anneau sur dix, les autres ne changent pas", f("%d sur %d", ours, many));
			int others = 0; for ( int i = 0; i < 3000; ++i ) { Item* one = newItem(itemLevelCurve(AMULET, 0, 25, draw), WORN, 0, 1, draw.rand(), false, nullptr); itemLevelCurvePostProcess(nullptr, one, draw, 25); others += ModClasses::isWealthRing(one); free(one); } check(others == 0, "jamais a la place d'autre chose qu'un anneau");
			Item* made = newItem(RING_STRENGTH, EXCELLENT, 0, 1, ModClasses::testRelic(RING_STRENGTH), false, nullptr);
			itemPickup(0, made); free(made);
			for ( int k = 0; Item* x = find(RING_STRENGTH, k); ++k ) { if ( ModClasses::isWealthRing(x) ) { ring = x; } }
			check(ring != nullptr, "l'anneau se ramasse"); if ( !ring ) { return; }
			ring->identified = true;
			std::string seen; bool good = true; st()->ring = nullptr; const int str = statGetSTR(st(), me()), ac = AC(st());
			for ( int bless : { -1, 0, 1, 2, 3 } ) { ring->beatitude = bless; st()->ring = ring; const int s = statGetSTR(st(), me()) - str, a = AC(st()) - ac; seen += f("%+d : Force %+d, armure %+d ; ", bless, s, a); good = good && a == 0 && (bless < 0 ? s < 0 : s >= 1) && (bless != 0 || s == 1); }
			check(good, "+1 Force, jamais d'armure, meme beni", seen);
			seen = ""; const auto lost = [](int gold) { st()->GOLD = gold; int sum = 0; for ( int i = 0; i < 20; ++i ) { sum -= ModClasses::onPlayerDamaged(me(), st(), -1000); } return sum / 20; };
			ring->beatitude = 0; const int none = lost(999), three = lost(1000), ten = lost(10000), hundred = lost(100000), all = lost(2000000);
			ring->beatitude = -1; const int cursed_ = lost(100000); ring->beatitude = 0;
			const int job = client_classes[0]; client_classes[0] = CLASS_FUSILIER; const int both = lost(100000); st()->ring = nullptr; const int rifle = lost(100000); client_classes[0] = job; const int bare = lost(100000);
			check(none == 1000 && three == 997 && ten == 970 && hundred == 700 && all == 0 && cursed_ == 1000 && bare == 1000, "0,3 % tous les 1000 d'or, sans plafond, rien si maudit ou sans anneau", f("999 : %d, 1000 : %d, 10000 : %d, 100000 : %d, 2000000 : %d, maudit %d, sans %d", none, three, ten, hundred, all, cursed_, bare));
			check(rifle == 700 && both == 400, "Gunslinger : le fusil et l'anneau s'ajoutent", f("%d puis %d", rifle, both));
			ring->identified = false; st()->GOLD = 0;
			players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM);
		});
		wait(30);
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = false; });
		hoverBag(RING_STRENGTH, "anneau_or_inconnu");
		once([]() { ring->identified = true; }); hoverBag(RING_STRENGTH, "anneau_or_0");
		once([]() { st()->GOLD = 11400; }); hoverBag(RING_STRENGTH, "anneau_or_riche");
		once([]() { ring->beatitude = 2; players[0]->inventoryUI.itemTooltipDisplay.expanded = true; }); hoverBag(RING_STRENGTH, "anneau_or_details");
		once([]() { ring->beatitude = -1; }); hoverBag(RING_STRENGTH, "anneau_or_maudit");
		once([]() { ring->beatitude = 0; players[0]->inventoryUI.itemTooltipDisplay.expanded = false; useItem(ring, 0); }); wait(40);
		once([]() { check(st()->ring && ModClasses::isWealthRing(st()->ring), "il se porte au doigt"); });
		shot("anneau_or_porte");
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		once([]() { Item lying = *st()->ring; dropItemMonster(&lying, me(), st()); });
		wait(5);
		once([]() { Entity* found = nullptr; for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->behavior == &actItem && e->skill[10] == RING_STRENGTH ) { found = e; } }
			check(found != nullptr, "il tombe au sol"); if ( found ) { found->x = me()->x + 9 * cos(me()->yaw); found->y = me()->y + 9 * sin(me()->yaw); found->vel_x = found->vel_y = 0; me()->pitch = 0.5; } });
		wait(40); shot("anneau_or_sol");
	}
