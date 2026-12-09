import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "channel-forge"
SKILL_MD = SKILL_DIR / "SKILL.md"


def frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    block = text.split("---", 2)[1]
    fields = {}
    for line in block.strip().splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip().strip('"')
    return fields


class SkillTests(unittest.TestCase):
    def setUp(self):
        self.text = SKILL_MD.read_text(encoding="utf-8")
        self.meta = frontmatter(self.text)

    def test_frontmatter_is_valid(self):
        self.assertTrue(self.meta, "SKILL.md needs a frontmatter block")
        self.assertEqual(self.meta.get("name"), "channel-forge")
        self.assertGreater(len(self.meta.get("description", "")), 200)

    def test_description_says_when_to_use_it(self):
        description = self.meta["description"].lower()
        self.assertIn("use when", description)
        for word in ("channel", "video", "transcript"):
            self.assertIn(word, description)

    def test_every_reference_link_exists(self):
        links = set(re.findall(r"\]\(([^)]+\.md)\)", self.text))
        self.assertTrue(links)
        for link in links:
            self.assertTrue((SKILL_DIR / link).is_file(), f"missing {link}")

    def test_reference_index_matches_files(self):
        on_disk = {path.name for path in (SKILL_DIR / "references").glob("*.md")}
        linked = {Path(link).name for link in re.findall(r"\]\(references/([^)]+)\)", self.text)}
        self.assertEqual(on_disk, linked, "the references table and the folder disagree")

    def test_hard_limits_are_in_the_skill_body(self):
        lowered = self.text.lower()
        self.assertIn("one video at a time", lowered)
        self.assertIn("no script reuse", lowered)
        self.assertIn("no identity cloning", lowered)

    def test_agents_manifest(self):
        manifest = (SKILL_DIR / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("display_name", manifest)
        self.assertIn("$channel-forge", manifest)

    def test_check_env_script_is_executable(self):
        script = SKILL_DIR / "scripts" / "check-env.sh"
        self.assertTrue(script.is_file())
        self.assertTrue(script.stat().st_mode & 0o111)

    def test_install_script_points_at_the_skill(self):
        text = (ROOT / "install-skill.sh").read_text(encoding="utf-8")
        self.assertIn("skills/channel-forge", text)
        self.assertIn(".claude/skills", text)


if __name__ == "__main__":
    unittest.main()
