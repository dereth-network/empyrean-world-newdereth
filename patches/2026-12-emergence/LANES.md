# How the lanes meet

The tier is four of Emergence's packs, `patches/2026-12-emergence/packs/tier-*`, one pack a lane. This note is the contract
between them: who owns what, which ids each takes, and what each publishes for the others. The integration
lane (T) keeps it; a lane that needs something changed here asks through the coordinator.

## Branches and files

- Branch from `agent/content-tier` (it holds this layer's skeleton), push to your own `agent/tier-<lane>`
  (`tier-towns`, `tier-creatures`, `tier-loot`, `tier-quests`). The integration lane merges them into
  `agent/content-tier`. Never push `main` or a tag.
- **Write only inside your own pack** (`packs/<your pack>/`). `world.toml`, `patch.toml`, this note and
  the layer's README are the integration lane's. Nobody changes a row of the base or of Emergence, but T,
  which may change Emergence's town people and vendors; another lane that needs one changed asks T.
- Every row: `prov = { from = "authored", by = "Dereth Network", note = "New Dereth, levels 1 to 275" }`.
- Write every name, line and quest text yourselves. Names and identifiers may be AC2's or AC1's; no line of
  20 characters or more from either game's text (the release's retail-content scan refuses it).
- Content is data: rows only. If something can't be done in rows, stop and say so.

## Ids

| Lane | Pack | Classes | Placement guids in each landblock | Quest and flag names |
|---|---|---|---|---|
| T | `tier-towns` | 2,700,000–2,799,999 | `0x7LLLLA00`–`0x7LLLLAFF` | `ndt_…` |
| L | `tier-loot` | 2,600,000–2,699,999 | `0x7LLLLB00`–`0x7LLLLBFF` | `ndl_…` |
| Q | `tier-quests` | 2,800,000–2,899,999 | `0x7LLLLC00`–`0x7LLLLCFF` | `ndq_…` |
| C | `tier-creatures` | 2,500,000–2,599,999 and 2,900,000–2,999,999 | `0x7LLLLD00`–`0x7LLLLFFF` | `ndc_…` |

`LLLL` is the landblock. Emergence uses `0x800`–`0x9FF` of each landblock; the base places nothing. Landscape
encounters (`[[encounter]]`) are C's alone.

## Level bands (C owns them)

Eight bands over levels 1 to 275, each with the AC1 loot tier the end of retail gives that level. C maps New
Dereth's regions onto them from yalain-world's camp levels and AC2's regions, scaled to AC1's 1 to 275, as
data in its pack (`packs/tier-creatures/bands.tsv`: one row a region, its landblocks and its band) and as the
table under this one when it's done. Until then, the four Emergence towns (Arwic, Millstone, Kehan,
Cragstone) and their surroundings are band 1.

| Band | Levels | Loot tier | Death treasure type | Boss death treasure type | Chest treasure type |
|---|---|---|---|---|---|
| 1 | 1–15 | 1 | 2601 | 2621 | 2611 |
| 2 | 15–30 | 2 | 2602 | 2622 | 2612 |
| 3 | 30–50 | 3 | 2603 | 2623 | 2613 |
| 4 | 50–80 | 4 | 2604 | 2624 | 2614 |
| 5 | 80–100 | 5 | 2605 | 2625 | 2615 |
| 6 | 100–125 | 6 | 2606 | 2626 | 2616 |
| 7 | 125–180 | 7 | 2607 | 2627 | 2617 |
| 8 | 180–275 | 8 | 2608 | 2628 | 2618 |

**Regions and their bands** (C): each region's landblocks are in `packs/tier-creatures/bands.tsv`, with the
dungeons' bands. Land outside AC2's regions (the Battlefield among it) takes the band of the region nearest it: an outskirts row
a region in `bands.tsv`, and its camps that band's creatures.

| Band | Regions |
|---|---|
| 1 | Arwic Outlands, Cragstone, Esper Reaches, Lost Wish, Mad Crone Mountains |
| 2 | Cobalt Sweeps, Drudge Citadel, Prosper Marches, southern Osteth, Kydi Delta |
| 3 | Ariaki River Basin, Lumari Spill Isles, Naderu Greenwood, Tou-Tou Peninsula |
| 4 | Farali Wasteland, Vesayen Islands, Knorr Wilds |
| 5 | Linvak: Rings of Oriad, Stoneshadow Plains, Thusik Delta, Nepeth Strata, Mount Malthabbor, Winterhollows, Gevoth |
| 6 | Arramora, Knorr Foundry, Knorr Gardens |
| 7 | Knorr Ramparts, Cacophos |
| 8 | Knorr Desolation |

## Treasure (L owns it)

L makes the death treasure and chest treasure of each band under the type ids above, whatever form the
world's loot takes (L says which in its report). C sets every creature's `DeathTreasureType` to its band's
death type, and every boss (variant 900 and up) its band's boss death type; a chest anyone places takes its
band's chest type. L also checks the starting gear and places
chests in camps and dungeons (its own guids), by the band C gives the place.

## Creature classes (C owns them)

A creature's class says its family, band and variant, so other lanes can name one before C writes it:

- families 0–9: `class = 2,500,000 + family × 10,000 + band × 1,000 + variant`
- families 10–19: `class = 2,900,000 + (family − 10) × 10,000 + band × 1,000 + variant`

So a family's classes stay inside C's ranges: the tyrant's band-1 common creature is 2,501,000, the thornling's
2,901,000, the vermin's 2,911,000, and the first AC1 family (12) starts at 2,921,000.

| Family | Index | Body (the land's setup) | Family | Index | Body |
|---|---|---|---|---|---|
| tyrant | 0 | `0x0200B000` | grutt | 6 | `0x0200B600` |
| beetle | 1 | `0x0200B100` | mimbu | 7 | `0x0200B700` |
| crone | 2 | `0x0200B200` | mucor | 8 | `0x0200B800` |
| darkenfowl | 3 | `0x0200B300` | scraven | 9 | `0x0200B900` |
| flayer | 4 | `0x0200B400` | thornling | 10 | `0x0200BA00` |
| gigurath | 5 | `0x0200B500` | vermin | 11 | `0x0200BB00` |

Families 12 to 19 are AC1 families C brings in: 12 drudge, 13 olthoi, 14 golem, 15 undead, 16 gurog,
17 burun, 18 armoredillo, 19 wasp. Variant 0 is the band's common creature
of the family, the one a kill task names; 1–99 are C's others; 900 and up are bosses. Every look of a family
is in the land's `creatures.tsv`.

**Kill counts:** every creature of a family and band but its bosses (variants 0 to 899) sets the string
`KillQuest2 = "ndq_kill_<family>_b<band>"`, the family's lowercase name above and its band 1–8: 2,501,000 is
`ndq_kill_tyrant_b1`, 2,911,000 `ndq_kill_vermin_b1`. Bosses (900 and up) set none. Q's kill tasks count only
through those names. `KillQuest` and `KillQuest3` stay free for C or T.

**C's reserved slots:** the formula never uses bands 0 and 9, so in each family those two thousand-blocks
(2,500,000 + family × 10,000 + 0 or 9,000, and the same from 2,900,000) are C's for AC2 kinds outside the 20
families and for camp generators. Nobody else names a class there.

C lists here, when written, which family and band pairs exist and where they stand. Q and T name only those:
a class nobody writes is an error at the merge.

**Families placed by band** (C): all 20 families at all 8 bands, so every variant-0 class the formula gives
exists.

## Places (T owns them)

T places life stones, portals, vendors and town people (its own guids). The 27 towns, by their life stones
(Emergence's):

| Town | Life stone cell | Town | Life stone cell | Town | Life stone cell |
|---|---|---|---|---|---|
| Palisade | `0x2864001E` | Keidelur | `0x5A56003D` | Caerlin Skyport | `0x8F49001C` |
| Arhovas | `0x3A64003D` | Cragstone | `0x5D8D0022` | Yaosenji | `0x9044001F` |
| Gurokora | `0x414C0021` | Arwic | `0x6498002C` | Mayoi | `0x99650022` |
| Ondekodo | `0x49560009` | Whitebay | `0x6554001B` | The Aerie | `0x9A410022` |
| Linvak Tukal | `0x4A5E0013` | Molwirth | `0x6B780008` | Greenstone | `0x9F340037` |
| Millstone | `0x55910010` | Rithwic | `0x6E83003E` | Rakani | `0xA685002F` |
| Kehan | `0x76970030` | Shoushi | `0x80760039` | Vothardun | `0xA846001F` |
| Cavendo | `0x887B0034` | Ikeras | `0xAA74001D` | Shinoko | `0xB3650032` |
| Ankoro | `0xB58A0034` | Zu | `0xB67A001A` | Hakata | `0xBB740022` |

**Quest givers and kill-task givers:** Q writes their weenies and their quests, and places them itself, in
its own pack with its own guids, in T's towns: each within 40 m of the town's life stone, never on a spot
T's list below holds, on the ground the town stands on. Q lists each giver here (town, class, what they give)
so T's town people can point at them (the table below). T leaves room: its vendors and people stand around the town's centre,
and it lists their cells below.

**Town people and vendors placed** (T): every one, with its class and cell, is in
[`towns-people.tsv`](towns-people.tsv); 245 in all. The 23 towns Emergence didn't people each have an armorer,
archmage, bowyer, healer, jeweler, provisioner, tailor and weaponsmith and two townsfolk; Emergence's four
gain what they lacked. They stand 8 m or more from the life stone.

**Portal loops** (T): the towns are joined by five loops, with no hub, each a ride round one region's
towns and its bands. Each town on a loop has two portals 5 to 8 m from its life stone, one on to the next
town and one back to the last; a crossover town, on two loops, has both pairs, and each crossover leads a
band on. Each portal is named for where it goes ("Portal to Kehan"), and arrives 3 m east and 3 m south of
that town's life stone. Keep the 8 m around every life stone clear: the portals and the arrival stand there.

| Loop | Bands | Towns, in order (it returns to the first) |
|---|---|---|
| Osteth | 1 | Arwic, Kehan, Rithwic, Cragstone, Millstone |
| Southern Osteth | 2 | Rithwic, Molwirth, Shoushi, Cavendo |
| Omishan | 2–4 | Cavendo, Mayoi, Ikeras, Shinoko, Hakata, Zu, Ankoro, Rakani |
| Knorr | 4–7 | Hakata, Vothardun, Greenstone, The Aerie, Yaosenji, Caerlin Skyport |
| Linvak | 4–5 | Caerlin Skyport, Whitebay, Keidelur, Ondekodo, Gurokora, Palisade, Arhovas, Linvak Tukal |

The crossovers are Rithwic (Osteth and Southern Osteth), Cavendo (Southern Osteth and Omishan), Hakata
(Omishan and Knorr) and Caerlin Skyport (Knorr and Linvak). The towns stand on 13 landmasses (Osteth,
Omishan and Linvak, and ten islands with one town each); every one is on a loop. The ground beside
`Start: Arwic` that the earlier Town Network ring held (landblock `0x629A`) is free for camps and givers.

**Givers placed** (Q): 53, in 25 towns (none in Arwic or Rithwic), 18 to 34 m from each life stone, by the
town's band. The number after what they give is the band.

| Town | Giver | Class | Gives |
|---|---|---|---|
| Millstone | Hanne Tallow | 2810000 | kill task: 10 vermin (1) |
| Millstone | Aldous Penwright | 2810020 | quest: The Esper Cairns (1) |
| Kehan | Orrin Dask | 2810001 | kill task: 10 beetles (1) |
| Kehan | Tobin Miller | 2810030 | quest: flour run to Cragstone (1) |
| Cragstone | Wenna Brightwater | 2810010 | collection: 8 Sprigs of Hearthmint (1) |
| Cragstone | Greta Pell | 2810031 | quest step: takes the Sack of Kehan Flour (1) |
| Mayoi | Jessa Corvane | 2820000 | kill task: 12 scraven (2) |
| Mayoi | Edwin Carr | 2820031 | quest step: takes the Chest of Shoushi Tea (2) |
| Cavendo | Talib Ourem | 2820001 | kill task: 12 crones (2) |
| Cavendo | Mirela Oakhart | 2820020 | quest: The Thornling Blight (2) |
| Molwirth | Corbin Ashgrove | 2820010 | collection: 8 Mist Opal Chips (2) |
| Shoushi | Ama Kiyoshi | 2820030 | quest: tea trade to Mayoi (2) |
| Ikeras | Sora Ikemi | 2830000 | kill task: 15 mimbu (3) |
| Ikeras | Yuna Sakai | 2830020 | quest: The Ariaki Vents (3) |
| Zu | Kenzo Arata | 2830001 | kill task: 15 darkenfowl (3) |
| Shinoko | Hoshi Natsume | 2830010 | collection: 10 Spill Glass Shards (3) |
| Shinoko | Rika Tanabe | 2830030 | quest: lantern order to Rakani (3) |
| Rakani | Haru Ishida | 2830031 | quest step: takes the Crate of Glass Lanterns (3) |
| Hakata | Ren Tashiro | 2840000 | kill task: 15 mucor (4) |
| Hakata | Mika Hollen | 2840001 | kill task: 15 burun (4) |
| Hakata | Doctor Ilyan | 2840031 | quest step: takes the Sealed Medicine Case (4) |
| Caerlin Skyport | Eadric Vane | 2840002 | kill task: 15 thornlings (4) |
| Caerlin Skyport | Lisbet Marrow | 2840003 | kill task: 15 giguraths (4) |
| Yaosenji | Petra Holm | 2840010 | collection: 10 Skyiron Nuggets (4) |
| Ankoro | Tomas Reyne | 2840020 | quest: Idols of the Farali (4) |
| Ankoro | Saya Moriko | 2840030 | quest: medicine run to Hakata (4) |
| Linvak Tukal | Grushak | 2850000 | kill task: 20 tyrants (5) |
| Linvak Tukal | Adda Fernreach | 2850001 | kill task: 20 gurogs (5) |
| Gurokora | Brannoc Hale | 2850010 | collection: 12 Frostroots (5) |
| Whitebay | Halla Greyson | 2850020 | quest: The Whitebay Beacons (5) |
| Whitebay | Captain Merrow | 2850031 | quest step: takes the Roll of Sea Charts (5) |
| Ondekodo | Vesna Krell | 2850021 | quest: The Ondekodo Wards (5) |
| Keidelur | Sten Halvor | 2850030 | quest: sea charts to Whitebay (5) |
| Palisade | Captain Roderic | 2850032 | quest: sealed orders to Arhovas (5) |
| Arhovas | Sergeant Hale | 2850033 | quest step: takes the Sealed Orders (5) |
| Greenstone | Marus Thale | 2860000 | kill task: 20 flayers (6) |
| Greenstone | Ysolde Brand | 2860001 | kill task: 20 giguraths (6) |
| Greenstone | Quartermaster Dain | 2860031 | quest step: takes the Crate of Forged Blades (6) |
| Greenstone | Elder Fenwick | 2870031 | quest step: takes the Aerie Relief Bundle (7) |
| Vothardun | Ilse Varga | 2860010 | collection: 12 Lumps of Foundry Slag (6) |
| Vothardun | Garrick Holt | 2860020 | quest: The Cold Forges (6) |
| Vothardun | Brekka Stone | 2860030 | quest: blade order to Greenstone (6) |
| Vothardun | Foundry Master Ulden | 2880031 | quest step: takes the Desolation Scouting Report (8) |
| The Aerie | Commander Halvard | 2870000 | kill task: 25 tyrants (7) |
| The Aerie | Bryn Holloway | 2870001 | kill task: 25 golems (7) |
| The Aerie | Tamsin Kell | 2870010 | collection: 12 Rampart Embers (7) |
| The Aerie | Warden Osric | 2870020 | quest: The Rampart Watch (7) |
| The Aerie | Marshal Ingrid | 2870030 | quest: relief bundle to Greenstone (7) |
| The Aerie | Serrin Ashby | 2880000 | kill task: 25 olthoi (8) |
| The Aerie | Rook Callan | 2880001 | kill task: 25 flayers (8) |
| The Aerie | Odile Marsh | 2880010 | collection: 12 Ash Crystals (8) |
| The Aerie | Captain Vey | 2880020 | quest: The Desolation Line (8) |
| The Aerie | Scout-Captain Lira | 2880030 | quest: scouting report to Vothardun (8) |

## Checks, per lane

Before pushing: `empyrean-import world check --world world.toml` (0 errors), the leak check over the world,
and Lyceum's validate over the world on land 2002 (0 errors; warnings explained in your report). Report to the
coordinator what you placed (counts by band and region), what you left out and why, your branch's hash and
your checks.
