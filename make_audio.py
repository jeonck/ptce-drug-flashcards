#!/usr/bin/env python3
"""Generate audio/<slug>.mp3 for every generic name in index.html.

Needs pico2wave (apt: libttspico-utils) and ffmpeg. Existing files are kept;
delete one to regenerate it. Run after build.py when cards are added.
"""
import json, os, re, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, "audio")


def slug(name):  # keep in sync with audioFile() in build.py
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def make(name):
    dst = os.path.join(out, slug(name) + ".mp3")
    if os.path.exists(dst):
        return
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "a.wav")
        text = '<speed level="85">' + re.sub(r"[/&<>]", " ", name) + "</speed>"
        subprocess.run(["pico2wave", "-l", "en-US", "-w", wav, text], check=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-af", "loudnorm=I=-16:TP=-1.5",
                        "-ar", "24000", "-ac", "1", "-b:a", "48k", dst], check=True)


if __name__ == "__main__":
    html = open(os.path.join(here, "index.html"), encoding="utf-8").read()
    names = {c["g"] for c in json.loads(re.search(r"^const DATA = (\[.*\]);$", html, re.M).group(1))}
    os.makedirs(out, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(make, names))
    print("audio files:", len(os.listdir(out)), "names:", len(names))
