# Empyrean world: New Dereth, Emergence

The world of **New Dereth**, a Dereth era on Asheron's Call 2's land, the sundered Dereth after the Devastation,
for [Empyrean](https://github.com/dereth-network/dereth) to serve and [Dereth](https://github.com/dereth-network/dereth)
to play.

The world is open. Its first patch, **Emergence**, is day one and the levels after it: Arwic and its neighbors
peopled, life stones in every town, camps, quests, shops, portals, AC2's dungeons and AC1's, and creatures, loot,
towns and quests for levels 1 to 275. New characters start in Arwic, Kehan or Millstone. Later patches add to it.

- **The land** is AC2's, converted from a host's own AC1 and AC2 installs into a data overlay that Empyrean sends
  to every Dereth client that joins. This repository never carries those files or the land; it carries the
  recipe that builds it (`world.toml` `[land]` and the files it names).
- **The calendar** is AC1's: its seasons, its day length and "P.Y.". The first day was **Leafcull 1, 498 P.Y.**,
  when the world opened on 1 December 2026.
- **The content** is an interpretation of AC2's world (from
  [yalain-world](https://github.com/dereth-network/yalain-world)), with AC1's classes, spells and loot beneath it.
- **The rules** are the New Dereth era's, as Empyrean serves them.

## Playing and hosting it

**With the Dereth Network launcher.** Add your Asheron's Call and Asheron's Call 2 data files to the Library and
build the **New Dereth data set** there: the launcher builds the land from your own files, with the recipe from
this repository's newest release. Then make a world on the Empyrean page with the New Dereth era; it plays that
land and follows the releases:

- It takes the newest written layer of the newest release. A world that updates by itself (the default) counts
  down for its players and restarts into it; otherwise the update waits for you to take it. **Undo** puts the
  world back.
- A release that changes the land builds the data set again first. If that can't be done here (your files are
  missing, or your launcher's converter makes another land format), the update waits and says why.
- A release whose world needs a newer Empyrean (its pack's `min_empyrean`) waits until the world's Empyrean
  updates.
- A world that plays your own edits, or a land of its own, is never overwritten.

A player whose launcher built the same land joins over it and is sent only the world's own records; anyone else is
sent the land the first time they join.

**By hand.** Build the land, then either serve a released world on it or build the world yourself.

Build the land from a checkout of this repository:

```text
dereth-art newdereth-world --world world.toml --dats <AC1 install> --ac2-dats <AC2 install> --out <folder>/overlay
```

It takes a few minutes. It refuses when your converter makes another land format than the world needs (it says
which side to update) and when your files aren't the expected ones.

To serve a released world, download its pack:

```text
empyrean-import fetch --era newdereth --pack
```

It takes the newest written layer of the newest release. Each pack names the oldest Empyrean that serves it
(`min_empyrean` in the release's `manifest.json`): update Empyrean first when yours is older. Put `world.pack`
beside `empyrean.toml`, and serve it over the land:

```toml
[dat_overlay]
path = "<folder>/overlay"
patching = true

[era]
profile = "newdereth"
```

To build the world yourself, publish it over the land with `lyceum` and `empyrean-import` from the same Dereth
release:

```text
lyceum publish world.toml --dats <AC1 install> --on <folder>/overlay --out <served> --empyrean <folder holding empyrean-import>
```

It checks the land is the one the world needs, builds the overlay the server sends and the world pack, and writes
`<served>/empyrean.toml` with the settings to take into your own, and `<served>/README.txt` with every file's hash.
Publish into the same folder each time: it keeps how your server numbers what it sends.

Empyrean's SETUP.md, "Serving a converted world"
([empyrean/SETUP.md](https://github.com/dereth-network/dereth/blob/main/empyrean/SETUP.md)), says the rest.

## What you need

- **Asheron's Call:** acclient 00.00.11.6096's `client_cell_1.dat`, `client_portal.dat`,
  `client_local_English.dat` and `client_highres.dat`.
- **Asheron's Call 2:** its end-of-retail `cell_1.dat`, `portal.dat`, `local_English.dat` and `highres.dat`,
  as the AC Community Preservation Project archives them.
- **By hand,** also `dereth-art` from any Dereth whose converter makes the land format the world needs
  (`[land] land_format`; `dereth-art newdereth-world --version` says which it makes), with `empyrean-import`, and
  `lyceum` to publish.

`world.toml` `[land]` names every one of these files by SHA-256.

## How it's laid out

| Path | What |
|---|---|
| `world.toml` | The world: its era, calendar, the month it opened, its own class ids, the lineage (its patches, in order) and `[land]`, the land's format, converter, recipe and inputs |
| `world.lock` | The ids the world builder gave the world's records and cells, generated |
| `land/start.toml` | Where the land's starting area goes, world meters east and north (the creation table's default; the world's own starts are its `Start:` points of interest) |
| `land/vista.toml` | The views behind character select, one picked each launch |
| `land/vaults.txt`, `land/scenery-omit.tsv`, `land/objects.tsv` | The converter's files: the AC2 dungeons it writes under AC1 blocks, the AC2 objects its scenery leaves out, and the AC2 objects made into looks the world's rows wear (the market shop doors) |
| `land/recipes.tsv` | The recipe ledger: each recipe the land has been built from, numbered |
| `land/generations.tsv` | The ledger of the lands the world pinned exactly before format 2, kept as provenance |
| `base/` | Layer 0: the land, and `base/library`, the AC1 classes, spells and treasure tables beneath every layer, written by a tool from `base/library.txt` (`base/README.md`) |
| `patches/<yyyy-mm>-<name>/` | One patch: its `patch.toml`, its player-facing `NOTES.md`, and its packs of rows. The first is `2026-12-emergence` |
| `FORMAT.md` | The layer format, the land's keys, and what the checks find |
| `CHANGES.md` | What each release brings |
| `release.toml` | The builder every release is made with |
| `.github/workflows/` | The release and pull-request workflows, and their checks |
| `CONTRIBUTING.md` | How to propose a change, and how it lands |
| `PROVENANCE.md`, `NOTICE`, `LICENSE` | Sources, notices and license |

The world at a patch is the base plus every patch up to it, folded in order, field by field. A patch only says
what it changes.

## Changing the world and releases

For maintainers. Check the world before anything goes to `main`:

```text
empyrean-import world check --world world.toml [--dats <folder>]... [--land <folder> [--report <file>]]
empyrean-import world build --world world.toml [--layer <id>] --out world.pack [--sql <folder>]
```

Given the AC1 files and the overlay `lyceum publish` writes (`--dats <AC1 install> --land <served>/overlay`), the
check also finds every record the world names that the land lacks, and tries every place the world sends a player.
FORMAT.md says what each command finds.

- **What makes a release.** A change on `main` to a layer's world or to the land's recipe gets one,
  `v<major>.<minor>.<patch>`. Comments, notes and this README change neither, so they make none.
- **The version rule**, from the release before:
  - major: the world's `format_version` grew (before 1.0, minor);
  - minor: a layer added, taken away, renamed or moved, or newly written or unwritten;
  - patch: any other change to a value a layer serves, to the land's recipe, or to the table rows a pack
    carries.

  A layer keeps its version until its digest or its pack changes. A release whose version isn't the rule's, or
  whose changed layer kept its version, is refused.
- **What a release holds.** The pack and world SQL of each written layer whose world no earlier release holds;
  `land-recipe.json`, the land's recipe, so a launcher builds the land without this repository; `manifest.json`,
  naming every layer with its digest, version, dataset id, era and where its pack is, and the land's digest; and
  `SHA256SUMS`. The newest manifest says where every layer's world is, so old releases are never deleted.
  Dereth's
  [docs/formats/51-world-release.md](https://github.com/dereth-network/dereth/blob/main/docs/formats/51-world-release.md)
  is the manifest's format.
- **Changing the land's recipe** (a converter argument, or a file one names) adds the recipe's line to
  `land/recipes.tsv`; FORMAT.md, "The land", says how.
- **Making one.** Add a line a player reads to `CHANGES.md` under `## Unreleased`. To release, date that section
  in a commit on `main` (`.github/workflows/release-check.py roll <version>`), build the release with the builder
  `release.toml` pins (`empyrean-import world release`; `world plan` says what the next version would be), and
  make an annotated tag whose message holds `manifest.json sha256 <hex>`, on the forge this repository is kept
  on.
- **Publishing.** The mirror carries the tag here, and `.github/workflows/release.yml` builds the release again
  from it. It publishes only when the manifest matches the tag's and the builder, its `Cargo.lock` and the
  compiler are the ones `release.toml` pins. The release's notes carry its `CHANGES.md` section and name the
  layers that changed. Run by hand on `main`, the workflow is a dry run.
- **The builder** moves only when the rows need a newer `empyrean-import`.

## Provenance and license

The library and some of Emergence's rows come from ACE's end-of-retail world database, the places of Emergence's
people, camps and portals from yalain-world, and the rows are written in ACE's world schema. PROVENANCE.md says
where every source comes from and under what terms, and NOTICE carries their notices. The world database is
licensed under the GNU Affero General Public License version 3 (LICENSE). Asheron's Call, Asheron's Call 2 and
their data files belong to their owners and are not part of this repository.
