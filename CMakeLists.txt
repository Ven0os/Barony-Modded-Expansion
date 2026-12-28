cmake_minimum_required(VERSION 3.16)
project(baronymod C CXX RC)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_EXTENSIONS ON)
if (NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()
get_filename_component(SRC "${CMAKE_CURRENT_SOURCE_DIR}/../barony-src" ABSOLUTE)
get_filename_component(DEPS "${CMAKE_CURRENT_SOURCE_DIR}/../deps" ABSOLUTE)
set(GAME_DIR "C:/Program Files (x86)/Steam/steamapps/common/Barony" CACHE PATH "Barony Steam")
add_subdirectory("${SRC}/src" "${CMAKE_BINARY_DIR}/src")
list(REMOVE_DUPLICATES GAME_SOURCES)
list(APPEND GAME_SOURCES "${SRC}/src/mod_classes.cpp")
# tout le jeu en objets : l'executable normal et celui de test partagent les memes
add_library(jeu OBJECT ${GAME_SOURCES})
target_include_directories(jeu BEFORE PUBLIC "${CMAKE_CURRENT_SOURCE_DIR}/compat")
target_include_directories(jeu PUBLIC "${SRC}/src" "${SRC}/src/imgui" "${DEPS}/inc" "${DEPS}/inc/SDL2")
target_compile_definitions(jeu PUBLIC BASE_DATA_DIR=\"./\" NDEBUG)
target_compile_options(jeu PUBLIC $<$<COMPILE_LANGUAGE:CXX>:-O2 -fno-strict-aliasing -fwrapv -fno-delete-null-pointer-checks -fpermissive -w>)
# aucun chemin de ce PC dans l'executable publie
set_source_files_properties("${SRC}/src/imgui/imgui_demo.cpp" TARGET_DIRECTORY jeu PROPERTIES COMPILE_OPTIONS "-fmacro-prefix-map=${SRC}=barony")
add_executable(barony WIN32 "${SRC}/barony.rc")
add_executable(barony_test WIN32 EXCLUDE_FROM_ALL "${SRC}/barony.rc" "${CMAKE_CURRENT_SOURCE_DIR}/tests/mod_tests.cpp" "${CMAKE_CURRENT_SOURCE_DIR}/tests/isolation.cpp")
# les tests tournent sans fenetre, sans son et sans manette : voir tests/isolation.cpp
foreach (F SDL_Init SDL_InitSubSystem SDL_GameControllerOpen SDL_JoystickOpen SDL_CreateWindow SDL_GetTicks SDL_GetPerformanceCounter SDL_ShowWindow SDL_RaiseWindow
  SDL_SetWindowFullscreen SDL_SetRelativeMouseMode SDL_WarpMouseInWindow SDL_ShowCursor SDL_GL_SetSwapInterval
  SDL_ShowSimpleMessageBox SDL_GL_SwapWindow FMOD_System_Init FMOD_System_Update)
target_link_options(barony_test PRIVATE "-Wl,--wrap=${F}")
endforeach()
foreach (T barony barony_test)
target_link_options(${T} PRIVATE -static -static-libgcc -static-libstdc++ -Wl,--stack,8388608)
target_link_libraries(${T} PRIVATE jeu mingw32 "${DEPS}/lib/libSDL2main.a"
  "${GAME_DIR}/SDL2.dll" "${GAME_DIR}/SDL2_image.dll" "${GAME_DIR}/SDL2_net.dll" "${GAME_DIR}/SDL2_ttf.dll"
  "${GAME_DIR}/fmod.dll" "${GAME_DIR}/libpng16.dll" "${GAME_DIR}/physfs.dll" "${GAME_DIR}/glew32.dll"
  opengl32 glu32 ws2_32 wsock32 dbghelp imm32 winpthread)
endforeach()
