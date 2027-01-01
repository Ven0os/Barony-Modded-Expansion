# Barony Modded Expansion

Unofficial mod for [Barony](https://store.steampowered.com/app/371970/Barony/) 5.0.2 by Turning Wheel LLC.

- Classes: Sanctifier, Thanaturge, Gunslinger, Assassin, Chronomancer, Colossus, Hexeater, Gambler, Humanoid Slime
- Races: Stone Golem and Card Soldier
- Bonus dungeon: the House of Cards
- Endless mode

**To play on Steam:** get it on the [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3861593525).

**Or download it here:** [Barony-Modded-Expansion.zip](https://github.com/Ven0os/Barony-Modded-Expansion/releases/latest/download/Barony-Modded-Expansion.zip). Extract it, run `Install.bat` and choose your Barony folder. You need your own copy of Barony 5.0.2. Outside Steam (GOG, Epic) it is experimental and has no Steam lobbies.

This repository holds the source of the mod. It contains no Barony game assets; the download includes the modded game files.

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
