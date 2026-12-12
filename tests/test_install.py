import json
import re
import tempfile
import unittest
from pathlib import Path

import install


EXPECTED_LEAD = {
    "instanceId": "antigravity",
    "model": "gemini-4-neon",
    "options": [{"id": "thought_level", "value": "high"}],
}
EXPECTED_FALLBACK = {
    "instanceId": "codex",
    "model": "gpt-6.2-astra",
    "options": [{"id": "reasoningEffort", "value": "medium"}],
}


class InstallTests(unittest.TestCase):
    def test_initialize_only_missing_selections(self):
        custom = {
            "instanceId": "codex",
            "model": "gpt-6.3-astra",
            "options": [{"id": "reasoningEffort", "value": "ultra"}],
        }
        cases = [
            ({}, EXPECTED_LEAD, EXPECTED_FALLBACK),
            ({"defaultModelSelection": custom}, custom, EXPECTED_FALLBACK),
            ({"fallbackModelSelection": custom}, EXPECTED_LEAD, custom),
            ({"defaultModelSelection": None, "fallbackModelSelection": None},
             EXPECTED_LEAD, EXPECTED_FALLBACK),
            ({"defaultModelSelection": custom, "fallbackModelSelection": custom}, custom, custom),
        ]
        for selected, lead, fallback in cases:
            with self.subTest(selected=selected), tempfile.TemporaryDirectory() as temp:
                user = Path(temp)
                state = user / ".t3/userdata"
                state.mkdir(parents=True)
                path = state / "settings.json"
                original = {"providerInstances": {}, **selected}
                path.write_text(json.dumps(original))
                plan, _, _ = install.configure(state, user)
                self.assertEqual(json.loads(path.read_text()), original)
                plan.apply()
                self.assertEqual(json.loads(path.read_text()), {
                    "providerInstances": {},
                    "defaultModelSelection": lead,
                    "fallbackModelSelection": fallback,
                })
                self.assertFalse(install.configure(state, user)[0].changes)

    def test_migrate_route_and_repeat_without_disturbing_personal_config(self):
        with tempfile.TemporaryDirectory() as temp:
            user = Path(temp)
            state = user / ".t3/userdata"
            state.mkdir(parents=True)
            settings = {
                "defaultModelSelection": {"instanceId": "antigravity", "model": "legacy"},
                "fallbackModelSelection": {"instanceId": "codex", "model": "legacy"},
                "providerModelPreferences": {"codex": {"modelOrder": ["my-model"]}},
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
            legacy_entry = "主控、备用、所有工程角色和生图统一使用 Codex gpt-6.3-astra。"
            (private / "entry.md").write_text(legacy_entry)

            plan, _, unsupported = install.configure(state, user)
            self.assertFalse(unsupported)
            plan.apply()
            private = state / "personal-workflow"
            entry = (private / "entry.md").read_text(encoding="utf-8")
            self.assertIn(str(private / "rules/t3-workflow-router.md"), entry)
            self.assertIn(str(private / "skills"), entry)
            self.assertNotRegex(entry, r"gpt-|gemini-|grok-|claude-|reasoningEffort")
            profile, = (state / "providers/antigravity").iterdir()
            self.assertTrue((profile / "config/GEMINI.md").samefile(private / "entry.md"))
            for name in install.SKILL_NAMES:
                self.assertTrue((profile / "antigravity-acp/skills" / name / "SKILL.md").samefile(
                    install.REPO / "skills" / name / "SKILL.md"))
            self.assertFalse((gemini / "GEMINI.md").is_symlink())
            self.assertEqual(json.loads((gemini / "skills.json").read_text())["entries"], [other])
            self.assertEqual(json.loads(hooks.read_text())["hooks"]["sessionStart"][0], {"command": "my-hook"})
            actual = json.loads((state / "settings.json").read_text())
            self.assertEqual(actual["defaultModelSelection"], settings["defaultModelSelection"])
            self.assertEqual(actual["fallbackModelSelection"], settings["fallbackModelSelection"])
            self.assertEqual(actual["providerModelPreferences"], settings["providerModelPreferences"])
            self.assertIn("--strict-config", actual["providerInstances"]["codex"]["config"]["launchArgs"])
            self.assertEqual(actual["providerInstances"]["ds"]["config"]["commandArgs"][:2], ["--profile", "acp"])
            self.assertFalse(install.configure(state, user)[0].changes)


class WorkflowTests(unittest.TestCase):
    router = (install.REPO / "rules/t3-workflow-router.md").read_text()
    engineering = (install.REPO / "skills/t3-eng-workflow/SKILL.md").read_text()

    def test_astra_lead_and_delegation_use_their_respective_api_fields(self):
        examples = {}
        for block in re.findall(r"```json\s+(.*?)```", self.router, re.DOTALL):
            examples.update(json.loads(block))
        common = {"model": "gpt-6.3-astra", "options": {"reasoningEffort": "ultra"}}
        self.assertEqual(examples["modelSelection"], {"instanceId": "codex", **common})
        self.assertEqual(examples["target"], {"providerInstanceId": "codex", **common})
        self.assertIn("t3_thread_configure({})", self.router)
        self.assertIn("../../rules/t3-workflow-router.md", self.engineering)

    def test_mixed_targets_and_independent_roles_in_both_modes(self):
        targets = {}
        roles = []
        for line in self.engineering.splitlines():
            if not line.startswith("|"):
                continue
            cells = [cell.strip().strip("`") for cell in line.strip("|").split("|")]
            if len(cells) == 4 and cells[-1].startswith("{"):
                name, provider, model, options = cells
                targets[name] = (provider, model, json.loads(options))
            if len(cells) == 6 and cells[2].startswith("["):
                roles.append(tuple(cells[1:]))

        self.assertEqual(targets, {
            "Neon": ("antigravity", "gemini-4-neon", {"thought_level": "high"}),
            "Grok high": ("cursor", "grok-4.7", {"reasoning_effort": "high"}),
            "Grok xhigh": ("cursor", "grok-4.7", {"reasoning_effort": "xhigh"}),
            "Opus": ("cursor", "claude-opus-5-5", {"effort": "medium"}),
            "6.2 Astra": ("codex", "gpt-6.2-astra", {"reasoningEffort": "ultra"}),
        })
        self.assertCountEqual(roles, [
            ("Neon", "[Req-Review-PM/AGY]", "[Req-Review-PM/Codex]", "design", "plan"),
            ("Grok high", "[Req-Review-Tech/Cursor]", "[Req-Review-Tech/Codex]", "review", "plan"),
            ("6.2 Astra", "[Plan/Codex]", "[Plan/Codex]", "design", "plan"),
            ("Neon", "[Plan-Review-Scope/AGY]", "[Plan-Review-Scope/Codex]", "review", "plan"),
            ("Grok xhigh / Opus", "[Plan-Review-Arch/<Provider>]", "[Plan-Review-Arch/Codex]", "review", "plan"),
            ("6.2 Astra", "[Plan-Review-Security/Codex]", "[Plan-Review-Security/Codex]", "review", "plan"),
            ("Opus", "[Decision/<Provider>]", "[Decision/Codex]", "design", "plan"),
            ("6.2 Astra", "[Coding/Codex]", "[Coding/Codex]", "implementation", "default"),
            ("Grok high", "[Coding/Cursor]", "[Coding-Scoped/Codex]", "implementation", "default"),
            ("Grok high", "[Fix/Cursor]", "[Fix/Codex]", "implementation", "default"),
            ("6.2 Astra", "[Image/Codex]", "[Image/Codex]", "design", "default"),
            ("6.2 Astra", "[Review/Codex]", "[Review/Codex]", "review", "inherit"),
            ("Grok high", "[Review/Cursor]", "[Review-Standards/Codex]", "review", "inherit"),
        ])

    def test_mode_scope_verification_and_restoration(self):
        # Check related concepts together without pinning whole instructions.
        for concepts in [
            ("默认", "常规混合", "用户", "语义", "单个角色"),
            ("仅本任务", "工程任务"),
            ("审批", "重试", "中断", "覆盖"),
            ("原选择", "重复开启", "options"),
            ("下一轮", "实际", "核对", "委派"),
            ("完成", "取消", "终止", "恢复", "核验"),
            ("13", "生图", "复审", "验收", "裁决", "不降档"),
        ]:
            with self.subTest(concepts=concepts):
                self.assertTrue(any(all(term in paragraph for term in concepts)
                                    for paragraph in self.router.split("\n\n")))

    def test_quota_and_acceptance_boundaries(self):
        self.assertIn("Role: <role> (degraded from Opus)", self.router)
        self.assertIn("Acceptance: Pass @ <version>", self.engineering)
        for concepts in [
            ("Grok xhigh", "no architectural impact", "Opus"),
            ("Mixed", "Cursor", "any role"),
            ("6.3 Astra", "Small-Fix Coder", "Localized Fixer", "Lead"),
            ("risk accepted", "Opus", "Astra", "Ask User"),
            ("Neon", "scope", "security", "core architecture"),
        ]:
            with self.subTest(concepts=concepts):
                self.assertTrue(any(all(term in line for term in concepts)
                                    for line in self.engineering.splitlines()))

    def test_document_and_personal_routes_use_their_own_skills(self):
        for name in ("t3-doc-workflow", "t3-personal-workflow"):
            with self.subTest(skill=name):
                relative = f"{name}/SKILL.md"
                self.assertIn(relative, self.router)
                skill = (install.REPO / "skills" / relative).read_text()
                self.assertIn("gpt-6.2-sol", skill)
                self.assertIn("deepseek-v4-pro", skill)
                self.assertIn("[Image/Codex]", skill)
