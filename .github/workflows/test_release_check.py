"""Tests of release-check.py: the version rule, a changed pack that must move its version, the tag's
manifest line, a release published already, the notes, and the files a release holds.

    python3 -B -m unittest discover -s .github/workflows
"""
import copy, hashlib, importlib.util, json, os, shutil, subprocess, sys, tempfile, unittest, zipfile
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
        self.assertEqual(with_(lambda m: m.update(format_version=2)), "0.2.0", "before 1.0")
        later, grown = copy.deepcopy(V1), copy.deepcopy(V1)
        later.update(release="v1.4.2", version="1.4.2")
        grown.update(format_version=2)
        self.assertEqual(rc.next_version(later, grown)[0], "2.0.0", "from 1.0 on")
        self.assertEqual(with_(lambda m: m["layers"].append(layer("2000-02-y", "c", "0.2.0"))), "0.2.0")
        self.assertEqual(with_(lambda m: m["layers"].pop()), "0.2.0")
        self.assertEqual(with_(lambda m: m["layers"][1].update(written=True)), "0.2.0")
        self.assertEqual(with_(lambda m: m["layers"][1].update(digest="B")), "0.1.1")
        self.assertEqual(with_(lambda m: m.update(land={"digest": "l"})), "0.1.1")
        rows = lambda r: lambda m: m["layers"][0]["pack"].update(table_rows=r)
        self.assertEqual(with_(rows("t")), "0.1.1", "its pack comes to carry table rows")

    def test_a_packs_table_rows_count_as_the_builder_counts_them(self):
        with_rows = copy.deepcopy(V1)
        with_rows["layers"][0]["pack"]["table_rows"] = "t"
        same = copy.deepcopy(with_rows)
        self.assertIsNone(rc.next_version(with_rows, same)[0], "the same rows: nothing changed")
        same["layers"][0]["pack"]["table_rows"] = "u"
        self.assertEqual(rc.next_version(with_rows, same)[0], "0.1.1", "other rows")
        self.assertEqual(rc.with_table_rows(with_rows["layers"][0]), "a table rows t")
        self.assertEqual(rc.with_table_rows(V1["layers"][1]), "b", "no pack, no rows")

    def test_packs_zipped_for_the_first_time_are_a_patch_that_moves_no_layers_version(self):
        zipped = copy.deepcopy(V1)
        zipped["release"], zipped["version"] = "v0.1.1", "0.1.1"
        zipped["layers"][0]["pack"]["world_sql"] = {
            "release": "v0.1.1", "asset": "base.world.sql.zip", "sha256": "z", "size": 1}
        self.assertEqual(rc.next_version(V1, zipped), ("0.1.1", "patch: the packs' world SQL zipped"))
        self.assertEqual(rc.version_faults(V1, zipped), [], "no layer's version moves")
        self.assertIsNone(rc.next_version(zipped, copy.deepcopy(zipped))[0], "zipped before: nothing")
        self.assertTrue(rc.sql_zipped(manifest("v0.1.0", [layer("base", "a", "0.1.0")])), "no packs")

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


class Files(unittest.TestCase):
    """The files a release holds: each pack it makes with its SQL, and each world SQL zip it makes,
    holding the SQL the manifest names; nothing else."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        self.sql = b"-- the world\n"
        with zipfile.ZipFile(self.dir / "base.world.sql.zip", "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("base.world.sql", self.sql)
        for name in ("manifest.json", "SHA256SUMS"):
            (self.dir / name).write_text("x")
        self.m = copy.deepcopy(V1)
        self.m["release"] = "v0.1.1"
        self.m["layers"][0]["pack"]["world_sql"] = {
            "release": "v0.1.1", "asset": "base.world.sql.zip",
            "sha256": hashlib.sha256(self.sql).hexdigest(), "size": len(self.sql)}

    def test_a_zip_holding_the_sql_named_is_the_releases_only_file(self):
        rc.release_files(self.m, self.dir)

    def test_a_zip_holding_other_sql_or_a_file_not_named_is_refused(self):
        self.m["layers"][0]["pack"]["world_sql"]["sha256"] = "0" * 64
        with self.assertRaises(SystemExit):
            rc.release_files(self.m, self.dir)
        self.setUp()
        (self.dir / "stray.txt").write_text("x")
        with self.assertRaises(SystemExit):
            rc.release_files(self.m, self.dir)

    def test_the_notes_name_the_zips_made_for_earlier_packs(self):
        notes = rc.notes_for(self.m, V1, changes_text="", log="", files=[], base_packs=set())
        self.assertIn("World SQL zipped in this release for packs of earlier ones: base.world.sql.zip (base).", notes)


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


class Published(unittest.TestCase):
    def test_only_the_tags_published_release_leaves_nothing_to_do(self):
        said = lambda tag, draft: json.dumps({"tagName": tag, "isDraft": draft})
        self.assertTrue(rc.published_already("v0.1.1", said("v0.1.1", False)))
        self.assertFalse(rc.published_already("v0.1.1", said("v0.1.1", True)), "a draft is built")
        self.assertFalse(rc.published_already("v0.1.1", said("v0.1.0", False)), "another tag's")

    def test_no_release_and_anything_unreadable_are_built(self):
        for said in ["", "release not found", "HTTP 502: Bad Gateway", "null", "[]",
                     json.dumps({"tagName": "v0.1.1"}), json.dumps({"tagName": "v0.1.1", "isDraft": "false"})]:
            self.assertFalse(rc.published_already("v0.1.1", said), said)

    def test_the_answer_is_written_to_the_workflows_output(self):
        root = Path(tempfile.mkdtemp(prefix="release-check-"))
        out = root / "output"
        try:
            for said, want in [(json.dumps({"tagName": "v0.1.1", "isDraft": False}), "done=true\n"),
                               ("", "done=false\n")]:
                out.write_text("", encoding="utf-8")
                r = subprocess.run([sys.executable, "-B", str(HERE / "release-check.py"), "published", "v0.1.1", said],
                                   env={**os.environ, "GITHUB_OUTPUT": str(out)}, capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertEqual(out.read_text(encoding="utf-8"), want)
        finally:
            shutil.rmtree(root, ignore_errors=True)


class Notes(unittest.TestCase):
    def test_the_notes_name_the_changed_layers_the_new_packs_and_the_changes(self):
        m = copy.deepcopy(V1)
        m.update(release="v0.1.1", version="0.1.1")
        m["layers"][1].update(digest="B", version="0.1.1", pack=pack("v0.1.1", "2000-01-x.pack", "s3"))
        text = rc.notes_for(m, V1, changes_text="## 0.1.1\n\n- Fixed a door.\n\n## 0.1.0\n\n- First.\n",
                            log=["- rows: a door"], files=["patches/2000-01-x/rows/door.toml"], base_packs=["base"])
        self.assertIn("- Fixed a door.", text)
        self.assertNotIn("First.", text)
        self.assertIn("Packs in this release: 2000-01-x.pack (2000-01-x).", text)
        self.assertNotIn("Changed in their own files", text, "a re-packed layer is named once")
        self.assertIn("Changes:\n- rows: a door", text)

    def test_a_new_base_names_its_pack_and_counts_the_layers_it_moved(self):
        """A change to the base moves every digest above it; the notes name the one pack made and the
        layer whose own files changed, and count the rest."""
        before = manifest("v0.1.0", [layer("base", "a", "0.1.0", True, pack("v0.1.0", "base.pack", "s1"))]
                          + [layer(f"2000-0{n}-x", f"b{n}", "0.1.0") for n in range(1, 5)]
                          + [layer("2005-02-c", "c", "0.1.0", True, pack("v0.1.0", "2005-02-c.pack", "s2"))])
        after = copy.deepcopy(before)
        after.update(release="v0.1.1", version="0.1.1")
        for l in after["layers"]:
            l.update(digest=l["digest"].upper(), version="0.1.1")
        after["layers"][0]["pack"] = pack("v0.1.1", "base.pack", "s3")
        text = rc.notes_for(after, before, changes_text="## Unreleased\n\n## 0.1.1 (2026-12-03)\n\n- Heavier maces.\n",
                            log=[], files=["base/weenie/00331.toml", "patches/2000-03-x/NOTES.md", "CHANGES.md"],
                            base_packs=["base"])
        self.assertIn("- Heavier maces.", text)
        self.assertIn("Packs in this release: base.pack (base).", text)
        self.assertIn("Changed in their own files: 2000-03-x.", text)
        self.assertIn("4 more layers changed only because a layer below them did.", text)
        self.assertNotIn("2005-02-c", text, "a checkpoint whose pack stands is only counted")
        self.assertNotIn("land", text)

    def test_without_the_release_befores_tag_the_moved_layers_are_counted(self):
        after = copy.deepcopy(V1)
        after.update(release="v0.1.1", version="0.1.1", land={"digest": "l2"})
        after["layers"][1].update(digest="B", version="0.1.1")
        before = copy.deepcopy(V1)
        before.update(release="v0.0.9-not-here", land={"digest": "l1"})
        text = rc.notes_for(after, before, changes_text="", log=[], base_packs=[])
        self.assertIn("No new packs in this release.", text)
        self.assertIn("1 more layer changed, in its own files or a layer's below it.", text)
        self.assertIn("The land's recipe changed", text)

    def test_a_file_is_its_layers_by_where_it_is(self):
        packs = ["base/library"]
        self.assertEqual(rc.layer_of("patches/2026-12-x/packs/q/rows.toml", packs), "2026-12-x")
        self.assertEqual(rc.layer_of("base/library/weenie/1.toml", packs), "base")
        self.assertEqual(rc.layer_of("world.toml", packs), "base")
        self.assertIsNone(rc.layer_of("CHANGES.md", packs))
        self.assertIsNone(rc.layer_of("base/README.md", packs), "not in the base's pack")
        self.assertIsNone(rc.layer_of("patches/README.md", packs))


class Roll(unittest.TestCase):
    """CHANGES.md's `## Unreleased` becomes the release's own dated section, as a product's release
    does, and a new empty one opens above it."""

    TEXT = "# Changes\n\n## Unreleased\n\n- Heavier maces.\n\n## 0.1.0\n\n- First.\n"

    def test_unreleased_is_dated_as_the_release(self):
        self.assertEqual(rc.roll("0.1.1", "2026-12-03", self.TEXT),
                         "# Changes\n\n## Unreleased\n\n## 0.1.1 (2026-12-03)\n\n- Heavier maces.\n\n## 0.1.0\n\n- First.\n")

    def test_a_version_with_its_section_is_left_and_no_unreleased_is_refused(self):
        rolled = rc.roll("0.1.1", "2026-12-03", self.TEXT)
        self.assertEqual(rc.roll("0.1.1", "2026-12-04", rolled), rolled)
        with self.assertRaises(SystemExit):
            rc.roll("0.1.1", "2026-12-03", "# Changes\n\n## 0.1.0\n\n- First.\n")

    def test_the_rolled_file_gives_the_notes_their_section(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d)
        (d / "CHANGES.md").write_text(self.TEXT, encoding="utf-8")
        cwd = os.getcwd()
        os.chdir(d)
        self.addCleanup(os.chdir, cwd)
        rc.roll_file("v0.1.1", "2026-12-03")
        m = copy.deepcopy(V1)
        m.update(release="v0.1.1", version="0.1.1")
        text = rc.notes_for(m, None, log=[])
        self.assertTrue(text.startswith("- Heavier maces.\n"), text)
        self.assertNotIn("First.", text)


class LandRecipe(unittest.TestCase):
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
        sha = lambda b: hashlib.sha256(b).hexdigest()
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
