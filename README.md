# Empyrean world: New Dereth, Emergence

The world of **New Dereth**, a Dereth era built on Asheron's Call 2's land, the sundered Dereth after the
Devastation, for [Empyrean](https://github.com/dereth-network/dereth) to serve and
[Dereth](https://github.com/dereth-network/dereth) to play.

**Status: v0.** The world's first patch, Emergence, holds day one: Arwic and its neighbors, the start, camps,
quests, shops and dungeons. It needs an Empyrean with the New Dereth era's rules. The world opens on
1 December 2026.

## What it is

- **The land** is AC2's, converted by `dereth-art newdereth-world` from the server owner's own AC1 and AC2 installs
  into a data overlay, which Empyrean serves to every Dereth client that joins; a player's launcher can build
  the same land from the player's own files. This repository never carries those files or the overlay. It
  carries what makes the land: the land format its rows need, the converter's arguments and files, the inputs'
  hashes and the recipe ledger (`world.toml` `[land]`, `land/recipes.tsv`). "Serving the land" below says how to
  build it.
- **The calendar** is AC1's: its seasons, its day length and "P.Y.". The era's first day is **Leafcull 1,
  498 P.Y.**, the year AC2's own client served, anchored at the moment the world launches.
- **The content** is day one's in the first patch, Emergence, and grows patch by patch after: an interpretation of AC2's world
  (from [yalain-world](https://github.com/dereth-network/yalain-world)), and in time dungeons brought
  over from AC1.
- **The rules** are AC1's, as Empyrean serves them.

## How it's laid out

| Path | What |
|---|---|
| `world.toml` | The era, its calendar, the land's converter and hashes, the month it opens, the world's own ids, and the lineage: the patches, in order |
| `land/start.toml` | Where the land's starting area goes, world meters east and north (the creation table's default; the world's own starting areas are its `Start:` points of interest) |
| `land/vista.toml` | The views behind character select, one picked each launch: where each camera stands and which way it looks |
| `land/recipes.tsv`, `land/vaults.txt`, `land/scenery-omit.tsv`, `land/objects.tsv` | The recipe ledger (each recipe the land has been built from, numbered), the AC2 dungeons it writes under AC1 blocks, the AC2 objects its scenery leaves out (and the stray statics), and the AC2 objects made into looks the world's rows wear (the market shop doors) |
| `land/generations.tsv` | The ledger of the lands the world pinned exactly, before source format 2: provenance |
| `base/` | Layer 0: what makes the land lives in `world.toml`; `base/library` is the AC1 rows beneath every layer (base/README.md) |
| `patches/<yyyy-mm>-<name>/` | One update: its `patch.toml`, its player-facing `NOTES.md`, and its packs of rows. The first, `2026-12-emergence`, is the prototype of day one |
| `FORMAT.md` | The patch-layer format |
| `PROVENANCE.md` | Where every source comes from and under what terms |

The world at a patch is the base plus every patch up to it, folded in order, field by field. A later patch
only says what it changes.

`empyrean-import world check --world world.toml [--dats <folder>] [--land <folder>]` checks every layer: what
each one's fold finds, the references to nothing it makes, its loot and, given the data files, the records it
names that they lack; given the land as `lyceum publish` serves it too, those the land lacks, and whether a
person stands at every place the world sends a player. `empyrean-import world build --world world.toml [--layer <id>] --out
world.pack [--sql <folder>]` builds the world at a layer into Empyrean's pack and, with `--sql`, ACE's
world SQL. FORMAT.md says what each does.

## Serving the land

A server owner builds the land from their own files, and Empyrean serves it: a Dereth client that joins is sent
it the first time, unless its player built the same land themselves. `world.toml`'s `[land]` names what makes it
(the land format, the converter's arguments and their files); FORMAT.md, "The land", says what each key means.

You need:
- **Asheron's Call:** acclient 00.00.11.6096's `client_cell_1.dat`, `client_portal.dat`,
  `client_local_English.dat` and `client_highres.dat`, the end-of-retail files Dereth's launcher fetches;
- **Asheron's Call 2:** its end-of-retail `cell_1.dat`, `portal.dat`, `local_English.dat` and `highres.dat`,
  the files the AC Community Preservation Project archives and Dereth's launcher fetches for Auberean;
- **`dereth-art`** of any Dereth whose converter makes the land format `[land] land_format` names
  (`dereth-art newdereth-world --version` says it), with `lyceum` and `empyrean-import` of the same release.

Build it from a checkout of this repository, which gives the converter its arguments and its recipe:

```text
dereth-art newdereth-world --world world.toml --dats <AC1 install> --ac2-dats <AC2 install> --out <folder>/overlay
```

It takes a few minutes, and refuses to build when your converter makes another land format than the world
needs (it says which side to update) or your files aren't the inputs `[land]` names. The overlay says which land
it is in a record of its portal file (see [FORMAT.md](FORMAT.md)).

Then publish the world over it, with `lyceum` and `empyrean-import` from the same dereth release:

```text
lyceum publish world.toml --dats <AC1 install> --on <folder>/overlay --out <served> --empyrean <folder holding empyrean-import>
```

It checks the land is of the world's format and recipe, builds the overlay the server sends (the land with the
world's records over it, numbered on your server past the land's own) and the world pack, and writes
`<served>/empyrean.toml` with what to take into your own `empyrean.toml`, and `<served>/README.txt` with every
file's hash. Publish into the same folder each time: its numbering of what you serve is kept there.

Serve it as Empyrean's SETUP.md says ("Serving a converted world").

### Known gaps

- **The land's rules hide a world database's placements** (`own_placements = true`). Empyrean keeps them for a
  world of the New Dereth era, which is made for this land, so the base's rows appear on it.

## Releases

Every push to `main` that changes a layer's world gets a release, `v<major>.<minor>.<patch>`. A maintainer
checks the world, builds the release with the builder `release.toml` pins (`empyrean-import world release`),
and makes its tag, its message naming the SHA-256 of the release's `manifest.json`, on the forge this
repository is kept on. `.github/workflows/release.yml` builds the same release from the tag and publishes it
only when its `manifest.json` is that one. A release carries the pack and the world SQL of each written layer
(the base, the checkpoints, and any patch whose `patch.toml` says `status = "written"`) whose world no earlier
release holds; `manifest.json`, which names every layer with its digest (what it is made of, the same whatever
builds it), its version (the release it last changed in), its world's dataset id and era, and the release and
asset holding its pack; and `SHA256SUMS`. One manifest, the newest, says where each layer's world is. Old
releases are never deleted, since later manifests name their packs.

The version moves by one rule from the release before: the world's `format_version` grew, the major number; a
layer added, taken away, moved, or newly written or unwritten, the minor; any other change to a value in a
layer's files (a comment alone changes nothing), or to the land's recipe, the patch. A release whose version
isn't the rule's, or whose changed pack kept its version, is refused. Dereth's
`docs/formats/51-world-release.md` is the manifest's format.

`CHANGES.md` says what each release brings, in a line or two a player reads. A change goes under `## Unreleased`;
the release dates that section as its own, `## <version> (<date>)`, in a commit on `main` before its tag
(`.github/workflows/release-check.py roll`). The release's notes carry that section, then name the layers it
re-packs and the others whose own files changed, and count those that moved only because a layer below them did.
