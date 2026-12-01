"""Render the additive DeepSeek Harness patch used by the T3 ACP instance."""

import json
import sys
from pathlib import Path


def overlay(private_dir: Path) -> list:
    private_dir = Path(private_dir).resolve()
    return [{"insert": [
        {
            "id": "t3-personal-workflow-router",
            "name": str(Path(__file__).with_name("deepseek-router.cjs").resolve()),
            "config": {"entry": str(private_dir / "entry.md")},
        },
        {
            "id": "t3-personal-workflow-skills",
            "name": "@deepseek-ai/dsh-skill-filesystem",
            "config": {
                "providerName": "t3-personal-workflow",
                "includeDefaultRoots": False,
                "customSkillDirs": [str(private_dir / "skills")],
            },
        },
    ]}]


if __name__ == "__main__":
    print(json.dumps(overlay(Path(sys.argv[1])), ensure_ascii=False, indent=2))
