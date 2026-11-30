"""Tests of release-check.py: the version rule, a changed pack that must move its version, the tag's
manifest line, the notes, and the files a release holds.

    python3 -B -m unittest discover -s .github/workflows
"""
import copy, importlib.util, json, os, shutil, subprocess, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("release_check", HERE / "release-check.py")
rc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc)


def layer(id, digest, version, written=False, pack=None):
    return {"id": id, "dataset_id": "0" * 32, "era": "launch", "written": written, "digest": digest,
            "version": version, "pack": pack}


def pack(release, asset, sha):
    return {"release": release, "asset": asset, "sha256": sha, "size": 1, "sql": []}


def manifest(release, layers, format_version=1, land=None, previous=None):
    return {"format": 2, "world": "w", "release": release, "version": release[1:], "previous": previous,
            "format_version": format_version, "builder": "b", "land": land, "layers": layers}


V1 = manifest("v0.1.0", [
    layer("base", "a", "0.1.0", True, pack("v0.1.0", "base.pack", "s1")),
    layer("2000-01-x", "b", "0.1.0"),
])


class Rule(unittest.TestCase):
    def test_the_first_release_is_0_1_0(self):
        self.assertEqual(rc.next_version(None, V1)[0], "0.1.0")

    def test_each_kind_of_change_moves_its_number(self):
        def with_(f):
            m = copy.deepcopy(V1)
            f(m)
            return rc.next_version(V1, m)[0]
        self.assertIsNone(with_(lambda m: None), "nothing changed")
        self.assertEqual(with_(lambda m: m.update(format_version=2)), "1.0.0")
        self.assertEqual(with_(lambda m: m["layers"].append(layer("2000-02-y", "c", "0.2.0"))), "0.2.0")
        self.assertEqual(with_(lambda m: m["layers"].pop()), "0.2.0")
        self.assertEqual(with_(lambda m: m["layers"][1].update(written=True)), "0.2.0")
        self.assertEqual(with_(lambda m: m["layers"][1].update(digest="B")), "0.1.1")
        self.assertEqual(with_(lambda m: m.update(land={"digest": "l"})), "0.1.1")

    def test_a_manifest_before_digests_moves_every_layer(self):
        old = copy.deepcopy(V1)
        for l in old["layers"]:
            del l["digest"], l["version"]
        del old["version"], old["format_version"]
        self.assertEqual(rc.next_version(old, V1)[0], "0.1.1")


class Faults(unittest.TestCase):
    def next(self):
        m = copy.deepcopy(V1)
        m.update(release="v0.1.1", version="0.1.1", previous="v0.1.0")
        m["layers"][1].update(digest="B", version="0.1.1")
        return m

    def test_a_release_by_the_rule_passes(self):
        self.assertEqual(rc.version_faults(V1, self.next()), [])
        self.assertEqual(rc.version_faults(None, V1), [])

    def test_a_changed_pack_that_kept_its_version_is_refused(self):
        m = self.next()
        m["layers"][0]["pack"] = pack("v0.1.1", "base.pack", "s2")
        faults = rc.version_faults(V1, m)
        self.assertTrue(any(f.startswith("base: its pack changed since v0.1.0") for f in faults), faults)

    def test_a_version_off_the_rule_and_nothing_to_release_are_refused(self):
        m = self.next()
        m.update(release="v0.2.0", version="0.2.0")
        self.assertTrue(any("should be v0.1.1" in f for f in rc.version_faults(V1, m)))
        same = copy.deepcopy(V1)
        same.update(release="v0.1.1", version="0.1.1")
        self.assertTrue(any("nothing to release" in f for f in rc.version_faults(V1, same)))

    def test_a_layer_version_after_the_release_is_refused(self):
        m = self.next()
        m["layers"][0]["version"] = "0.3.0"
        self.assertTrue(any(f.startswith("base: version 0.3.0") for f in rc.version_faults(V1, m)))


class Tag(unittest.TestCase):
    def test_the_manifest_line_is_read_from_the_tags_message(self):
        sha = "ab" * 32
        self.assertEqual(rc.manifest_of(f"v0.1.0\n\nmanifest.json sha256 {sha}\n"), sha)
        self.assertIsNone(rc.manifest_of("v0.1.0\n"))
        self.assertIsNone(rc.manifest_of(f"manifest.json sha256 {sha[:-1]}\n"))

    def test_an_annotated_tags_message_is_read_and_a_light_one_has_none(self):
        root = Path(tempfile.mkdtemp(prefix="release-check-"))
        was = os.getcwd()
        try:
            env = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
                   "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
            run = lambda *a: subprocess.run(["git", *a], cwd=root, env=env, check=True, capture_output=True)
            run("init", "-q", "-b", "main")
            run("commit", "-q", "--allow-empty", "-m", "x")
            run("tag", "-a", "v0.1.0", "-m", "v0.1.0", "-m", "manifest.json sha256 " + "cd" * 32)
            run("tag", "v0.1.1")
            os.chdir(root)
            self.assertEqual(rc.manifest_of(rc.tag_message("v0.1.0")), "cd" * 32)
            self.assertEqual(rc.tag_message("v0.1.1"), "")
        finally:
            os.chdir(was)
            shutil.rmtree(root, ignore_errors=True)


class Notes(unittest.TestCase):
    def test_the_notes_name_the_changed_layers_the_new_packs_and_the_changes(self):
        m = copy.deepcopy(V1)
        m.update(release="v0.1.1", version="0.1.1")
        m["layers"][1].update(digest="B", version="0.1.1", pack=pack("v0.1.1", "2000-01-x.pack", "s3"))
        text = rc.notes_for(m, V1, changes_text="## 0.1.1\n\n- Fixed a door.\n\n## 0.1.0\n\n- First.\n",
                            log=["- rows: a door"])
        self.assertIn("- Fixed a door.", text)
        self.assertNotIn("First.", text)
        self.assertIn("Layers changed: 2000-01-x.", text)
        self.assertIn("Packs in this release: 2000-01-x.pack.", text)
        self.assertIn("Changes:\n- rows: a door", text)


class Files(unittest.TestCase):
    """A release folder holds the files its manifest names, each as it hashes them: the packs, their
    SQL and the land's recipe, and nothing else."""

    def folder(self, files):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d)
        for name, body in files.items():
            (d / name).write_bytes(body)
        return d

    def refused(self, m, d):
        with self.assertRaises(SystemExit):
            rc.release_files(m, d)

    def test_a_release_carrying_its_land_recipe_names_and_hashes_it(self):
        sha = lambda b: __import__("hashlib").sha256(b).hexdigest()
        files = {"manifest.json": b"{}", "SHA256SUMS": b"", "base.pack": b"p", "land-recipe.json": b"r"}
        m = manifest("v0.1.1", [layer("base", "a", "0.1.1", True, pack("v0.1.1", "base.pack", sha(b"p")))],
                     land={"digest": "l", "recipe": {"asset": "land-recipe.json", "sha256": sha(b"r")}})
        rc.release_files(m, self.folder(files))
        # The recipe changed after the manifest was made, or left out of the manifest: refused.
        self.refused(m, self.folder({**files, "land-recipe.json": b"another"}))
        bare = copy.deepcopy(m)
        bare["land"] = {"digest": "l"}
        self.refused(bare, self.folder(files))
        # A manifest naming a recipe the release lacks, or one outside the folder: refused.
        self.refused(m, self.folder({k: v for k, v in files.items() if k != "land-recipe.json"}))
        outside = copy.deepcopy(m)
        outside["land"]["recipe"]["asset"] = "../land-recipe.json"
        self.refused(outside, self.folder(files))


if __name__ == "__main__":
    unittest.main()
