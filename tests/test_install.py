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
            private = state / "personal-workflow"
            private.mkdir(parents=True)
            legacy_sentence = "执行已有开发计划时，按工程工作流直接创建独立的 [Coding/Codex] 编码子会话。"
            (private / "entry.md").write_text(
                "# T3 个人工作流\n\n"
                "在 T3 Code 顶层对话中，收到工程、文档或个人工作请求时，先读取 "
                "`legacy-router`，再从 `legacy-skills` 读取对应的 SKILL.md。"
                f"{legacy_sentence}"
                "这些规则适用于所选主 Agent。受委派的子会话直接完成分配的任务。\n",
                encoding="utf-8",
            )
            self.assertIn(legacy_sentence, (private / "entry.md").read_text(encoding="utf-8"))

            plan, _, unsupported = install.configure(state, user)
            self.assertFalse(unsupported)
            plan.apply()
            private = state / "personal-workflow"
            entry = (private / "entry.md").read_text(encoding="utf-8")
            self.assertIn("核对范围后直接进入编码阶段，按分工委派独立的编码子会话", entry)
            self.assertNotIn(legacy_sentence, entry)
            self.assertNotIn("直接创建独立的 [Coding/Codex]", entry)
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
