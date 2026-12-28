// dirent minimal pour Visual Studio : ce que Barony utilise (opendir, readdir, closedir, d_name)
#pragma once
#include <WinSock2.h>
#include <windows.h>
#include <string>
struct dirent { char d_name[MAX_PATH]; };
struct DIR { HANDLE h; WIN32_FIND_DATAA data; bool first; dirent ent; };
inline DIR* opendir(const char* path)
{
	DIR* d = new DIR;
	d->h = FindFirstFileA((std::string(path) + "\\*").c_str(), &d->data);
	if ( d->h == INVALID_HANDLE_VALUE ) { delete d; return nullptr; }
	d->first = true;
	return d;
}
inline dirent* readdir(DIR* d)
{
	if ( !d->first && !FindNextFileA(d->h, &d->data) ) { return nullptr; }
	d->first = false;
	lstrcpynA(d->ent.d_name, d->data.cFileName, MAX_PATH);
	return &d->ent;
}
inline int closedir(DIR* d) { FindClose(d->h); delete d; return 0; }
