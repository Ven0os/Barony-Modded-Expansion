// point d'entree Visual Studio : remplace libSDL2main (compilee pour MinGW)
#include <windows.h>
#include <cstdlib>
extern "C" void SDL_SetMainReady(void);
extern "C" int SDL_main(int argc, char** argv);
int WINAPI WinMain(HINSTANCE, HINSTANCE, LPSTR, int)
{
	SDL_SetMainReady();
	return SDL_main(__argc, __argv);
}
