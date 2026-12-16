#!/usr/bin/env python3
"""Build reviewed source dependencies in the runner local Maven repository."""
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

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "BlockModelRenderer": ("24649025c14713413b94f5518eaca87922c95d0b", "1.1.4.0", 21, ".", "BlockModelRenderer"),
    "BungeeCord": ("80b3135a93f0e23489cc19086e31feb12ff51798", "1.9-SNAPSHOT", 8, "chat", "bungeecord-chat"),
    "BungeeCord-1.10": ("e4cf010bdafea747aea8932679041c90268c4940", "1.10-SNAPSHOT", 8, "chat", "bungeecord-chat"),
    "BungeeCord-1.11": ("9ecdde2292885b2fbf95c43a386c291f735a1770", "1.11-SNAPSHOT", 8, "chat", "bungeecord-chat"),
    "BungeeCord-1.12": ("ff891c000ecf4b65f9a30f092aba3d7642f5fc11", "1.12-SNAPSHOT", 8, "chat", "bungeecord-chat"),
    "InteractiveChat": ("55528e1bacf497426fd299d358805d578ae78350", "2026.1.2.0", 25, "common", "InteractiveChat"),
}


def source_url(name):
    owner = "SpigotMC" if name.startswith("BungeeCord") else "LOOHP"
    repo = "BungeeCord" if name.startswith("BungeeCord") else name
    return f"https://github.com/{owner}/{repo}.git"


def run(args, cwd, env=None):
    subprocess.run(args, cwd=cwd, env=env, check=True)


def git(path, *args):
    return subprocess.check_output(["git", "-C", str(path), *args], text=True).strip()


def source_identity(path, name):
    commit, version, _, module, artifact = SOURCES[name]
    if git(path, "rev-parse", "HEAD") != commit or git(path, "status", "--porcelain", "--untracked-files=no"):
        raise ValueError(f"{name}: wrong source commit or dirty checkout")
    # Maven writes untracked target directories in upstream repositories which
    # do not ignore them. Only those generated paths are acceptable.
    for entry in git(path, "ls-files", "--others", "--exclude-standard", "--directory").splitlines():
        if "target" not in Path(entry.rstrip("/")).parts:
            raise ValueError(f"{name}: unexpected untracked input {entry}")
    root = ET.parse(path / module / "pom.xml").getroot()
    actual = [root.findtext("{*}" + tag) for tag in ("groupId", "artifactId", "version")]
    parent = root.find("{*}parent")
    if actual[2] is None and parent is not None:
        actual[2] = parent.findtext("{*}version")
    group = "net.md-5" if name.startswith("BungeeCord") else "com.loohp"
    if actual != [group, artifact, version]:
        raise ValueError(f"{name}: unexpected coordinates {actual}")


def build(name):
    commit, version, java, module, artifact = SOURCES[name]
    base = ROOT / "build" / "chat-dependency-bootstrap"
    base.mkdir(parents=True, exist_ok=True)
    result = base / f"{name}.json"
    result.unlink(missing_ok=True)
    path = base / name
    if not path.exists():
        path.mkdir()
        run(["git", "init"], path)
        run(["git", "remote", "add", "origin", source_url(name)], path)
        run(["git", "fetch", "--depth", "1", "origin", commit], path)
        run(["git", "checkout", "--detach", commit], path)
    if git(path, "remote", "get-url", "origin") != source_url(name):
        raise ValueError(f"{name}: unexpected origin")
    source_identity(path, name)
    home = os.environ.get(f"JAVA_HOME_{java}_X64") or os.environ.get(f"JAVA_HOME_{java}") or os.environ.get("JAVA_HOME")
    if not home:
        raise ValueError(f"JDK {java} required")
    env = dict(os.environ, JAVA_HOME=home)
    env["PATH"] = str(Path(home) / "bin") + os.pathsep + env.get("PATH", "")
    binary = Path(home) / "bin" / ("java.exe" if os.name == "nt" else "java")
    output = subprocess.check_output([str(binary), "-version"], stderr=subprocess.STDOUT, text=True)
    version_pattern = r'version "(?:1\.8|8)(?:[._"]|$)' if java == 8 else rf'version "{java}(?:[."]|$)'
    if not re.search(version_pattern, output):
        raise ValueError(f"Expected JDK {java}")
    mvn = shutil.which("mvn.cmd" if os.name == "nt" else "mvn")
    if not mvn:
        raise ValueError("Maven required on PATH")
    scope = ["-pl", "chat", "-am"] if name.startswith("BungeeCord") else []
    run([mvn, "-B", "-ntp", *scope, "clean", "install"], path, env)
    source_identity(path, name)
    jar = path / module / "target" / f"{artifact}-{version}.jar"
    with zipfile.ZipFile(jar) as archive:
        if not any(entry.endswith(".class") for entry in archive.namelist()):
            raise ValueError(f"{name}: no classes in built artifact")
        if archive.testzip() is not None:
            raise ValueError(f"{name}: corrupt jar")
    evidence = {"source": git(path, "remote", "get-url", "origin"), "commit": commit,
                "coordinate": f"{'net.md-5' if name.startswith('BungeeCord') else 'com.loohp'}:{artifact}:{version}", "java": java,
                "sha256": hashlib.sha256(jar.read_bytes()).hexdigest(),
                "artifact": str(jar.relative_to(ROOT))}
    result.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(evidence))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dependency", choices=SOURCES)
    args = parser.parse_args()
    try:
        build(args.dependency)
    except (ValueError, OSError, subprocess.CalledProcessError, zipfile.BadZipFile) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
