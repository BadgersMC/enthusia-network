import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("chat_deps", Path(__file__).with_name("build-chat-deps.py"))
deps = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(deps)


class SourceBootstrapTests(unittest.TestCase):
    def test_source_coordinates_and_exact_commit_required(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path / "pom.xml").write_text("<project><groupId>com.loohp</groupId><artifactId>BlockModelRenderer</artifactId><version>1.1.4.0</version></project>")
            with patch.object(deps, "git", side_effect=[deps.SOURCES["BlockModelRenderer"][0], "", "target/"]):
                deps.source_identity(path, "BlockModelRenderer")
            for values in (["wrong", ""], [deps.SOURCES["BlockModelRenderer"][0], " M pom.xml"]):
                with patch.object(deps, "git", side_effect=values), self.assertRaises(ValueError):
                    deps.source_identity(path, "BlockModelRenderer")
            (path / "pom.xml").write_text("<project><groupId>com.loohp</groupId><artifactId>BlockModelRenderer</artifactId><version>1.0</version></project>")
            with patch.object(deps, "git", side_effect=[deps.SOURCES["BlockModelRenderer"][0], "", "target/"]), self.assertRaises(ValueError):
                deps.source_identity(path, "BlockModelRenderer")

    def test_bungeecord_coordinates(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path / "chat").mkdir()
            (path / "chat/pom.xml").write_text("<project><groupId>net.md-5</groupId><artifactId>bungeecord-chat</artifactId><version>1.9-SNAPSHOT</version></project>")
            with patch.object(deps, "git", side_effect=[deps.SOURCES["BungeeCord"][0], "", ""]):
                deps.source_identity(path, "BungeeCord")
            self.assertEqual(deps.source_url("BungeeCord"), "https://github.com/SpigotMC/BungeeCord.git")

    def test_interactivechat_inherits_version(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path / "common").mkdir()
            (path / "common/pom.xml").write_text("<project><parent><version>2026.1.2.0</version></parent><groupId>com.loohp</groupId><artifactId>InteractiveChat</artifactId></project>")
            with patch.object(deps, "git", side_effect=[deps.SOURCES["InteractiveChat"][0], "", ""]):
                deps.source_identity(path, "InteractiveChat")


if __name__ == "__main__":
    unittest.main()
