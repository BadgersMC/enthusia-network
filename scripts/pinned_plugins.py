#!/usr/bin/env python3
"""Verify, test and package the pinned standalone plugins (REQ-020).

These public submodules are outside the Gradle composite and outside
scripts/build-all.*. This helper is shared by
.github/workflows/pinned-plugins.yml and local runs so both execute the same
pin check, test-enabled build and artifact inspection.

Usage:
  python3 scripts/pinned_plugins.py list
  python3 scripts/pinned_plugins.py matrix
  python3 scripts/pinned_plugins.py verify-pin <plugin>
  python3 scripts/pinned_plugins.py build <plugin>
  python3 scripts/pinned_plugins.py all            # verify-pin + build, every plugin

JDK selection: JAVA_HOME_<N>_X64, JAVA_HOME_<N>, then JAVA_HOME / PATH. The
selected JDK's major version must equal the plugin's required JDK.

Outputs (git-ignored): build/pinned-plugins/<plugin>/{*.jar,build.log,
provenance.json,SHA256SUMS}. Nothing is deployed or uploaded by this script.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_ROOT = ROOT / "build" / "pinned-plugins"
WINDOWS = os.name == "nt"
IN_ACTIONS = os.environ.get("GITHUB_ACTIONS") == "true"
NON_DEPLOYABLE = re.compile(r"(^original-|-(sources|javadoc|tests|dev)\.jar$)")


class PinnedPluginError(Exception):
    pass


@dataclass(frozen=True)
class Plugin:
    name: str
    url: str  # must equal the .gitmodules URL
    tool: str  # maven-wrapper | maven | gradle-root-wrapper
    jdk: int
    artifact_glob: str  # relative to the plugin directory

    @property
    def path(self) -> str:
        return f"plugins/{self.name}"

    @property
    def build_file(self) -> str:
        return "build.gradle" if self.tool == "gradle-root-wrapper" else "pom.xml"

    @property
    def report_dir(self) -> str:
        return "build/test-results/test" if self.tool == "gradle-root-wrapper" else "target/surefire-reports"


# JDKs follow each pinned build: MaceGuard's enforcer pins [21,22); FasterSleep
# compiles against the Paper 26.2 API (Java 25 class files); the rest target
# Paper 1.21.x with release 21. EnthusiaBiomes ships gradlew but git-ignores
# gradle/, so it builds with the monorepo's checked-in Gradle 9.1.0 wrapper
# (the version its BUILD_SUCCESS.md records).
PLUGINS: tuple[Plugin, ...] = (
    Plugin("mace-guard", "https://github.com/wsg138/MaceGuard.git", "maven-wrapper", 21, "target/MaceGuard.jar"),
    Plugin("faster-sleep", "https://github.com/wsg138/FasterSleep.git", "maven", 25, "target/SleepMultiplier-*.jar"),
    Plugin("enthusia-teleport", "https://github.com/wsg138/EnthusiaTeleport.git", "maven", 21,
           "target/EnthusiaTeleport-*.jar"),
    Plugin("warzone-duels", "https://github.com/wsg138/WarzoneDuels.git", "maven", 21, "target/WarzoneDuels-*.jar"),
    Plugin("enthusia-donor", "https://github.com/Hermes-Enthusia/EnthusiaDonor.git", "maven", 21,
           "target/EnthusiaDonors-*.jar"),
    Plugin("enthusia-donor-npcs", "https://github.com/Hermes-Enthusia/EnthusiaDonorNPCs.git", "maven", 21,
           "target/EnthusiaDonorNPCs-*.jar"),
    Plugin("enthusia-biomes", "https://github.com/BadgersMC/EnthusiaBiomes.git", "gradle-root-wrapper", 21,
           "build/libs/EnthusiaBiomes-*.jar"),
)


# ── pure helpers (unit-tested) ────────────────────────────────────────────


def plugin_by_name(name: str) -> Plugin:
    for plugin in PLUGINS:
        if plugin.name == name:
            return plugin
    raise PinnedPluginError(f"unknown pinned plugin {name!r}; known: {', '.join(p.name for p in PLUGINS)}")


def matrix_json() -> str:
    return json.dumps({"include": [{"plugin": p.name, "jdk": str(p.jdk)} for p in PLUGINS]}, separators=(",", ":"))


def parse_gitmodules(text: str) -> dict[str, str]:
    """Return {path: url} from .gitmodules text."""
    modules: dict[str, str] = {}
    current: dict[str, str] = {}

    def flush() -> None:
        if "path" in current and "url" in current:
            modules[current["path"]] = current["url"]

    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("["):
            flush()
            current = {}
        elif "=" in line:
            key, value = line.split("=", 1)
            current[key.strip()] = value.strip()
    flush()
    return modules


def parse_java_major(version_output: str) -> int:
    match = re.search(r'version "(\d+)(?:\.(\d+))?', version_output)
    if not match:
        raise PinnedPluginError(f"cannot parse Java version from: {version_output.strip()[:200]}")
    major = int(match.group(1))
    if major == 1 and match.group(2):
        major = int(match.group(2))
    return major


def parse_gitlink(ls_tree_output: str) -> str:
    match = re.match(r"^160000 commit ([0-9a-f]{40})\t", ls_tree_output.strip() + "\t")
    if not match:
        raise PinnedPluginError(f"not a submodule gitlink: {ls_tree_output.strip()!r}")
    return match.group(1)


def normalize_url(url: str) -> str:
    url = url.strip().rstrip("/").lower()
    return url[:-4] if url.endswith(".git") else url


def has_test_sources(plugin_dir: Path) -> bool:
    for sub in ("src/test/java", "src/test/kotlin"):
        base = plugin_dir / sub
        if base.is_dir() and any(f.suffix in {".java", ".kt"} for f in base.rglob("*") if f.is_file()):
            return True
    return False


def summarize_test_reports(report_dir: Path, has_test_sources: bool) -> dict | None:
    """Sum JUnit XML reports; prove tests ran when test sources exist."""
    if not has_test_sources:
        return None
    reports = sorted(report_dir.glob("TEST-*.xml")) if report_dir.is_dir() else []
    if not reports:
        raise PinnedPluginError(f"test sources exist but no JUnit reports in {report_dir}")
    totals = {"suites": 0, "tests": 0, "failures": 0, "errors": 0, "skipped": 0}
    for report in reports:
        root = ET.parse(report).getroot()
        suites = [root] if root.tag == "testsuite" else root.findall("testsuite")
        for suite in suites:
            totals["suites"] += 1
            for key in ("tests", "failures", "errors", "skipped"):
                totals[key] += int(suite.get(key, "0") or 0)
    if totals["tests"] <= totals["skipped"]:
        raise PinnedPluginError("test sources exist but zero tests executed")
    if totals["failures"] or totals["errors"]:
        raise PinnedPluginError(f"test failures/errors reported: {totals}")
    return totals


def select_artifacts(plugin_dir: Path, pattern: str) -> list[Path]:
    found = sorted(p for p in plugin_dir.glob(pattern) if p.is_file() and not NON_DEPLOYABLE.search(p.name))
    if not found:
        raise PinnedPluginError(f"build produced no artifact matching {pattern}")
    return found


def inspect_jar(jar: Path) -> dict[str, str]:
    """Require exactly one plugin.yml whose main class is packaged."""
    with zipfile.ZipFile(jar) as archive:
        names = archive.namelist()
        if names.count("plugin.yml") != 1:
            raise PinnedPluginError(f"{jar.name}: expected exactly one plugin.yml, found {names.count('plugin.yml')}")
        descriptor = archive.read("plugin.yml").decode("utf-8", errors="replace")
    fields: dict[str, str] = {}
    for key in ("name", "main", "version"):
        match = re.search(rf"^{key}:\s*['\"]?([^'\"\r\n#]+?)['\"]?\s*$", descriptor, re.MULTILINE)
        if match:
            fields[key] = match.group(1)
    if "main" not in fields:
        raise PinnedPluginError(f"{jar.name}: plugin.yml has no main class")
    if "${" in fields.get("version", ""):
        raise PinnedPluginError(f"{jar.name}: plugin.yml version was not filtered: {fields['version']}")
    main_class = fields["main"].replace(".", "/") + ".class"
    if main_class not in names:
        raise PinnedPluginError(f"{jar.name}: main class {fields['main']} is not packaged")
    return fields


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


# ── git / process wrappers ────────────────────────────────────────────────


def git(*args: str, cwd: Path = ROOT) -> str:
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        raise PinnedPluginError(f"git {' '.join(args)} failed in {cwd}: {result.stderr.strip()}")
    return result.stdout.strip()


def verify_pin(plugin: Plugin) -> dict[str, str]:
    """Fail unless the checked-out submodule is exactly the superproject gitlink."""
    modules = parse_gitmodules((ROOT / ".gitmodules").read_text(encoding="utf-8"))
    declared = modules.get(plugin.path)
    if declared != plugin.url:
        raise PinnedPluginError(f"{plugin.path}: .gitmodules URL {declared!r} != registry {plugin.url!r}")

    gitlink = parse_gitlink(git("ls-tree", "HEAD", "--", plugin.path))
    plugin_dir = ROOT / plugin.path
    if not (plugin_dir / ".git").exists():
        raise PinnedPluginError(f"{plugin.path}: submodule not checked out")
    toplevel = Path(git("rev-parse", "--show-toplevel", cwd=plugin_dir)).resolve()
    if toplevel != plugin_dir.resolve():
        raise PinnedPluginError(f"{plugin.path}: not an initialised submodule (toplevel {toplevel})")

    head = git("rev-parse", "HEAD", cwd=plugin_dir)
    if head != gitlink:
        raise PinnedPluginError(f"{plugin.path}: checked out {head} but superproject pins {gitlink}")

    origin = git("config", "--get", "remote.origin.url", cwd=plugin_dir)
    if normalize_url(origin) != normalize_url(plugin.url):
        raise PinnedPluginError(f"{plugin.path}: origin {origin!r} != pinned repository {plugin.url!r}")

    modified = git("status", "--porcelain", "--untracked-files=no", cwd=plugin_dir)
    if modified:
        raise PinnedPluginError(f"{plugin.path}: tracked files differ from the pin:\n{modified}")
    untracked = git("status", "--porcelain", "--untracked-files=all", cwd=plugin_dir)
    if untracked:
        message = f"{plugin.path}: untracked files present:\n{untracked}"
        if IN_ACTIONS:
            raise PinnedPluginError(message)
        print(f"warning: {message}", file=sys.stderr)

    if (plugin_dir / ".gitmodules").exists():
        raise PinnedPluginError(f"{plugin.path}: nested submodules are not supported by this workflow")

    print(f"pin ok: {plugin.path} @ {gitlink} ({plugin.url})")
    return {"gitlink": gitlink, "head": head, "origin": origin}


def resolve_java_home(jdk: int) -> Path | None:
    for key in (f"JAVA_HOME_{jdk}_X64", f"JAVA_HOME_{jdk}_ARM64", f"JAVA_HOME_{jdk}"):
        if os.environ.get(key):
            return Path(os.environ[key])
    return Path(os.environ["JAVA_HOME"]) if os.environ.get("JAVA_HOME") else None


def java_environment(jdk: int) -> tuple[dict[str, str], str]:
    env = dict(os.environ)
    java_home = resolve_java_home(jdk)
    java = "java"
    if java_home:
        env["JAVA_HOME"] = str(java_home)
        env["PATH"] = str(java_home / "bin") + os.pathsep + env.get("PATH", "")
        java = str(java_home / "bin" / ("java.exe" if WINDOWS else "java"))
    try:
        result = subprocess.run([java, "-version"], capture_output=True, text=True, env=env)
    except FileNotFoundError as exc:
        raise PinnedPluginError(f"JDK {jdk} not found; set JAVA_HOME_{jdk}") from exc
    version = (result.stderr or result.stdout).strip()
    major = parse_java_major(version)
    if major != jdk:
        raise PinnedPluginError(f"JDK {jdk} required but selected Java is {major}; set JAVA_HOME_{jdk}")
    return env, version


def build_command(plugin: Plugin, plugin_dir: Path) -> list[str]:
    if plugin.tool == "maven-wrapper":
        wrapper = [str(plugin_dir / "mvnw.cmd")] if WINDOWS else ["sh", str(plugin_dir / "mvnw")]
        return [*wrapper, "-B", "-ntp", "clean", "verify"]
    if plugin.tool == "maven":
        mvn = shutil.which("mvn")
        if not mvn:
            raise PinnedPluginError("mvn not found on PATH")
        return [mvn, "-B", "-ntp", "clean", "verify"]
    wrapper = [str(ROOT / "gradlew.bat")] if WINDOWS else ["sh", str(ROOT / "gradlew")]
    return [*wrapper, "clean", "build", "--no-daemon", "--console=plain", "--stacktrace"]


def tool_version(plugin: Plugin, plugin_dir: Path, env: dict[str, str]) -> str:
    if plugin.tool == "gradle-root-wrapper":
        props = (ROOT / "gradle/wrapper/gradle-wrapper.properties").read_text(encoding="utf-8")
        match = re.search(r"distributionUrl=(\S+)", props)
        return "root wrapper " + (match.group(1).replace("\\:", ":") if match else "unknown")
    cmd = build_command(plugin, plugin_dir)[:-4] + ["-v"]
    result = subprocess.run(cmd, cwd=plugin_dir, capture_output=True, text=True, env=env)
    return (result.stdout.strip().splitlines() or ["unknown"])[0]


def run_logged(cmd: list[str], cwd: Path, env: dict[str, str], log: Path) -> int:
    with log.open("w", encoding="utf-8") as sink:
        sink.write("$ " + " ".join(cmd) + "\n")
        process = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                   text=True, encoding="utf-8", errors="replace")
        assert process.stdout is not None
        for line in process.stdout:
            sys.stdout.write(line)
            sink.write(line)
        return process.wait()


def build(plugin: Plugin) -> dict:
    pin = verify_pin(plugin)
    plugin_dir = ROOT / plugin.path
    out = OUT_ROOT / plugin.name
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    env, java_version = java_environment(plugin.jdk)
    cmd = build_command(plugin, plugin_dir)
    version = tool_version(plugin, plugin_dir, env)
    log = out / "build.log"
    print(f"build: {plugin.name} on JDK {plugin.jdk} with {version}", flush=True)
    code = run_logged(cmd, plugin_dir, env, log)
    if code != 0:
        raise PinnedPluginError(f"{plugin.name}: build exited {code}; see {log.relative_to(ROOT)}")

    tests = summarize_test_reports(plugin_dir / plugin.report_dir, has_test_sources(plugin_dir))
    artifacts = []
    for jar in select_artifacts(plugin_dir, plugin.artifact_glob):
        descriptor = inspect_jar(jar)
        shutil.copy2(jar, out / jar.name)
        artifacts.append({
            "file": jar.name,
            "source_path": jar.relative_to(ROOT).as_posix(),
            "sha256": sha256(jar),
            "size_bytes": jar.stat().st_size,
            "plugin_yml": descriptor,
        })
    if tests is not None and (plugin_dir / plugin.report_dir).is_dir():
        shutil.copytree(plugin_dir / plugin.report_dir, out / "test-reports")

    provenance = {
        "schema": "enthusia-network/pinned-plugin-build/v1",
        "plugin": plugin.name,
        "submodule_path": plugin.path,
        "repository": plugin.url,
        "pinned_commit": pin["gitlink"],
        "superproject_commit": git("rev-parse", "HEAD"),
        "build": {
            "tool": plugin.tool,
            "tool_version": version,
            "command": [Path(c).name if os.sep in c or "/" in c else c for c in cmd],
            "java": java_version.splitlines(),
            "jdk_required": plugin.jdk,
            "os": sys.platform,
        },
        "tests": tests if tests is not None else "no test sources at pinned commit",
        "artifacts": artifacts,
        "ci": {k: os.environ[k] for k in (
            "GITHUB_SERVER_URL", "GITHUB_REPOSITORY", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
            "GITHUB_WORKFLOW_REF", "GITHUB_EVENT_NAME", "GITHUB_REF", "GITHUB_SHA", "RUNNER_OS",
        ) if k in os.environ},
        "generated_at": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "deployment": "none — artifacts are verification outputs, not releases",
    }
    (out / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    (out / "SHA256SUMS").write_text("".join(f"{a['sha256']}  {a['file']}\n" for a in artifacts), encoding="utf-8")
    write_step_summary(provenance)
    print(f"ok: {plugin.name} tests={provenance['tests']} artifacts={[a['file'] for a in artifacts]}")
    return provenance


def write_step_summary(provenance: dict) -> None:
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if not summary:
        return
    tests = provenance["tests"]
    tests_text = tests if isinstance(tests, str) else (
        f"{tests['tests']} tests / {tests['suites']} suites, {tests['skipped']} skipped")
    lines = [
        f"### {provenance['plugin']}",
        f"- pin: `{provenance['repository']}` @ `{provenance['pinned_commit']}`",
        f"- JDK {provenance['build']['jdk_required']}, {provenance['build']['tool_version']}",
        f"- tests: {tests_text}",
        *[f"- `{a['file']}` sha256 `{a['sha256']}`" for a in provenance["artifacts"]],
        "",
    ]
    with open(summary, "a", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def report(error: PinnedPluginError) -> None:
    prefix = "::error::" if IN_ACTIONS else "error: "
    print(prefix + str(error).replace("\n", "%0A" if IN_ACTIONS else "\n"), file=sys.stderr)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    sub.add_parser("matrix")
    for name in ("verify-pin", "build"):
        sub.add_parser(name).add_argument("plugin")
    sub.add_parser("all")
    args = parser.parse_args(argv)

    try:
        if args.command == "list":
            for p in PLUGINS:
                print(f"{p.name:22} JDK {p.jdk}  {p.tool:20} {p.url}")
        elif args.command == "matrix":
            print(matrix_json())
        elif args.command == "verify-pin":
            verify_pin(plugin_by_name(args.plugin))
        elif args.command == "build":
            build(plugin_by_name(args.plugin))
        else:
            failed = []
            for plugin in PLUGINS:
                try:
                    build(plugin)
                except PinnedPluginError as error:
                    report(error)
                    failed.append(plugin.name)
            print(f"\npinned plugins: {len(PLUGINS) - len(failed)}/{len(PLUGINS)} passed")
            if failed:
                print("failed: " + ", ".join(failed), file=sys.stderr)
                return 1
    except PinnedPluginError as error:
        report(error)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
