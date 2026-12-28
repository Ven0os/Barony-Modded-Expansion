#pragma once
#include "fmod.hpp"
#include <stdio.h>
// Texte court : le code numerique suffit pour le journal.
static inline const char* FMOD_ErrorString(FMOD_RESULT r)
{
	static thread_local char buf[32];
	::sprintf(buf, "FMOD_RESULT %d", (int)r);
	return buf;
}
