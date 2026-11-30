# Semester VI exhibition loop (TV)

For the TCL 65V6C (3840 × 2160). One person at a time, in a new random order every round:
- **left:** their killer image;
- **right:** their masterplan and island, title, name, narrative, and a plan of the hall with their station lit and **"You are here"** at the TV (below Hana's table).

**To run:** plug the laptop into the TV, open `app/index.html` in Chrome or Edge, and press **F** for full screen. It works offline.

| Key | Action |
|---|---|
| Space | pause |
| → / ← | next / back |
| R | reshuffle |
| F | full screen |

The cursor hides by itself. Each person shows for 25–55 s, depending on the length of their narrative.

**The three books** (F. Magoodhoo, K. Atoll, Greater Malé Region) each have their own slide, spread evenly through every round, in order 1, 2, 3. A book slide shows a mosaic of its cover and two pages, the poster's figures and text, and the books table split in three with that book's third lit. The text comes from the exhibition posters (`Desktop/Book/templates/_scripts/exhibition_posters_v3.py`); the content is in `BOOKS` in `tools/build_tv_loop.py`.

**The hall plan** is the Sem 6 half of the PE hall: `_hall_pdf/PE_hall_floor_plan_V1_2.pdf` (15,240 × 30,480 mm). It shows only Sem 6:
- the stations;
- the masterplan tables;
- the books table;
- the "TV for Sem 6" on the left wall below Hana's table;
- the start of the debrief area;
- a dashed cut where the rest of the hall carries on.

**Adding people:**
1. Put their folder in `_source_zip/` (or a new zip).
2. Add a row to `PEOPLE` in `p3 concept/tools/build_tv_loop.py`.
3. Run `python -I tools/build_tv_loop.py`.

The hall plan (station positions, the masterplan tables (square to the walls), the books table, the TV) is the `SEATS` / `TABLES` / `BOOKS` / `YOU` constants at the top of `app/index.html`. Positions are in mm, from `../sem6_names_on_hall_plan.png` and the student's sketch of 30 Nov.

**Waiting for an image:** Ali Moosa Fulhu. His PDF has the narrative text but no render, so he is left out until he sends one.

## This repo

**Public since 30 Nov (student)**, served at https://seven-leven.github.io/sem6-exhibition-loop/ (GitHub Pages, branch main). It holds classmates' names, narratives and images, so both pages carry a noindex tag and nothing links to them. To take it down: Settings → Pages → Unpublish, or set the repo back to private.
- The scripts in `tools/` are copies. The working copies live in `p3 concept/tools/` and read the raw submissions from `_source_zip/`, which is not committed: the originals are the class Drive.
- `video/` (the USB MP4) is not committed either: re-make it with `python -I tools/build_tv_video.py`.
