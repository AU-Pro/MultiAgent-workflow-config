"""Install personal T3 workflow routes into the local providers used by T3 Code."""

import argparse
import hashlib
import json
import os
import shlex
import sys
import tempfile
from pathlib import Path

from adapters.deepseek import overlay


REPO = Path(__file__).resolve().parent
SKILL_NAMES = ("t3-eng-workflow", "t3-doc-workflow", "t3-personal-workflow")
DEFAULT_LEAD = {
    "instanceId": "antigravity",
    "model": "gemini-4-neon",
    "options": [{"id": "thought_level", "value": "high"}],
}
QUOTA_LEAD = {
    "instanceId": "codex",
    "model": "gpt-6.2-astra",
    "options": [{"id": "reasoningEffort", "value": "medium"}],
}


def load_json(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def as_json(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


class Installation:
    def __init__(self):
        self.changes = {}

    def file(self, path, content):
        target = path.resolve()
        if not target.is_file() or target.read_text(encoding="utf-8") != content:
            self.changes[target] = ("write", content)

    def link(self, path, target):
        if path.is_symlink() and path.resolve() == target.resolve():
            return
        if path.is_symlink() or path.exists():
            raise ValueError(f"已有其他内容，请先合并此入口：{path}")
        self.changes[path] = ("link", target)

    def remove_owned_link(self, path, target):
        if path.is_symlink() and path.resolve() == target.resolve():
            self.changes[path] = ("unlink", None)

    def apply(self):
        for path, (action, value) in self.changes.items():
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            if action == "link":
                path.symlink_to(value)
            elif action == "unlink":
                path.unlink()
            else:
                with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                                 dir=path.parent, delete=False) as tmp:
                    tmp.write(value)
                if path.exists():
                    os.chmod(tmp.name, path.stat().st_mode & 0o777)
                os.replace(tmp.name, path)


def configure(state_dir, user_dir):
    private = state_dir / "personal-workflow"
    settings_path = state_dir / "settings.json"
    if not settings_path.is_file():
        raise ValueError(f"找不到 T3 设置：{settings_path}")
    settings = load_json(settings_path, {})
    original_settings = as_json(settings)
    instances = settings["providerInstances"]
    change = Installation()
    entry = private / "entry.md"
    router = private / "rules/t3-workflow-router.md"
    skills = private / "skills"
    change.link(private / "rules", REPO / "rules")
    change.link(skills, REPO / "skills")
    change.file(entry, (
        "# T3 个人工作流\n\n"
        "在 T3 Code 顶层对话中，收到工程（含模式切换）、文档或个人工作请求时，先读取 "
        f"`{router}`，再从 `{skills}` 读取对应的 SKILL.md。"
        "工程模式及续接以路由为准。执行已批准的开发计划时，核对主控和工作区后直接进入编码阶段。"
        "受委派的子会话直接完成分配的任务。\n"
    ))
    supported = []
    unsupported = []
    for name, instance in instances.items():
        driver = instance.get("driver", name)
        if driver == "antigravity":
            digest = hashlib.sha256(name.encode()).hexdigest()
            profile = state_dir / "providers" / "antigravity" / digest
            change.link(profile / "config/GEMINI.md", entry)
            for skill in SKILL_NAMES:
                change.link(profile / "antigravity-acp/skills" / skill, REPO / "skills" / skill)
        elif driver == "codex":
            config = instance.setdefault("config", {})
            instructions = (
                "For T3 top-level engineering, document or personal work, first read " + str(entry)
                + " and follow its router. A delegated child executes only its assigned task."
            )
            flag = "-c " + shlex.quote("developer_instructions=" + json.dumps(instructions))
            args = config.get("launchArgs", "")
            if flag not in args:
                if "developer_instructions=" in args:
                    raise ValueError(f"请先合并 {name} 已有的 developer_instructions 启动参数")
                config["launchArgs"] = (args + " " + flag).strip()
        elif driver == "cursor":
            hook_path = user_dir / ".cursor/hooks.json"
            hooks = load_json(hook_path, {"version": 1})
            command = shlex.join(["/usr/bin/python3", str(REPO / "adapters/cursor-session-start.py"), str(entry)])
            session_hooks = hooks.setdefault("hooks", {}).setdefault("sessionStart", [])
            if not any(hook.get("command") == command for hook in session_hooks):
                session_hooks.append({"command": command})
                change.file(hook_path, as_json(hooks))
        elif driver == "claudeAgent":
            config = instance.setdefault("config", {})
            args = config.get("launchArgs", "")
            flag = "--append-system-prompt-file " + shlex.quote(str(entry))
            if flag not in args:
                if "--append-system-prompt-file" in args:
                    raise ValueError(f"请先合并 {name} 已有的系统提示文件")
                config["launchArgs"] = (args + " " + flag).strip()
        elif driver == "acpRegistry" and Path(instance.get("config", {}).get("commandPath", "")).name == "dsh":
            config = instance["config"]
            patch = private / "deepseek.patch.json"
            change.file(patch, as_json(overlay(private)))
            args = config.setdefault("commandArgs", [])
            if not any(args[i:i + 2] == ["--patch", str(patch)] for i in range(len(args))):
                args.extend(["--patch", str(patch)])
        else:
            if instance.get("enabled", True):
                unsupported.append(name)
            continue
        supported.append(name)

    # Retire only the old installer's two links and its exact manifest entry.
    old = user_dir / ".gemini/config"
    old_main = old / "GEMINI.md"
    if old_main.is_symlink() and old_main.resolve() == REPO / "rules/t3-workflow-router.md":
        backups = sorted(old.glob("GEMINI.md.bak.*"))
        if backups:
            print("旧安装器保留的独立 AGY 指令备份：" + ", ".join(map(str, backups)), file=sys.stderr)
    for path in (old_main, old / "rules/t3-workflow-router.md"):
        change.remove_owned_link(path, REPO / "rules/t3-workflow-router.md")
    manifest_path = old / "skills.json"
    manifest = load_json(manifest_path, {})
    entries = manifest.get("entries", [])
    old_entries = [{"path": path, "include_only": list(SKILL_NAMES)}
                   for path in (str(REPO / "skills"), "~/.agents/MultiAgent-workflow-config/skills")]
    keep = [item for item in entries if item not in old_entries]
    if keep != entries:
        manifest["entries"] = keep
        change.file(manifest_path, as_json(manifest))

    if settings.get("defaultModelSelection") is None:
        settings["defaultModelSelection"] = DEFAULT_LEAD
    if settings.get("fallbackModelSelection") is None:
        settings["fallbackModelSelection"] = QUOTA_LEAD
    if as_json(settings) != original_settings:
        change.file(settings_path, as_json(settings))
    return change, supported, unsupported


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="只检查安装状态")
    parser.add_argument("--base-dir", type=Path,
                        default=Path(os.environ.get("T3CODE_HOME") or Path.home() / ".t3"))
    args = parser.parse_args()
    state_dir = args.base_dir.expanduser().resolve() / "userdata"
    change, supported, unsupported = configure(state_dir, Path.home())
    if args.check and change.changes:
        for path in change.changes:
            print(f"需要安装或更新：{path}", file=sys.stderr)
        return 1
    if not args.check:
        change.apply()
    print(f"T3 工作流配置已就绪（{', '.join(supported)}）")
    print(f"入口：{state_dir / 'personal-workflow/entry.md'}")
    if unsupported:
        print("以下已启用的 Provider 需要接入上述入口：" + ", ".join(unsupported), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
