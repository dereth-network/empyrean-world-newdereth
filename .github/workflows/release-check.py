"""What release.yml checks, in one place it can be tried without a run.

release-check.py pin
    Reads release.toml's builder, and the tag: it names the version, `v<x.y.z>`, and its message
    holds the line `manifest.json sha256 <hex>`, the manifest the release must make. A run without a
    tag (by hand, on main) is a dry run of the next version. Refuses an unset pin, a tag that isn't
    a version and a tag with no manifest line. Writes the pins, and the dumps the checkpoints pin
    (`<world>@<revision>`), to GITHUB_OUTPUT when set, else prints them.

release-check.py verify <builder checkout> <release folder> <what rustc -V said> [<manifest sha256>]
    Refuses unless the builder, its Cargo.lock and the compiler are the ones release.toml pins; the
    manifest is the one the tag states (when one is given), of this world, built by the builder;
    and every file the manifest says this release holds (each new pack and its SQL) is in the
    folder, each pack with the hash the manifest gives. Writes release-notes.md into the release
    folder.

release-check.py versions <previous manifest.json, or -> <manifest.json>
    Refuses a release whose version isn't the rule's after the previous (the first is 0.1.0; the
    world's format_version grew: the major number; a layer added, taken away, moved, or newly
    written or unwritten: the minor; any other layer's digest or the land's: the patch; nothing
    changed: no release), and a layer whose pack or digest changed but whose version didn't move.
"""
import hashlib, json, os, re, subprocess, sys, tomllib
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


def shape(m):
    """What the version rule reads of a manifest: its format, each layer's id, whether it is written
    and its digest, and the land's digest."""
    land = m.get("land") or {}
    return (
        m.get("format_version") or 1,
        [(l["id"], bool(l.get("written")), l.get("digest")) for l in m["layers"]],
        land.get("digest"),
    )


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
        return f"{a + 1}.0.0", f"major: format_version {pf} to {nf}"
    if [l[0] for l in pl] != [l[0] for l in nl]:
        return f"{a}.{b + 1}.0", "minor: the layers changed"
    flipped = [n[0] for p, n in zip(pl, nl) if p[1] != n[1]]
    if flipped:
        return f"{a}.{b + 1}.0", f"minor: written or unwritten: {', '.join(flipped)}"
    changed = [n[0] for p, n in zip(pl, nl) if p[2] is None or p[2] != n[2]]
    if changed or pland != nland:
        return f"{a}.{b}.{c + 1}", "patch: layers or the land changed"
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


def notes_for(m, previous, changes_text=None, log=None):
    """The release's notes: CHANGES.md's section for its version when it has one, the layers that
    changed and the packs it holds, and the commits since the release before."""
    tag = m["release"]
    parts = []
    if changes_text is None:
        changes_text = Path("CHANGES.md").read_text(encoding="utf-8") if Path("CHANGES.md").is_file() else ""
    found = re.search(rf"^## {re.escape(version_of(m))}\b.*?\n(.*?)(?=^## |\Z)", changes_text, re.M | re.S)
    if found and found.group(1).strip():
        parts.append(found.group(1).strip())
    was = {l["id"]: l for l in (previous or {}).get("layers", [])}
    changed = [l["id"] for l in m["layers"]
               if l["id"] not in was or was[l["id"]].get("digest") is None
               or was[l["id"]].get("digest") != l.get("digest")]
    new = sorted({l["pack"]["asset"] for l in m["layers"] if l["pack"] and l["pack"]["release"] == tag})
    shown = changed[:12] + ([f"and {len(changed) - 12} more"] if len(changed) > 12 else [])
    parts.append(
        (f"Layers changed: {', '.join(shown)}. " if changed else "")
        + (f"Packs in this release: {', '.join(new)}. " if new else "No new packs in this release. ")
        + "`manifest.json` names every layer of the world, its digest, its version and the release holding its pack."
    )
    if log is None and previous:
        log = subprocess.run(
            ["git", "log", "--no-merges", "--format=- %s", f"{previous['release']}..HEAD"],
            capture_output=True, text=True,
        ).stdout.strip().splitlines()
    if log:
        parts.append("Changes:\n" + "\n".join(log[:40]) + (f"\n- and {len(log) - 40} more" if len(log) > 40 else ""))
    return "\n\n".join(parts) + "\n"


def release_files(m, release):
    """Every file the manifest `m` says this release holds is in the folder `release`, and nothing
    else: each pack as the manifest hashes it, its SQL, and the land's recipe as the manifest hashes
    it, when the release carries one."""
    tag = m["release"]
    expected = {"manifest.json", "SHA256SUMS"}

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
        if p is None or p["release"] != tag:
            continue
        hashed(p["asset"], p["sha256"], "pack")
        expected.update(p["sql"])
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
    if sys.argv[1:2] == ["pin"]:
        pin()
    elif sys.argv[1:2] == ["verify"] and len(sys.argv) in (5, 6):
        verify(*sys.argv[2:])
    elif sys.argv[1:2] == ["versions"] and len(sys.argv) == 4:
        versions(*sys.argv[2:])
    else:
        sys.exit(__doc__)
