# Barony Modded Expansion

Unofficial mod for [Barony](https://store.steampowered.com/app/371970/Barony/) 5.0.2 by Turning Wheel LLC.

- Classes: Sanctifier, Thanaturge, Gunslinger, Assassin, Chronomancer, Colossus, Hexeater, Gambler
- Race: Stone Golem
- Bonus dungeon: the House of Cards
- Endless mode

**To play:** get it on the [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3861593525). Player instructions are in [README.txt](README.txt).

This repository holds the source of the mod. It contains no Barony game assets.

## Layout

| Path | Content |
|---|---|
| `jeu.patch` | C++ changes on top of the Barony source |
| `msvc/` | Windows build (Visual Studio Build Tools) |
| `*.py` | Generators for models, icons, sounds and images |
| `dessins/`, `illustration/`, `blender/` | Art sources |
| `tests/` | In-game test scenarios |
| `publication/` | Install scripts and Steam Workshop page |

## Building

1. Clone [TurningWheel/Barony](https://github.com/TurningWheel/Barony) and check out `be0e3aa`.
2. Apply the patch: `git apply path/to/jeu.patch`.
3. Put the Barony sources in `barony-src/` and its dependencies in `deps/`, both next to this repository folder, then run `msvc\build.cmd <game folder> <build folder>`.

The build also needs third-party headers and libraries that are not included here. The paths in `msvc/build.cmd` match one Visual Studio installation and may need changes.

## License

Barony's source code is under the BSD 2-Clause license (see [LICENSE.Barony.txt](LICENSE.Barony.txt)). Barony and its assets belong to Turning Wheel LLC.
