"""The Semester VI exhibition loop as a 4K MP4 for a USB stick (30 Nov 2026, student: no laptop at the TV).

Every slide of 05_boards/part4A/exhibition/tv_loop/app/index.html is captured at 3840 x 2160 with headless Chrome
(the page's ?still= mode), then held for the same time the live page gives it (25-55 s by narrative length), with a
short fade through the paper colour between slides. ROUNDS shuffled rounds, the three books spread evenly through
each, as on the page. Video only (H.264, 25 fps, no sound): set the TV's player to repeat.

  python -I tools/build_tv_video.py        ->  tv_loop/video/SemVI_exhibition_loop_4K.mp4
Re-run after build_tv_loop.py when people are added.
"""
import json
import os
import random
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TV = os.path.join(ROOT, "05_boards", "part4A", "exhibition", "tv_loop")
APP = os.path.join(TV, "app")
OUT = os.path.join(TV, "video")
STILLS = os.path.join(OUT, "stills")
SEGS = os.path.join(OUT, "segments")
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
ROUNDS, FPS, FADE, SEED = 3, 25, 0.7, 2026


def load():
    js = open(os.path.join(APP, "data.js"), encoding="utf-8").read()
    parts = {}
    for name in ("BOOKS", "GROUPS", "PEOPLE"):
        a = js.index(f"window.{name} = ") + len(f"window.{name} = ")
        b = js.index(";\n", a)
        parts[name] = json.loads(js[a:b])
    return parts


def dur(words):
    return min(55, max(25, 10 + words / 3.5))


def still(key, path):
    url = "file:///" + os.path.join(APP, "index.html").replace("\\", "/") + f"?still={key}"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--window-size=3840,2160", "--virtual-time-budget=8000", "--allow-file-access-from-files",
                    f"--screenshot={path}", url], check=True, capture_output=True)


def main():
    d = load()
    for p in (OUT, STILLS, SEGS):
        os.makedirs(p, exist_ok=True)
    slides = [(f"people-{i}", p["words"], p["name"]) for i, p in enumerate(d["PEOPLE"])]
    books = [(f"book-{b['book']}", b["words"], b["title"]) for b in d["BOOKS"]]
    for key, _, label in slides + books:
        path = os.path.join(STILLS, f"{key}.png")
        still(key, path)
        print("still", key, label)
    rng = random.Random(SEED)
    order, last = [], None
    for r in range(ROUNDS):
        o = slides[:]
        rng.shuffle(o)
        if last and o[0][0] == last:
            o.append(o.pop(0))
        n = len(o)
        for k in range(len(books), 0, -1):
            o.insert(round(k * n / (len(books) + 1)), books[k - 1])
        order += o
        last = o[-1][0]
    made = {}
    for key, words, _ in set(slides + books):
        t = dur(words)
        seg = os.path.join(SEGS, f"{key}.mp4")
        vf = (f"fade=t=in:st=0:d={FADE}:color=0xF4EFE6,fade=t=out:st={t - FADE}:d={FADE}:color=0xF4EFE6,"
              f"format=yuv420p")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{t:.2f}",
                        "-i", os.path.join(STILLS, f"{key}.png"), "-vf", vf, "-c:v", "libx264", "-preset", "medium",
                        "-tune", "stillimage", "-crf", "18", "-r", str(FPS), "-video_track_timescale", "12800", seg], check=True)
        made[key] = t
    lst = os.path.join(OUT, "_concat.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for key, _, _ in order:
            f.write(f"file 'segments/{key}.mp4'\n")
    final = os.path.join(OUT, "SemVI_exhibition_loop_4K.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    "-movflags", "+faststart", final], cwd=OUT, check=True)
    total = sum(made[k] for k, _, _ in order)
    print(final, f"{len(order)} slides, {total / 60:.1f} min, {os.path.getsize(final) / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
