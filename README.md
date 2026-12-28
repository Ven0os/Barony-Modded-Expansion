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

## License

Barony's source code is under the BSD 2-Clause license (see [LICENSE.Barony.txt](LICENSE.Barony.txt)). Barony and its assets belong to Turning Wheel LLC.
