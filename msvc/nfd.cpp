#include <windows.h>
#include <shlobj.h>
#include <cstdlib>
#include <cstring>
#include "compat/nfd.h"
nfdresult_t NFD_PickFolder(const nfdchar_t*, nfdchar_t** out)
{
	BROWSEINFOA bi = {};
	bi.lpszTitle = "Choose the mod folder";
	bi.ulFlags = BIF_RETURNONLYFSDIRS | BIF_NEWDIALOGSTYLE;
	PIDLIST_ABSOLUTE id = SHBrowseForFolderA(&bi);
	if ( !id ) { return NFD_CANCEL; }
	char path[MAX_PATH] = "";
	const BOOL ok = SHGetPathFromIDListA(id, path);
	CoTaskMemFree(id);
	if ( !ok ) { return NFD_ERROR; }
	*out = _strdup(path);
	return NFD_OKAY;
}
const char* NFD_GetError() { return "folder selection failed"; }
