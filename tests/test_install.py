"""Exercise install.py from outside the checkout, using only temporary projects."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILLS = sorted(path.parent for path in (ROOT / "skills").glob("shotspeak*/SKILL.md"))
FILES = ("SKILL.md", "agents/openai.yaml")


class InstallTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name) / "镜译 测试项目"
        self.project.mkdir()
        self.skills = self.project / ".agents" / "skills"

    def install(self, *args, agent="codex", success=True):
        result = subprocess.run(
            [sys.executable, str(ROOT / "install.py"), "--agent", agent, *args],
            cwd=self.project, capture_output=True, timeout=30,
        )
        self.assertEqual(result.returncode == 0, success, result)

    def test_invalid_checker_blocks_install_before_any_writes(self):
        checkout = self.project / "source"
        shutil.copytree(ROOT / "skills", checkout / "skills")
        shutil.copyfile(ROOT / "install.py", checkout / "install.py")
        script = checkout / "skills/shotspeak/scripts/check_delivery.py"
        for broken in (b"", b"# empty\n", b"def inspect(", b"return 1", b"\xff"):
            with self.subTest(source=broken):
                script.write_bytes(broken)
                result = subprocess.run(
                    [sys.executable, str(checkout / "install.py"), "--agent", "codex"],
                    cwd=self.project, capture_output=True, timeout=30,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(b"check_delivery.py", result.stderr)
                self.assertNotIn(b"Traceback", result.stderr)
                self.assertFalse(self.skills.parent.exists())

    def test_checker_validation_does_not_execute_source(self):
        checkout = self.project / "source"
        shutil.copytree(ROOT / "skills", checkout / "skills")
        shutil.copyfile(ROOT / "install.py", checkout / "install.py")
        script = checkout / "skills/shotspeak/scripts/check_delivery.py"
        with script.open("ab") as output:
            output.write(b"\nraise RuntimeError('must not run during install')\n")
        subprocess.run(
            [sys.executable, str(checkout / "install.py"), "--agent", "codex"],
            cwd=self.project, capture_output=True, timeout=30, check=True,
        )
        installed = self.skills / "shotspeak/scripts/check_delivery.py"
        self.assertEqual(installed.read_bytes(), script.read_bytes())

    def test_project_path_and_host_layouts(self):
        self.assertEqual(len(SKILLS), 9)
        for agent, folder in (
            ("codex", ".agents"), ("antigravity", ".agents"),
            ("claude-code", ".claude"), ("cursor", ".cursor"), ("opencode", ".opencode"),
        ):
            with self.subTest(agent=agent):
                target = self.project / agent
                target.mkdir()
                self.install("--project", str(target), agent=agent)
                dest = target / folder / "skills"
                self.assertEqual(set(dest.iterdir()), {dest / src.name for src in SKILLS})
                for src in SKILLS:
                    for name in FILES:
                        copy = dest / src.name / name
                        self.assertEqual(copy.read_bytes(), (src / name).read_bytes())
                        self.assertFalse(copy.samefile(src / name))
        self.assertFalse(self.skills.exists())

    def test_cwd_install_skips_matching_files_and_preserves_other_skills(self):
        other = self.skills / "unrelated" / "SKILL.md"
        other.parent.mkdir(parents=True)
        other.write_bytes(b"keep me")
        self.install()
        sample = self.skills / SKILLS[0].name / "SKILL.md"
        self.assertFalse(sample.samefile(SKILLS[0] / "SKILL.md"))
        os.utime(sample, (946684800, 946684800))
        before = sample.stat().st_mtime_ns
        self.install()
        self.install("--check")
        self.assertEqual(sample.stat().st_mtime_ns, before)
        self.assertEqual(other.read_bytes(), b"keep me")

    def test_review_method_reaches_each_skill_without_importing_project_history(self):
        record = self.project / "LESSONS.md"
        previous = "已有的项目记录，仅属于当前创作目录。".encode()
        record.write_bytes(previous)
        self.install()
        self.install("--check")
        self.assertEqual(record.read_bytes(), previous)
        manual = (ROOT / "ShotSpeak.md").read_text(encoding="utf-8")
        for src in SKILLS:
            with self.subTest(skill=src.name):
                text = (self.skills / src.name / "SKILL.md").read_text(encoding="utf-8")
                body = text.split("---\n", 2)[-1].strip().split("\n", 1)[1]
                self.assertIn("Harness² v1.1", body)
                self.assertIn("故事逻辑与空间逻辑", body)
                self.assertEqual(body.count("## 交稿前 · 正向改写"), 1)
                self.assertEqual(body.count("## 短视频传播与作者试评"), 1)
                for paragraph in body.strip().split("\n\n"):
                    self.assertIn(paragraph, manual, src.name)
                self.assertNotIn(previous, text.encode())
        self.assertEqual(list(self.skills.rglob("LESSONS.md")), [])

    def test_single_file_is_current_and_consolidates_shared_guidance(self):
        subprocess.run(
            [sys.executable, str(ROOT / "tools" / "build_handbook.py"), "--check"],
            cwd=self.project, timeout=30, check=True,
        )
        manual = (ROOT / "ShotSpeak.md").read_text(encoding="utf-8")
        roles = [line.split("　·　")[-1] for line in manual.splitlines()
                 if line.startswith("# ") and "　·　shotspeak" in line]
        self.assertCountEqual(roles, [src.name for src in SKILLS])
        for label in ("**先看成片总长。**", "**片段怎么接。**", "**先选画面，再排时间。**"):
            self.assertEqual(manual.count(label), 1)
        self.assertNotRegex(manual, r"(?m)^## .+\n\n#")

    def test_interview_choices_reach_installed_and_single_file_editions(self):
        self.install()
        for path in [self.skills / "shotspeak" / "SKILL.md", ROOT / "ShotSpeak.md"]:
            text = path.read_text(encoding="utf-8")
            interview = text.split("## 新片访谈", 1)[1].split("\n## ", 1)[0]
            for term in ("可点击选项", "单选", "多选", "自由补充", "纯文本", "BC 结合", "只问缺项"):
                self.assertIn(term, interview, path)
        for role in ("shotspeak-visual", "shotspeak-adapt"):
            body = (self.skills / role / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("可点击", body)
            self.assertIn("多选", body)

    def test_shorts_rubric_is_identical_and_counted_once(self):
        self.install()
        heading = "### 45 秒选片评分 v0.10"
        def rubric(path):
            text = path.read_text(encoding="utf-8")
            self.assertEqual(text.count(heading), 1)
            return text.split(heading, 1)[1].split("\n##", 1)[0].strip()
        guide = rubric(ROOT / "docs" / "audience.md")
        for name in ("shotspeak", "shotspeak-review"):
            self.assertEqual(rubric(self.skills / name / "SKILL.md"), guide)
        rows = [r.split("|") for r in guide.splitlines() if r.startswith("| ")][2:]
        weights = [int(row[2]) for row in rows]
        self.assertEqual(weights, [25, 20, 20, 8, 12, 10, 5])
        self.assertEqual(sum(weights), 100)
        self.assertEqual(sum(weights[2:5]), 40)
        self.assertEqual(sum(weights[:5]), 85)
        self.assertEqual((ROOT / "ShotSpeak.md").read_text(encoding="utf-8").count(guide), 1)

    def test_form_follows_finished_runtime_across_roles(self):
        self.install()
        rules = []
        for name in ("shotspeak", "shotspeak-story", "shotspeak-review"):
            text = (self.skills / name / "SKILL.md").read_text(encoding="utf-8")
            block = text.split("**先看成片总长。**", 1)[1].split("\n\n", 2)
            self.assertIn("不足 3 分钟", block[0])
            self.assertIn("3 分钟及以上才考虑完整故事", block[0])
            self.assertIn("成片总长", block[0])
            self.assertIn("段间留白", block[0])
            self.assertIn("跨时空", block[1])
            rules.append(block[:2])
        self.assertEqual(rules[0], rules[1])
        self.assertEqual(rules[0], rules[2])

    def test_storyboard_first_and_two_independent_prompts(self):
        self.install()
        cue = "第一帧参考首帧锁定人物和分镜，第二帧硬切到"
        manual = (ROOT / "ShotSpeak.md").read_text(encoding="utf-8")
        for name in ("shotspeak", "shotspeak-adapt"):
            text = (self.skills / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(cue, text)
            self.assertIn("真首帧", text)
        self.assertIn(cue, manual)
        self.assertIn("## 专项方法索引", manual)
        examples = (ROOT / "docs" / "models.md").read_text(encoding="utf-8")
        section = examples.split("### D　", 1)[1].split("\n## ", 1)[0]
        prompts = [s[2:] for s in section.splitlines() if s.startswith("> ")]
        self.assertEqual(len(prompts), 2)
        for prompt in prompts:
            self.assertTrue(prompt.startswith(cue))
            self.assertNotIn("……", prompt)
            for term in ("从左到右、从上到下", "尾图", "0–2 秒第 1 格", "4–6 秒第 4 格"):
                self.assertIn(term, prompt)
            self.assertNotIn("同上", prompt)

    def test_check_does_not_create_missing_directories(self):
        self.install("--check", success=False)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_check_does_not_repair_missing_metadata(self):
        self.install()
        metadata = self.skills / SKILLS[-1].name / "agents/openai.yaml"
        metadata.unlink()
        self.install("--check", success=False)
        self.assertFalse(metadata.exists())

    def test_conflict_blocks_all_writes(self):
        src = SKILLS[-1]
        dest = self.skills / src.name
        for name in FILES:
            with self.subTest(file=name):
                shutil.copytree(src, dest)
                (dest / name).write_bytes(b"local edits")
                for args in (("--check",), ()):
                    self.install(*args, success=False)
                    self.assertEqual(list(self.skills.iterdir()), [dest])
                    self.assertEqual((dest / name).read_bytes(), b"local edits")
                shutil.rmtree(dest)

    def test_symlinked_parent_cannot_redirect_install(self):
        outside = self.project.parent / "outside"
        outside.mkdir()
        for link in (self.skills.parent, self.skills):
            with self.subTest(link=link):
                link.parent.mkdir(exist_ok=True)
                try:
                    link.symlink_to(outside, target_is_directory=True)
                except (OSError, NotImplementedError) as error:
                    self.skipTest(f"Directory symlinks unavailable: {error}")
                self.install(success=False)
                self.assertTrue(link.is_symlink())
                self.assertEqual(list(outside.iterdir()), [])
                link.unlink()


if __name__ == "__main__":
    unittest.main()
