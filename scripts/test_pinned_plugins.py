#!/usr/bin/env python3
"""Regression tests for scripts/pinned_plugins.py (REQ-003).

Pure tests run without submodules (the CI plan job has none checked out).
Source-contract tests skip unless the pinned submodule tree is present.

Run: python3 scripts/test_pinned_plugins.py -v
"""
from __future__ import annotations

import json
import re
import tempfile
import unittest
import zipfile
from pathlib import Path

import pinned_plugins as pp

EXPECTED = {
    "mace-guard",
    "faster-sleep",
    "enthusia-teleport",
    "warzone-duels",
    "enthusia-donor",
    "enthusia-donor-npcs",
    "enthusia-biomes",
}


def _write_jar(path: Path, entries: dict[str, str]) -> Path:
    with zipfile.ZipFile(path, "w") as jar:
        for name, body in entries.items():
            jar.writestr(name, body)
    return path


class RegistryTest(unittest.TestCase):
    def test_registry_covers_exactly_the_seven_pinned_plugins(self):
        names = [p.name for p in pp.PLUGINS]
        self.assertEqual(len(names), len(set(names)), "duplicate registry entry")
        self.assertEqual(set(names), EXPECTED)

    def test_matrix_is_valid_json_with_one_leg_per_plugin(self):
        matrix = json.loads(pp.matrix_json())
        legs = matrix["include"]
        self.assertEqual({leg["plugin"] for leg in legs}, EXPECTED)
        for leg in legs:
            self.assertIn(leg["jdk"], {"21", "25"})
            self.assertEqual(set(leg), {"plugin", "jdk"})

    def test_registry_matches_gitmodules_paths_and_urls(self):
        modules = pp.parse_gitmodules((pp.ROOT / ".gitmodules").read_text(encoding="utf-8"))
        for plugin in pp.PLUGINS:
            with self.subTest(plugin=plugin.name):
                self.assertIn(plugin.path, modules)
                self.assertEqual(modules[plugin.path], plugin.url)

    def test_registry_excludes_composite_members_and_private_display(self):
        settings = (pp.ROOT / "settings.gradle.kts").read_text(encoding="utf-8")
        composite = set(re.findall(r'includeBuild\("plugins/([^"]+)"\)', settings))
        self.assertTrue(composite, "settings.gradle.kts parse failed")
        for plugin in pp.PLUGINS:
            self.assertNotIn(plugin.name, composite)
            self.assertNotEqual(plugin.name, "enthusia-display")

    def test_unknown_plugin_is_rejected(self):
        with self.assertRaises(pp.PinnedPluginError):
            pp.plugin_by_name("enthusia-display")


class ParsingTest(unittest.TestCase):
    def test_parse_gitmodules(self):
        text = (
            '[submodule "plugins/a"]\n\tpath = plugins/a\n\turl = https://x/a.git\n'
            '[submodule "b"]\n\turl = https://x/b.git\n\tpath = plugins/b\n'
        )
        self.assertEqual(
            pp.parse_gitmodules(text),
            {"plugins/a": "https://x/a.git", "plugins/b": "https://x/b.git"},
        )

    def test_parse_java_major(self):
        self.assertEqual(pp.parse_java_major('openjdk version "21.0.5" 2024-10-15'), 21)
        self.assertEqual(pp.parse_java_major('openjdk version "25" 2025-09-16'), 25)
        self.assertEqual(pp.parse_java_major('java version "1.8.0_402"'), 8)
        with self.assertRaises(pp.PinnedPluginError):
            pp.parse_java_major("no version here")

    def test_parse_gitlink_requires_commit_mode(self):
        sha = "e18093c612eb0c7b58c29c229ac83c751fc97309"
        self.assertEqual(pp.parse_gitlink(f"160000 commit {sha}\tplugins/mace-guard"), sha)
        with self.assertRaises(pp.PinnedPluginError):
            pp.parse_gitlink(f"040000 tree {sha}\tplugins/mace-guard")
        with self.assertRaises(pp.PinnedPluginError):
            pp.parse_gitlink("")

    def test_normalize_url(self):
        self.assertEqual(
            pp.normalize_url("https://GitHub.com/wsg138/MaceGuard.git/"),
            pp.normalize_url("https://github.com/wsg138/MaceGuard"),
        )


class TestReportTest(unittest.TestCase):
    def _suite(self, directory: Path, name: str, tests: int, failures=0, errors=0, skipped=0):
        (directory / f"TEST-{name}.xml").write_text(
            f'<?xml version="1.0"?><testsuite name="{name}" tests="{tests}" '
            f'failures="{failures}" errors="{errors}" skipped="{skipped}"/>',
            encoding="utf-8",
        )

    def test_totals_are_summed_across_suites(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            self._suite(d, "A", 3, skipped=1)
            self._suite(d, "B", 4)
            summary = pp.summarize_test_reports(d, has_test_sources=True)
        self.assertEqual(summary, {"suites": 2, "tests": 7, "failures": 0, "errors": 0, "skipped": 1})

    def test_test_sources_without_reports_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(pp.PinnedPluginError):
                pp.summarize_test_reports(Path(tmp) / "missing", has_test_sources=True)

    def test_all_skipped_tests_fail_when_sources_exist(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            self._suite(d, "A", 3, skipped=3)
            with self.assertRaises(pp.PinnedPluginError):
                pp.summarize_test_reports(d, has_test_sources=True)

    def test_zero_executed_tests_fail_when_sources_exist(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            self._suite(d, "A", 0)
            with self.assertRaises(pp.PinnedPluginError):
                pp.summarize_test_reports(d, has_test_sources=True)

    def test_failures_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            self._suite(d, "A", 2, failures=1)
            with self.assertRaises(pp.PinnedPluginError):
                pp.summarize_test_reports(d, has_test_sources=True)

    def test_no_test_sources_reports_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(pp.summarize_test_reports(Path(tmp), has_test_sources=False))

    def test_has_test_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            self.assertFalse(pp.has_test_sources(d))
            (d / "src/test/resources").mkdir(parents=True)
            (d / "src/test/resources/x.yml").write_text("a: 1", encoding="utf-8")
            self.assertFalse(pp.has_test_sources(d))
            (d / "src/test/java/a").mkdir(parents=True)
            (d / "src/test/java/a/FooTest.java").write_text("class FooTest {}", encoding="utf-8")
            self.assertTrue(pp.has_test_sources(d))


class ArtifactTest(unittest.TestCase):
    def test_select_artifacts_skips_non_deployable_jars(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "target").mkdir()
            for name in (
                "Foo-1.0.jar",
                "original-Foo-1.0.jar",
                "Foo-1.0-sources.jar",
                "Foo-1.0-javadoc.jar",
                "Foo-1.0-tests.jar",
                "Foo-1.0-dev.jar",
            ):
                (d / "target" / name).write_bytes(b"x")
            selected = pp.select_artifacts(d, "target/Foo-*.jar")
        self.assertEqual([p.name for p in selected], ["Foo-1.0.jar"])

    def test_select_artifacts_requires_a_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(pp.PinnedPluginError):
                pp.select_artifacts(Path(tmp), "target/Foo-*.jar")

    def test_inspect_jar_accepts_descriptor_with_present_main_class(self):
        with tempfile.TemporaryDirectory() as tmp:
            jar = _write_jar(
                Path(tmp) / "ok.jar",
                {"plugin.yml": "name: Foo\nmain: 'a.b.Foo'\nversion: 1.0\n", "a/b/Foo.class": "x"},
            )
            self.assertEqual(pp.inspect_jar(jar), {"name": "Foo", "main": "a.b.Foo", "version": "1.0"})

    def test_inspect_jar_rejects_missing_main_class(self):
        with tempfile.TemporaryDirectory() as tmp:
            jar = _write_jar(Path(tmp) / "bad.jar", {"plugin.yml": "name: Foo\nmain: a.b.Foo\n"})
            with self.assertRaises(pp.PinnedPluginError):
                pp.inspect_jar(jar)

    def test_inspect_jar_rejects_missing_descriptor(self):
        with tempfile.TemporaryDirectory() as tmp:
            jar = _write_jar(Path(tmp) / "bad.jar", {"a/b/Foo.class": "x"})
            with self.assertRaises(pp.PinnedPluginError):
                pp.inspect_jar(jar)

    def test_inspect_jar_rejects_unexpanded_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            jar = _write_jar(
                Path(tmp) / "bad.jar",
                {"plugin.yml": "name: Foo\nmain: a.b.Foo\nversion: ${version}\n", "a/b/Foo.class": "x"},
            )
            with self.assertRaises(pp.PinnedPluginError):
                pp.inspect_jar(jar)


@unittest.skipUnless(
    all((pp.ROOT / p.path).joinpath(p.build_file).is_file() for p in pp.PLUGINS),
    "pinned submodules not checked out",
)
class PinnedSourceContractTest(unittest.TestCase):
    """Guards the registry against the real pinned build files."""

    def test_declared_tool_matches_pinned_build_files(self):
        for plugin in pp.PLUGINS:
            d = pp.ROOT / plugin.path
            with self.subTest(plugin=plugin.name):
                if plugin.tool == "maven-wrapper":
                    self.assertTrue((d / "mvnw").is_file())
                    self.assertTrue((d / ".mvn/wrapper/maven-wrapper.properties").is_file())
                elif plugin.tool == "maven":
                    self.assertTrue((d / "pom.xml").is_file())
                    self.assertFalse((d / "mvnw").is_file(), "upstream added mvnw; switch to maven-wrapper")
                else:
                    self.assertEqual(plugin.tool, "gradle-root-wrapper")
                    self.assertFalse(
                        (d / "gradle/wrapper/gradle-wrapper.jar").is_file(),
                        "upstream now ships a wrapper; build with it instead of the root wrapper",
                    )

    def test_jdk_matches_pinned_java_contract(self):
        for plugin in pp.PLUGINS:
            build = (pp.ROOT / plugin.path / plugin.build_file).read_text(encoding="utf-8")
            with self.subTest(plugin=plugin.name):
                enforced = re.search(r"<requireJavaVersion>\s*<version>\[(\d+),", build)
                if enforced:
                    self.assertEqual(plugin.jdk, int(enforced.group(1)))
                paper = re.search(r"<artifactId>paper-api</artifactId>\s*<version>([^<]+)</version>", build)
                if paper and re.match(r"2\d\.", paper.group(1)):
                    # Paper 26.x API jars are Java 25 class files.
                    self.assertGreaterEqual(plugin.jdk, 25)
                else:
                    self.assertEqual(plugin.jdk, 21)


if __name__ == "__main__":
    unittest.main()
