# Loot in New Dereth's levels 1 to 275

What this pack (`tier-loot`) holds, what of New Dereth's loot is its own and can be redone by changing rows,
and what is still bound to AC1 by the server's loot generation.

## What is ours

Every creature and chest names one of New Dereth's own treasure types, never an AC1 type number, so a tier is
redone by changing this pack's rows and nothing else.

- **Treasure types** (`treasure_death/`). Each band has a death type, a boss death type and a chest type. Each is
  today a copy of the end-of-retail type that fits, under our own id:

  | Band | Levels | Tier | Death | Boss | Chest | Copied from (death, boss, chest) |
  |---|---|---|---|---|---|---|
  | 1 | 1–15 | 1 | 2601 | 2621 | 2611 | 453, 30, 6 |
  | 2 | 15–30 | 2 | 2602 | 2622 | 2612 | 451, 28, 4 |
  | 3 | 30–50 | 3 | 2603 | 2623 | 2613 | 450, 27, 3 |
  | 4 | 50–80 | 4 | 2604 | 2624 | 2614 | 448, 25, 1 |
  | 5 | 80–100 | 5 | 2605 | 2625 | 2615 | 452, 29, 5 |
  | 6 | 100–125 | 6 | 2606 | 2626 | 2616 | 449, 26, 2 |
  | 7 | 125–180 | 7 | 2607 | 2627 | 2617 | 1000, 1026, 1001 |
  | 8 | 180–275 | 8 | 2608 | 2628 | 2618 | 2000, 2121, 2001 |

  - **Death:** one or two items, one or two magic items and maybe a common item (tiers 1 to 5); more from tier 6.
  - **Boss:** three to six items and three to six magic items.
  - **Chest:** the dungeon chest's one or two items and two or three magic items (tiers 1 to 6), the mixed
    equipment chest (tier 7), the chorizite chest (tier 8), and in each one or two common items.
  - **Common items** (death, boss and chest alike) are potions and food, healing kits, mana stones, spell
    components, lockpicks or coins, of the type's tier. A spell component is a scarab pea, which the
    splitting tool every archmage sells splits into twenty scarabs (`recipe/`, `cook_book/`).
  - **Diamond scarabs and chorizite**, which the dispel scrolls need, drop from the bosses of bands 2 to 8
    (lane C's rows): three of each, each a quarter of the time.

  A type sets the tier its items are made at, how many of each kind drop and how likely, the item quality, and
  which of the server's item-kind mixes it draws from (weapons and armor, jewelry and gems, scrolls, ...).
- **Who names them.** Lane C's creatures name `2600 + band` (bosses `2620 + band`). The chests name
  `2610 + band`. Emergence's creatures, AC1 classes of the base library and three of Emergence's own, named
  end-of-retail types; this pack gives each its band's death type instead (`weenie/` rows of
  `did.DeathTreasureType` alone).
- **Chests** (`weenie/2610001.toml` to `2610008.toml`): one class a band, `2,610,000 + band`, that fills with its
  band's chest type and fills again ten to twenty minutes after it is emptied. Placed (`landblock/`, guids
  `0x7LLLLB00` up), 361 in all:
  - **Dungeons:** one in each of the AC2 dungeons lane C populates, by the dungeon's band, two in those of 20
    spawn points or more. Each stands on the floor of a room no camp spawns in, 3 to 40 m from the nearest spawn point,
    as near the boss as such a room is. Where no room's floor can be read, it stands at the spawn point that
    scatters its creatures widest.
  - **Emergence's dungeons:** two in each of the nine AC1 dungeons, where retail kept a chest. Band 1, but band 2
    in the Carved Cave, Hunter's Leap and the Halls of the Lost Light, whose creatures are levels 15 to 20.
    One more in Arwic's vault.
  - **Big camps:** camps of four to six creatures, of the kinds that would keep a chest (people and the dead, not
    beasts), at each camp's spawn point. Up to twelve a band, at least 600 m apart, and the seven biggest camps
    near Arwic and Millstone.

  | Band | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
  |---|---|---|---|---|---|---|---|---|
  | Chests | 41 | 38 | 34 | 45 | 85 | 54 | 50 | 14 |
- **The items' own rows.** The AC1 items treasure rolls are copied into this pack (below); any of their fields
  (name, looks, value, burden, base damage and armor, spells, skill) can be changed by a row here.

## What is still AC1's

The server's loot generation is ACE's end-of-retail algorithm. A treasure type picks *how much* drops and of
*what kind*; *which classes* each kind can be is the server's own, fixed in its code:

- **The item pools.** For each kind (melee weapons by type and heritage, missile weapons, casters, armor by
  type, clothing, jewelry, gems, art, cloaks, summoning essences, scrolls, components, kits, mana stones, rares)
  and tier, the classes and their weights are tables in the server, by AC1 class number. New Dereth's world
  holds only the classes it copies, and its loot rolls only those (V572: a class the world lacks is rolled
  again). So a world can *narrow* a pool by not holding a class, but not add a class of its own to one, or
  build pools of its own.
- **The kind mixes** a type's selection numbers name (24 for magic items, 11 for items, 8 for common items).
- **The rest of the making:** each tier's spells and cantrips by kind, the mutation scripts (damage, speed,
  armor, wield requirements by tier), workmanship and quality chances. Materials, their colors and gem counts
  are rows (the base library's `treasure_material_*` and `treasure_gem_count`), so those can be redone now.
- **Tiers 1 to 8** are the algorithm's; a type names one of them.

That is why this pack copies the classes under their AC1 numbers (`weenie/`, about 3,400 rows, each naming its
source, ACE's end-of-retail world): the pools name them by number. Melee and missile weapons keep their
end-of-retail skills (Heavy, Light, Finesse, Missile Weapons and Two Handed Combat), the skills character creation
trains; eleven cloaks leave out ACE's palette base, which is no palette.

## A full redo

- **Today, by rows alone:** new treasure types or new numbers in ours (amounts, chances, quality, tier, kind
  mix); which type each creature and chest names; chests anywhere; any copied item's fields; materials, colors
  and gem counts; leaving a class out of the world to drop it from every pool.
- **Needs the server:** pools of New Dereth's own (its own classes, its own weights, by tier and kind), new kind
  mixes, and spells and mutations by tier as data. The server already reads a data-driven form for its 1999
  loot (a world's loot policy holds its pools, tiers, mutations and spells); the same for the end-of-retail
  algorithm would let a world replace AC1's pools whole. Once a world names its own pools, the copied AC1
  classes it no longer names can go.
