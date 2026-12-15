# The patch-layer format

What `empyrean-world-db` reads: the shared pack format's lineage (dereth-pack), with Empyrean's rows for
AC1, in ACE's world tables and names. Empyrean's Dereth world (empyrean-world) uses the same format;
its FORMAT.md shows the rows in full.

## Layers

- **The base** (the packs `world.toml` lists in `packs`: here `base/library` alone) is a whole world: here,
  the land and the library of AC1 rows beneath every layer. Its first pack is the snapshot the rest fold over;
  the others set, unset and remove field by field, and a class they add takes one of the world's own ids. A
  patch never edits it; it changes the world on top of it.
- **A patch** (`patches/<yyyy-mm>-<name>/`) is a delta on the layer before it (`after` in its `patch.toml`).
  Its folder is the month it is the game of, and its name in lowercase letters, digits and hyphens.
- **The lineage** (`lineage` in `world.toml`) lists every patch, oldest first.

The world at patch N is the base with each patch up to N folded in order, field by field. Each field keeps
its own provenance and the layer that set it.

```text
world.toml                                packs = ["base/library"], lineage, [base] month, [ids] classes, [land]
world.lock                                the world builder's ids for its records and cells, generated
land/recipes.tsv, land/vaults.txt         the land's recipe ledger, and the AC2 dungeons it writes
land/start.toml                           where the land's starting area goes: world meters east and north
land/vista.toml                           the views behind character select, one picked each launch: cameras, as explore mode writes them
base/library.txt                          what base/library copies from ACE's end-of-retail world
base/<pack>/pack.toml                     a pack's header (the library's names its source)
base/library/world-db.toml                the rows' format, era and stamp
base/<pack>/<kind>/...                    its rows
patches/<yyyy-mm>-<name>/patch.toml       id, title, date, after, packs, <dat>_iteration
patches/<yyyy-mm>-<name>/NOTES.md         the patch notes, as a player reads them
patches/<yyyy-mm>-<name>/packs/<pack>/    its packs of rows, in the order patch.toml lists them
```

A pack's rows live at its root, a folder per kind. A world builder (Lyceum) may keep its own folders
beside them, `records/` (its records of the client's files), `edits/` (its edits of the land) and `art/`
(its pictures); they hold no rows, and the server's tools pass over them. No other folder may.

A pack's name is its own across the world, since the world builder names what it makes by its pack; a
patch's pack is named for the patch (`patches/2027-01-fixes/packs/fixes/`). The ids the world builder gives
its records and cells are in `world.lock`, beside `world.toml`, and are committed with them. Two branches
that both gave ids conflict there: regenerate it, never by hand (`lyceum lock world.toml --dats <client
folder>`), which keeps every id and numbers again what both gave one id, with the rows that name it.

## The land

The base is served on AC2's land, converted into a data overlay over acclient 00.00.11.6096's files. The
overlay is made from a server owner's own installs, or a player's, and is never in this repository. From source
format 2 (`format_version = 2`), `world.toml`'s `[land]` names the land by what makes it, not by its bytes
(docs/formats/51-converted-land.md in dereth has the whole of it):

| Key | What it names |
|---|---|
| `land_format` | The land format the rows need: cell ids, where the dungeons lie, collision, floors. Any Dereth whose converter makes this format builds a land the world can be served on; another is refused, saying which side to update |
| `converter`, `converter_args` | The tool, `dereth-art newdereth-world`, and its options, whose files are read from the repository's folder; every option left out is at its default |
| `recipes` | The recipe ledger: each recipe the world has had (its arguments and the bytes of the files they name), with its generation |
| `ac1_cell_sha256`, `ac1_portal_sha256`, `ac1_local_sha256`, `ac1_highres_sha256` | The SHA-256 of AC1's `client_cell_1.dat`, `client_portal.dat`, `client_local_English.dat` and `client_highres.dat`: each one SHA-256, or a list of them where players hold the file in more than one layout (the English strings: the launcher's copy and another). The land lies over them, so Lyceum opens and publishes the world only over AC1 files that match |
| `ac1_cell_records`, `ac1_portal_records`, `ac1_local_records`, `ac1_highres_records` | The records each of AC1's files holds, by their digest, the same in every layout of them: a copy whose SHA-256 is none of those pinned but whose records are these is the same file |
| `ac2_cell_sha256`, `ac2_portal_sha256`, `ac2_local_sha256`, `ac2_highres_sha256` | AC2's `cell_1.dat`, `portal.dat`, `local_English.dat` and `highres.dat` |
| `[land.authored]` | The land the world was written on, as its provenance: the converter's commit, the land's number (`land`), its content digest, iterations and files' SHA-256, and the ledger of format 1's lands (`land/generations.tsv`). Nothing checks it |

- **A land's number and name.** The converter numbers a land by its own revision (which rises with any change to
  what it makes) and the recipe's generation: `revision × 1000 + recipe`. The land's overlay names its world by
  that number and by what the land holds, `<key> land <n> <content>`: the world's key, the land's number, and the
  first sixteen hex digits of the land's content digest. The land this world was written on (`[land.authored]`)
  is `empyrean-world-newdereth land 2002 4d8f5275d7346ce5`: the key `empyrean-world-newdereth`, land 2002
  (revision 2, recipe 2), and the content `4d8f5275d7346ce5`, the start of its `content_sha256`. Two builds are
  the same land exactly when their names agree, so a land built again holding other content is another world,
  which a player who held the one before is sent. The overlay says what land it is in a record of its portal
  file.
- **A player who built the land** (the launcher builds it from their own AC2 files) joins a server on the same
  land over it, and is sent only the world's own records. One on another land is sent the server's land, or with
  the server's patching off is refused, told which side is behind.
- **Changing the recipe** (an argument, or a file it names) is a commit that changes `[land]`'s arguments or
  files and adds the recipe's line, which its author's build with `--new-land` writes. A world has at most 999.
- **What a server serves** is the land with the world's records at a layer over it, built by `lyceum publish`,
  and numbered on that host alone, past the land's own iteration: nothing goes into this repository. A server
  serving a release instead (its layer's pack over a land it built, as the launcher's hosted world does) makes
  the records the pack speaks for itself and lays them over the land the same way: the contract table, from
  the `[[contract]]` rows of the packs' `records/` (the pack carries them), the creation table listing the
  starting areas, and the AC1 dungeons the world places things in. So a released world's contracts reach its
  players with no publish.
- **The base's rows are AC1 positions on this land.** A cell a row names is a cell of the converted
  landblocks, or one of AC1's dungeon rooms the conversion keeps under them.
- **Checking a world on its land.** `empyrean-import world check --world world.toml --dats <AC1 install>
  --land <served>/overlay`, with the overlay folder `lyceum publish` writes (the land with the world's own
  records over it), checks every layer against the AC1 files with that overlay over them, so a record the
  world names that the served land lacks is an error. It also tries every place the world sends a player
  (each portal's destination, each emote's teleport) as the server puts a player there: one where a person
  can't be placed, stands buried in a floor, is slid or lifted out of something, or is in no room is an
  error (a warning when nothing places the portal), said with the nearest place a person stands; one left
  in the air is a warning. A destination is a place a person stands.

## Rows

A file holds `[[<kind>]]` rows (`[[weenie]]`, `[[placement]]`, `[[encounter]]`, `[[quest]]`, ...). Each row
sets one **item**, named from its stable key: `weenie <class>`, `spawn <guid>`, `quest <name>`, ... A
weenie's property tables (`int`, `did`, `skill`, ...) merge by key, each key a field of its own
(`int.ItemType`); every list (a create list, the emotes) is one field, replaced whole. Ids a dump numbers
freely are never written; reading numbers them by one rule, so the same rows always build the same pack.

A house players can buy is its own `[[weenie]]` (its class is its house id), its spawns `[[placement]]`
rows, and where its house portals lead `[[house_portal]]` rows, each `house-portal <class> <cell>`.
Lyceum writes a house dropped in a layer this way, and reads and writes `[[house_portal]]` rows as ACE's
`house_portal` table.

## What a patch's row can do

```toml
[[weenie]]
class = 2000001
int = { Value = 25 }                       # set one property; the rest stay as below
remove_fields = ["int.ItemUseable"]        # unset fields
prov = { from = "authored", by = "a-builder" }

[[remove]]
items = ["spawn 0x7A9B400A"]              # take items away
```

- **Add** an item with a new key: a weenie of this world's own takes one of its classes, `[ids] classes`
  in `world.toml` (New Dereth's are 2,000,000 to 2,999,999).
- **Change** an item: only the fields the row names.
- **Remove** an item, or a field of one. A patch's `[[remove]]` rows are kept in one file of its pack,
  `remove.toml`, so what a patch takes away is read in one place.

## Checking and building

```text
empyrean-import world check --world world.toml [--dumps <folder>] [--dats <folder>]... [--land <folder>]
empyrean-import world build --world world.toml [--layer <id>] --out world.pack [--sql <folder>] [--dumps <folder>] [--dats <folder>]...
```

- **`world check`** folds every layer and lists, layer by layer, what the fold finds (two packs setting a
  field differently, a removal of what nothing sets, drift at a checkpoint, a change to the value already
  below, an edit a later layer hides) and the references to nothing a layer makes: a placement, create
  list, generator, emote or wielded treasure naming a class no weenie has, a cook book naming no recipe,
  a spell no spell row has, a link to no placement, a creature's death treasure type in neither treasure
  table. It fails on any error. A reference to nothing that a snapshot brings (the base's, a
  checkpoint's) is its source's own: a warning, said once, where it comes in.
- **The loot swap.** A world's loot is the source's (a `loot-policy` and `grouped-treasure` rows) or
  ACE's (no `loot-policy`, `treasure_death` rows). The layer where it becomes ACE's does three things at
  once: it removes `loot-policy` and every `grouped-treasure <type>`, and adds `[[treasure_death]]` rows
  for the types its creatures name. Each part alone is an error, and so is a treasure type in both
  tables. A checkpoint whose source's loot is ACE's, over a world whose loot was the source's, is the
  swap: the check reports it there.
- **Closure**, with `--dats`: every record a layer's world names (a weenie's setup, motion table, sound
  table, icons, palettes, textures and parts; every cell a placement, an encounter, a position, a
  generator or an emote names) is looked up in the data files that layer serves. A patch names them in
  `patch.toml` (`portal_iteration`, `cell_iteration`, `highres_iteration`), and the base in `world.toml`'s
  `[land]`. `--dats` names folders of data files, each file known by its header and its iteration, so a
  folder of captures from many months serves every layer it holds files for. Give it only complete
  files: a cell file a player's client saved holds only what that player visited. A record the layer's
  files lack is an error where the layer's own rows name it or the files below it held it; a warning
  where the world below named it and no files were checked for it there, and at a snapshot, its
  source's own. A layer whose files aren't among those given says so in a line and isn't checked.
- **`world build`** folds the world up to `--layer` (the last, when left out), refuses it when the check
  finds an error in any layer up to it, and writes Empyrean's pack, the same bytes for the same rows.
  `--sql` also writes the layer's world as ACE's SQL: `world.sql`, ACE's world schema (WorldBase.sql at
  `47edade3`, an emote action's `motion` unsigned as ACE's world releases have it) with every row as ACE's
  own writers write it; and `empyrean.sql`, applied after it, what stock ACE has no table for (recipes
  with current-vital preconditions, source loot). Loaded into an empty database in that order they are
  the world, and `empyrean-import --sql <an empty file> --patches world.sql --patches empyrean.sql` builds
  the same pack from them.
- **`--dumps`** names the folder a checkpoint's pinned dump is read from; without it, the folder
  `EMPYREAN_WORLD_DUMPS` names, else the per-user cache `empyrean-import fetch` fills.

## Per patch

- `patch.toml`: its id, title, date, the layer before it, its packs and its client data's iterations.
- `NOTES.md`: the patch notes, as a player reads them.
- `packs/`: its rows.
- `migrations.toml`, when a patch removes or renames a weenie characters may carry or a spell: what each
  becomes. Each `[[migrate]]` names its `item` (`weenie <class>` or `spell <id>`), then `to`, another of the
  same kind, or `remove = true` with an optional `refund = { pyreals = N }` for each one of a stack, and a
  `reason` the player is told. The check makes a removal of such a thing with no entry an error once the
  layer is written; the pack carries every layer's, and a character entering the world has each applied once.
