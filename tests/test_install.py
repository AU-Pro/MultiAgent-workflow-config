import json
import tempfile
import unittest
from pathlib import Path

import install


class InstallTests(unittest.TestCase):
    def test_migrate_route_and_repeat_without_disturbing_personal_config(self):
        with tempfile.TemporaryDirectory() as temp:
            user = Path(temp)
            state = user / ".t3/userdata"
            state.mkdir(parents=True)
            original_fallback = {"instanceId": "cursor", "model": "user-selected"}
            settings = {
                "fallbackModelSelection": original_fallback,
                "providerInstances": {
                    "antigravity": {"driver": "antigravity"},
                    "codex": {"driver": "codex", "config": {"launchArgs": "--strict-config"}},
                    "cursor": {"driver": "cursor"},
                    "ds": {"driver": "acpRegistry", "config": {
                        "commandPath": "/example/bin/dsh", "commandArgs": ["--profile", "acp"]}},
                },
            }
            (state / "settings.json").write_text(json.dumps(settings))
            gemini = user / ".gemini/config"
            gemini.mkdir(parents=True)
            (gemini / "GEMINI.md").symlink_to(install.REPO / "rules/t3-workflow-router.md")
            other = {"path": "/my/skills"}
            legacy = {"path": str(install.REPO / "skills"), "include_only": list(install.SKILL_NAMES)}
            (gemini / "skills.json").write_text(json.dumps({"entries": [other, legacy]}))
            hooks = user / ".cursor/hooks.json"
            hooks.parent.mkdir()
            hooks.write_text(json.dumps({"version": 1, "hooks": {"sessionStart": [{"command": "my-hook"}]}}))

            plan, _, unsupported = install.configure(state, user)
            self.assertFalse(unsupported)
            plan.apply()
            private = state / "personal-workflow"
            profile, = (state / "providers/antigravity").iterdir()
            self.assertTrue((profile / "config/GEMINI.md").samefile(private / "entry.md"))
            for name in install.SKILL_NAMES:
                self.assertTrue((profile / "antigravity-acp/skills" / name / "SKILL.md").samefile(
                    install.REPO / "skills" / name / "SKILL.md"))
            self.assertFalse((gemini / "GEMINI.md").is_symlink())
            self.assertEqual(json.loads((gemini / "skills.json").read_text())["entries"], [other])
            self.assertEqual(json.loads(hooks.read_text())["hooks"]["sessionStart"][0], {"command": "my-hook"})
            actual = json.loads((state / "settings.json").read_text())
            self.assertEqual(actual["defaultModelSelection"], install.DEFAULT_LEAD)
            self.assertEqual(actual["fallbackModelSelection"], original_fallback)
            self.assertIn("--strict-config", actual["providerInstances"]["codex"]["config"]["launchArgs"])
            self.assertEqual(actual["providerInstances"]["ds"]["config"]["commandArgs"][:2], ["--profile", "acp"])
            self.assertFalse(install.configure(state, user)[0].changes)
