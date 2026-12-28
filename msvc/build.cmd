@echo off
rem usage : build.cmd <dossier du jeu> <dossier de compilation> [nosteam]
call "C:\Program Files (x86)\Microsoft Visual Studio\18\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
set "CM=C:\Program Files (x86)\Microsoft Visual Studio\18\BuildTools\Common7\IDE\CommonExtensions\Microsoft\CMake"
set "PATH=%CM%\Ninja;%CM%\CMake\bin;%PATH%"
if not exist "%~2\imports" mkdir "%~2\imports"
for %%D in (SDL2 SDL2_image SDL2_net SDL2_ttf fmod libpng16 physfs glew32) do (
  if not exist "%~2\imports\%%D.lib" (
    echo LIBRARY %%D.dll> "%~2\imports\%%D.def"
    echo EXPORTS>> "%~2\imports\%%D.def"
    for /f "skip=19 tokens=4" %%F in ('dumpbin /exports "%~1\%%D.dll"') do echo %%F>> "%~2\imports\%%D.def"
    lib /nologo /machine:x64 "/def:%~2\imports\%%D.def" "/out:%~2\imports\%%D.lib" >nul
  )
)
set "OPT="
if "%~3"=="nosteam" set "OPT=-DNOSTEAM:BOOL=ON"
cmake -S "%~dp0." -B "%~2" -G Ninja -DCMAKE_BUILD_TYPE=Release %OPT% >"%~2\configure.log" 2>&1 || (type "%~2\configure.log" & exit /b 1)
cmake --build "%~2" -- -j 6 -k 0 >"%~2\build.log" 2>&1
echo code %errorlevel%
