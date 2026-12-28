// Isole l'executable de test du reste du PC : aucune fenetre, aucun son, aucune manette, priorite la plus basse,
// et reseau limite a cette machine. Rien de ce fichier n'est dans la version normale du jeu.
// Les fonctions __wrap_ remplacent celles de SDL et FMOD a l'edition de liens (-Wl,--wrap).
#include <winsock2.h>
#include <windows.h>
#include "SDL.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>

typedef int FMOD_RESULT;
extern "C" FMOD_RESULT __stdcall FMOD_System_SetOutput(void* system, int output);
extern "C" FMOD_RESULT __stdcall FMOD_System_GetOutput(void* system, int* output);
extern "C" FMOD_RESULT __stdcall FMOD_System_SetSoftwareFormat(void* system, int rate, int speakers, int raw);
extern "C" FMOD_RESULT __stdcall FMOD_System_SetDSPBufferSize(void* system, unsigned int length, int count);
extern "C" FMOD_RESULT __stdcall __real_FMOD_System_Update(void* system);

std::string isolationReport;
std::string pendingShot; // capture demandee par le test, prise juste avant l'affichage de l'image
void takePendingShot();

// film : le jeu avance d'un tic exactement par image, quelle que soit la vitesse du PC, et chaque image part vers ffmpeg
static HANDLE filmPipe = nullptr, filmProcess = nullptr;
// son des films : FMOD melange un bloc de 20 ms par image et l'ecrit dans son.wav ; rien ne va vers les haut-parleurs
static void* soundSystem = nullptr; static long soundBlocks = 0, filmFrom = 0; static std::string filmName;
static Uint32 clockShift = 0, clockAt = 0; static Uint64 counterShift = 0, counterAt = 0;
extern "C" { Uint32 __real_SDL_GetTicks(void); Uint64 __real_SDL_GetPerformanceCounter(void);
	Uint32 __wrap_SDL_GetTicks(void) { return filmPipe ? clockAt : __real_SDL_GetTicks() + clockShift; }
	Uint64 __wrap_SDL_GetPerformanceCounter(void) { return filmPipe ? counterAt : __real_SDL_GetPerformanceCounter() + counterShift; } }
void startFilm(const std::string& file, int w, int h)
{
	SECURITY_ATTRIBUTES sa = { sizeof(sa), nullptr, TRUE }; HANDLE in, out;
	if ( filmPipe || !getenv("MODTEST_FFMPEG") || !CreatePipe(&in, &out, &sa, 1 << 24) ) { return; }
	SetHandleInformation(out, HANDLE_FLAG_INHERIT, 0);
	char cmd[1024]; snprintf(cmd, sizeof(cmd), "\"%s\" -v error -y -f rawvideo -pix_fmt rgb24 -s %dx%d -r 50 -i - -vf vflip -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p \"%s\"", getenv("MODTEST_FFMPEG"), w, h, file.c_str());
	STARTUPINFOA si = { sizeof(si) }; si.dwFlags = STARTF_USESTDHANDLES; si.hStdInput = in; HANDLE log = CreateFileA((file + ".log").c_str(), GENERIC_WRITE, FILE_SHARE_READ, &sa, CREATE_ALWAYS, 0, nullptr); si.hStdOutput = si.hStdError = log; PROCESS_INFORMATION pi;
	const BOOL ok = CreateProcessA(nullptr, cmd, nullptr, nullptr, TRUE, CREATE_NO_WINDOW | IDLE_PRIORITY_CLASS, nullptr, nullptr, &si, &pi);
	CloseHandle(in); CloseHandle(log);
	if ( !ok ) { CloseHandle(out); return; }
	CloseHandle(pi.hThread); filmProcess = pi.hProcess;
	const Uint32 t = SDL_GetTicks(); const Uint64 c = SDL_GetPerformanceCounter(); clockAt = t; counterAt = c; filmPipe = out; filmFrom = soundBlocks; filmName = file;
}
void stopFilm()
{
	if ( !filmPipe ) { return; }
	CloseHandle(filmPipe); filmPipe = nullptr;
	if ( soundSystem ) { if ( FILE* list = fopen("films.txt", "a") ) { fprintf(list, "%s %ld %ld\n", filmName.c_str(), filmFrom, soundBlocks); fclose(list); } } // ou trouver le son de ce film
	clockShift = clockAt - __real_SDL_GetTicks(); counterShift = counterAt - __real_SDL_GetPerformanceCounter();
	WaitForSingleObject(filmProcess, 60000); CloseHandle(filmProcess);
}
void grabFrame(std::string& pixels); // mod_tests.cpp
static void filmFrame()
{
	static std::string pixels; grabFrame(pixels);
	for ( size_t at = 0; at < pixels.size(); ) { DWORD done = 0; if ( !WriteFile(filmPipe, pixels.data() + at, (DWORD)(pixels.size() - at), &done, nullptr) ) { break; } at += done; }
	if ( soundSystem ) { ++soundBlocks; __real_FMOD_System_Update(soundSystem); }
	clockAt += 20; counterAt += SDL_GetPerformanceFrequency() / 50 + 1;
}

// memoire du jeu toutes les 300 images : tas du programme (jeu et mod) a part du reste (pilote graphique, son)
static void measureMemory()
{
	static int frames = 0;
	if ( !getenv("MODTEST_MEM") || frames++ % 300 ) { return; }
	struct Summary { DWORD cb; SIZE_T allocated, committed, reserved, maxReserve; };
	typedef BOOL (WINAPI* HeapSummaryFn)(HANDLE, DWORD, Summary*);
	static HeapSummaryFn summary = (HeapSummaryFn)GetProcAddress(GetModuleHandleA("kernel32.dll"), "HeapSummary");
	HANDLE heaps[256]; const DWORD count = GetProcessHeaps(256, heaps); SIZE_T heap = 0, biggest = 0;
	for ( DWORD i = 0; summary && i < count && i < 256; ++i ) { Summary h = {}; h.cb = sizeof(h); if ( summary(heaps[i], 0, &h) ) { heap += h.allocated; if ( h.allocated > biggest ) { biggest = h.allocated; } } }
	SIZE_T priv = 0, mapped = 0; int privCount = 0, mappedCount = 0; MEMORY_BASIC_INFORMATION m;
	for ( char* at = nullptr; VirtualQuery(at, &m, sizeof(m)) == sizeof(m); at = (char*)m.BaseAddress + m.RegionSize )
	{
		if ( m.State != MEM_COMMIT ) { continue; }
		if ( m.Type == MEM_PRIVATE ) { priv += m.RegionSize; ++privCount; } else if ( m.Type == MEM_MAPPED ) { mapped += m.RegionSize; ++mappedCount; }
	}
	if ( FILE* file = fopen("memoire.txt", frames == 1 ? "w" : "a") )
	{
		fprintf(file, "%5d images %6lu ms : prive %5d Mo (%d zones), tas %5d Mo (le plus gros %d, %lu tas), projete %d Mo (%d)\n", frames - 1, GetTickCount(), (int)(priv >> 20), privCount, (int)(heap >> 20), (int)(biggest >> 20), count, (int)(mapped >> 20), mappedCount);
		fclose(file);
	}
}

extern "C"
{
	static const Uint32 FORBIDDEN = SDL_INIT_JOYSTICK | SDL_INIT_GAMECONTROLLER | SDL_INIT_HAPTIC | SDL_INIT_SENSOR | SDL_INIT_AUDIO;
	int __real_SDL_Init(Uint32 flags);
	int __wrap_SDL_Init(Uint32 flags)
	{
		if ( flags & SDL_INIT_EVERYTHING & SDL_INIT_GAMECONTROLLER ) { isolationReport += "manette non initialisee ; "; }
		return __real_SDL_Init(flags & ~FORBIDDEN);
	}
	int __real_SDL_InitSubSystem(Uint32 flags);
	int __wrap_SDL_InitSubSystem(Uint32 flags) { return flags & ~FORBIDDEN ? __real_SDL_InitSubSystem(flags & ~FORBIDDEN) : 0; }

	SDL_GameController* __wrap_SDL_GameControllerOpen(int) { return nullptr; }
	SDL_Joystick* __wrap_SDL_JoystickOpen(int) { return nullptr; }

	SDL_Window* __real_SDL_CreateWindow(const char* title, int x, int y, int w, int h, Uint32 flags);
	SDL_Window* __wrap_SDL_CreateWindow(const char* title, int x, int y, int w, int h, Uint32 flags)
	{
		flags &= ~(SDL_WINDOW_SHOWN | SDL_WINDOW_FULLSCREEN | SDL_WINDOW_FULLSCREEN_DESKTOP | SDL_WINDOW_INPUT_GRABBED | SDL_WINDOW_MAXIMIZED | SDL_WINDOW_ALLOW_HIGHDPI);
		if ( getenv("MODTEST") && !strncmp(getenv("MODTEST"), "tease", 5) ) { flags |= SDL_WINDOW_BORDERLESS; } // sans barre de titre : 1080 lignes entieres
		SDL_Window* window = __real_SDL_CreateWindow(title, x, y, w, h, flags | SDL_WINDOW_HIDDEN);
		isolationReport += window && !(SDL_GetWindowFlags(window) & SDL_WINDOW_SHOWN) ? "fenetre cachee ; " : "FENETRE VISIBLE ; ";
		return window;
	}
	void __wrap_SDL_ShowWindow(SDL_Window*) {}
	void __wrap_SDL_RaiseWindow(SDL_Window*) {}
	int __wrap_SDL_SetWindowFullscreen(SDL_Window*, Uint32) { return 0; }
	int __wrap_SDL_SetRelativeMouseMode(SDL_bool) { return 0; }
	void __wrap_SDL_WarpMouseInWindow(SDL_Window*, int, int) {}
	int __wrap_SDL_ShowCursor(int) { return SDL_DISABLE; }
	int __wrap_SDL_GL_SetSwapInterval(int) { return 0; }
	int __wrap_SDL_ShowSimpleMessageBox(Uint32, const char* title, const char* message, SDL_Window*)
	{
		if ( FILE* file = fopen("message.txt", "a") ) { fprintf(file, "%s : %s\n", title, message); fclose(file); }
		return 0;
	}
	void __real_SDL_GL_SwapWindow(SDL_Window* window);
	void __wrap_SDL_GL_SwapWindow(SDL_Window* window)
	{
		if ( !pendingShot.empty() ) { takePendingShot(); pendingShot.clear(); }
		if ( filmPipe ) { filmFrame(); }
		// fenetre cachee : presenter l'image fait grossir sans fin la file du pilote graphique (200 Mo par seconde) ; on attend juste la fin du dessin
		static void (__stdcall* finish)() = (void (__stdcall*)())SDL_GL_GetProcAddress("glFinish");
		if ( finish ) { finish(); } else { __real_SDL_GL_SwapWindow(window); }
		measureMemory();
	}

	FMOD_RESULT __stdcall __real_FMOD_System_Init(void* system, int channels, unsigned flags, void* extra);
	FMOD_RESULT __stdcall __wrap_FMOD_System_Update(void* system)
	{
		if ( system == soundSystem && filmPipe ) { return 0; } // pendant un film, c'est filmFrame qui avance le son
		if ( system == soundSystem ) // hors film, un bloc toutes les 20 ms au plus : sinon le chargement remplit des centaines de Mo
		{
			static Uint32 last = 0; const Uint32 now = __real_SDL_GetTicks();
			if ( now - last < 20 ) { return 0; }
			last = now; ++soundBlocks;
		}
		return __real_FMOD_System_Update(system);
	}
	FMOD_RESULT __stdcall __wrap_FMOD_System_Init(void* system, int channels, unsigned flags, void* extra)
	{
		if ( getenv("MODTEST") && !strncmp(getenv("MODTEST"), "galerie", 7) )
		{
			int type = -1;
			remove("films.txt");
			if ( FMOD_System_SetOutput(system, 5 /* FMOD_OUTPUTTYPE_WAVWRITER_NRT */) == 0 && FMOD_System_SetSoftwareFormat(system, 48000, 3 /* stereo */, 0) == 0
				&& FMOD_System_SetDSPBufferSize(system, 960, 4) == 0 && FMOD_System_GetOutput(system, &type) == 0 && type == 5 )
			{
				const FMOD_RESULT done = __real_FMOD_System_Init(system, channels, flags, (void*)"son.wav");
				isolationReport += done == 0 ? "son ecrit dans son.wav ; " : "son indisponible ; ";
				if ( done == 0 ) { soundSystem = system; }
				return done;
			}
		}
		const FMOD_RESULT silent = FMOD_System_SetOutput(system, 2 /* FMOD_OUTPUTTYPE_NOSOUND */);
		isolationReport += silent == 0 ? "sortie audio nulle ; " : "SORTIE AUDIO ACTIVE ; ";
		return silent == 0 ? __real_FMOD_System_Init(system, channels, flags, extra) : silent; // sans silence garanti, pas de son du tout
	}
}

// le jeu ecoute normalement sur toutes les cartes reseau : ici, seulement sur la machine elle-meme
static int __stdcall loopbackBind(SOCKET socket, const sockaddr* address, int length)
{
	sockaddr_in local;
	if ( address && address->sa_family == AF_INET && length >= (int)sizeof(local) )
	{
		memcpy(&local, address, sizeof(local));
		const char* mode = getenv("MODTEST"); while ( mode && *mode && (*mode < '0' || *mode > '9') ) { ++mode; }
		local.sin_addr.s_addr = htonl(INADDR_LOOPBACK + (mode ? atoi(mode) % 100 : 0)); // hote2 et client2 sur 127.0.0.3 : plusieurs parties a la fois
		return bind(socket, (sockaddr*)&local, sizeof(local));
	}
	return bind(socket, address, length);
}

static bool redirectBind(const char* moduleName)
{
	unsigned char* base = (unsigned char*)GetModuleHandleA(moduleName);
	if ( !base ) { return false; }
	auto nt = (IMAGE_NT_HEADERS*)(base + ((IMAGE_DOS_HEADER*)base)->e_lfanew);
	auto import = (IMAGE_IMPORT_DESCRIPTOR*)(base + nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT].VirtualAddress);
	bool done = false;
	for ( ; import->Name; ++import )
	{
		HMODULE dll = GetModuleHandleA((const char*)base + import->Name);
		void* target = dll ? (void*)GetProcAddress(dll, "bind") : nullptr;
		if ( !target ) { continue; }
		for ( auto thunk = (IMAGE_THUNK_DATA*)(base + import->FirstThunk); thunk->u1.Function; ++thunk )
		{
			if ( (void*)thunk->u1.Function == target )
			{
				DWORD old;
				VirtualProtect(&thunk->u1.Function, sizeof(void*), PAGE_READWRITE, &old);
				thunk->u1.Function = (ULONGLONG)&loopbackBind;
				VirtualProtect(&thunk->u1.Function, sizeof(void*), old, &old);
				done = true;
			}
		}
	}
	return done;
}

static struct Isolation
{
	Isolation()
	{
		SetPriorityClass(GetCurrentProcess(), IDLE_PRIORITY_CLASS);
		SetErrorMode(SEM_FAILCRITICALERRORS | SEM_NOGPFAULTERRORBOX | SEM_NOOPENFILEERRORBOX);
		isolationReport = "priorite basse ; ";
		isolationReport += redirectBind("SDL2_net.dll") ? "reseau local a la machine ; " : "RESEAU NON ISOLE ; ";
	}
} isolation;
