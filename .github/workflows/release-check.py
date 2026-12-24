"""What release.yml checks, in one place it can be tried without a run.

release-check.py published <tag> <what `gh release view <tag> --json tagName,isDraft` said, or nothing>
    Whether the tag's release is published already, so that a second run of one tag has nothing to
    do: `done=true` when what GitHub said is that tag's release and not a draft; `done=false` for a
    draft, for no release, and for anything it can't read, which builds as a first run does. Writes
    it to GITHUB_OUTPUT when set, else prints it. Never refuses.

release-check.py pin
    Reads release.toml's builder, and the tag: it names the version, `v<x.y.z>`, and its message
    holds the line `manifest.json sha256 <hex>`, the manifest the release must make. A run without a
    tag (by hand, on main) is a dry run of the next version. Refuses an unset pin, a tag that isn't
    a version and a tag with no manifest line. Writes the pins, and the dumps the checkpoints pin
    (`<world>@<revision>`), to GITHUB_OUTPUT when set, else prints them.

release-check.py verify <builder checkout> <release folder> <what rustc -V said> [<manifest sha256>]
    Refuses unless the builder, its Cargo.lock and the compiler are the ones release.toml pins; the
    manifest is the one the tag states (when one is given), of this world, built by the builder;
    and every file the manifest says this release holds (each new pack and its SQL, and each world
    SQL zip) is in the folder, each pack with the hash the manifest gives and each zip holding the
    SQL it names. Writes release-notes.md into the release
    folder.

release-check.py roll <version> [<date>]
    Dates CHANGES.md's `## Unreleased` as the release's own section, `## <version> (<date>)` (today's,
    in UTC, when none is given), under a new empty `## Unreleased`, as a product's release does. A
    CHANGES.md that has the version's section already is left as it is. The release's notes carry
    that section.

release-check.py notes <previous manifest.json, or -> <manifest.json>
    Prints the notes `verify` writes for the release, from this checkout's CHANGES.md and history.

release-check.py versions <previous manifest.json, or -> <manifest.json>
    Refuses a release whose version isn't the rule's after the previous (the first is 0.1.0; the
    world's format_version grew: the major number, or before 1.0 the minor; a layer added, taken away, moved, or newly
    written or unwritten: the minor; any other layer's digest, the table rows its pack carries, the
    land's digest, or the packs' world SQL zipped for the first time: the patch; nothing changed: no
    release), and a layer whose pack or digest
    changed but whose version didn't move.
"""
import datetime, hashlib, json, os, re, subprocess, sys, tomllib, zipfile
from pathlib import Path

VERSION = re.compile(r"v(\d+)\.(\d+)\.(\d+)")
MANIFEST_LINE = re.compile(r"^manifest\.json sha256 ([0-9a-f]{64})$", re.M)


def refuse(why):
    print(f"::error::{why}")
    sys.exit(1)


def pins():
    return tomllib.load(open("release.toml", "rb"))


def world_key():
    return tomllib.load(open("world.toml", "rb"))["key"]


def checkpoint_dumps():
    """The dump each checkpoint pins, `<world>@<revision>`, each once."""
    out = []
    for c in sorted(Path("patches").glob("*/checkpoint.toml")):
        t = tomllib.load(open(c, "rb"))
        pin = f"{t['world']}@{t['revision']}"
        if pin not in out:
            out.append(pin)
    return out


def tag_message(tag):
    """The tag's message; empty for a tag that has none (one that isn't annotated)."""
    done = subprocess.run(
        ["git", "for-each-ref", f"refs/tags/{tag}", "--format=%(objecttype)%0a%(contents)"],
        capture_output=True, text=True,
    )
    kind, _, message = done.stdout.partition("\n")
    return message if kind.strip() == "tag" else ""


def manifest_of(message):
    """The manifest's SHA-256 a tag's message states, or None."""
    found = MANIFEST_LINE.search(message)
    return found.group(1) if found else None


def published_already(tag, said):
    """Whether `said`, what `gh release view <tag> --json tagName,isDraft` printed, is the published
    release of `tag`. Anything else (a draft, no release, an error, nothing at all) is not."""
    try:
        release = json.loads(said)
    except ValueError:
        return False
    return isinstance(release, dict) and release.get("tagName") == tag and release.get("isDraft") is False


def published(tag, said):
    done = published_already(tag, said)
    if done:
        print(f"::notice::{tag} is published already: nothing to do")
    else:
        print(f"{tag} has no published release yet: it is built")
    text = f"done={'true' if done else 'false'}\n"
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(text)
    else:
        print(text, end="")


def pin():
    t = pins()
    builder = t.get("builder", {})
    for name in ("commit", "cargo_lock_sha256", "toolchain"):
        if not builder.get(name):
            refuse(f"release.toml doesn't set builder.{name}")
    if os.environ.get("GITHUB_REF_TYPE") == "tag":
        tag = os.environ["GITHUB_REF_NAME"]
        if not VERSION.fullmatch(tag):
            refuse(f"the tag {tag} isn't a version, v<major>.<minor>.<patch>")
        sha = manifest_of(tag_message(tag))
        if not sha:
            refuse(f"the tag {tag} has no line `manifest.json sha256 <hex>`: make it with the release script")
        version, manifest = tag[1:], sha
    else:
        tag, version, manifest = "", "next", ""
    out = {
        "tag": tag,
        "version": version,
        "manifest": manifest,
        "commit": builder["commit"],
        "toolchain": builder["toolchain"].split()[1],
        "dumps": " ".join(checkpoint_dumps()),
    }
    text = "".join(f"{k}={v}\n" for k, v in out.items())
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(text)
    else:
        print(text, end="")


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def numbers(version):
    m = VERSION.fullmatch(f"v{version}")
    return tuple(int(x) for x in m.groups()) if m else None


def version_of(m):
    return m.get("version") or m["release"].removeprefix("v")


def layer_version(m, layer):
    return layer.get("version") or version_of(m)


def with_table_rows(layer):
    """What the version rule compares of a layer: its files' digest, and the digest of the world's own
    table rows its pack carries when it carries any, as the builder's rule does. A pack that comes to
    carry the rows its files already had is a change of its own."""
    digest = layer.get("digest")
    rows = (layer.get("pack") or {}).get("table_rows")
    return digest if digest is None or not rows else f"{digest} table rows {rows}"


def shape(m):
    """What the version rule reads of a manifest: its format, each layer's id, whether it is written
    and its digest with its pack's table rows (`with_table_rows`), and the land's digest."""
    land = m.get("land") or {}
    return (
        m.get("format_version") or 1,
        [(l["id"], bool(l.get("written")), with_table_rows(l)) for l in m["layers"]],
        land.get("digest"),
    )


def sql_zipped(m):
    """Whether every pack `m` names has its world SQL zipped (`world_sql`), as the builder's rule
    asks: a release whose packs are zipped for the first time is a patch, and moves no layer's
    version."""
    return all((l.get("pack") or {}).get("world_sql") for l in m["layers"] if l.get("pack"))


def next_version(previous, now):
    """The version the rule gives the release `now` after `previous` (None: the first), and why;
    (None, why) when nothing changed."""
    if previous is None:
        return "0.1.0", "the first release"
    (pf, pl, pland), (nf, nl, nland) = shape(previous), shape(now)
    was = numbers(version_of(previous))
    if was is None:
        refuse(f"{previous['release']} isn't a version")
    a, b, c = was
    if nf < pf:
        refuse(f"the world's format_version went back from {pf} to {nf}")
    if nf > pf:
        return f"{a + 1}.0.0" if a else f"0.{b + 1}.0", f"a new format: format_version {pf} to {nf}"
    if [l[0] for l in pl] != [l[0] for l in nl]:
        return f"{a}.{b + 1}.0", "minor: the layers changed"
    flipped = [n[0] for p, n in zip(pl, nl) if p[1] != n[1]]
    if flipped:
        return f"{a}.{b + 1}.0", f"minor: written or unwritten: {', '.join(flipped)}"
    changed = [n[0] for p, n in zip(pl, nl) if p[2] is None or p[2] != n[2]]
    if changed or pland != nland:
        return f"{a}.{b}.{c + 1}", "patch: layers or the land changed"
    if sql_zipped(now) and not sql_zipped(previous):
        return f"{a}.{b}.{c + 1}", "patch: the packs' world SQL zipped"
    return None, "nothing changed"


def version_faults(previous, now):
    """What is wrong with the numbers of release `now` after `previous`: empty when nothing is."""
    out = []
    want, why = next_version(previous, now)
    if want is None:
        out.append(f"nothing changed since {previous['release']}, so there is nothing to release")
    elif want != version_of(now):
        out.append(f"{now['release']} should be v{want} ({why}), by the version rule")
    released = numbers(version_of(now))
    was = {l["id"]: l for l in (previous or {}).get("layers", [])}

    def sha(layer):
        return (layer.get("pack") or {}).get("sha256")

    for l in now["layers"]:
        v = layer_version(now, l)
        if numbers(v) is None or released is None or numbers(v) > released:
            out.append(f"{l['id']}: version {v} isn't one at or before the release's")
            continue
        p = was.get(l["id"])
        if p is None:
            continue
        moved = sha(p) != sha(l) or p.get("digest") is None or p.get("digest") != l.get("digest")
        then = layer_version(previous, p)
        if moved and numbers(v) <= numbers(then):
            what = "files" if sha(p) == sha(l) else "pack"
            out.append(f"{l['id']}: its {what} changed since {previous['release']} but its version {v} "
                       f"didn't move past {then}")
    return out


def versions(previous_path, manifest_path):
    previous = None if previous_path == "-" else json.loads(Path(previous_path).read_text(encoding="utf-8"))
    now = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    faults = version_faults(previous, now)
    for f in faults:
        print(f"::error::{f}")
    if faults:
        sys.exit(1)
    print(f"{now['release']} is numbered by the rule, and every layer that changed moved its version")


UNRELEASED = re.compile(r"^## Unreleased[ \t]*\n", re.M)


def roll(version, date, text):
    """`text`, a CHANGES.md, with its `## Unreleased` section dated as release `version`'s own,
    `## <version> (<date>)`, under a new empty `## Unreleased`; as it is when the version has its
    section already."""
    if re.search(rf"^## {re.escape(version)}\b", text, re.M):
        return text
    found = UNRELEASED.search(text)
    if not found:
        refuse("CHANGES.md has no `## Unreleased` section to date")
    return text[: found.start()] + f"## Unreleased\n\n## {version} ({date})\n" + text[found.end():]


def roll_file(version, date=None):
    date = date or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    path = Path("CHANGES.md")
    before = path.read_text(encoding="utf-8")
    after = roll(version.lstrip("v"), date, before)
    if after == before:
        print(f"CHANGES.md has {version}'s section already")
        return
    path.write_text(after, encoding="utf-8")
    print(f"CHANGES.md: `## Unreleased` dated as {version.lstrip('v')} ({date})")


def layer_of(path, base_packs):
    """The layer whose own files `path` (from the world's folder) is one of: a patch's folder is the
    patch's, the base's packs and the world's own files the base's; `None` for a file no layer's
    digest reads (the notes, the workflow)."""
    parts = path.split("/")
    if parts[0] == "patches" and len(parts) > 2:
        return parts[1]
    if path in ("world.toml", "world.lock", "FEATURES.toml"):
        return "base"
    if any(path == p or path.startswith(p.rstrip("/") + "/") for p in base_packs):
        return "base"
    return None


def changed_files(previous):
    """The files changed since the release before's tag, or `None` when its tag isn't here."""
    if not previous:
        return None
    r = subprocess.run(["git", "diff", "--name-only", "--no-renames", f"{previous['release']}..HEAD"],
                       capture_output=True, text=True)
    return r.stdout.splitlines() if r.returncode == 0 else None


def more(n):
    return f"{n} more layer" + ("" if n == 1 else "s")


def notes_for(m, previous, changes_text=None, log=None, files=None, base_packs=None):
    """The release's notes: CHANGES.md's section for its version when it has one; the layers whose
    packs this release makes, the other layers whose own files changed, and how many more moved
    only because a layer below them changed; and the commits since the release before."""
    tag = m["release"]
    parts = []
    if changes_text is None:
        changes_text = Path("CHANGES.md").read_text(encoding="utf-8") if Path("CHANGES.md").is_file() else ""
    found = re.search(rf"^## {re.escape(version_of(m))}\b.*?\n(.*?)(?=^## |\Z)", changes_text, re.M | re.S)
    if found and found.group(1).strip():
        parts.append(found.group(1).strip())
    was = {l["id"]: l for l in (previous or {}).get("layers", [])}
    moved = [l for l in m["layers"]
             if l["id"] not in was or was[l["id"]].get("digest") is None
             or was[l["id"]].get("digest") != l.get("digest")]
    packed = [l for l in m["layers"] if l["pack"] and l["pack"]["release"] == tag]
    lines = []
    if packed:
        lines.append("Packs in this release: "
                     + ", ".join(f"{l['pack']['asset']} ({l['id']})" for l in packed) + ".")
    else:
        lines.append("No new packs in this release.")
    # Packs of earlier releases whose world SQL this one zips, each zip once.
    zipped, seen = [], set()
    for l in m["layers"]:
        p = l["pack"] or {}
        z = p.get("world_sql") or {}
        if z.get("release") == tag and p["release"] != tag and z["asset"] not in seen:
            seen.add(z["asset"])
            zipped.append(l)
    if zipped:
        lines.append("World SQL zipped in this release for packs of earlier ones: "
                     + ", ".join(f"{l['pack']['world_sql']['asset']} ({l['id']})" for l in zipped) + ".")
    if previous:
        if files is None:
            files = changed_files(previous)
        if base_packs is None:
            world = Path("world.toml")
            base_packs = tomllib.load(open(world, "rb")).get("packs", []) if world.is_file() else []
        named = {l["id"] for l in packed}
        rest = [l for l in moved if l["id"] not in named]
        if files is None:
            if rest:
                lines.append(f"{more(len(rest))} changed, in {'its' if len(rest) == 1 else 'their'} own files "
                             f"or a layer's below {'it' if len(rest) == 1 else 'them'}.")
        else:
            own = {layer_of(f, base_packs) for f in files}
            mine = [l["id"] for l in rest if l["id"] in own or l["id"] not in was]
            if mine:
                shown = mine[:12] + ([f"and {len(mine) - 12} more"] if len(mine) > 12 else [])
                lines.append(f"Changed in their own files: {', '.join(shown)}.")
            below = len(rest) - len(mine)
            if below:
                lines.append(f"{more(below)} changed only because a layer below "
                             f"{'it' if below == 1 else 'them'} did.")
    if previous and (m.get("land") or {}).get("digest") != (previous.get("land") or {}).get("digest"):
        lines.append("The land's recipe changed: a host builds its land again.")
    lines.append("`manifest.json` names every layer of the world, its digest, its version and the release "
                 "holding its pack.")
    parts.append(" ".join(lines))
    if log is None and previous:
        log = subprocess.run(
            ["git", "log", "--no-merges", "--format=- %s", f"{previous['release']}..HEAD"],
            capture_output=True, text=True,
        ).stdout.strip().splitlines()
    if log:
        parts.append("Changes:\n" + "\n".join(log[:40]) + (f"\n- and {len(log) - 40} more" if len(log) > 40 else ""))
    return "\n\n".join(parts) + "\n"


def notes(previous_path, manifest_path):
    previous = None if previous_path == "-" else json.loads(Path(previous_path).read_text(encoding="utf-8"))
    print(notes_for(json.loads(Path(manifest_path).read_text(encoding="utf-8")), previous), end="")

def zipped_sql(zip_path, layer_id):
    """The SHA-256 and size of the world SQL `<layer>.world.sql` the zip at `zip_path` holds, read as
    it is unzipped; None when it holds no such file."""
    want = f"{layer_id}.world.sql"
    with zipfile.ZipFile(zip_path) as z:
        names = [n for n in z.namelist() if n.rsplit("/", 1)[-1] == want]
        if not names:
            return None
        h, size = hashlib.sha256(), 0
        with z.open(names[0]) as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
                size += len(block)
    return h.hexdigest(), size


def release_files(m, release):
    """Every file the manifest `m` says this release holds is in the folder `release`, and nothing
    else: each pack as the manifest hashes it, its SQL beside it, each world SQL zip holding the SQL
    the manifest names (the zip's own bytes depend on the compressor, so the SQL is checked), and the
    land's recipe as the manifest hashes it, when the release carries one."""
    tag = m["release"]
    expected = {"manifest.json", "SHA256SUMS"}
    zips = set()

    def hashed(asset, sha, what):
        if not asset or "/" in asset or "\\" in asset:
            refuse(f"the manifest names {what} {asset!r}")
        path = release / asset
        if not path.is_file():
            refuse(f"the manifest names {asset} in {tag}, and it wasn't made")
        if sha256_of(path) != sha:
            refuse(f"{asset} isn't the {what} the manifest hashes")
        expected.add(asset)

    for layer in m["layers"]:
        p = layer["pack"]
        if p is None:
            continue
        if p["release"] == tag:
            hashed(p["asset"], p["sha256"], "pack")
            expected.update(p["sql"])
        z = p.get("world_sql")
        if z and z["release"] == tag and z["asset"] not in zips:
            zips.add(z["asset"])
            path = release / z["asset"]
            if not path.is_file():
                refuse(f"the manifest names {z['asset']} in {tag}, and it wasn't made")
            if zipped_sql(path, layer["id"]) != (z["sha256"], z["size"]):
                refuse(f"{z['asset']} doesn't hold the world SQL the manifest names")
            expected.add(z["asset"])
    recipe = (m.get("land") or {}).get("recipe")
    if recipe:
        hashed(recipe["asset"], recipe["sha256"], "land recipe")
    files = {p.name for p in release.iterdir() if p.is_file()}
    if files != expected:
        refuse(f"the release folder holds {sorted(files)}, the manifest names {sorted(expected)}")


def verify(builder, release, rustc_said, manifest_sha=""):
    t, builder, release = pins(), Path(builder), Path(release)
    pinned = t["builder"]

    head = subprocess.run(
        ["git", "-C", str(builder), "rev-parse", "HEAD"], capture_output=True, text=True
    ).stdout.strip()
    if head != pinned["commit"]:
        refuse(f"the builder is at {head}, release.toml pins {pinned['commit']}")
    lock = hashlib.sha256((builder / "Cargo.lock").read_bytes()).hexdigest()
    if lock != pinned["cargo_lock_sha256"]:
        refuse(f"the builder's Cargo.lock is {lock}, release.toml pins {pinned['cargo_lock_sha256']}")
    if rustc_said.strip() != pinned["toolchain"]:
        refuse(f"built with {rustc_said.strip()}, release.toml pins {pinned['toolchain']}")

    manifest_path = release / "manifest.json"
    if not manifest_path.is_file():
        refuse("no manifest.json was made")
    found = sha256_of(manifest_path)
    if manifest_sha and found != manifest_sha:
        refuse(f"the manifest is {found}, the tag states {manifest_sha}: nothing published")
    m = json.loads(manifest_path.read_text(encoding="utf-8"))
    if m["world"] != world_key():
        refuse(f"the manifest is of {m['world']}, not {world_key()}")
    tag = m["release"]
    if m.get("builder") != pinned["commit"]:
        refuse(f"the manifest says it was built by {m.get('builder')}, release.toml pins {pinned['commit']}")

    release_files(m, release)

    previous_path = Path("previous") / "manifest.json"
    previous = json.loads(previous_path.read_text(encoding="utf-8")) if previous_path.is_file() else None
    (release / "release-notes.md").write_text(notes_for(m, previous), encoding="utf-8")
    print(f"{tag}: manifest {found}" + (", as the tag states" if manifest_sha else " (a dry run: no tag)"))


if __name__ == "__main__":
    if sys.argv[1:2] == ["published"] and len(sys.argv) == 4:
        published(*sys.argv[2:])
    elif sys.argv[1:2] == ["pin"]:
        pin()
    elif sys.argv[1:2] == ["verify"] and len(sys.argv) in (5, 6):
        verify(*sys.argv[2:])
    elif sys.argv[1:2] == ["versions"] and len(sys.argv) == 4:
        versions(*sys.argv[2:])
    elif sys.argv[1:2] == ["roll"] and len(sys.argv) in (3, 4):
        roll_file(*sys.argv[2:])
    elif sys.argv[1:2] == ["notes"] and len(sys.argv) == 4:
        notes(*sys.argv[2:])
    else:
        sys.exit(__doc__)
