"""Offline checks on disposable Markdown, metadata, and short media fixtures."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from bs4 import BeautifulSoup

if __package__:
    from . import ReaderLinks
    from .site_build import build, check
else:
    import ReaderLinks
    from site_build import build, check


class ReadingSite(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "guide"
        self.assets = self.root.parent / "assets"
        self.out = self.root / "site"
        self.write("README.md", "# Gimbal\n\n[A clip](Media/README.md#a-clip)\n\n## Details\n")
        self.write("Media/README.md", "# Media\n\n## A clip\n\n![Frame](posters/a-clip.jpg)\n")
        self.write("Media/posters/a-clip.jpg", b"poster")
        self.assets.mkdir()
        (self.assets / "clip.mp4").write_bytes(b"movie")
        self.entry = {
            "id": "a-clip", "title": "A clip", "asset": "clip.mp4",
            "paths": ["Studies/Katana/clip.mp4"], "sha256": sha256(b"movie").hexdigest(),
            "bytes": 5, "poster": "Media/posters/a-clip.jpg", "poster_bytes": 6,
            "poster_sha256": sha256(b"poster").hexdigest(),
            "youtube": None, "github": None, "download": None,
        }
        self.manifest()

    def manifest(self):
        self.write("Media/manifest.json", json.dumps({
            "repository": "MickWest/Gimbal-Analysis", "tag": "media-v1", "assets": [self.entry]}))

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode() if isinstance(text, str) else text)

    def html(self, name="index.html"):
        return BeautifulSoup((self.out / name).read_text(), "html.parser")

    def test_full_size_illustration_and_caption(self):
        self.write("images/step.svg", '<svg xmlns="http://www.w3.org/2000/svg"/>')
        self.write("Claims/Level.md", """# Leveling

![The first step](../images/step.svg)

*Compare the [measurements](../README.md).*

Next paragraph.

[![Linked preview](../images/step.svg)](../README.md)
""")
        build(self.root)
        doc = self.html("Claims/Level.md.html")
        self.assertEqual(len(doc.select("figure")), 1)
        self.assertEqual(doc.figure.a["href"], doc.img["src"])
        self.assertEqual(doc.img["alt"], "The first step")
        self.assertEqual(doc.figcaption.a["href"], "../index.html")
        self.assertEqual(doc.figure.find_next_sibling().text, "Next paragraph.")
        self.assertEqual(doc.find("img", alt="Linked preview").parent["href"], "../index.html")

    def test_demo_cannot_be_bundled_in_release(self):
        self.write("demo.MP4", b"movie")
        self.write("Files.sha256", sha256(b"movie").hexdigest() + "  demo.MP4\n")
        with self.assertRaisesRegex(ValueError, "outside Git"):
            build(self.root)

    def test_attachment_and_challenge_navigation(self):
        self.write("README.md", "# Home\n\n## Challenges and answers\n")
        self.write("Claims/Tilt.md", "# Tilt\n\n[Compare](../Media/README.md#a-clip)\n")
        url = "https://" + "github.com/user-attachments/assets/12345678-1234-1234-1234-123456789abc"
        self.entry.update(github=url, github_bytes=5, github_sha256=self.entry["sha256"])
        self.manifest()
        build(self.root)
        article = self.html("Claims/Tilt.md.html")
        self.assertEqual(article.video["src"], url)
        self.assertEqual(article.video["preload"], "none")
        self.assertTrue(article.find("a", href=url))
        self.assertTrue(article.find("a", href="../index.html#challenges-and-answers"))
        build(self.root, self.assets)
        self.assertEqual(self.html("Claims/Tilt.md.html").video["src"], "../Studies/Katana/clip.mp4")

    def test_local_and_public_players(self):
        self.write("Studies/Katana/README.md", "# Study\n\n[Watch](clip.mp4)\n")
        self.entry["youtube"] = "https://www.youtube.com/watch?v=abcdefghijk"
        self.manifest()
        self.assertEqual(build(self.root, self.assets), check(self.out))
        self.assertEqual(self.html().video["src"], "Studies/Katana/clip.mp4")
        self.assertEqual(self.html("Media/index.html").video["poster"], "posters/a-clip.jpg")
        self.assertEqual(self.html("Studies/Katana/index.html").video["src"], "clip.mp4")
        self.assertEqual((self.out / "Studies/Katana/clip.mp4").read_bytes(), b"movie")
        build(self.root)
        self.assertEqual(self.html().iframe["src"], "https://www.youtube-nocookie.com/embed/abcdefghijk")
        self.assertFalse((self.out / "Studies/Katana/clip.mp4").exists())

    def test_clip_references_share_one_player_and_keep_sources(self):
        self.entry["youtube"] = "https://www.youtube.com/watch?v=abcdefghijk"
        self.manifest()
        self.write("Studies/Katana/frame.png", b"still")
        self.write("Studies/Katana/README.md", """# Comparison

[![Frame](frame.png)](../../Media/README.md#a-clip)

[Watch](clip.mp4) or [compare](https://www.youtube.com/watch?v=abcdefghijk).

[Watch again](../../Media/README.md#a-clip)
""")
        build(self.root, self.assets)
        doc = self.html("Studies/Katana/index.html")
        self.assertEqual(len(doc.select("figure.player")), 1)
        self.assertEqual(doc.video["poster"], "frame.png")
        self.assertIsNone(doc.img)
        self.assertIn("Frame", doc.select_one('figcaption a[href="frame.png"]')["aria-label"])
        self.assertTrue(doc.select_one('figcaption a[href="../../Media/index.html#a-clip"]'))
        self.assertTrue(doc.figcaption.find("a", href=self.entry["youtube"]))
        self.assertEqual(len(doc.select('a[data-play="play-a-clip"][href="#play-a-clip"]')), 3)
        self.assertEqual(doc.script["src"], "../../playback.js")
        self.assertTrue((self.out / "playback.js").is_file())
        build(self.root)
        doc = self.html("Studies/Katana/index.html")
        self.assertEqual(len(doc.select("figure#play-a-clip iframe")), 1)
        self.assertTrue(doc.select_one('figcaption a[href="frame.png"]'))

    def test_citation_times_are_preserved_without_loading_players(self):
        self.write("Claims/Passages.md", """# Citations

[Passage](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=288s)
[Clip](https://youtu.be/kIWEPmyf86U?t=1h2m3s)
[Other](https://example.org/watch?v=hk_cuDp3pY4)
[Invalid](https://youtu.be/kIWEPmyf86U?t=no)
""")
        build(self.root)
        doc = self.html("Claims/Passages.md.html")
        self.assertFalse(doc.iframe)
        links = doc.select("a[data-youtube]")
        self.assertEqual([a["data-youtube"] for a in links], [
            "https://www.youtube-nocookie.com/embed/hk_cuDp3pY4?start=288",
            "https://www.youtube-nocookie.com/embed/kIWEPmyf86U?start=3723",
        ])
        self.assertEqual(links[0]["href"], "https://www.youtube.com/watch?v=hk_cuDp3pY4&t=288s")
        self.assertEqual(doc.script["src"], "../playback.js")

    def test_standalone_article_gets_player_and_no_duplicate_attachment(self):
        url = "https://" + "github.com/user-attachments/assets/12345678-1234-1234-1234-123456789abc"
        self.entry.update(github=url, github_bytes=5, github_sha256=self.entry["sha256"])
        self.manifest()
        self.write("report.html", '<main><p><a href="Media/README.md#a-clip">Watch</a></p>'
                   f'<p>{url}</p></main>')
        build(self.root)
        doc = self.html("report.html")
        self.assertEqual(len(doc.select("main video")), 1)
        self.assertEqual(doc.main.a["href"], "#play-a-clip")
        self.assertEqual(doc.video["src"], url)
        self.assertNotIn(url, doc.main.get_text())

    def test_markdown_navigation(self):
        sources = {
            "README.md": "",
            "Studies/Example/README.md": "Studies/Example/",
            "Claims/Two words.md": "Claims/Two%20words.md.html",
            ".github/ISSUE_TEMPLATE/check.md": "repository/ISSUE_TEMPLATE/check.md.html",
        }
        for name, path in sources.items():
            url = ReaderLinks.SITE_URL + path
            link = f"**[View as web page with embedded videos]({url})**"
            self.assertEqual(ReaderLinks.web_link(name), link)
            header = "---\nname: Check\n---\n\n" if name.startswith(".github") else ""
            body = "# Example\n\n[Files](" + "../" * name.count("/") + "source/)\n"
            self.write(name, header + link + "\n\n" + body)
        self.write("source/a.csv", "1,2\n")
        build(self.root)
        for name in sources:
            doc = self.html(ReaderLinks.page(name))
            self.assertNotIn("View as web page", doc.get_text())
            back = doc.footer.find("a", string="View original Markdown on GitHub")
            self.assertEqual(back["href"], "https://github.com/MickWest/Gimbal-Analysis/blob/main/"
                             + name.replace(" ", "%20"))
        self.assertNotIn("original Markdown", self.html("source/index.html").footer.get_text())

    def test_release_navigation(self):
        root = Path(__file__).resolve().parents[1]
        for line in (root / "Files.sha256").read_text().splitlines():
            name = line.split("  ", 1)[1]
            if name.endswith(".md"):
                text = (root / name).read_text(encoding="utf-8")
                _, body = ReaderLinks.split_header(text)
                self.assertTrue(body.startswith(ReaderLinks.web_link(name) + "\n\n"), name)
                self.assertEqual(body.count(ReaderLinks.web_link(name)), 1, name)

    def test_pages_address_is_only_for_site_navigation(self):
        def validate(url):
            files = {"README.md": f"[Read online]({url})".encode()}
            return ReaderLinks.check("Gimbal-Analysis", files, {"Gimbal-Analysis"})

        site = "https://mickwest.github.io/Gimbal-Analysis/"
        self.assertEqual(validate(site), [site])
        link = ReaderLinks.web_link("Topic.md").encode() + b"\n\n"
        for name, text in [("Wrong.md", link), ("Topic.md", b"Body\n" + link)]:
            with self.assertRaisesRegex(ValueError, "Expected the public GitHub project URL"):
                ReaderLinks.check("Gimbal-Analysis", {name: text}, {"Gimbal-Analysis"})
        for url in (site + "data.csv", site.replace("https:", "http:"), site.replace("mickwest", "other")):
            with self.assertRaisesRegex(ValueError, "Expected the public GitHub project URL"):
                validate(url)

    def test_directory_links_templates_and_names(self):
        self.write("README.md", """# Guide

[File list](source/) · [Template](.github/ISSUE_TEMPLATE/check.md) · [Report](report.md#s1--a-test)
[Read with inline video](https://mickwest.github.io/Gimbal-Analysis/)

| One | Two |
| --- | --- |
| 1 | 2 |
""")
        self.write(".github/ISSUE_TEMPLATE/check.md", "# Test\n\n[Workflow](../workflows/verify.yml)\n")
        self.write(".github/workflows/verify.yml", "name: Verify\n")
        self.write("source/numbers.csv", "one,two\n")
        self.write("report.html", '<a href="report.md#s1--a-test-1">Next</a>')
        self.write("report.md", "# Report\n\n## S1 · A test\n\n## S1 · A test\n")
        build(self.root)
        self.assertIsNotNone(self.html().table)
        self.assertTrue(self.html().find("a", href="https://github.com/MickWest/Gimbal-Analysis"))
        self.assertFalse((self.out / ".github").exists())
        self.assertTrue(self.html().find("a", href="repository/ISSUE_TEMPLATE/check.md.html"))
        self.assertTrue((self.out / "repository/workflows/verify.yml").is_file())
        self.assertEqual(self.html("report.html").a["href"], "report.md.html#s1--a-test-1")
        self.assertTrue(self.html("source/index.html").find("a", href="numbers.csv"))

    def test_unlisted_material(self):
        self.write("local/original.mp4", "ignored")
        self.write("venv/temp.md", "ignored")
        self.write("out/ignored.md", "ignored")
        self.write(".env", "ignored")
        self.write("survey/archive.zip", "ignored")
        self.write("video.wmv", "ignored")
        self.write("Claims/scripts/viewer.html", "ignored template")
        self.write("unlisted.txt", "ignored by Git")
        self.write(".gitignore", "unlisted.txt\n")
        subprocess.run(["git", "init", "-q", self.root], check=True)
        build(self.root)
        for name in ("local", "venv", ".env", "out", "survey", "video.wmv", "Claims", "unlisted.txt"):
            self.assertFalse((self.out / name).exists())
        self.assertIsNone(self.html().video)
        self.assertEqual(self.html().figure.img["src"], "Media/posters/a-clip.jpg")

    def test_release_uses_only_reviewed_files(self):
        index = "".join(f"{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(self.root)}\n"
                        for p in self.root.rglob("*") if p.is_file())
        self.write("Files.sha256", index)
        self.write("notes.md", "# Unreviewed notes")
        self.write("log.txt", "Not for export")
        build(self.root)
        self.assertFalse((self.out / "notes.md.html").exists())
        self.assertFalse((self.out / "log.txt").exists())
        self.assertTrue((self.out / "Files.sha256").is_file())
        self.write("README.md", "# Changed wording")
        with self.assertRaisesRegex(ValueError, "Files.sha256"):
            build(self.root)

    def test_interactive_page_has_one_player(self):
        self.write("Claims/RedLine.html", '<video id="movie" controls data-src="../Studies/Katana/clip.mp4">'
                   '</video><p><a href="../Media/README.md#a-clip">Media record</a></p>')
        build(self.root, self.assets)
        doc = self.html("Claims/RedLine.html")
        self.assertEqual(len(doc.select("video")), 1)
        self.assertEqual(doc.video["src"], "../Studies/Katana/clip.mp4")
        build(self.root)
        self.assertFalse(self.html("Claims/RedLine.html").video.has_attr("src"))

    def test_errors_leave_prior_site_intact(self):
        build(self.root)
        original = (self.out / "index.html").read_bytes()
        (self.assets / "clip.mp4").write_bytes(b"wrong")
        with self.assertRaisesRegex(ValueError, "Missing or changed"):
            build(self.root, self.assets)
        for broken in ("missing.md", "#no-such-heading", "../../outside.md", "file:///tmp/name"):
            self.write("README.md", f"# Gimbal\n\n[Broken]({broken})\n")
            with self.assertRaises(ValueError):
                build(self.root)
            self.assertEqual((self.out / "index.html").read_bytes(), original)

    def test_reader_urls(self):
        self.write("Claims/Reader.html", """<a id="methods" href="Methods.md">Methods</a>
<script>
const rows=[{"id":"C38","test":"Track","stills":[1],"parts":[{"first":263}]}];
</script>""")
        self.write("Claims/Methods.md", "# Methods\n\n## Track\n")
        self.write("Claims/Claims.md", "# Claims\n\n### C38\n")
        self.write("Claims/Passages.md", '# Passages\n\n<a id="q263"></a> Caption\n')
        self.write("Claims/README.md", "# Claims\n\n[Timeline](Reader.html#C38)")
        build(self.root)
        self.assertEqual("Methods.md.html", self.html("Claims/Reader.html").a["href"])
        self.write("Claims/Passages.md", "# Passages\n")
        with self.assertRaisesRegex(ValueError, "q263"):
            build(self.root)
        self.write("Claims/Passages.md", '# Passages\n\n<a id="q263"></a> Caption\n')
        self.write("Claims/README.md", "# Claims\n\n[Missing](Reader.html#C99)")
        with self.assertRaisesRegex(ValueError, "C99"):
            build(self.root)


if __name__ == "__main__":
    unittest.main()
