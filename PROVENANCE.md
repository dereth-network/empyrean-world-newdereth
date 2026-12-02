# Provenance

| Source | What it gives | Terms |
|---|---|---|
| AC1's and AC2's own files, the player's or server owner's installs | The land, through `dereth-art newdereth-world` | Never carried here |
| [ACE-World-Database](https://github.com/ACEmulator/ACE-World-16PY-Patches) v0.9.296, the end of retail | `base/library`: the AC1 classes, spells and treasure tables the world copies, each pack row naming its source | GNU AGPL 3.0; see NOTICE |
| [ACE](https://github.com/ACEmulator/ACE)'s world schema, `Database/Base/WorldBase.sql` at `47edade3bd3f6044b676d4eb877c4965c7eda62b` | The tables and fields the rows are written in | GNU AGPL 3.0; see NOTICE |
| [yalain-world](https://github.com/dereth-network/yalain-world) v0.41.0 (`d82f02e8`) | Where Emergence's people and camps stand, interpreted for this era | CC0 1.0 |
| [ACE-World-Database](https://github.com/ACEmulator/ACE-World-16PY-Patches) v0.9.296, the end of retail | In `patches/2026-12-emergence/packs/tier-*`: the classes its loot, chests and stores name, the summoning essences and pets, and the creatures and vendors it adapts, each row naming its source (or, renumbered into this world's classes, saying so in its note) | GNU AGPL 3.0; see NOTICE |
| [yalain-world](https://github.com/dereth-network/yalain-world) v0.45.0 (`8be72cd8`) | Where the levels 1 to 275 tier's life stones, portals, people, camps and quests stand, interpreted for this era | CC0 1.0 |
| This repository's own rows | Everything authored here, the name tables among them | See LICENSE |

`base/library` is ACE-World-Database's data, modified: converted to rows and cut to what `base/library.txt`
reaches. `empyrean-world-db rows` at dereth `ee106b5d154e8c1028d37098e4c68ef9d92df4b7` wrote it from the
world pack `empyrean-import fetch --version v0.9.296 --pack` builds from that release's SQL (pack SHA-256
`40fdb0e2dcbdcea1a1cf674787e19a95d082b7f45c65b2f33724cd187d79eaa6`), with the arguments `base/library.txt`
names; its `pack.toml` was then given its name, license and authors. The same commit and pack write the
same files.

Any row taken from another world database names its source and keeps that source's notice.
