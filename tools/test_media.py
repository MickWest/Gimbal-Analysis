"""Offline media checks. Run python3 -m unittest discover -s tools -p test_media.py"""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

if __package__:
    from . import media
else:
    import media


class CatalogTest(TestCase):
    def test_one_github_player_per_clip(self):
        # GitHub renders a linked poster as another player for the same attachment.
        catalog = (media.ROOT / "Media/README.md").read_text()
        for row in media.load():
            if row["github"]:
                with self.subTest(clip=row["id"]):
                    self.assertEqual(catalog.count(row["github"]), 1)
                    self.assertIn("\n\n" + row["github"] + "\n\n", catalog)


class MediaTest(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.cache = self.root/"assets"
        self.cache.mkdir()
        self.src = self.cache/"demo.zip"
        self.src.write_bytes(b"test bytes")
        self.dest = self.root/"data/demo.zip"
        self.row = {"id": "a-test", "asset": "demo.zip", "paths": ["data/demo.zip"],
                    "poster": None, "github": None, "youtube": None, "download": None,
                    "sha256": media.checksum(self.src), "bytes": self.src.stat().st_size}
        self.file = self.root/"Media/manifest.json"
        self.file.parent.mkdir()

    def entries(self, *rows):
        self.file.write_text(json.dumps({"repository": media.PROJECT, "tag": media.TAG,
                                         "assets": rows or [self.row]}))
        return media.load(self.root)

    def test_offline(self):
        with patch.object(media, "get", side_effect=AssertionError("unexpected request")):
            self.assertEqual(media.process(self.root, self.entries()), 1)
            self.assertFalse(self.dest.exists())
            media.process(self.root, self.entries(), restore=True, cache=self.cache)
            self.assertEqual(self.dest.read_bytes(), self.src.read_bytes())
            self.assertEqual(media.process(self.root, self.entries(), restore=True, cache=self.cache), 0)

    def test_corrupt_original_or_existing_file(self):
        rows = self.entries()
        self.src.write_bytes(b"test Bytes")
        with self.assertRaises(ValueError):
            media.process(self.root, rows, restore=True, cache=self.cache)
        self.assertFalse(self.dest.exists())
        self.src.write_bytes(b"test bytes")
        self.dest.parent.mkdir()
        self.dest.write_bytes(b"user data")
        with self.assertRaises(ValueError):
            media.process(self.root, rows, restore=True, cache=self.cache)
        self.assertEqual(self.dest.read_bytes(), b"user data")

    def test_wrong_path_or_url(self):
        for path in ("../x.zip", "/x.zip", "data/../x.zip", ".git/a.zip", "x.mp4", "bad\\a.zip"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.entries({**self.row, "paths": [path]})
        (self.root/"data").symlink_to(self.cache, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.entries()
        (self.root/"data").unlink()
        with self.assertRaisesRegex(ValueError, "download"):
            self.entries({**self.row, "download": media.release("different.zip")})
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.entries(self.row, self.row)

    def test_download(self):
        with patch.object(media, "get") as get, self.assertRaisesRegex(ValueError, "Awaiting"):
            media.process(self.root, self.entries(), restore=True, remote=True)
        get.assert_not_called()
        rows = self.entries({**self.row, "download": media.release(self.row["asset"])})
        with patch.object(media, "get", side_effect=lambda u, f, n: f.write(b"wrong")):
            with self.assertRaises(ValueError):
                media.process(self.root, rows, restore=True, remote=True)
        self.assertFalse(self.dest.exists())
        with patch.object(media, "get", side_effect=lambda u, f, n: f.write(self.src.read_bytes())):
            media.process(self.root, rows, restore=True, remote=True)
        self.assertEqual(self.dest.read_bytes(), self.src.read_bytes())

    def video(self):
        pic = self.root/"Media/posters/demo.jpg"
        pic.parent.mkdir()
        pic.write_bytes(b"poster")
        return {**self.row, "asset": "demo.mp4", "paths": ["videos/demo.mp4"],
                "id": "demo", "poster": "Media/posters/demo.jpg", "poster_bytes": 6,
                "poster_sha256": media.checksum(pic)}

    def test_video_and_posters(self):
        video = self.video()
        self.assertEqual(self.entries(video), [video])
        with self.assertRaisesRegex(ValueError, "YouTube"):
            self.entries({**video, "youtube": "https://example.org/watch"})
        (self.root/video["poster"]).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "changed"):
            self.entries(video)

    def test_viewing_without_release(self):
        video = self.video()
        video.update(github="https://" + "github.com/user-attachments/assets/12345678-abcd-abcd-abcd-123456789012",
                     github_bytes=7, github_sha256=media.hashlib.sha256(b"preview").hexdigest(),
                     youtube="https://www.youtube.com/watch?v=a-Bcd_Efghi", title="Catalog heading")
        rows = self.entries(self.row, video)
        metadata = {"type": "video", "provider_name": "YouTube", "title": "Upload title",
                    "html": '<iframe src="https://www.youtube.com/embed/a-Bcd_Efghi?feature=oembed"></iframe>'}
        oembed = "https://www.youtube.com/oembed?" + media.urlencode({"url": video["youtube"], "format": "json"})

        def respond(url, out, limit):
            return out.write({video["github"]: b"preview", oembed: json.dumps(metadata).encode()}[url])

        with patch.object(media, "ROOT", self.root), patch.object(media, "load", return_value=rows), \
                patch.object(media, "get", side_effect=respond) as get, patch("builtins.print") as report:
            with self.assertRaisesRegex(ValueError, "Awaiting"):
                media.main(["check", "--online"])
            get.assert_not_called()
            media.main(["check", "--viewing"])
            self.assertEqual([call.args[0] for call in get.call_args_list], [video["github"], oembed])
            report.assert_any_call("demo — Upload title")
            self.assertFalse((self.root/video["paths"][0]).exists())
            get.reset_mock()
            with self.assertRaisesRegex(ValueError, "No videos"):
                media.main(["check", "--viewing", self.row["id"]])
            get.assert_not_called()

    def test_viewing_checks_attachment_size_and_hash(self):
        row = self.video()
        row.update(github="https://" + "github.com/user-attachments/assets/12345678-abcd-abcd-abcd-123456789012",
                   github_bytes=row["bytes"], github_sha256=row["sha256"],
                   download=media.release(row["asset"]))
        for wrong in (b"short", b"test Bytes"):
            with self.subTest(wrong=wrong), patch.object(media, "get", side_effect=lambda u, f, n: f.write(wrong)) as get:
                with self.assertRaisesRegex(ValueError, "changed"):
                    media.online(row, viewing=True)
                self.assertEqual(get.call_args.args[0], row["github"])

    def test_viewing_checks_youtube_id_and_title(self):
        row = {"id": "demo", "youtube": "https://www.youtube.com/watch?v=a-Bcd_Efghi",
               "youtube_title": "Upload title"}
        html = '<iframe src="https://www.youtube.com/embed/a-Bcd_Efghi"></iframe>'
        data = {"title": "Upload title", "html": html}
        self.assertEqual(media.youtube_title(row, data), data["title"])
        for change in ({"html": html.replace("Efghi", "efghi")}, {"html": ""}, {"title": " "}, {"title": "Other"}):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "YouTube"):
                media.youtube_title(row, {**data, **change})
