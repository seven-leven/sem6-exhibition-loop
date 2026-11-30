"""The Semester VI exhibition TV loop (30 Nov 2026, student): a web page for the TCL 65V6C (3840 x 2160) that loops
through the class's work in a random order, one person at a time: [killer image] [title, name, narrative, key map].

Source: the class's Drive download (Downloads/drive-download-20261130T115727Z-1-001.zip), extracted read-only into
05_boards/part4A/exhibition/tv_loop/_source_zip/. Not everyone has sent theirs yet ("got only some people"): add a
folder to the zip / _source_zip and a row to PEOPLE, then re-run.
Key map = the group's masterplan map from the class book (Desktop/Book/book/links/03_masterplan/3.0_masterplan_map_*).
Groups from the hall seating plan (05_boards/part4A/exhibition/sem6_names_on_hall_plan.png).

Writes 05_boards/part4A/exhibition/tv_loop/app/: index.html, data.js, img/*.jpg, map/*.jpg, fonts/. Open index.html
in Chrome or Edge on the laptop plugged into the TV, press F for full screen. Works offline.
"""
import json
import os
import re
import shutil
import zipfile
from xml.etree import ElementTree as ET

import fitz
from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TV = os.path.join(ROOT, "05_boards", "part4A", "exhibition", "tv_loop")
SRC = os.path.join(TV, "_source_zip")
APP = os.path.join(TV, "app")
BOOK = r"C:/Users/gaahi/Desktop/Book/book/links/03_masterplan"
FONTS = os.path.join(os.environ["LOCALAPPDATA"], "Microsoft", "Windows", "Fonts")
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

GROUPS = {
    "male": {"island": "Malé", "plan": "Fahi-Malé", "col": "#b8474b", "map": "3.0_masterplan_map_male.png"},
    "hulhumale": {"island": "Hulhumalé", "plan": "Hiyaa-Vehi", "col": "#3d5aa8", "map": "3.0_masterplan_map_hulhumale.png"},
    "villimale": {"island": "Vilimalé", "plan": "Villi-Veshi", "col": "#3f8a4e", "map": "3.0_masterplan_map_villimale.png"},
}

# folder, name, group, title, image ("docx" = the largest picture in the narrative .docx), text file
PEOPLE = [
    ("Aasir Abdul Samad - s079391", "Aasir Abdul Samad", "hulhumale", "Nivaa", "docx", "Nivaa.docx"),
    ("Aishath Shifna s082059", "Aishath Shifna", "villimale", "Mosaic", "docx", "mosaic. Aishath shiffna.docx"),
    ("Ali Thaail - s068616", "Ali Thaail", "hulhumale", "Haaviyaa", "24th Submission.png", "Ali Thaail_s Narrative.docx"),
    ("Ali moosa s002869", "Ali Moosa Fulhu", "male", "Unfolding", None, "Ali moosa.pdf"),   # his PDF has the text only: no image yet
    ("Amatullaah Binth Ibrahim - S076672", "Amatullaah Binth Ibrahim", "male", "Reconnecting Fragments", "docx", "S076672.docx"),
    ("Aminath Izuwa - s078422", "Aminath Izuwa", "hulhumale", "Ataraxia", "docx", "Ataraxia.docx"),
    ("Dhiva Abdul Muhaimin", "Dhiva Abdul Muhaimin", "villimale", "A New Familiar", "Render.png", "A new familiar- Dhiva.docx"),
    ("Fathimath Hishma Mohamed -s082298", "Fathimath Hishma Mohamed", "villimale", "Perspectives", "docx", "Fathimath Hishma Mohamed- s082298.docx"),
    ("Gaahis Yaugoob - s069483", "Gaahis Yaugoob", "male", "Known Again", "draft_aerial_2480.png", "S069483_GaahisYaugoob.docx"),
    ("Hana Ahmed - S083042", "Hana Ahmed", "male", "At the Edge of Water", "Context_At the edge of water.png", "Narrative_At the edge of water.docx"),
    ("Hawwa Jaushan Naseer_S064341", "Hawwa Jaushan Naseer", "villimale", "Re-root", "S064341_Hawwa Jaushan Naseer.png", "S064341_Hawwa Jaushan Naseer.docx"),
    ("Imraan Mohamed S028231", "Imraan Mohamed", "male", "", "Killer image.png", "NArrative.docx"),
    ("Jafna Ibrahim - s084477", "Jafna Ibrahim", "male", "Rhythm of Choices", "section 1 .png", "concept statement.docx"),
    ("Leena Mohamed -s042671", "Leena Mohamed", "villimale", "Presence", "docx", "Leena .docx"),
    ("Luha Nihaz - s078676", "Fathimath Luha Nihaz", "male", "The Exhale: Pressure and Release", "docx", "S078676_ Luha Nihaz.docx"),
    ("Malak abdulla jameel s084543", "Malak Abdulla Jameel", "villimale", "Playful Instinct", "killer.png", "malak narrative.docx"),
    ("Mariyam Shaima Hussain - S084625", "Mariyam Shaima Hussain", "villimale", "The Whole Between Us", "SHAIMA S084625.png", "The Whole Between Us.docx"),
    ("Mijdhaf Abdul Majeed - S085212", "Mijdhaf Abdul Majeed", "male", "Pulse", "docx", "Design Narrative + Killer.docx"),
    ("Mohamed Eaman Rasheed - s055050", "Mohamed Eaman Rasheed", "hulhumale", "Scattered Expansions", "SECTION_2480x2480.jpg", "DESIGN NARRATIVE.docx"),
    ("Naahil Ibrahim - s087873", "Naahil Ibrahim", "male", "Still in Motion", "docx", "design 6_Naahilibrahim-s087873.docx"),
    ("Raaya Rameez - s082136", "Raaya Rameez", "villimale", "The In-Between", "perspective view of the building.jpg", "Raaya Rameez - S082136.docx"),
    ("mohamed thoif s049446", "Mohamed Thoif", "male", "Beyond Ground", "perspective section (2).png", "narrative.docx"),
]

# lines that are titles, bylines or labels, not narrative
SKIP = re.compile(r"^(design narrative|concept narrative|narrative:?$|\(\d+ words\)|perspective section through|fracturing the monolith|"
                  r"ali thaail \(|.*\bs0\d{5}\b.*arc307|design narrative\s*[·•\-–]|scattered expansions\s*-\s*design narrative|"
                  r"design narrative\s*–\s*pulse)", re.I)


# 30 Nov (student): the books table holds the batch's three books; one slide each, the table split in three.
# Text and figures from the exhibition posters (Desktop/Book/templates/_scripts/exhibition_posters_v3.py).
PIMG = r"C:/Users/gaahi/Desktop/Book/out/exhibition_posters_2026-11-27"
BOOKS = [
    {"no": 1, "title": "F. Magoodhoo", "sub": "Analytical Study · Semester II · 2024", "cover": PIMG + "/img/1_magoodhoo_cover_cut.png",
     "pages": [PIMG + "/img/1_magoodhoo_big_p12.png", PIMG + "/img/1_magoodhoo_p34.png"],
     "stats": [["50", "students"], ["1", "island"], ["225", "pages"], ["16", "interviews"]],
     "text": ["The whole studio on one island: 50 students from two batches, ours and the one above us. Each group took a broad topic.",
              "We read the island's records, walked and counted its activity through the day, measured its roads by laser, and asked: a household survey, 16 interviews, folk stories.",
              "Our first island study: one island read in depth, by walking it, measuring it and listening to its people."]},
    {"no": 2, "title": "K. Atoll", "sub": "Comparative Analysis · Semester V · 2026", "cover": PIMG + "/k_atoll_cover_interior_colours.png",
     "pages": [PIMG + "/img/2_k_atoll_big_p179.png", PIMG + "/img/2_k_atoll_p68.png"],
     "stats": [["27", "students"], ["5", "islands"], ["194", "pages"], ["5", "strategies"]],
     "text": ["Five groups, one island each: Dhiffushi, Guraidhoo, Himmafushi, Huraa and Thulusdhoo, with one set of survey questions so the five could be compared.",
              "Mapped from the desk, then on the ground; the same interviews and surveys on all five; hazards, strategies and intervention maps brought together.",
              "From one island to five: the same questions on every island, the hazards mapped, a strategy for each."]},
    {"no": 3, "title": "Greater Malé Region", "sub": "Site Analysis and Masterplans · Semester VI · 2026", "cover": "pdf:C:/Users/gaahi/Desktop/Book/book/links/covers/cover_wraparound_front_art.pdf",
     "pages": [PIMG + "/img/3_greater_male_big_p139.png", PIMG + "/img/3_masterplan_male.jpg"],
     "stats": [["31", "students"], ["3", "islands"], ["215", "pages"], ["3", "masterplans"]],
     "text": ["Three groups of 10 or 11, one island each: Malé, Villimalé and Hulhumalé, studied the same way: one reading stage, one shared toolkit, one masterplan brief.",
              "Six shared toolkits walked over about 10 to 12 ha on each island, then about 4 ha redeveloped and 8 ha renewed: Fahi-Malé, Villi-Veshi and Hiyaa-Vehi.",
              "From reading islands to designing them. The work on these screens starts here."]},
]


def book_mosaic(b, out_path):
    """The cover large on the left, two pages stacked on the right, on white."""
    W_, H_ = 2600, 1700
    c = Image.new("RGB", (W_, H_), (255, 255, 255))
    if b["cover"].startswith("pdf:"):
        pg = fitz.open(b["cover"][4:])[0]
        pix = pg.get_pixmap(dpi=180)
        cov = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    else:
        cov = Image.open(b["cover"])
        if cov.mode in ("RGBA", "LA", "P"):
            cov = cov.convert("RGBA"); bg = Image.new("RGB", cov.size, (255, 255, 255)); bg.paste(cov, mask=cov.split()[-1]); cov = bg
    cov = ImageOps.contain(cov.convert("RGB"), (1560, 1560))
    c.paste(cov, (60 + (1560 - cov.width) // 2, 70 + (1560 - cov.height) // 2))
    for i, pth in enumerate(b["pages"]):
        im = ImageOps.contain(Image.open(pth).convert("RGB"), (760, 760))
        x, y = 1720 + (760 - im.width) // 2, 70 + i * 800 + (760 - im.height) // 2
        sh = Image.new("RGB", (im.width + 14, im.height + 14), (228, 224, 216))
        c.paste(sh, (x + 6, y + 8)); c.paste(im, (x, y))
    c.save(out_path, "JPEG", quality=88)


def docx_paras(fp):
    x = ET.fromstring(zipfile.ZipFile(fp).read("word/document.xml"))
    return [p for p in (''.join(t.text or '' for t in pp.iter(W + 't')).strip() for pp in x.iter(W + 'p')) if p]


def narrative(folder, title, tf):
    fp = os.path.join(SRC, folder, tf)
    if tf.lower().endswith(".pdf"):
        t = fitz.open(fp)[0].get_text()
        t = re.sub(r"\s*\n\s*", " ", t).strip()
        sents, seen = [], set()                     # the PDF repeats some sentences: keep each once
        for s in re.split(r"(?<=[.!?])\s+", t):
            k = s.strip().lower()
            if k and k not in seen:
                seen.add(k)
                sents.append(s.strip())
        return [" ".join(sents)]
    paras = docx_paras(fp)
    out = []
    for i, p in enumerate(paras):
        low = p.lower().strip("`'\" :")
        if SKIP.match(p) or low == title.lower() or (i == 0 and low in (title.lower(), "mosaic", "haaviyaa (decentralization)")):
            continue
        if i == 0 and title and p.lower().startswith(title.lower()) and len(p) > len(title) + 5:
            p = p[len(title):].strip()             # "At The Edge of WaterMalé is ..." -> the title glued to the first line
        p = p.replace("Narrative:", "").strip()
        p = re.sub(r"([a-z])\.([A-Z])", r"\1. \2", p)  # "fragmentation.Reconnecting" -> a missing space
        p = re.sub(r"\s+,", ",", p).replace(" ,", ",").replace("o f ", "of ")
        out.append(p)
    return out


def killer(folder, img, tf, out_path):
    if img == "docx":
        z = zipfile.ZipFile(os.path.join(SRC, folder, tf))
        media = sorted((i for i in z.infolist() if i.filename.startswith("word/media/")), key=lambda i: -i.file_size)
        tmp = os.path.join(TV, "_tmp_" + os.path.basename(media[0].filename))
        open(tmp, "wb").write(z.read(media[0]))
        im = Image.open(tmp)
    elif img == "pdf":
        d = fitz.open(os.path.join(SRC, folder, tf))
        best = None
        for pg in d:
            for x in pg.get_images(full=True):
                pix = fitz.Pixmap(d, x[0])
                if best is None or pix.width * pix.height > best.width * best.height:
                    best = pix
        if best is None or best.width < 1200:       # no big picture inside: render the page that is mostly picture
            pg = max(d, key=lambda p: sum(b[2] * b[3] for b in [(0, 0, *p.rect[2:])]) if p.get_images() else 0)
            best = pg.get_pixmap(dpi=200)
        if best.n - best.alpha >= 4:
            best = fitz.Pixmap(fitz.csRGB, best)
        im = Image.frombytes("RGB", (best.width, best.height), best.samples) if not best.alpha else Image.frombytes("RGBA", (best.width, best.height), best.samples)
    else:
        im = Image.open(os.path.join(SRC, folder, img))
    im = ImageOps.exif_transpose(im)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        im = bg
    im = im.convert("RGB")
    im.thumbnail((3000, 2160), Image.LANCZOS)           # the image area on a 3840 x 2160 screen
    im.save(out_path, "JPEG", quality=88, optimize=True)
    return im.size


def main():
    for d in ("img", "map", "fonts"):
        os.makedirs(os.path.join(APP, d), exist_ok=True)
    for k, g in GROUPS.items():
        im = Image.open(os.path.join(BOOK, g["map"])).convert("RGB")
        im.thumbnail((1400, 1400), Image.LANCZOS)
        im.save(os.path.join(APP, "map", f"{k}.jpg"), "JPEG", quality=86)
    for f in ("InstrumentSerif-Regular.ttf", "InstrumentSerif-Italic.ttf", "Inter-VariableFont_opsz,wght.ttf"):
        dst = os.path.join(APP, "fonts", f.replace(",", "_"))
        if not os.path.exists(dst):                      # a browser showing the page holds the font open
            shutil.copy2(os.path.join(FONTS, f), dst)
    data = []
    waiting = []
    for i, (folder, name, grp, title, img, tf) in enumerate(PEOPLE):
        if img is None:                                  # no killer image yet: left out of the loop
            waiting.append(name)
            continue
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        size = killer(folder, img, tf, os.path.join(APP, "img", f"{slug}.jpg"))
        paras = narrative(folder, title, tf)
        words = sum(len(p.split()) for p in paras)
        data.append({"name": name, "group": grp, "title": title, "img": f"img/{slug}.jpg", "w": size[0], "h": size[1],
                     "text": paras, "words": words})
        print(f"{words:4d} w  {size[0]}x{size[1]}  {name}: {title}")
    for t in [f for f in os.listdir(TV) if f.startswith("_tmp_")]:
        os.remove(os.path.join(TV, t))
    books = []
    for b in BOOKS:
        f = f"img/book-{b['no']}.jpg"
        book_mosaic(b, os.path.join(APP, f))
        books.append({"book": b["no"], "title": b["title"], "sub": b["sub"], "img": f, "text": b["text"], "stats": b["stats"],
                      "words": sum(len(t.split()) for t in b["text"])})
    js = "window.BOOKS = " + json.dumps(books, ensure_ascii=False, indent=1) + ";\n"
    js +="window.GROUPS = " + json.dumps(GROUPS, ensure_ascii=False) + ";\nwindow.PEOPLE = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n"
    open(os.path.join(APP, "data.js"), "w", encoding="utf-8").write(js)
    print(len(data), "people ->", APP, "| waiting for an image:", ", ".join(waiting) or "none")


if __name__ == "__main__":
    main()
