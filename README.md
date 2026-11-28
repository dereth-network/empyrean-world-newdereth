# Empyrean world: New Dereth, Emergence

The world of **New Dereth**, a Dereth era built on Asheron's Call 2's land, the sundered Dereth after the
Devastation, for [Empyrean](https://github.com/dereth-network/dereth) to serve and
[Dereth](https://github.com/dereth-network/dereth) to play.

**Status: v0.** The world's first patch, Emergence, holds day one: Arwic and its neighbors, the start, camps,
quests, shops and dungeons. It needs an Empyrean with the New Dereth era's rules. The world opens on
1 December 2026.

## What it is

- **The land** is AC2's, converted by `dereth-art newdereth-world` from the server owner's own AC1 and AC2 installs
  into a data overlay, which Empyrean serves and streams to every Dereth client that joins. This repository
  never carries those files or the overlay. It carries the converter's version, the inputs' and outputs'
  hashes and the converter's ledger (`world.toml` `[land]`, `land/generations.tsv`). "Serving the land" below
  says how to build it.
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
| `land/generations.tsv`, `land/vaults.txt` | The converter's ledger, and the AC2 dungeons it writes under AC1 blocks: the land's content digest and its generation, which number the overlay's iterations |
| `base/` | Layer 0: the land's pins live in `world.toml`; `base/library` is the AC1 rows beneath every layer (base/README.md) |
| `patches/<yyyy-mm>-<name>/` | One update: its `patch.toml`, its player-facing `NOTES.md`, and its packs of rows. The first, `2026-12-emergence`, is the prototype of day one |
| `FORMAT.md` | The patch-layer format |
| `PROVENANCE.md` | Where every source comes from and under what terms |

The world at a patch is the base plus every patch up to it, folded in order, field by field. A later patch
only says what it changes.

`empyrean-import world check --world world.toml [--dats <folder>]` checks every layer: what each one's
fold finds, the references to nothing it makes, its loot and, given the data files, the records it names
that they lack. `empyrean-import world build --world world.toml [--layer <id>] --out
world.pack [--sql <folder>]` builds the world at a layer into Empyrean's pack and, with `--sql`, ACE's
world SQL. FORMAT.md says what each does.

## Serving the land

A server owner builds the land once, from their own files, and Empyrean serves it: every Dereth client that
joins is sent it the first time. `world.toml`'s `[land]` names exactly what to build; FORMAT.md, "The land",
says what each key means.

You need:
- **Asheron's Call:** acclient 00.00.11.6096's `client_cell_1.dat`, `client_portal.dat`,
  `client_local_English.dat` and `client_highres.dat`, the end-of-retail files Dereth's launcher fetches;
- **Asheron's Call 2:** its end-of-retail `cell_1.dat`, `portal.dat`, `local_English.dat` and `highres.dat`,
  the files the AC Community Preservation Project archives and Dereth's launcher fetches for Auberean;
- **`dereth-art`,** built from the dereth commit `converter_commit` names:
  `cargo build --release -p dereth-art`.

Build it from a checkout of this repository, which gives the converter its arguments and its ledger:

```text
dereth-art newdereth-world --world world.toml --dats <AC1 install> --ac2-dats <AC2 install> --out <folder>/overlay
```

It takes a few minutes, and refuses a land that isn't the one `[land]` pins, before it touches the ledger:
your files or your converter aren't this land's, so don't serve it as New Dereth. Then check the four files
in the overlay folder against `*_overlay_sha256`, `places_sha256` and `rules_sha256`.

Then publish the world over it, with `lyceum` and `empyrean-import` from the same dereth release:

```text
lyceum publish world.toml --dats <AC1 install> --on <folder>/overlay --out <served> --empyrean <folder holding empyrean-import>
```

It checks the land against `[land]`, builds the overlay the server sends (the land with the world's records
over it, numbered from the ledger) and the world pack, and writes `<served>/empyrean.toml` with what to take
into your own `empyrean.toml`, and `<served>/README.txt` with every file's hash. It refuses a world the
ledger has no line for: that build isn't the one this repository serves.

Serve it as Empyrean's SETUP.md says ("Serving a converted world").

### Known gaps

- **The land's rules hide a world database's placements** (`own_placements = true`). Empyrean keeps them for a
  world of the New Dereth era, which is made for this land, so the base's rows appear on it.

## Releases

Each release, `v0.x.y`, is made from a tag by `.github/workflows/release.yml` with the converter
`release.toml` pins (`empyrean-import world release`): the pack and the world SQL of each written layer whose
world no earlier release holds, and `manifest.json`, which names every layer with its world's dataset id and
the release and asset holding its pack. Old releases are never deleted. `releases/v<version>/` keeps each release's
`manifest.json` and `SHA256SUMS` as built.
