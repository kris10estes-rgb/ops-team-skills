from conftest import ROOT
from ops_skills import lint

SKILLS = sorted((ROOT / "skills").glob("*/SKILL.md"))


def test_eight_skills():
    assert len(SKILLS) == 8


def test_every_skill_passes_lint():
    assert lint.check_all(ROOT) == []


def test_lint_catches_a_missing_section(tmp_path):
    folder = tmp_path / "skills" / "demo"
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(
        "---\nname: demo\ndescription: A demo skill that exists only to prove the lint test works.\n---\n\n"
        "## Team rules\n\n## Practice mode\n\n## Time log\n",
        encoding="utf-8",
    )
    problems = lint.check_all(tmp_path)
    assert problems == ["demo: missing section '## Never, even with a yes'"]


def test_lint_catches_a_wrong_name(tmp_path):
    folder = tmp_path / "skills" / "demo"
    folder.mkdir(parents=True)
    body = "\n".join(lint.REQUIRED_SECTIONS)
    (folder / "SKILL.md").write_text(
        f"---\nname: other\ndescription: A demo skill that exists only to prove the lint test works.\n---\n{body}\n",
        encoding="utf-8",
    )
    assert lint.check_all(tmp_path) == ["demo: front matter name must be 'demo'"]

