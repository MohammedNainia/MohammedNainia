# Handoff: PaperLit horror pipeline (read this first in a new session)

**Moving to Blender clay: read `YTB/horror/blender/README.md` first** (character bible, everything learned, research, current work).

Channel: PaperLit (YouTube @paperlit, channel UCEPxEir-yy6bpwdue24CLlA). **YouTube only** for now (Instagram and TikTok dropped).
Branch: `claude/dead-star-philosophy-reel-2kq6ee`. Commit + push there; no PRs unless asked. Never use the long dash in any text.

## Style and rules
- Narration never describes what the picture already shows (the monster's look, its weapon). Lines carry what we can't see: the rules, the power, what happens to Haru. Open straight on the monster, no waking-up intros.
- POSTING TIME: the user's clock is GMT+00 (same as UTC). Post one Short a day around 22:00 GMT (best window 21:30 to 03:30 GMT, from channel stats Nov 13 to 18). Never 16:9 for horror.
- FORMAT FROM NOW ON (user, Nov 17 2026): every reel is ONE complete story like "The Path" (YTB/horror/the_path):
  9:16, UNDER 55 s (aim 30 to 50 s; see LENGTH RULE below), Haru at the centre, a simple rule the world follows, Haru's own choice/flaw drives it,
  a twist that recontextualises everything, a clear ending that leaves one unspoken question (the loop goes back to the hook shot).
  Outcome-first hook spoken + on screen at frame 0. Script audited with writing-principles/storyteller before voicing.
  Close-ups on the key moments; sound motifs set up early and paid off (e.g. the bracelet, the breathing).
- LENGTH RULE (user, Nov 30 2026): every Short is under 55 s, ideally 30 to 50 s. Evidence from Studio on Nov 30:
  viewers give a Short about 18 to 20 s whatever its length. The 52 s "Licked My Hand" kept 59.7% past the opening, ~34% watched,
  1,053 views. Monkey's Paw (95 s) kept 55.8% but ~21% watched, so the feed stopped at 107 views (typical 603). The Window (98 s)
  got 7 views (typical 673). Mujina (97 s): 13 views at 2.7 h (typical 187). The hooks worked; the length killed them.
  Plan scripts for about 45 s of voice, cut a scene before cutting the hook or the ending.
- YouTube is English only. Darija for the Facebook Page is ON again since 2027-01-01 (the user's request).
  Darija NARRATOR for the SCP longs, picked by the user from 5 samples (darija_narrator/make.py): Russell on Artlist with
  the Eleven v4 model (group 623, voice 224911, language Arabic, stability 0.35), about 43 credits per 360 characters.
  Speech recognition writes this voice as standard Arabic, so its score can't check the takes: the user's ear decides.
  Darija scripts need the user's approval and corrections before voicing.
- Every reel needs a clear, understandable ending (a closer line that makes the threat obvious, e.g. "I live alone.")
  and close-ups on the key reveal so it reads at a glance on a phone.
- Pure horror (no philosophy question). Real, everyday situations that turn wrong; horror carried by sound and ambiguity.
  Avoid the "it gets closer every time" mechanic and "wish" stories (user says they are overused / didn't like).
- Look: low-poly faceted 3D built in three.js (YTB/horror/three). From Nov 19 the user also likes DARK CLAY stop-motion (scenes/clay.js, human-anatomy Haru); Artlist plan has NO sound-effects downloads; Freesound key needs the value `Token <key>`. Haru = main character (yellow hoodie or pyjamas, long black hair, dot eyes).
- Voice: Samara X (Artlist voice id 224933), Eleven v3, voice_stability 0.5, **one generation per line**, gentle tags
  ([whispering], [softly], [nervous], [scared]). See YTB/horror/VOICE.md. Second voices: "Assistance" (id 44) was Mum.
- Captions: white, sentence-safe chunks; other speakers in pink italic. Hook text on frame 0; reels loop (last frame = first).
- Loudness -14 LUFS (two-pass loudnorm in each post.py).
- THUMBNAILS: ALWAYS made on Artlist (user rule, 2026-12-08; image spend for thumbnails is approved). Nano Banana 2 I2I 2K,
  9:16 (or 16:9 for long videos), 4 images per call (~520 credits), with clean frames from our own reel uploaded as style
  references so it matches the episode; prompt says "no text". Our script then adds the SCP tag and title words
  (see feelfine/thumb_art.py). No Haru on thumbnails.

## Skills
- writing-principles + storyteller (.claude/skills): use them to write and audit every script (causality, a flaw/choice for Haru, setups that pay off, no explaining feelings).
- Hooks: state the outcome in the first line ("I walked my whole village to the mountain. I got there alone."), spoken AND on screen at frame 0.
- Shorts can technically be up to 3:00, but ours must stay under 55 s (LENGTH RULE above). Compress in-line pauses with the_path/voice/cut.py.
- camera-cinematography (.claude/skills/camera-cinematography): use it when planning shots, lenses and camera moves for any scene.
- bang-motion: HTML + GSAP motion graphics (openers, title cards, kinetic type, explainers; 9:16 or 16:9, renders to MP4). Use for intros/outros, series title cards, thumbnail-style text animation.
- claude-drawing: code-painted images in 83 styles (ink wash, ukiyo-e, VHS, cave painting, pencil...), numpy + Pillow only, draw-on GIFs. Use for 2D story art, posters, the "photo"/drawing inserts.
- huashu-art-motion: animated paintings / art-style explainer clips (35+ styles, mostly Chinese docs; README.en.md in English). Needs uv + Playwright.
- vox-director: Vox-style paper-collage explainers. Needs a paid Atlas Cloud API key (ATLASCLOUD_API_KEY), not set up yet.
  (All four from the "4 repos" list: bangtutorial/bang-motion, cloveric/claude-drawing-skill, alchaincyf/huashu-art-motion,
  Alisa0808/vox-director; MIT; installed without their demo media.)

## Pipeline (see YTB/horror/mum as the latest complete example)
1. Script -> generate voice lines (Artlist) -> faster-whisper word timings -> layout.json (line starts) + words.json.
2. Scene: YTB/horror/three/scenes/<name>.html using scenes/lib.js (person(), flat(), mesh(), canvasTex(), post FX).
   Check frames here: `node render.js --cpu --scene <name> --frames 0,300,...` (add `--landscape` for 16:9).
3. Final render on the user's PC GPU (RTX 5090) via their local agent:
   `node render.js --gpu --scene <name> --dur <sec> --out ..\<name>\raw.mp4` then `git add -f raw.mp4` and push.
   Long 16:9 videos: split with `--start/--dur` and `--maxrate 9M` so each file is < 95 MB.
4. `python post.py` in the project folder: captions, hook, narration, sound design -> final mp4.
5. Post with vidIQ: vidiq_video_upload (localFile + run the given curl command) -> vidiq_social_post_draft_create
   (YouTube, public, category 24) -> show the user -> vidiq_social_post_publish only after they say go.
   Thumbnails: upload via a raw.githubusercontent.com URL (mcp.vidiq.com upload URL is blocked here).

## Saved for later (not used yet)
- fframes, https://github.com/dmtrKovalenko/fframes (MIT, Rust; Python wrapper https://github.com/Scr44gr/fframes-py):
  renders videos from code, every frame an SVG tree, claims 30x faster than Remotion, live preview, SkSL shaders, beat-grid
  timing. Not a fit for the paper cut-out reels (our look is raster paper.py sprites plus numpy grading, and a switch means a
  full rewrite). Worth a try for a new clean motion-graphics style: animated file pages, title or end cards, shader effects
  such as fire, water or glitch. Saved at the user's request on 2026-12-05.

## Done so far
- Floor 13 (Short), The Keeper's Rules Part 1 (16:9, 2:43, https://www.youtube.com/watch?v=KngNLKLPzas), Part 2 "The Light Stopped" (16:9, 2:31, https://www.youtube.com/watch?v=X2a-0pQ_ov0, thumbnail "THEY WERE ON THE STAIRS / PART 2"), Part 3 "The Last Keeper" (final, 16:9, 2:01, https://www.youtube.com/watch?v=iHF9rADSaGI), Mum? (Short), Baby Monitor (Short, 71 s, https://www.youtube.com/watch?v=VBFJkhn1cy0), Baby Monitor Part 2 (Short, 57 s, https://www.youtube.com/watch?v=HEXrLwstn0g), Baby Monitor Part 3 / final (101 s, https://www.youtube.com/watch?v=Og5Wlfrve7c), Doorbell Camera (62 s, https://www.youtube.com/watch?v=3j97KUMR9LI), The Path (9:16, 2:58, https://www.youtube.com/watch?v=K-eyH8zZ_T0, one complete story; see YTB/horror/the_path, scene three/scenes/the_path.html; rendered in 3 parts raw_a/b/c, joined into raw.mp4 before post.py), Black Sky (9:16, 2:58, https://www.youtube.com/watch?v=rPJ6qMx5am4, user's premise; see YTB/horror/black_sky, scene three/scenes/black_sky.html), The Pie (9:16, 84.5 s, https://www.youtube.com/watch?v=xhH4ch-fZwU, user's premise, visual-first; phone-screen overlay in post.py), The Tooth Fairy (9:16, 88.6 s, https://www.youtube.com/watch?v=QXfLo8ff_qE, user's premise, FIRST DARK CLAY STOP-MOTION video: scenes/clay.js kit (clay materials, boil, makePerson/makeFairy) + scenes/tooth_fairy.html; sound in tooth_fairy/post.py, real recordings dropped into tooth_fairy/sfx/ replace the synthesized cues), Thanksgiving (9:16, 93.4 s, https://www.youtube.com/watch?v=NVEPSruoTzg, dark clay; the thing under the table speaks an invented dead language, caption '(is she ready?)'; scene three/scenes/thanksgiving.html, post in thanksgiving/post.py), The Vacancy (9:16, 74.2 s, https://www.youtube.com/watch?v=GBh0-loW6i0, user's premise; FIRST REEL BUILT FROM THE CLAY LIBRARY (data/lib, lib_sets.js, moves.js): scene three/scenes/vacancy.html, post in vacancy/post.py), The Pattern (9:16, 75.2 s, https://www.youtube.com/watch?v=ERJEaHH1R-I, Egypt school trip, user's premise; cult, goat and pyramid built in code because Artlist credits ran out; scene three/scenes/pattern.html, post in pattern/post.py), The Night Count (9:16, 69.6 s, https://www.youtube.com/watch?v=x6DN3S5Le7I, hospital night nurse; Haru's narration from the user's local VoiceStudio; FIRST REEL WITH CONTACT FITTING (scenes/contact.js: sitOn/lieOn/drape, check with `node check_contact.js --scene night_count` before rendering); scene three/scenes/night_count.html, post in night_count/post.py), Don't Turn Around (9:16, 12 s, WORDLESS LOOP, first test of the format the competitor study points to (YTB/horror/research/COMPETITORS.md): Haru and a snowman that moves when she looks away; scene three/scenes/snowman.html, sound synthesized in snowman/post.py; https://www.youtube.com/watch?v=FTBoaqQGOtc): all posted. The Baby Monitor story is finished.
- Something Came In With Her / "Something Under the Bed" (Haru #2, 9:16, 17 s, WORDLESS; FIRST REEL MADE IN BLENDER: clay Haru puppets/haru_clay.py, Mixamo motion capture, horror moonlight; scene blender/scenes/under_bed.py (from under_bed_tail.py), sound in under_bed/post.py; https://www.youtube.com/watch?v=dbHbHuqqmQk): posted.
- Don't Turn the Light Back On / "Lights Off" (Haru #3, 9:16, 13 s, WORDLESS; Blender clay Haru, quiet modelled sound at -18 LUFS; scene blender/scenes/lights_off.py (from lights_off_tail.py), sound in lights_off/post.py; https://www.youtube.com/watch?v=z7Pbvd89xlQ): posted.
- Sector B13 / "If It Calls Your Name, Don't Answer" (Haru, 9:16, 46.5 s, narrated: Haru on Artlist Samara X, Mika and the creature on Candid; Blender clay Haru with the clay dot-eye face (puppets/haru_face.py); scene blender/scenes/sector_b13.py, voices and layout in sector_b13/voice, sound and captions in sector_b13/post.py; full render 528 frames at 96 samples took ~3.5 h on the 5090; https://www.youtube.com/watch?v=4ty_CaURFzY): posted 2026-11-28.
- Humans Can Lick Too (Haru #9, 9:16, 52 s, FIRST ROBLOX-STYLE TEST: urban legend, narrated (Samara X) + TV newsreader (Artlist Anchor); blocky kit blender/puppets/blocky.py, decals licked_hand/decals.py, scene blender/scenes/licked_hand.py (24 fps, 32 samples, ~1.3 s/frame), sound and captions licked_hand/post.py; https://www.youtube.com/watch?v=b-qAFpx01wA): posted 2026-11-28. Compare stayed-to-watch with Sector B13 (clay) at 48 h before choosing a style.
- The Back Seat (Haru #10, 9:16, 52 s, blocky style, urban legend; Haru (Samara X) + trucker (Artlist Gravity); car/truck/cast in blender/puppets/blocky_props.py, scene blender/scenes/back_seat.py (~30 min render), sound in back_seat/post.py (breathing is a synthetic unvoiced rasp: the recorded breath read as moaning); #roblox in the hashtags at the user's request; https://www.youtube.com/watch?v=UcaNDsBxrPY): posted 2026-11-29.
- The Paw (Haru #11, 9:16, 95 s, FIRST LONGER REEL, blocky style; based on "The Monkey's Paw" (W. W. Jacobs, public domain) with a time-loop twist; Haru (Samara X at 1.35x) + Mum (Artlist Assistance); decals the_paw/decals.py, scene blender/scenes/the_paw.py (~45 min render), sound/captions/WISH counter the_paw/post.py, thumbnail the_paw/thumb.py (THUMB=1 still); retention plan in the_paw/script.txt; https://www.youtube.com/watch?v=0D6FMpHKsvU): posted 2026-11-29. Compare stayed-to-watch with the 52 s reels.
- The Window (Haru #12, 9:16, 98 s, blocky style, DARK (candle and lightning only, at the user's request); after Ambrose Bierce, "The Boarded Window" (1891, public domain), written as a real story rather than a formula (user: "stop the AI slop"); Haru only (Samara X at 1.25x); decals the_window/decals.py, scene blender/scenes/the_window.py (~45 min render), sound/captions the_window/post.py, thumbnail the_window/thumb.py (Nan's dead stare, the thing's eyes behind her); https://www.youtube.com/watch?v=b0vyeRSlroU): posted 2026-11-30.
- Mujina (Haru #13, 9:16, 96.6 s, FIRST PAPER CUT-OUT REEL in the Yami Shibai style, painted entirely in code: mujina/art/paper.py (painter), sets.py (2x sprite pieces), anim.py (held-step animator, 8 steps a second); after Lafcadio Hearn, "Mujina" (Kwaidan, 1904, public domain) with a looping ending; Haru (Samara X at 1.25x, true whispers on n6-n8, n14) + the seller (Artlist Professor); sound, scare hits (own bus, ducked -11 dB under the voice) and captions in mujina/post.py (--remux puts a new mix on the rendered picture); thumbnail mujina/thumb.py (NO FACE); no #roblox; https://www.youtube.com/watch?v=9E-MpOPePrU): posted 2026-11-30, the same day as The Window. Compare stayed-to-watch with The Window and the clay reels.
- The Snow Woman (Haru #14, 9:16, 54.7 s, FIRST REEL UNDER THE LENGTH RULE, paper cut-out (reuses the Mujina painter);
  after Lafcadio Hearn, "Yuki-Onna" (Kwaidan, 1904, public domain); Haru (Samara X at 1.25x) + the snow woman and Mio
  (Artlist "Gloom", one voice for both: the twist); sets snow_woman/art/sets.py, animator art/anim.py (per-frame snow,
  camera clamp), sound/captions snow_woman/post.py, thumbnail snow_woman/thumb.py (YOU PROMISED); SEO title "She Let Me
  Live on One Condition. Last Night I Broke It | Yuki-Onna #shorts #horror", 25 tags; no #roblox; https://www.youtube.com/watch?v=DJF12torbE8): posted 2026-12-01.
  Compare stayed-to-watch and views with the 95 s reels to confirm the length rule.
- Don't Stop for Her (Haru #15, 9:16, 54.5 s EN / 52.5 s Darija, paper cut-out; the user's own premise after the Moroccan
  legend of Aicha Kandicha; Haru (Samara X) + Dad (Gravity) + Aicha (Hushed), Darija voiced in VoiceStudio; kandicha/;
  https://www.youtube.com/watch?v=5bfN35pChfM): EN posted 2026-12-02. The Darija cut (kandicha_ary_1080x1920.mp4) is for the
  user to post on the Facebook Page by hand.
- Don't Blink (Haru #16, 9:16, 50.5 s, paper cut-out; after SCP-173 by Moto42, SCP Wiki, CC BY-SA 3.0, credited in the
  description; our own statue; Haru only (Samara X 1.1-1.3x); black frames on every blink, stone scrape, phone battery
  twist, DON'T BLINK card loops to frame 0; dontblink/ (art/sets.py, art/anim.py, post.py, thumb.py); SEO title
  "It Can Only Move When I Blink | SCP-173 #shorts #horror", 28 tags; https://www.youtube.com/watch?v=RAOcaQ0oDVQ): posted 2026-12-02. First of a planned SCP run
  (next: Shy Guy SCP-096). Pitch from searchable names (see research/COMPETITORS.md), not obscure legends.
- Don't Look at Its Face (Haru #17, 9:16, 51.1 s, paper cut-out; after SCP-096 "The Shy Guy" by Dr Dan, SCP Wiki,
  CC BY-SA 3.0, credited in the description; our own creature; Haru only (Samara X 1.1-1.35x); beach photo with a red circle,
  zoom into pixels, one-frame face flash on "face", distant screams growing each night, TV wreck line, delete dialog, hand on
  the glass, jaw tears open into the scream and loops to frame 0; shyguy/ (art/sets.py imports dontblink/art helpers,
  art/anim.py, post.py, thumb.py); title "Don't Look at Its Face (SCP-096) #scp #horror #shorts", 13 tags;
  https://www.youtube.com/watch?v=ytQ2jhp6gjc): posted 2026-12-02. Second of the SCP run.
- Don't Walk to the Gate (Haru #18, 9:16, 53.5 s, paper cut-out; after SCP-001 "The Gate Guardian" by Dr Clef, SCP Wiki,
  CC BY-SA 3.0, credited in the description; Haru (Samara X 1.1-1.4x) + the Guardian (Adam, pitched down and doubled, pink
  italic captions); he says only PREPARE and FORGET; runner burned at the 1 KM line, white burn, tallies on her arm, him fallen,
  gate open, riders of light reach her, RULE 001: NEVER LOOK FOR THE GATE; gate/ (art/sets.py, art/anim.py, post.py, thumb.py,
  voice/build.py); title "DON'T WALK TO THE GATE (Haru #18) #shorts #scp #horror", 11 tags;
  https://www.youtube.com/watch?v=umNr3mfk5Yk): posted 2026-12-02. Third of the SCP run; every reel ends on a RULE card.
- Don't Let Go (Haru #19, 9:16, 53.6 s, paper cut-out; after SCP-002 "The Living Room", author unknown, SCP Wiki, CC BY-SA 3.0,
  credited in the description; first reel made with the haru-director skill (.claude/skills/haru-director): the room is the star,
  Haru only the gateway, detailed art, the fate shown on screen. Opens on the SCP file; Portugal photos, the Mulhausen order,
  the inventory board with an empty slot 8; power dies, a hand of braided hair takes hers; she melts into the armchair in 5 stages,
  badge sewn into the cushion, slot 8 filled; RULE 002: NEVER LET GO OF THE HAND. Haru Samara X, the partner Mark (warped, pink);
  livingroom/ (art/sets.py, art/anim.py, post.py, thumb.py, voice/build.py); title "DON'T LET GO (Haru #19) #shorts #scp #horror",
  11 tags; https://www.youtube.com/watch?v=U74eimwcKq4): posted 2026-12-03.
- Never Let It Get Cold (Haru #20, 9:16, 53.7 s, paper cut-out; after SCP-003 "Biological Motherboard" by Xian, rewritten by
  thedeadlymoose, SCP Wiki, CC BY-SA 3.0, credited in the description). First reel with the jointed Haru puppet (rig/puppet.py:
  woman's proportions, hidden pins, anatomical hands with palm/back views). Narration: scary first-person POV of a Foundation
  researcher with the object class and facts inside (rule in .claude/skills/haru-director). Written after studying the SCP
  Explained and TheVolgun explainers: the doctor's line "she didn't have time to finish analysing us" pays off as "It finished";
  the copy of Haru lures a guard to open the door. RULE 003: NEVER LET IT GET COLD. motherboard/ (art/sets.py, art/anim.py,
  post.py, thumb.py, voice/build.py); title "NEVER LET IT GET COLD (Haru #20) #shorts #scp #horror", 11 tags;
  https://www.youtube.com/watch?v=u87axFEi1Cw): posted 2026-12-03. vidIQ is out of credits; uploads and drafts still work.
- Never Let Your Light Go Out (Haru #21, 9:16, 50.4 s, paper cut-out; after SCP-004 "The 12 Rusty Keys and the Door" by
  deusprogrammer, SCP Wiki, CC BY-SA 3.0, credited in the description). Studied the SCP Explained animation first. Key 7 is safe;
  the door slams, her torch dies, a huge breath beside her (one green-skin flicker), she can't read the tags and picks key 12:
  the end shows her strapped in the same chair as the key-12 man from n3. RULE 004: NEVER LET YOUR LIGHT GO OUT. Artlist
  stock SFX can't be downloaded on this plan: breaths and screams were performed by Artlist voices (keys/sfx), doors/locks from
  the free packs. keys/ (art/sets.py, art/anim.py, post.py, thumb.py, voice/build.py); title "NEVER LET YOUR LIGHT GO OUT
  (Haru #21) #shorts #scp #horror", 11 tags; https://www.youtube.com/watch?v=f3mWcvdbZ2c): posted 2026-12-03.
- Never Think of a Lock (Haru #22, 9:16, 54.8 s, paper cut-out; after SCP-005 "Skeleton Key", author unknown, SCP Wiki,
  CC BY-SA 3.0, credited in the description; the article's photo is copyrighted, so the key is our own design). Hook J from a
  hook audit: "SCP-005 can't be locked away. Object class: Safe. It opens any lock, and it decides where it goes." The key reads
  the holder; in the test she thinks of the door behind her, every door to the outside clicks green, her fist won't open, it
  walks her over the SITE-19 BOUNDARY line: three laser dots, black, one far shot, the key turning in the grass.
  RULE 005: NEVER THINK OF A LOCK. First thumbnail without Haru (rule in .claude/skills/haru-director): the key sunk in a green
  keypad, "IT CHOOSES"; SCP-004's thumbnail was redone the same way and swapped by the user. New shared sound library
  YTB/horror/sfxkit: 29 CC0 sounds from SFX Kit by Wyzowl (github.com/wyzowl/sfx-kit), with sync points in sounds.json.
  skeleton/ (art/sets.py, art/anim.py, post.py, thumb.py, voice/build.py); title "NEVER THINK OF A LOCK (Haru #22) #shorts
  #scp #horror", 11 tags; https://www.youtube.com/watch?v=4QQuSjATjls): posted 2026-12-04.
- One Bubble (Haru #23, 9:16, 54.3 s, paper cut-out; after SCP-006 "Fountain of Youth", unknown author, rewritten by Epic Phail
  Spy and Proxtown, SCP Wiki, CC BY-SA 3.0, credited in the description; the article's photo is not reused). Told as Haru's
  memory: they told us the water was poison; we dove in sealed suits, one bubble meant a leak; one bubble rose from her glove;
  locked in the burn room (a grate full of ash) to die; but her scar faded; it was never poison, it heals: the heads of the
  Foundation drink it so they never die; "And anyone who finds out gets terminated" (the voice provider blocked "gets burned"
  three times). Burners light, black, the spring alone with one bubble. RULE 006: NEVER LET IT TOUCH YOU. New director rule:
  the O5 Council is drawn as black shadows with white glowing eyes and grins (from a user reference frame). Thumbnail redone
  at the user's request to make people ask what SCP-006 is: a dead leaf in the glowing spring, half of it coming back to life,
  fire creeping in, "DON'T TOUCH IT". spring/ (art/sets.py, art/anim.py, post.py, thumb.py, voice/build.py); title "SCP-006:
  The Water Heals You. So They Burn You. #shorts", 13 tags; https://www.youtube.com/watch?v=jrulE8yG5eA): posted 2026-12-05.
- They Want Out (Haru #24, 9:16, 54.8 s, paper cut-out; after SCP-007 "Abdominal Planet", unknown author, SCP Wiki, CC BY-SA
  3.0, credited in the description). The SCP is the story, Haru only watches (user: she is the common thread, not the story).
  Haru is the doctor who checks his planet weekly: last year swords, last month electric light, this week half the planet dark
  and one species gone; "They finished their war. Now they want to meet you"; that's why he wants the internet; we said no;
  every screen on the site turned on by itself: WE SEE YOU; his cell camera: he waves. RULE 007: NEVER GIVE HIM THE INTERNET.
  New: the planet is painted live in code (planet/art/planet.py: turning globe, clouds, day and night, city lights, a war that
  burns a continent, lights that signal). New director rule: the file shows a Safe / Euclid / Keter danger scale, the class
  lit with a marker ring on its word. planet/ (art/sets.py, art/planet.py, art/anim.py, post.py, thumb.py, voice/build.py);
  title "SCP-007: A Whole World Lives Inside This Man. And It Wants Out. #shorts", 13 tags; https://www.youtube.com/watch?v=AurryW45oPE): posted 2026-12-05.
- SCP-001 The Gate Guardian (first LONG-FORM video, 16:9 1920x1080, 9:14, no Haru; after "Dr Clef's Proposal", DrClef,
  SCP Wiki, CC BY-SA 3.0, credited in the description). Only SCP-001, told in 7 chapters + cold open + ending, RULE 001 card.
  Narrator: Artlist "Spuds Oxley - Grandpa" (chosen by the user from 14 male tests). The giant is a new design, "the Watcher"
  (eyed seraph: ragged ash wings full of bloodshot slit eyes, crossed face wings with one big eye, rings of eyes, charred robe,
  long grey fingers, sword of fire), red sky kept by the user; everything else repainted to match the Shorts (puppet people
  from art/folk.py, muted palette, the Shorts' finish). Full animation: 62 shots, 104 eyes that blink and look on their own.
  Sound: user disliked code-made sounds; Artlist plan has no SFX, so 40 real recordings from Pixabay (sfx/SOURCES.md).
  scp001_long/ (script.txt, shotlist.txt, voice/lines.py + build.py, art/concepts.py, giant.py, folk.py, sets.py, anim.py,
  render.py, post.py, thumb.py). Thumbnail: Artlist Nano Banana 2 from our Watcher as reference, throne pose after the Solo
  Leveling statue scene, crowd at its feet, text SAVIOR / OR EXECUTIONER? (user picked E). Title "SCP-001 The Gate Guardian:
  Savior or Executioner? (SCP Explained)", 20 tags, chapters in the description. https://www.youtube.com/watch?v=B9UxugAhSuc: posted 2026-12-06.
- SCP-008 "I Feel Fine" (9:16, 54.9 s, YTB/horror/feelfine): Grandpa narrator, Haru on screen, ends with a CTA to the latest
  long video (SCP-003 https://www.youtube.com/watch?v=cBuampWxRwg). First Artlist thumbnail for a Short (thumb_art.py, option 4).
  Title "SCP-008: He Said He Felt Fine #shorts #scp #horror", 13 tags; https://www.youtube.com/watch?v=vKxlZvCXPUA: posted 2026-12-08.
  Related video set to SCP-003 (done 2026-12-16).
- SCP-004 long episode (long #4, 16:9, 9:03, paper cut-out, no Haru; after "SCP-004" by deusprogrammer, SCP Wiki,
  CC BY-SA 3.0, credited in the description). Grandpa narrator; 9 chapters, ends on the RULE 004: NEVER LET YOUR LIGHT GO OUT card.
  scp004_long/ (script, voice/, art/anim.py + render.py, post.py, sfx/picks.json, thumb.py). render.py now pads the audio
  (apad=whole_dur) so -shortest no longer cuts the end screen. Mix: 44 Pixabay sounds (33 reused from scp003, 11 new: keys,
  doors, rain, lamp buzz, breath, birds, switch, dark wind), -18.2 LUFS, peak -3.3 dBFS (loudnorm TP -3.5).
  Thumbnail: Artlist Nano Banana 2 from our line-up/door frames, Squid Game line-up idea, text 12 KEYS / 1 DOOR (user picked D).
  Title "SCP-004: 12 Keys, 1 Door, and 53 Minutes in the Dark (SCP Explained)", 20 tags, chapters in the description.
  Uploaded with vidiq_video_upload localFile (710 MB, PowerShell command saved to a .ps1 and run with -File). https://www.youtube.com/watch?v=hujFZFGxmzY: posted 2026-12-11.
- SCP-005 long episode (long #5, 16:9, 8:02, paper cut-out, no Haru; after "SCP-005" (author unknown), SCP Wiki,
  CC BY-SA 3.0, credited in the description). Grandpa narrator; 8 chapters, chapters 5-7 are our own story, ends on the
  RULE 005: NEVER THINK OF A LOCK card. scp005_long/ (script, voice/, art/anim.py + sets.py + render.py, post.py,
  sfx/picks.json, thumb.py). Mix: 41 Pixabay sounds (32 reused, 9 new), -18.5 LUFS, peak -3.5 dBFS.
  Thumbnail: Artlist Nano Banana 2 from our key-bow and CCTV frames. Went from idea E (the bow as an eye) to an Illuminati
  triangle to a Lord of the Rings dark tower with a burning eye; user picked D, text IT SEES / EVERY LOCK (thumb_en_1280x720.jpg).
  Title "SCP-005: The Key That Opens Every Lock, Even the Ones You Can't See (SCP Explained)", 20 tags, chapters in the description.
  Uploaded with vidiq_video_upload localFile (977 MB, .ps1 run with -File), scheduled public for 2026-12-12 22:00 GMT. https://www.youtube.com/watch?v=EU8i60Yos7I
- SCP-006 long episode (long #6, 16:9, 7:23, paper cut-out, no Haru; after "SCP-006" (unknown author, rewritten by Epic Phail
  Spy and Proxtown), SCP Wiki, CC BY-SA 3.0, credited in the description). Grandpa narrator, 32 takes; 7 chapters, chapters 5-7
  are our own story (the One Bubble Short told in full, the O5 drink it), ends on the RULE 006: NEVER LET IT TOUCH YOU card.
  scp006_long/ (script, shotlist, voice/, art/sets.py (17 sets, the Short's spring/leaf/bubble/fire/O5 helpers reused at 16:9;
  the diver is a folk Man in a white suit), art/anim.py (111 shots), post.py, sfx/picks.json, thumb.py). voice/build.py fix: the
  4 s title gap now only falls between the cold open and chapter 1. Mix: 39 Pixabay sounds (31 reused, 8 new: underwater,
  bubble, trickle, gas, igniter, murmur, radio, car idle), -18.4 LUFS, peak -3.4 dBTP.
  Thumbnail: user asked for a famous scene; the Last Supper of the O5 shadows round a glowing cup of the water (Artlist Nano
  Banana 2 from our O5 frame), text THEY LIED. IT'S NOT POISON (user picked E). Title "SCP-006: They Said It Was Poison. It
  Wasn't. (SCP Explained)", 20 tags, chapters in the description. Uploaded with vidiq_video_upload localFile (742 MB, .ps1 run
  with -File), scheduled public for 2026-12-14 22:00 GMT. https://www.youtube.com/watch?v=xrPP5gYJoGk
- SCP-007 long episode (long #7, 16:9, 7:28, paper cut-out, no Haru; after "SCP-007" (unknown author), SCP Wiki, CC BY-SA 3.0,
  credited in the description). Grandpa narrator; 7 chapters, chapters 5-7 are our own story (the "They Want Out" Short told in
  full: the planet's people grow, find the cameras, WE SEE YOU), ends on the RULE 007: NEVER GIVE HIM THE INTERNET card.
  scp007_long/ (script, shotlist, voice/, art/sets.py, art/anim.py, post.py, sfx/picks.json, thumb.py). E16 DENIED stamp times fixed
  and spliced. Mix: 34 Pixabay sounds (26 reused, 8 new: tv_on, tv_button, keyboard, chess, space, space2, glitch, crt_noise),
  -18.3 LUFS, peak -3.4 dBTP.
  Thumbnail: the man as Leonardo's Vitruvian Man on an old file page, planet glowing in his stomach (Artlist Nano Banana 2 from
  our frames, 4 images, 520 credits), text THEY WANT / OUT (user picked c). Title "SCP-007: The Man With a Living World Inside Him
  (SCP Explained)", 20 tags, chapters in the description. Uploaded with vidiq_video_upload localFile (648 MB, .ps1 run with -File)
  and published public immediately on 2026-12-15 (user asked for no scheduling). https://www.youtube.com/watch?v=x5daos1xy_s
- Playlist "SCP Explained: The Files in Order" (public, date published oldest first) with the 7 longs SCP-001 to 007,
  created 2026-12-16: https://www.youtube.com/playlist?list=PLRTIGwexAuwA . Add every new long to it.
- End screens (2026-12-16, set in Studio, video files untouched) on all 7 longs, over the RULE card: next episode top left
  (001>002>...>006>007; 007 uses "most recent upload"), Subscribe logo top right. When SCP-008 long is out, point SCP-007's box
  at it if "most recent upload" doesn't, and give the new long the same end screen.
- SCP-015 long PUBLISHED 2026-12-28: "SCP-015: These Pipes Grow When Nobody Is Watching (SCP Explained)",
  https://www.youtube.com/watch?v=4B5DJTaungQ. Thumbnail: Creation of Adam, "DON'T TOUCH THE PIPES". Not for kids, AI label on, in the
  playlist. End screen starts at 8:07 (after the rule card), video box: SCP-016.
  SCP-014's end screen points at SCP-015. When importing an end screen, move its start to after the rule card (import defaults to the last 20 s).
- SCP-016 long PUBLISHED 2026-12-30: "SCP-016: The Disease That Knows When You're Afraid (SCP Explained)",
  https://www.youtube.com/watch?v=0XxqSNulrf8 (folder scp016_long; thumbnail: Mona Lisa, "SHE FEELS FINE", thumb.py).
  Not for kids, AI label on, in the playlist. End screen starts at 8:28 (after the rule card), video box "best for viewer": point it at
  SCP-017 when that is out. SCP-015's end screen points at SCP-016.
- SCP-017 long PUBLISHED 2026-12-31: "SCP-017: Never Let Your Shadow Touch It (SCP Explained)",
  https://www.youtube.com/watch?v=XrOMB4Txei8 (8:17). Thumbnail: Nosferatu staircase shadow, "WRONG MONSTER". Not made for
  kids, AI use Yes, in the playlist. End screen starts at 8:01 (after the rule card), video box: Best for viewer; point it
  at SCP-018 when that is out. SCP-016's end screen now points at SCP-017.
- SCP-018 long PUBLISHED 2027-01-01: "SCP-018: The Toy That Kills You in 3 Seconds (SCP Explained)",
  https://www.youtube.com/watch?v=yO7p8gRw4yI, 9:02. Thumbnail: the boulder chase (Indiana Jones), text DON'T DROP IT.
  First long with the faster voice (167 wpm) and loud effects: compare its retention with SCP-017's. Not kids, AI use
  Yes, in the playlist. End screen from 8:46 (Best for viewer): point it at SCP-019 when that is out. SCP-017's end
  screen now points at SCP-018.
- SCP-019 long PUBLISHED 2027-01-01: "SCP-019: It Makes a Monster Every Hour (SCP Explained)",
  https://www.youtube.com/watch?v=CqwEz8TDin0, 8:50. Thumbnail: the Jaws poster, text DON'T LOOK IN (the monster came out
  more shark than our creature; the user accepted it). Not kids, AI use Yes, in the playlist. End screen from 8:34 (Best
  for viewer): point it at SCP-020 when that is out. SCP-018's end screen now points at SCP-019.
- Shorts Related video (2026-12-16): SCP-008 Short > SCP-003 long, SCP-006 Short > SCP-006 long, SCP-007 Short > SCP-007 long.
  Every new SCP Short gets its Related video set to the matching long.
- Darija versions on the Facebook Page Ù‚ØµØµ Ù‡Ø§Ø±Ùˆ Ø§Ù„Ù…Ø±Ø¹Ø¨Ø© (YTB/horror/facebook): Part 1 https://www.facebook.com/reel/1300685672216645 , Part 2 https://www.facebook.com/reel/3061539507571879 , Part 3 https://www.facebook.com/reel/4490946704487451 .
  Darija voices come from the user's VoiceStudio (OmniVoice) via their local agent; one render serves both languages (fixed line slots, see baby_monitor2).
- The Keeper's Rules is finished (3 parts).

## DONE: "Baby Monitor" (posted; see YTB/horror/baby_monitor, scene three/scenes/baby_monitor.html)
Monitor voice used: Artlist "Hushed" (id 28), pitched down and band-limited in post.py. The final render was done on the user's GPU (38 s).
Original plan:
Haru (Samara) + the voice on the monitor (a soft older woman; crackly, close-miked, band-limited in the mix).
1. Haru [whispering]: The baby monitor picked up someone singing. I was the only one home.
2. Haru [softly]: I was babysitting. The baby was asleep upstairs. I was on the couch, half asleep, with the monitor next to me.
3. Monitor (humming a lullaby): Hush now... hush now, little one...
4. Haru [nervous]: I thought it was a radio. Interference. Monitors do that.
5. Haru [whispering]: But then it stopped humming... and it laughed. Softly. Like someone leaning over the crib.
6. Haru [scared]: I ran upstairs. The nursery door was open. The baby was asleep. And there was nobody there. Nobody.
7. Haru [softly]: I checked the closet. Under the crib. Behind the curtains. Nothing.
8. Haru [whispering]: So I went back downstairs... and sat down next to the monitor.
9. Monitor (very close, whisper): Shh... she's gone. You can open your eyes now.
10. Haru [whispering]: It wasn't singing to the baby. It was waiting for me to leave.
Visuals: dark living room, monitor sound-LEDs jumping; nursery with a rotating star nightlight projector; the search (closet,
crib, curtains); final shot on the monitor's night-vision screen (render-to-texture): the baby's eyes open and a pale hand rests on
the crib rail, inside the room she just checked. Reuse the house from scenes/mum.html.

## SCP-001 Darija reel (Facebook)
- One complete reel, never parts. Voice approved: `scp001_darija/voice/scp001_darija_fixed.mp3` (B character voices; the giant says "nsa", not "nsi").
- `scp001_darija/styletest/`: 5 s look tests from one acted Blender scene. `scene.py --exr`, then `styles.py clay,oil,engrave,comic`, then `cut.py`. Waiting for the user's style pick before animating the full 60 s.

## SCP-001 Darija reel (clay), 2027-01-02
- User chose the clay style (test 1), asked for correct hands and a gigantic, terrifying giant. Built in YTB/horror/scp001_darija/reel: 25 shots, 63 s, 1080x1920, 12 fps poses in a 24 fps file, -15.7 LUFS.
- Rebuild: full.sh (Blender to exr/), post.py (look and captions to fin/), 8 black frames 749-756, mix.py (sound), enc2.py 1 756 out.mp4 20.
- Sent to the user for approval. NOT posted: Facebook Page only after his yes. Caption must credit "Dr Clef's Proposal" by DrClef, SCP Wiki, CC BY-SA 3.0.
- Facebook Page renamed by the user from "قصص هارو المرعبة" to "ملفات SCP بالدارجة" on 2027-01-02 (name locked 60 days). Picture, cover and bio changed to the YouTube art (facebook/scp_*). Old Haru posts and reels are still on the Page. Reel caption draft: scp001_darija/caption.txt.
- SCP-001 Darija reel PUBLISHED on the Page 2027-01-02: https://www.facebook.com/reel/1230225689681180 (via vidIQ post c3a1a1ee-ab96-48c9-a6a9-1f724c8985bb). Search words from Google/YouTube suggestions in Morocco: قصص رعب بالدارجة المغربية, قصص رعب انيميشن, scp 001 بالعربي.
- Reel cover set to the awake giant (facebook/scp001_reel_cover.jpg, made by scp001_darija/reel/cover.py). Three old baby monitor reels moved to the Page's trash 2027-01-02 (Facebook deletes them after 30 days). Cover is changed from the post's menu > Modifier la publication > Miniature.
- The old Haru text post is in the Page's trash too. The old Haru cover and profile photo stay on the Page (the user's choice; Facebook has no trash for them).
- SCP-002 Darija reel: script approved, Said voice A chosen (voice/build.py A -> preview_A.mp3, 1:44.5). Clay animation in scp002_darija/reel/: shots.py (45 shots), set.py (room, flesh ball, hatch, chair, radio), puppet.py (Hamza, Said), reel.py (acting), full.sh renders exr/, then post.py (captions), mix.py, enc2.py. Tests: bash t.sh out.jpg cols shot:frames. Draft rendered 2027-01-02 (reel/scp002_darija_draft.mp4). Draft APPROVED by the user. Caption scp002_darija/caption.txt and cover facebook/scp002_reel_cover.jpg (reel/cover.py) approved. PUBLISHED on the Page 2027-01-02: https://www.facebook.com/reel/1968467657894926 (by hand in Chrome, the user picked reel/SCP-002_darija_FINAL.mp4; AI label turned on after publishing at the user's request: post menu > Modifier la publication > Ajouter une mention IA; boost off). Reels over 90 s must be posted by hand on Facebook (API limit 90 s), and Chrome file_upload takes 10 MB at most.
- SCP-003 Darija reel "ما تبردش" (1:26): made without approval stops at the user's request (he was asleep). Adil the night guard, clay animation in scp003_darija/reel/: shots.py (28 shots), set.py, puppet.py, reel.py, full.sh -> exr/, post.py (captions), mix.py, enc_prev.py, enc_final.py -> SCP-003_darija_FINAL.mp4 (local only). Voices: voice/build.py -> narration.mp3. Cover facebook/scp003_reel_cover.jpg, caption caption.txt. Approved by the user. **Fixed 2027-01-02 after the user listened:** he wants bradti / ma tbradch / ma nbradch with one light r (not barradti). Put marks in the voice text (بْرَدْتي, ما تْبْرَدْشْ, ما نْبْرَدْشْ); `voice/others2.py`, `voice/spec.py` show how it was checked. PUBLISHED on the Page 2027-01-02 after the user said "Yes, post it": https://www.facebook.com/reel/1482204880791359 (via vidIQ post 4f2dbee9-def3-4a9b-ac70-90ef40b50ba8; cover and AI label set after publishing; boost off). Same evening, about 8 h after posting, the SCP-002 reel showed 46K views and about 675 likes; SCP-001 907 views; the Page 158 followers.
- SCP-004 Darija reel "حضاش" (Eleven): script draft 1 in scp004_darija/script.txt, APPROVED 2027-01-02. Voices made (voice/build.py -> narration.mp3, 1:22), approved ("Start the animation"). Animation made in reel/ (84 s, 34 shots; edit set_body.py then mkset.py; t.sh stills, full.sh render, post.py words, mix.py sound, enc_final.py). Draft APPROVED 2027-01-02. Final: SCP-004_darija_FINAL.mp4 (this PC, not in git). Cover (reel/cover.jpg) and caption.txt sent: waiting for his go to post (84 s, vidIQ can post it). Adil/Hamza/Youssef share the same narrator; the word "eleven" in the dark is his own voice on purpose.
- Darija voice: the narrator can read a word-initial jim as a hard g (garit for jarit; the user caught it). Spell it with the Persian letter zhe (U+0698) and check every jim with scp002_darija/voice/jcheck.py before sending.
