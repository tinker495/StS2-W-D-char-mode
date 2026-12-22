# Official StS2 Visual Reference Files

Mega Crit public material downloaded on 2026-10-18. Originals without a local copy are named by URL and hash, because every observation uses their crops and still frames. Only rectangular crops at original coordinates and GIF still frames were extracted for comparison. No generative correction, upscaling, or background removal was applied. Copyright belongs to Mega Crit and the relevant rights holders. These are research references, not mod runtime assets.

| File | Original URL / processing |
|---|---|
| `official-combat.png` | https://www.megacrit.com/images/steam_screenshot1_new.png — 2560×1440, Defect combat in this snapshot |
| `official-combat-2.png` (not stored) | https://www.megacrit.com/images/steam_screenshot2_new.png — 2560×1440, four-player combat |
| `official-select.png` | https://www.megacrit.com/images/steam_screenshot3_new.png — 2560×1440, Necrobinder selection |
| `official-silent-anim.gif` (not stored) | https://www.megacrit.com/images/silent_anim.gif — 600×495, 121 frames, October 2024 development release |
| `official-necro-anim.gif` (not stored) | https://www.megacrit.com/images/osty_poke3.gif — 700×432, 130 frames, October 2025 development release |
| `official-silent-anim-frame0.png` | Silent GIF frame 0; hit numbers make it unsuitable for head analysis |
| `official-silent-anim-frame40.png` | Silent GIF frame 40; frame indices start at 0 |
| `official-necro-anim-frame0.png` | Necrobinder GIF frame 0 |
| `defect-combat-crop.png` | `official-combat.png` rectangle `(x=480,y=610,width=320,height=365)` |
| `ironclad-combat-crop.png` | `official-combat-2.png` rectangle `(320,640,245,315)`; another character's hand/sword overlap at upper-left |
| `necro-combat-crop.png` | `official-combat-2.png` rectangle `(110,320,320,500)`; Osty and other figures overlap below |
| `silent-combat-crop.png` | Silent frame 40 rectangle `(130,50,340,410)` |

Installed-build Spine renders of all five characters' combat and merchant poses are not stored here. Regenerate them locally with `asset-pipeline.ps1 official-poses` into a temporary output directory; procedure and observations are in [combat-style study section 5](/docs/research/sts2-combat-style-study.md#5-installed-build-spine-renders). The crops above remain the public, tracked fallback.

Related pages: [official press kit](https://www.megacrit.com/press-kits/slay-the-spire-2/), [2024 art direction](https://www.megacrit.com/news/2024-10-02-neowsletter-issue-3/), [2025 Necrobinder introduction](https://www.megacrit.com/news/2025-10-16-neowsletter-issue-15/).

Do not copy GIF dithering or enlargement blur as style features. URLs may change contents; compare a new download with the hashes below before measuring it. They identify downloads, not expected values for product tests.

```text
official-combat.png       4AD5F844C542C1B7CF49300082E3DEA7D07BEC85D6467087C6BCD1C8FECD7DCA
official-combat-2.png     FA8911645048A688D75AE6F1DD0D3415FE6924F4E3911FAB4D52863B639BA207
official-select.png       BD2588AF2489E6F6C45F0D310EF28A51A2E29679B05AC39F72501C399A95D5DE
official-silent-anim.gif  27BF1C450DD93A44B4BD3956369E89E32FB373A7EF3ECE1F76AB546D4C571E35
official-necro-anim.gif   5B1FC59476D817B20FAD515540CB9878790AAB3408772A5C36E05B79BE898154
```
