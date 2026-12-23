[Gimbal](README.md) / Reading offline

# Read the investigation and watch the comparisons

Start with the [site map](README.md#site-map), [challenges and answers](README.md#challenges-and-answers) or [94 presentation entries](Claims/Claims.md). On GitHub the Markdown pages link directly to the studies. For each demonstration the [media catalog](Media/README.md) gives a still, duration and exact file fingerprint. On GitHub, smaller videos appear beside the argument and larger videos have YouTube links. Use the catalog links if an embedded player is unavailable.

The [interactive claim reader](Claims/Reader.html) runs in a browser. Download the repository and open `Claims/Reader.html` to search 94 presentation entries, select slide times and jump to the presentation. The YouTube links open at the relevant passage. For offline playback you can select your own local copy of the same presentation. Its timing must match. No file is sent to a server by the file picker.

## Build the reading site

The site uses the same Markdown, illustrations and data. With Python 3.11, run these commands at the repository root. Installation needs access to the packages.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r tools/requirements-site.txt
python3 tools/site_build.py
```

Open `site/index.html` locally. To include the videos, build again with `python3 tools/site_build.py --media-dir /path/to/assets`. Give the folder of [original MP4 files](Media/manifest.json). The builder checks their bytes before copying them. The generated site is ignored by Git. Building it creates no public page.

## Which recording should I measure?

A smaller viewing copy can help explain the argument. Use [the exact inputs](Verification.md) for measurements. A re-encoded video can have different pixel values and a different frame count. The [evidence guide](Evidence.md) records the frame conventions used by each study.
