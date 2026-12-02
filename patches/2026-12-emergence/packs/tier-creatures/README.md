# tier-creatures: creatures and their population, levels 1 to 275

Lane C of the tier. Generated rows: rewrite them by regenerating, not by hand.

## Level bands

`bands.tsv` maps New Dereth's regions (AC2's chat zones, by landmass) and its populated dungeons to the eight
bands of `../../LANES.md`. AC2's levels are scaled to AC1's: AC2 1-10 to AC1 1-15, 10-20 to 15-30, 20-30 to
30-50, 30-40 to 50-80, 40-50 to 80-100, 50-60 to 100-125, 60-70 to 125-180 and 70-90 to 180-275. A region's band
is the commonest band of its camps; `low` and `high` say how far its camps reach.

## Creatures

- **Classes:** `2,500,000 + family x 10,000 + band x 1,000 + variant` for families 0-9, and `2,900,000 +
  (family - 10) x 10,000 + band x 1,000 + variant` for families 10-19 (LANES.md has the families). Variant 0 is
  the band's common creature, 1-99 its others, 900 and up its bosses. Every family has a common at every band,
  placed in camps; each carries `KillQuest2 = "ndq_kill_<family>_b<band>"`, as do the family's other non-boss
  creatures of that band.
- **AC2's twelve families** stand on the bodies the land makes, one of the family's looks each. **Eight AC1
  families** (drudge, olthoi, golem, undead, gurog, burun, armoredillo, wasp) and AC2's other kinds stand on the
  body of an AC1 creature of their kind near their level.
- **Stats** come from AC1's end-of-retail creatures of the same level: attributes, vitals, skills, armor,
  damage and experience are their medians. Creatures AC2 fights in groups have twice the health and pay twice
  the experience; bosses (AC2's named and champion creatures, and an elder of each dungeon's commonest creature
  where its camps hold none) have six times the health and pay eight times the experience.
- **Ranged:** every creature AC2 gives a ranged attack casts a war bolt of its band's level (I at band 1 to
  VIII at band 8), of an element fitting its kind. Every tyrant casts Flame Bolt of its band's level.
- **Death treasure:** 2600 + band; bosses 2620 + band (lane L's).
- **Summoning:** essences and pets of six AC2 families (tyrant, beetle, vermin, mimbu, thornling, crone) at
  four of AC1's essence tiers (pets of level 50, 100, 150 and 200), classes 2,509,000 to 2,509,047. Bosses
  drop one now and then.
- **Other classes:** AC2's kinds outside the twenty families and the camps' generators take the thousands the
  formula leaves free (`2,5F0,xxx`, `2,5F9,xxx`, `2,9F0,xxx`, `2,9F9,xxx`).

## Population

- **Camps:** AC2's outdoor camps as AC1 generators, camps of one band within 30 m of each other made one (up to
  six creatures), on the ground the land makes. Camps Emergence already holds, and those within 90 m of a town's
  life stone or by Emergence's fledglings, are left to it.
- **Dungeons:** AC2's dungeons as the land writes them under AC1 blocks: their recorded camps, and for those
  with none that a portal leads into, camps of their entrance region's band; a boss in each with 40 rooms or
  more. Arwic's vault is Emergence's.
- **Placements** take guids `0x7LLLLD00` to `0x7LLLLFFF` of each landblock.
