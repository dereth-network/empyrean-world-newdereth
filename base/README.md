# Base

Layer 0: New Dereth's land and what a server needs beneath every layer. It places nothing: the people, camps,
quests, portals, dungeons and starts are the patches', from the first, Emergence, on.

- **The land** (`world.toml` `[land]`): AC2's land, converted from the server owner's own installs, with the
  statics the converter places for its places. The repository carries only what names it.
- **The library** (`library/`): the AC1 classes, spells and treasure tables the world uses, copied from ACE's
  end-of-retail world with everything they reach (their create lists, vendors' stock, generators, wielded
  treasure, spells and treasure types). Its `pack.toml` names the source. Written, never edited by hand but
  for its `pack.toml`'s header: `library.txt` lists what it copies, and `empyrean-world-db rows <the end-of-retail
  world.pack> base/library --only base/library.txt --era newdereth --source ACE-World-Database --revision
  v0.9.296` writes it. Its `world-db.toml` says the rows' format and era.

The library is here, not in a patch, because the format and the server need it below everything else:
- a server refuses a world without the human class new characters are made from;
- the source's rows keep their own gaps (a wielded treasure list naming classes the source lacks) only in
  the base, where they're the source's own;
- Emergence's field rows over the library's classes must be in a later layer than the library.

A server at the base alone starts with the land and its statics and nothing placed. New characters there
start at the character-generation location, with the era's rules.
