"""What release.yml checks, in one place it can be tried without a run.

release-check.py pin
    Reads release.toml. Refuses a tag that doesn't name its version, or an unset pin. Writes the pins,
    and the dumps the checkpoints pin (`<world>@<revision>`), to GITHUB_OUTPUT when set, else prints them.

release-check.py verify <converter checkout> <release folder> <what rustc -V said>
    Refuses unless the converter, its Cargo.lock and the compiler are the ones release.toml pins; the
    manifest is the hash release.toml states, of this world and this release; and every file the
    manifest says this release holds (each new pack and its SQL) is in the folder, each pack with the
    hash the manifest gives. Writes release-notes.md into the release folder.
"""
import hashlib, json, os, re, subprocess, sys, tomllib
from pathlib import Path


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


def pin():
    t = pins()
    version = t.get("version", "")
    if not version:
        refuse("release.toml doesn't set version")
    tag = f"v{version}"
    if os.environ.get("GITHUB_REF_TYPE") == "tag" and os.environ["GITHUB_REF_NAME"] != tag:
        refuse(f"the tag {os.environ['GITHUB_REF_NAME']} doesn't name release.toml's version {version}")
    wanted = {
        "converter.commit": t["converter"]["commit"],
        "converter.cargo_lock_sha256": t["converter"]["cargo_lock_sha256"],
        "converter.toolchain": t["converter"]["toolchain"],
        "manifest.sha256": t.get("manifest", {}).get("sha256", ""),
    }
    for name, value in wanted.items():
        if not value:
            refuse(f"release.toml doesn't set {name}")
    out = {
        "tag": tag,
        "version": version,
        "commit": t["converter"]["commit"],
        "toolchain": t["converter"]["toolchain"].split()[1],
        "dumps": " ".join(checkpoint_dumps()),
    }
    text = "".join(f"{k}={v}\n" for k, v in out.items())
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(text)
    else:
        print(text, end="")


def notes_for(version):
    """release.toml's version's section of CHANGES.md."""
    text = Path("CHANGES.md").read_text(encoding="utf-8")
    found = re.search(rf"^## {re.escape(version)}\b.*?\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not found or not found.group(1).strip():
        refuse(f"CHANGES.md has nothing under {version}")
    return found.group(1).strip()


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def verify(converter, release, rustc_said):
    t, converter, release = pins(), Path(converter), Path(release)
    pinned = t["converter"]
    tag = f"v{t['version']}"

    head = subprocess.run(
        ["git", "-C", str(converter), "rev-parse", "HEAD"], capture_output=True, text=True
    ).stdout.strip()
    if head != pinned["commit"]:
        refuse(f"the converter is at {head}, release.toml pins {pinned['commit']}")
    lock = hashlib.sha256((converter / "Cargo.lock").read_bytes()).hexdigest()
    if lock != pinned["cargo_lock_sha256"]:
        refuse(f"the converter's Cargo.lock is {lock}, release.toml pins {pinned['cargo_lock_sha256']}")
    if rustc_said.strip() != pinned["toolchain"]:
        refuse(f"built with {rustc_said.strip()}, release.toml pins {pinned['toolchain']}")

    manifest_path = release / "manifest.json"
    if not manifest_path.is_file():
        refuse("no manifest.json was made")
    found = sha256_of(manifest_path)
    if found != t["manifest"]["sha256"]:
        refuse(f"the manifest is {found}, release.toml states {t['manifest']['sha256']}: nothing published")
    m = json.loads(manifest_path.read_text(encoding="utf-8"))
    if m["world"] != world_key():
        refuse(f"the manifest is of {m['world']}, not {world_key()}")
    if m["release"] != tag:
        refuse(f"the manifest is of {m['release']}, not {tag}")

    # Every file the manifest says this release holds is here, each pack as the manifest hashes it.
    expected = {"manifest.json", "SHA256SUMS"}
    for layer in m["layers"]:
        p = layer["pack"]
        if p is None or p["release"] != tag:
            continue
        pack = release / p["asset"]
        if not pack.is_file():
            refuse(f"the manifest names {p['asset']} in {tag}, and it wasn't made")
        if sha256_of(pack) != p["sha256"]:
            refuse(f"{p['asset']} isn't the pack the manifest hashes")
        expected.add(p["asset"])
        expected.update(p["sql"])
    files = {p.name for p in release.iterdir() if p.is_file()}
    if files != expected:
        refuse(f"the release folder holds {sorted(files)}, the manifest names {sorted(expected)}")

    # The same inputs are meant to give the same bytes, but only the manifest's hash refuses: the record
    # kept here is of a build on another system, and it says nothing against a world that matches.
    record = Path("releases") / tag / "SHA256SUMS"
    if record.is_file() and record.read_bytes() != (release / "SHA256SUMS").read_bytes():
        print(f"::warning::SHA256SUMS differs from the one kept in {record}")

    new = sorted({l["pack"]["asset"] for l in m["layers"] if l["pack"] and l["pack"]["release"] == tag})
    (release / "release-notes.md").write_text(
        notes_for(t["version"])
        + "\n\n"
        + (f"Packs in this release: {', '.join(new)}. " if new else "No new packs in this release. ")
        + "`manifest.json` names every layer of the world, its dataset id and the release holding its pack.\n",
        encoding="utf-8",
    )
    print(f"{tag}: manifest {found}, as release.toml states; {len(new)} new packs")


if __name__ == "__main__":
    if sys.argv[1:2] == ["pin"]:
        pin()
    elif sys.argv[1:2] == ["verify"] and len(sys.argv) == 5:
        verify(*sys.argv[2:])
    else:
        sys.exit(__doc__)
