// Remplace la bibliotheque nativefiledialog : seul le choix d'un dossier est utilise (envoi de mod)
#pragma once
typedef char nfdchar_t;
typedef enum { NFD_ERROR, NFD_OKAY, NFD_CANCEL } nfdresult_t;
nfdresult_t NFD_PickFolder(const nfdchar_t*, nfdchar_t** out);
const char* NFD_GetError();
