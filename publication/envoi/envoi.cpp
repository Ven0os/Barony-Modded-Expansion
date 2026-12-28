// Met a jour l'objet du Workshop sans ouvrir le jeu : Steam doit tourner, avec le compte du proprietaire connecte.
// envoi voir <objet>                          : affiche ce qui est en ligne
// envoi langue <objet> <page> <langue>       : meme titre et description anglaise pour une autre langue de la page
// envoi publier <objet> <dossier> <page> <note> : contenu, vignette, titre, description anglaise et galerie
#include "steam/steam_api.h"
#include <windows.h>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
namespace fs = std::filesystem;
static const AppId_t APP = 371970;

template <class T> static bool waitFor(SteamAPICall_t call, T& out, int seconds, UGCUpdateHandle_t progress = 0)
{
	for ( int i = 0; i < seconds * 10; ++i )
	{
		SteamAPI_RunCallbacks();
		bool failed = false;
		if ( SteamUtils()->IsAPICallCompleted(call, &failed) ) { return SteamUtils()->GetAPICallResult(call, &out, sizeof(out), T::k_iCallback, &failed) && !failed; }
		if ( progress && i % 20 == 0 ) { uint64 a = 0, b = 0; const int s = SteamUGC()->GetItemUpdateProgress(progress, &a, &b); printf("  etape %d : %llu / %llu\n", s, a, b); fflush(stdout); }
		Sleep(100);
	}
	return false;
}

static std::string read(const fs::path& p) { std::ifstream f(p, std::ios::binary); std::stringstream s; s << f.rdbuf(); std::string t = s.str(); t.erase(std::remove(t.begin(), t.end(), '\r'), t.end()); while ( !t.empty() && t.back() == '\n' ) { t.pop_back(); } return t; }

static bool look(PublishedFileId_t id, SteamUGCDetails_t& d, std::vector<std::string>& pictures, bool print)
{
	UGCQueryHandle_t q = SteamUGC()->CreateQueryUGCDetailsRequest(&id, 1);
	SteamUGC()->SetReturnLongDescription(q, true); SteamUGC()->SetReturnAdditionalPreviews(q, true); SteamUGC()->SetReturnChildren(q, true); SteamUGC()->SetLanguage(q, "english"); SteamUGC()->SetAllowCachedResponse(q, 0);
	SteamUGCQueryCompleted_t r{};
	if ( !waitFor(SteamUGC()->SendQueryUGCRequest(q), r, 60) || r.m_eResult != k_EResultOK || !SteamUGC()->GetQueryUGCResult(q, 0, &d) || d.m_eResult != k_EResultOK ) { printf("lecture impossible (%d)\n", (int)r.m_eResult); return false; }
	const uint32 n = SteamUGC()->GetQueryUGCNumAdditionalPreviews(q, 0);
	for ( uint32 i = 0; i < n; ++i )
	{
		char url[1024] = "", name[512] = ""; EItemPreviewType type{};
		SteamUGC()->GetQueryUGCAdditionalPreview(q, 0, i, url, sizeof(url), name, sizeof(name), &type);
		pictures.push_back(std::string(name) + " (type " + std::to_string((int)type) + ")");
	}
	if ( print )
	{
		printf("titre : %s\nproprietaire du compte connecte : %s\nvisibilite : %d (0 = public)\nmis a jour : %u\ntaille : %d octets, vignette %d octets\netiquettes : %s\ndescription : %d caracteres\n%s\nobjets requis : %u\ngalerie : %u images\n",
			d.m_rgchTitle, d.m_ulSteamIDOwner == SteamUser()->GetSteamID().ConvertToUint64() ? "oui" : "NON", (int)d.m_eVisibility, d.m_rtimeUpdated, d.m_nFileSize, d.m_nPreviewFileSize, d.m_rgchTags, (int)strlen(d.m_rgchDescription), d.m_rgchDescription, d.m_unNumChildren, n);
		for ( auto& p : pictures ) { printf("  - %s\n", p.c_str()); }
	}
	SteamUGC()->ReleaseQueryUGCRequest(q);
	return true;
}

int main(int argc, char** argv)
{
	if ( argc < 3 ) { return 2; }
	SetEnvironmentVariableA("SteamAppId", "371970"); SetEnvironmentVariableA("SteamGameId", "371970");
	SteamErrMsg err{};
	if ( SteamAPI_InitEx(&err) != k_ESteamAPIInitResult_OK ) { printf("Steam indisponible : %s\n", err); return 3; }
	const PublishedFileId_t id = strtoull(argv[2], nullptr, 10);
	SteamUGCDetails_t d{}; std::vector<std::string> pictures;
	int code = 0;
	if ( !look(id, d, pictures, true) ) { code = 4; }
	else if ( !strcmp(argv[1], "publier") && argc >= 6 )
	{
		if ( d.m_ulSteamIDOwner != SteamUser()->GetSteamID().ConvertToUint64() ) { printf("ce compte n'est pas le proprietaire\n"); SteamAPI_Shutdown(); return 5; }
		const fs::path content = fs::absolute(argv[3]), page = fs::absolute(argv[4]);
		const std::string title = read(page / "titre.txt"), text = read(page / "description_EN.txt");
		std::vector<fs::path> shots; for ( auto& f : fs::directory_iterator(page / "images") ) { shots.push_back(f.path()); }
		std::sort(shots.begin(), shots.end());
		bool ok = !title.empty() && title.size() < k_cchPublishedDocumentTitleMax && !text.empty() && text.size() < k_cchPublishedDocumentDescriptionMax;
		for ( auto& s : shots ) { ok = ok && fs::file_size(s) < 1000000; }
		ok = ok && fs::file_size(page / "vignette.png") < 1000000;
		if ( !ok ) { printf("titre, description ou image hors limites (description %d sur %d)\n", (int)text.size(), (int)k_cchPublishedDocumentDescriptionMax); SteamAPI_Shutdown(); return 6; }
		UGCUpdateHandle_t u = SteamUGC()->StartItemUpdate(APP, id);
		ok = SteamUGC()->SetItemTitle(u, title.c_str()) && SteamUGC()->SetItemDescription(u, text.c_str())
			&& SteamUGC()->SetItemContent(u, content.string().c_str()) && SteamUGC()->SetItemPreview(u, (page / "vignette.png").string().c_str());
		// galerie : les anciennes images sont remplacees une a une, le surplus est retire ou ajoute
		for ( size_t i = 0; ok && i < shots.size(); ++i ) { ok = i < pictures.size() ? SteamUGC()->UpdateItemPreviewFile(u, (uint32)i, shots[i].string().c_str()) : SteamUGC()->AddItemPreviewFile(u, shots[i].string().c_str(), k_EItemPreviewType_Image); }
		for ( size_t i = pictures.size(); ok && i > shots.size(); --i ) { ok = SteamUGC()->RemoveItemPreview(u, (uint32)i - 1); }
		if ( !ok ) { printf("Steam refuse un des champs, rien n'est envoye\n"); SteamAPI_Shutdown(); return 7; }
		SubmitItemUpdateResult_t r{};
		const bool done = waitFor(SteamUGC()->SubmitItemUpdate(u, read(argv[5]).c_str()), r, 900, u);
		printf("envoi : %s, resultat %d, accord du Workshop a accepter : %d\n", done && r.m_eResult == k_EResultOK ? "REUSSI" : "ECHEC", (int)r.m_eResult, (int)r.m_bUserNeedsToAcceptWorkshopLegalAgreement);
		code = done && r.m_eResult == k_EResultOK ? 0 : 8;
		if ( !code ) { Sleep(3000); pictures.clear(); look(id, d, pictures, true); }
	}
	else if ( !strcmp(argv[1], "creer") && argc >= 6 ) // nouvel objet public qui demande l'objet argv[2]
	{
		const fs::path content = fs::absolute(argv[3]), page = fs::absolute(argv[4]);
		const std::string title = read(page / "titre.txt"), text = read(page / "description_EN.txt");
		std::vector<fs::path> shots; for ( auto& f : fs::directory_iterator(page / "images") ) { shots.push_back(f.path()); }
		std::sort(shots.begin(), shots.end());
		bool ok = !title.empty() && title.size() < k_cchPublishedDocumentTitleMax && !text.empty() && text.size() < k_cchPublishedDocumentDescriptionMax && fs::file_size(page / "vignette.png") < 1000000 && fs::exists(content / "mod.json");
		for ( auto& s : shots ) { ok = ok && fs::file_size(s) < 1000000; }
		if ( !ok ) { printf("champs hors limites, rien n'est cree\n"); SteamAPI_Shutdown(); return 6; }
		CreateItemResult_t c{};
		if ( !waitFor(SteamUGC()->CreateItem(APP, k_EWorkshopFileTypeCommunity), c, 60) || c.m_eResult != k_EResultOK ) { printf("creation refusee (%d)\n", (int)c.m_eResult); SteamAPI_Shutdown(); return 9; }
		printf("OBJET CREE : %llu, accord a accepter : %d\n", c.m_nPublishedFileId, (int)c.m_bUserNeedsToAcceptWorkshopLegalAgreement); fflush(stdout);
		UGCUpdateHandle_t u = SteamUGC()->StartItemUpdate(APP, c.m_nPublishedFileId);
		const char* tags[] = { "gameplay", "Models", "misc", "v5.0.2" }; SteamParamStringArray_t list{ tags, 4 };
		ok = SteamUGC()->SetItemTitle(u, title.c_str()) && SteamUGC()->SetItemDescription(u, text.c_str()) && SteamUGC()->SetItemTags(u, &list)
			&& SteamUGC()->SetItemContent(u, content.string().c_str()) && SteamUGC()->SetItemPreview(u, (page / "vignette.png").string().c_str())
			&& SteamUGC()->SetItemVisibility(u, k_ERemoteStoragePublishedFileVisibilityPublic);
		for ( auto& s : shots ) { ok = ok && SteamUGC()->AddItemPreviewFile(u, s.string().c_str(), k_EItemPreviewType_Image); }
		if ( !ok ) { printf("Steam refuse un des champs, objet vide\n"); SteamAPI_Shutdown(); return 7; }
		SubmitItemUpdateResult_t r{};
		const bool done = waitFor(SteamUGC()->SubmitItemUpdate(u, read(argv[5]).c_str()), r, 300, u) && r.m_eResult == k_EResultOK;
		printf("envoi : %s, resultat %d\n", done ? "REUSSI" : "ECHEC", (int)r.m_eResult); code = done ? 0 : 8;
		AddUGCDependencyResult_t a{};
		const bool linked = waitFor(SteamUGC()->AddDependency(c.m_nPublishedFileId, id), a, 60) && a.m_eResult == k_EResultOK;
		printf("objet requis : %s (%d)\n", linked ? "AJOUTE" : "ECHEC", (int)a.m_eResult);
		Sleep(3000); pictures.clear(); look(c.m_nPublishedFileId, d, pictures, true);
	}
	else if ( !strcmp(argv[1], "langue") && argc >= 5 ) // seulement titre et description d'une langue de la page
	{
		if ( d.m_ulSteamIDOwner != SteamUser()->GetSteamID().ConvertToUint64() ) { printf("ce compte n'est pas le proprietaire\n"); SteamAPI_Shutdown(); return 5; }
		const fs::path page = fs::absolute(argv[3]);
		const std::string title = read(page / "titre.txt"), text = read(page / "description_EN.txt");
		UGCUpdateHandle_t u = SteamUGC()->StartItemUpdate(APP, id);
		if ( title.empty() || text.empty() || !SteamUGC()->SetItemUpdateLanguage(u, argv[4]) || !SteamUGC()->SetItemTitle(u, title.c_str()) || !SteamUGC()->SetItemDescription(u, text.c_str()) ) { printf("champs refuses\n"); SteamAPI_Shutdown(); return 7; }
		SubmitItemUpdateResult_t r{};
		const bool done = waitFor(SteamUGC()->SubmitItemUpdate(u, nullptr), r, 120, u);
		printf("langue %s : %s, resultat %d\n", argv[4], done && r.m_eResult == k_EResultOK ? "REUSSI" : "ECHEC", (int)r.m_eResult);
		code = done && r.m_eResult == k_EResultOK ? 0 : 8;
	}
	SteamAPI_Shutdown();
	return code;
}
