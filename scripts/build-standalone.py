#!/usr/bin/env python3
"""Verify pinned independent builds. Build pinned sources and record artifact provenance."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PLUGINS = {
    "startup-guardian": (21, "maven", "target/StartupGuardian.jar"),
    "discordsrv": (25, "gradle", "build/libs/DiscordSRV-*.jar"),
    "interactivechat": (25, "maven", "common/target/InteractiveChat-*.jar"),
    "interactivechat-discord-addon": (25, "maven", "common/target/InteractiveChatDiscordSrvAddon-*.jar"),
    "enthusia-autoclicker": (21, "maven", "target/EnthusiaServerAutoClicker.jar"),
}


def project_path(plugin):
    path = ROOT / "plugins" / plugin
    return path / "server-plugin" if plugin == "enthusia-autoclicker" else path


def followup_commands(plugin):
    if plugin == "enthusia-autoclicker":
        executable = shutil.which("mvn.cmd" if os.name == "nt" else "mvn")
        if not executable:
            raise ValueError("Maven is required on PATH; do not skip verification")
        return [[executable, "-B", "-ntp", "org.apache.maven.plugins:maven-pmd-plugin:3.26.0:check"]]
    return []


def verify_packaging(path, plugin):
    if plugin in {"interactivechat", "interactivechat-discord-addon"}:
        namespace = "interactivechat" if plugin == "interactivechat" else "interactivechatdiscordsrvaddon"
        prefix = f"com/loohp/{namespace}/nms/"
        with zipfile.ZipFile(path) as archive:
            adapters = {name for name in archive.namelist()
                        if re.fullmatch(re.escape(prefix) + r"V[0-9_]+\.class", name)}
        if adapters != {prefix + "V26_2.class", prefix + "V26_3.class"}:
            raise ValueError(f"Unexpected {plugin} adapters: {sorted(adapters)}")
        return
    if plugin != "enthusia-autoclicker":
        return
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
    required = {"net/enthusia/autoclicker/server/api/ClientHandshakeSnapshot.class",
                "net/enthusia/autoclicker/server/api/EnthusiaAutoClickerClientApi.class"}
    if not required.issubset(names):
        raise ValueError("AutoClicker artifact is missing public client evidence APIs")
    if any(name.startswith(("org/bukkit/", "org/junit/")) for name in names):
        raise ValueError("AutoClicker artifact packages provided server/test APIs")


def git(*args):
    return subprocess.check_output(["git", *map(str, args)], cwd=ROOT, text=True).strip()


def pin(plugin):
    path = ROOT / "plugins" / plugin
    fields = git("ls-files", "--stage", "--", f"plugins/{plugin}").split()
    if len(fields) < 3 or fields[0] != "160000" or fields[2] != "0":
        raise ValueError(f"Missing or conflicted gitlink: {plugin}")
    if git("-C", path, "rev-parse", "HEAD") != fields[1]:
        raise ValueError(f"{plugin} checkout differs from gitlink {fields[1]}")
    dirty = git("-C", path, "status", "--porcelain")
    # This repository stores a CRLF wrapper blob while .gitattributes marks it
    # text. Git reports it modified even when checkout bytes equal HEAD. Accept
    # only that exact single path and prove raw-byte identity, never a patch.
    if plugin == "enthusia-autoclicker" and dirty == "M gradlew.bat":
        raw = git("-C", path, "hash-object", "--no-filters", "gradlew.bat")
        committed = git("-C", path, "rev-parse", "HEAD:gradlew.bat")
        if raw == committed:
            dirty = ""
    if dirty:
        raise ValueError(f"{plugin} has local changes; use clean pinned source")
    return fields[1]


def java_environment(major):
    home = os.environ.get(f"JAVA_HOME_{major}_X64") or os.environ.get("JAVA_HOME")
    if not home:
        raise ValueError(f"Set JAVA_HOME_{major}_X64 to a JDK {major} installation")
    binary = Path(home) / "bin" / ("java.exe" if os.name == "nt" else "java")
    version = subprocess.check_output([str(binary), "-version"], stderr=subprocess.STDOUT, text=True)
    if not re.search(rf'version "{major}(?:[.\"]|$)', version):
        raise ValueError(f"Expected Java {major} at {home}; found {version.splitlines()[0]}")
    env = dict(os.environ, JAVA_HOME=home)
    env["PATH"] = str(Path(home) / "bin") + os.pathsep + env.get("PATH", "")
    return env


def command(path, kind, clean_only=False):
    if kind == "maven":
        executable = shutil.which("mvn.cmd" if os.name == "nt" else "mvn")
        if not executable:
            raise ValueError("Maven is required on PATH; do not skip verification")
        return [executable, "-B", "-ntp", "clean", *([] if clean_only else ["verify"])]
    wrapper = path / ("gradlew.bat" if os.name == "nt" else "gradlew")
    return ([str(wrapper)] if os.name == "nt" else ["sh", str(wrapper)]) + [
        "clean", *([] if clean_only else ["test", "shadowJar", "spotlessCheck"]), "--no-daemon"]


def mirror_args(plugin, env, clean_only=False):
    """Opt in only for the add-on; no secrets or blanket repository override."""
    if plugin != "interactivechat-discord-addon" or clean_only:
        return []
    url = env.get("ENTHUSIA_LOOHP_MIRROR_URL", "")
    if not url:
        return []
    parsed = urlsplit(url)
    if (url != url.strip() or any(c.isspace() or ord(c) < 32 for c in url)
            or parsed.username is not None or parsed.password is not None
            or parsed.query or parsed.fragment or not parsed.hostname
            or not parsed.path.startswith("/repository/")
            or parsed.path.count("/") not in (2, 3)
            or not re.fullmatch(r"/repository/[A-Za-z0-9_-]+/?", parsed.path)):
        raise ValueError("Invalid Loohp mirror repository URL; no credentials in URLs")
    loopback = parsed.hostname in ("localhost", "127.0.0.1", "::1")
    if parsed.scheme != "https" and not (
            parsed.scheme == "http" and loopback and env.get("GITHUB_ACTIONS") != "true"):
        raise ValueError("Loohp mirror requires HTTPS outside local loopback testing")
    try:
        parsed.port
    except ValueError as exc:
        raise ValueError("Invalid Loohp mirror port") from exc
    settings = ROOT / "ci/maven-mirror/settings.xml"
    if not settings.is_file():
        raise ValueError("Missing scoped Maven mirror settings")
    return ["--settings", str(settings)]


def evidence(path, plugin, log):
    if plugin == "interactivechat":
        checks = re.search(r"(\d+) modern-version checks passed", log)
        if not checks or int(checks[1]) == 0:
            raise ValueError("Missing executed InteractiveChat version proof")
        return {"version_checks": int(checks[1])}
    if plugin == "interactivechat-discord-addon":
        patterns = {
            "item_name_checks": r"Passed (\d+) Discord item-name checks",
            "plain_chat_checks": r"Passed (\d+) plain Discord chat checks",
            "staff_visibility_checks": r"Staff visibility proof: (\d+) checks passed",
        }
        result = {}
        for name, pattern in patterns.items():
            found = re.search(pattern, log)
            if not found or int(found[1]) == 0:
                raise ValueError(f"Missing executed add-on proof: {name}")
            result[name] = int(found[1])
        return result
    folder = "build/test-results/test" if plugin == "discordsrv" else "target/surefire-reports"
    totals = dict(tests=0, failures=0, errors=0, skipped=0)
    for report in (path / folder).glob("TEST-*.xml"):
        suite = ET.parse(report).getroot()
        for key in totals:
            totals[key] += int(suite.get(key, "0"))
    if totals["tests"] <= totals["skipped"] or totals["failures"] or totals["errors"]:
        raise ValueError(f"Missing or failing executed tests: {totals}")
    return totals


def artifact(path, pattern, plugin=None):
    jars = [p for p in path.glob(pattern) if not any(
        marker in p.name for marker in ("-original", "original-", "-sources", "-javadoc"))]
    if len(jars) != 1:
        raise ValueError(f"Expected one shaded artifact for {pattern}, found {len(jars)}")
    verify_packaging(jars[0], plugin)
    with zipfile.ZipFile(jars[0]) as jar:
        descriptor = jar.read("plugin.yml").decode("utf-8")
    version = re.search(r"^version:\s*['\"]?([^\s'\"]+)", descriptor, re.MULTILINE)
    if not version or "${" in version[1]:
        raise ValueError("Missing resolved plugin version")
    return {"path": jars[0].relative_to(ROOT).as_posix(), "version": version[1],
            "sha256": hashlib.sha256(jars[0].read_bytes()).hexdigest()}


def build(plugin, clean_only=False):
    path = project_path(plugin)
    major, kind, pattern = PLUGINS[plugin]
    output = ROOT / "build" / "standalone"
    output.mkdir(parents=True, exist_ok=True)
    provenance = output / f"{plugin}.json"
    provenance.unlink(missing_ok=True)  # failed rebuilds must not retain a success record
    source = pin(plugin)
    provider = None
    if plugin == "interactivechat-discord-addon" and not clean_only:
        provider = build("interactivechat")
    env = java_environment(major)
    args = command(path, kind, clean_only)
    args[1:1] = mirror_args(plugin, env, clean_only)
    commands = [args] + ([] if clean_only else followup_commands(plugin))
    if plugin == "interactivechat" and not clean_only:
        args[-1] = "install"
        vendor = path / "ci/vendor/platformscheduler"
        for line in (vendor / "SHA256SUMS").read_text(encoding="ascii").splitlines():
            digest, name = line.split()
            if hashlib.sha256((vendor / name).read_bytes()).hexdigest() != digest:
                raise ValueError(f"PlatformScheduler checksum mismatch: {name}")
        install = [args[0], "-B", "-ntp", "org.apache.maven.plugins:maven-install-plugin:3.1.4:install-file",
                   f"-Dfile={vendor / 'PlatformScheduler-1.0.0.jar'}",
                   f"-DpomFile={vendor / 'PlatformScheduler-1.0.0.pom'}"]
        api = Path.home() / ".m2/repository/org/spigotmc/spigot-api/26.2-R0.1-SNAPSHOT/spigot-api-26.2-R0.1-SNAPSHOT.jar"
        proof = output / "interactivechat-version-proof"
        proof.mkdir(exist_ok=True)
        jdk = Path(env["JAVA_HOME"]) / "bin"
        suffix = ".exe" if os.name == "nt" else ""
        commands = [install, args,
                    [str(jdk / f"javac{suffix}"), "-cp", str(api), "-d", str(proof),
                     "common/src/main/java/com/loohp/interactivechat/utils/MCVersion.java",
                     "scripts/ModernVersionProof.java"],
                    [str(jdk / f"java{suffix}"), "-cp", os.pathsep.join(map(str, (proof, api))),
                     "ModernVersionProof"]]
    with (output / f"{plugin}.log").open("w", encoding="utf-8") as log_file:
        for invocation in commands:
            with subprocess.Popen(invocation, cwd=path, env=env, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace") as process:
                for line in process.stdout:
                    print(line, end="", flush=True)
                    log_file.write(line)
                if process.wait():
                    raise subprocess.CalledProcessError(process.returncode, invocation)
    if pin(plugin) != source:
        raise ValueError("Source changed during verification")
    if not clean_only:
        result = {"source_commit": source, "java": major, "command": args, "commands": commands,
                  "loohp_mirror": env.get("ENTHUSIA_LOOHP_MIRROR_URL") if plugin == "interactivechat-discord-addon" else None,
                  "evidence": evidence(path, plugin, (output / f"{plugin}.log").read_text(encoding="utf-8")),
                  "artifact": artifact(path, pattern, plugin)}
        if provider:
            if pin("interactivechat") != provider["source_commit"]:
                raise ValueError("InteractiveChat provider changed during add-on verification")
            result["provider"] = {key: provider[key] for key in ("source_commit", "artifact")}
        provenance.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2))
        return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", choices=PLUGINS)
    parser.add_argument("--clean-only", action="store_true")
    options = parser.parse_args()
    try:
        build(options.plugin, options.clean_only)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
