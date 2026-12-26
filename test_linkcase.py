"""Run with python3 -m unittest -v. Only the last test needs Git."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from linkcase import correction, links, path_index


class LinkTests(unittest.TestCase):
    def setUp(self):
        self.index = path_index(['docs/Setup.md', 'img/First Step.png', 'README.md'])

    def test_wrong_case_in_filename(self):
        self.assertEqual(correction('README.md', 'docs/setup.md', self.index), 'docs/Setup.md')

    def test_nested_image_keeps_query_and_fragment(self):
        url = '../IMG/first%20step.png?raw=1#example'
        fixed = correction('docs/Setup.md', url, self.index)
        self.assertEqual(fixed, '../img/First%20Step.png?raw=1#example')

    def test_repository_root_and_directories(self):
        self.assertEqual(correction('docs/Setup.md', '/readme.md', self.index), '/README.md')
        self.assertEqual(correction('README.md', 'Docs/', self.index), 'docs/')

    def test_no_guess_for_unknown_exact_or_ambiguous_paths(self):
        index = path_index(['Guide.md', 'guide.md'])
        for url in ['missing.md', 'guide.md', 'GUIDE.md']:
            with self.subTest(url=url):
                self.assertIsNone(correction('README.md', url, index))

    def test_skip_external_links_and_section_anchors(self):
        for url in ['https://example.org/readme.md', '//example.org', '#Setup', 'mailto:me@example.org']:
            with self.subTest(url=url):
                self.assertIsNone(correction('README.md', url, self.index))

    def test_ignore_code_and_keep_line_numbers(self):
        text = ('`[example](wrong.md)`\n'
                '```md\n[example](wrong.md)\n```\n'
                '~~~\n[example](wrong.md)\n~~~\n'
                '[read](docs/setup.md "Guide") and ![img](img/First%20Step.png)')
        self.assertEqual(list(links(text)), [(8, 'docs/setup.md'), (8, 'img/First%20Step.png')])

    def test_real_git_checkout_before_and_after_fix(self):
        script = Path(__file__).with_name('linkcase.py').resolve()
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder)
            subprocess.run(['git', 'init', '-q', repo], check=True)
            (repo / 'docs').mkdir()
            (repo / 'docs/Setup.md').write_text('# Setup\n', encoding='utf-8')
            readme = repo / 'README.md'
            readme.write_text('[Setup](docs/setup.md)\n', encoding='utf-8')
            subprocess.run(['git', '-C', repo, 'add', '-f', 'README.md', 'docs/Setup.md'], check=True)
            command = [sys.executable, script, repo]
            before = subprocess.run(command, text=True, capture_output=True)
            self.assertEqual(before.returncode, 1, before.stderr)
            self.assertIn('README.md:1: docs/setup.md -> docs/Setup.md', before.stdout)
            self.assertEqual(readme.read_text(encoding='utf-8'), '[Setup](docs/setup.md)\n')
            readme.write_text('[Setup](docs/Setup.md)\n', encoding='utf-8')
            after = subprocess.run(command, text=True, capture_output=True)
            self.assertEqual(after.returncode, 0, after.stderr)
            self.assertIn('Markdown files checked: 2. Case mismatches: 0.', after.stdout)
