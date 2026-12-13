import csv
import io
import json
import os
import re
import struct
import subprocess
import unittest
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

from core.runtime import PLUGIN_NAME

ROOT = Path(__file__).resolve().parents[1]
CSV = "docs/command-mappings.csv"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


class RepoInvariants(unittest.TestCase):
    def test_metadata_and_readmes(self):
        text = (ROOT / "metadata.yaml").read_text("utf-8")
        fields = dict(re.findall(r"^(\w+): (.+)$", text, re.MULTILINE))
        self.assertEqual(fields["name"], PLUGIN_NAME)
        self.assertEqual(fields["repo"], f"https://github.com/xiangerwu/{PLUGIN_NAME}")
        self.assertRegex(fields["version"], r"^\d+\.\d+\.\d+$")
        for path in ROOT.glob("README*.md"):
            readme = path.read_text("utf-8")
            self.assertIn(fields["astrbot_version"].strip("'\""), readme)
            version = re.search(
                r"^(?:### |Version |版本 )(\d+\.\d+\.\d+)", readme, re.MULTILINE
            )
            self.assertIsNotNone(version, path)
            self.assertEqual(version[1], fields["version"], path)
            self.assertRegex(readme, r"\b114 (?:筆對照|mappings)")
        schema = json.loads((ROOT / "_conf_schema.json").read_text("utf-8"))
        self.assertIs(schema["webui_traditional_enabled"]["default"], False)

    def test_mappings_and_catalog(self):
        with (ROOT / CSV).open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream, strict=True)
            self.assertEqual(
                reader.fieldnames,
                [
                    "plugin",
                    "version",
                    "kind",
                    "original",
                    "traditional",
                    "evidence",
                    "note",
                ],
            )
            rows = list(reader)
        self.assertEqual(
            Counter(r["kind"] for r in rows),
            {"registered_command": 51, "existing_alias": 4, "manual_keyword": 59},
        )
        keys = set()
        expected = []
        for row in rows:
            self.assertNotIn(None, row)
            self.assertTrue(all(row.values()), row)
            versions = tuple(v.removeprefix("v") for v in row["version"].split("|"))
            self.assertEqual(len(versions), len(set(versions)))
            for version in versions:
                self.assertRegex(version, r"^\d+\.\d+\.\d+(?:[-+][\w.]+)?$")
                key = row["plugin"], version, row["original"]
                self.assertNotIn(key, keys)
                keys.add(key)
            left, right = row["original"], row["traditional"]
            self.assertEqual(len(left.split()), len(right.split()))
            expected.append((versions, left, right))
        catalog = ROOT / "docs/command-catalog.md"
        if catalog.exists():
            text = catalog.read_text("utf-8")
            self.assertIn(f"共 {len(rows)} 筆", text)
            actual = []
            for section in re.split("^## ", text, flags=re.MULTILINE)[1:]:
                title, body = section.split("\n", 1)
                versions = tuple(
                    v.removeprefix("v") for v in title.rsplit(" ", 1)[1].split("、")
                )
                for line in body.splitlines():
                    if line.startswith("|") and "`" in line:
                        left, right = re.findall("`([^`]+)`", line)
                        actual.append((versions, left, right))
            self.assertCountEqual(actual, expected)

    def test_markdown_links(self):
        prefix = f"https://github.com/xiangerwu/{PLUGIN_NAME}/blob/main/"
        for name in git("ls-files", "-z", "*.md").decode().split("\0")[:-1]:
            path = ROOT / name
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text("utf-8")):
                base = ROOT if link.startswith(prefix) else path.parent
                url = urlsplit(link.removeprefix(prefix))
                if not url.scheme and not url.netloc and url.path:
                    target = (base / unquote(url.path)).resolve()
                    self.assertTrue(
                        target.is_relative_to(ROOT) and target.exists(), (name, link)
                    )

    def test_tracked_files(self):
        files = set(git("ls-files", "-z").decode().split("\0")[:-1])
        docs = {
            "CHANGELOG.md",
            "README.md",
            "README.en.md",
            "docs/command-catalog.md",
            CSV,
            "docs/webui.md",
        }
        self.assertTrue(docs <= files, docs - files)
        for path in files - docs:
            self.assertRegex(
                path,
                r"^(?:\.gitignore|LICENSE|main\.py|metadata\.yaml|requirements\.txt|_conf_schema\.json|logo\.png|assets/intro\.png|core/\w+\.py|tests/test_\w+\.py)$",
            )

    def test_release_archive(self):
        prefix = PLUGIN_NAME + "/"
        data = git(
            "archive",
            "--format=zip",
            f"--prefix={prefix}",
            "HEAD",
            "--",
            ".",
            ":(exclude)tests",
            ":(exclude).gitignore",
        )
        self.assertLessEqual(len(data), 16 * 1024**2)
        with ZipFile(io.BytesIO(data)) as archive:
            files = {
                n.removeprefix(prefix)
                for n in archive.namelist()
                if not n.endswith("/")
            }
            expected = set(
                git("ls-tree", "-r", "--name-only", "HEAD").decode().splitlines()
            )
            self.assertEqual(
                files,
                {
                    p
                    for p in expected
                    if not p.startswith("tests/") and p != ".gitignore"
                },
            )
            self.assertTrue(
                {
                    "main.py",
                    "metadata.yaml",
                    "_conf_schema.json",
                    "requirements.txt",
                    "core/runtime.py",
                    "README.md",
                    "LICENSE",
                    "logo.png",
                    "assets/intro.png",
                    CSV,
                }
                <= files
            )
            # Git archive applies the host's checkout line endings on Windows.
            self.assertTrue(all(n.startswith(prefix) for n in archive.namelist()))
            self.assertEqual(
                archive.read(prefix + CSV).splitlines(),
                git("show", "HEAD:" + CSV).splitlines(),
            )
            self.assertIn(
                b"opencc-python-reimplemented",
                archive.read(prefix + "requirements.txt"),
            )

    def test_artwork(self):
        for name, ratio, color in [
            ("logo.png", (1, 1), 6),
            ("assets/intro.png", (3, 2), 2),
        ]:
            header = (ROOT / name).read_bytes()[:26]
            self.assertTrue(header.startswith(b"\x89PNG\r\n\x1a\n"))
            w, h, depth, kind = struct.unpack(">IIBB", header[16:])
            self.assertEqual(w * ratio[1], h * ratio[0])
            self.assertEqual((depth, kind), (8, color))

    @unittest.skipUnless(os.getenv("ASTRBOT_REFERENCE"), "External reference required")
    def test_pulse_sources(self):
        root = Path(os.environ["ASTRBOT_REFERENCE"])
        for name, blob in [
            ("main", "ec9e3a9e01be4a844d3393775a7f3c41533f7de1"),
            ("card_renderer", "f851119b960a2d6c8163ea46ced511eae6ffeaa3"),
        ]:
            self.assertEqual(
                git("hash-object", str((root / f"codex-pulse-{name}.py").resolve()))
                .decode()
                .strip(),
                blob,
            )
