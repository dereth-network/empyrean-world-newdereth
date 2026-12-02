# 2026-12-emergence: Emergence

The prototype of New Dereth's first day, over the base's land and library: one pack, `packs/emergence`, New
Dereth's own rows. A class of its own takes an id from 2,000,000 (`world.toml` `[ids]`).

## What it holds

- **The rules** (`packs/emergence/rules.toml`): new characters start at the world's starting areas, and are
  Aluvian, Gharu'ndim, Sho, Viamontian or Empyrean. Everything else is the era's; an operator's `[era]`
  settings still win.
- **The starts:** the point of interest `Start: Arwic`, beside Arwic's life stone, and `Start: Kehan` and
  `Start: Millstone`, three spots each (`#2` and `#3` the others) a few steps from the town's life
  stone, with a guide beside them who points a new character to the stone and the shops (classes from
  2,310,000). A world's starting areas are its points of interest named `Start: <name>`; character creation
  lists each, and the server starts a new character at one of its spots.
- **Arwic, Millstone (Mount Esper), Kehan (Lost Wish) and Cragstone:** AC2's people where AC2 places them,
  each with a line of their own; their storekeepers as AC1 vendors (provisioner, weaponsmith, bowyer,
  healer, and an archmage in Arwic); a ring of portals between the four, on AC2's portal stones (in
  Arwic, `packs/tier-towns`' portals).
- **Life stones** in all 27 towns.
- **Camps:** AC2's camps within 1.5 km of the four towns, each an AC1 generator of AC1 creatures for the AC2
  family (rats for vermin, mites for beetles, AC1's own drudges, shreth, armoredillos, phyntos wasps,
  golems for bloodstone, rabbits, reedshark pups).
- **Quests (Arwic):** the Explorer's obelisk search (three obelisks, a blessing, experience and pyreals);
  the Explorer's errand to Sel the Overseer, and his drudges at the mine works (six kills); Brenel
  Fairford's mite hunt and Mara Elmwell's wasp hunt (ten kills each, daily).
- **Dungeons:** portals by the towns into Hunter's Leap, the six key dungeons of the Sword of Lost Light
  (Holtburg Dungeon, Rithwic Crypt, Dungeon Manor, Shoushi Grotto, Yanshi Tunnel, Yaraq Tunnels), the
  Carved Cave and from it the Halls of the Lost Light; New Dereth's own camps in their rooms, and a portal
  back to the town in each. Arwic's vault, which the land writes, with its two portals, one from Arwic, and
  camps in its rooms. In Arwic, the portals to Rithwic Crypt, Hunter's Leap and the vault stand on open
  ground a few steps from the portal stones.
- **Fledglings:** every look of AC2's twelve creature families, whose bodies the land makes
  (`creatures.tsv`), as a level-1 creature, "Fledgling <name>", that fights back when struck and drops
  nothing: one line a family beside the road north of `Start: Arwic` and up the terrace, the tyrants along
  the road beyond, and the giguraths and mucors on the open ground east of it (classes from 2,400,000).
