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

    def test_video_and_posters(self):
        pic = self.root/"Media/posters/demo.jpg"
        pic.parent.mkdir()
        pic.write_bytes(b"poster")
        video = {**self.row, "asset": "demo.mp4", "paths": ["videos/demo.mp4"],
                 "id": "demo", "poster": "Media/posters/demo.jpg", "poster_bytes": 6,
                 "poster_sha256": media.checksum(pic)}
        self.assertEqual(self.entries(video), [video])
        with self.assertRaisesRegex(ValueError, "YouTube"):
            self.entries({**video, "youtube": "https://example.org/watch"})
        pic.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "changed"):
            self.entries(video)
