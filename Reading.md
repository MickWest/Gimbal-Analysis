**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Reading.md.html)**

[Gimbal](README.md) / Reading online and offline

# Read the investigation and watch the comparisons

Each Markdown file starts with **View as web page with embedded videos**. At the bottom of the web page, **View original Markdown on GitHub** returns to the editable source.

Open the [Gimbal reading site](https://mickwest.github.io/Gimbal-Analysis/) to play videos alongside the articles. Select a video link to play the clip or a timestamp to watch the cited passage. The caption keeps a link to the source.

[Three ways to level the panorama](Media/README.md#three-ways-to-level-the-panorama) · [Full-size still](Studies/Katana/figures/three-methods.png)

https://github.com/user-attachments/assets/4a42d924-1ca8-4ece-9df6-f648a9c153eb

*Try the panorama comparison. Watch the frame centers trace different paths as the three versions play in sync.*

On each push to `main`, the [verification workflow](.github/workflows/verify.yml) checks the evidence, runs the tests and builds the site. GitHub Pages publishes the checked HTML with GitHub video attachments and YouTube players. Failed checks leave the previous site online. Pull requests, other branches and manual reproductions run checks without deploying.

Start with the [site map](README.md#site-map), [challenges and answers](README.md#challenges-and-answers) or [94 presentation entries](Claims/Claims.md). On GitHub the Markdown pages link directly to the studies. For each demonstration the [media catalog](Media/README.md) gives a still, duration and exact file fingerprint. GitHub shows attachment players alongside the text and links to the demonstrations hosted on YouTube. The web pages embed both kinds of video. Use the catalog links if an embedded player is unavailable.

The [interactive claim reader](Claims/Reader.html) runs in a browser. Download the repository and open `Claims/Reader.html` to search 94 presentation entries, select slide times and jump to the presentation. The YouTube links open at the relevant passage. For offline playback you can select your own local copy of the same presentation. Its timing must match. No file is sent to a server by the file picker.

## Build the reading site

The [site builder](tools/site_build.py) checks the files listed in [Files.sha256](Files.sha256), converts the Markdown to HTML and rewrites internal links. Each `README.md` becomes `index.html` in the corresponding directory under `site/`. Other pages keep their names and gain an HTML extension, so `Claims/Tilt.md` becomes `site/Claims/Tilt.md.html`. Edit the source files, update their checksums and rebuild to see changes locally. Git ignores `site/`.

When adding an article, put its web link on the first line followed by a blank line. Use the page’s published URL, including the trailing slash for a directory index. The site builder omits this line from the web page and adds the return link automatically.

With Python 3.11, run these commands at the repository root. Installation needs access to the packages.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r tools/requirements-site.txt
python3 tools/site_build.py
```

Open `site/index.html`. To bundle the [original MP4 files](Media/manifest.json) for offline viewing, run `python3 tools/site_build.py --media-dir /path/to/assets` with the folder containing them. The builder checks their sizes and hashes before copying them. Run `python3 tools/site_build.py --check` to check local links in an existing build.

For YouTube playback in the local build, serve the generated files and open `http://127.0.0.1:8000/` while this command runs.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory site
```

Selecting a timestamp loads just that passage's player. YouTube requires an [HTTP referrer](https://developers.google.com/youtube/terms/required-minimum-functionality) and an internet connection. When opening HTML files directly, external citations link to the corresponding time on YouTube. Bundled videos play directly in either mode.

## Which recording should I measure?

A smaller viewing copy can help explain the argument. Use [the exact inputs](Verification.md) for measurements. A re-encoded video can have different pixel values and a different frame count. The [evidence guide](Evidence.md) records the frame conventions used by each study.
