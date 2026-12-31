# What the first long episodes taught us (stats read 2026-12-15)

Source: YouTube Analytics through vidIQ (40 credits), lifetime to 2026-12-15. SCP-006 was one day old and had no data yet.
The numbers are small (13 to 95 views per video), so read them as early signals, not proof. Check again when each long
passes about 300 views.

## The numbers

| Long | Length | Views | Engaged | Avg watched | Avg % | Viewers left at 1 min | Viewers left at the end |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SCP-001 The Gate Guardian | 9:14 | 15 | 12 | 4:16 | 46% | about 60% | 33% |
| SCP-002 Furniture | 6:14 | 53 | 39 | 1:09 | 19% | about 30% | 3% |
| SCP-003 Power Fails | 9:04 | 26 | 24 | 1:17 | 14% | about 37% | 4% |
| SCP-004 12 Keys | 9:03 | 13 | 10 | 4:21 | 48% | about 50% | 30% |
| SCP-005 Skeleton Key | 8:02 | 95 | 24 | 1:58 | 24% | about 40% | 17% |

Where the views came from (all longs together, 1 to 15 December):

| Source | Views | Avg % watched |
| --- | --- | --- |
| Subscribers (feed, notifications) | 91 | 35% |
| Suggested next to other videos | 81 | 22% |
| YouTube search | 20 | 19% |
| Our channel page | 7 | 48% |

Thumbnail impressions and click rate need the vidIQ browser extension, which isn't connected, so they're not here.

## What it means

1. **The first minute decides everything.** In every long, the viewers still there at about 2 minutes stay almost to the
   end (SCP-001 sits flat at 42% from 1:50 to the end; SCP-004 at 50% until 5:30). Nearly all the loss happens in the
   cold open and the first part of Chapter 1.
2. **Death in the first sentences holds people.** SCP-001 ("Walk within one kilometre of it, and you are gone") and
   SCP-004 ("Ten of them will tear you apart") kept 50 to 60% at one minute. SCP-005 opens on a key with "no immediate
   risk", SCP-003 on a sleeping computer, SCP-002 on a cosy room: those lost half their viewers in the first 20 to 40
   seconds.
3. **Strangers leave much faster than subscribers.** Subscribers watch 35% on average, viewers from suggested and search
   only about 20%. Our openings work for people who already know the channel, not for newcomers, and newcomers are
   how the channel grows.
4. **Length is not the problem.** The two longest episodes (9 minutes) held best. Shorter did not help SCP-002.
5. **Reach is the bigger problem.** No long has passed 100 views yet. Most views come from our own subscribers, so the
   titles and thumbnails are not yet pulling in people from search and suggested.

## Rules for the next longs

1. **First line: the threat.** Within the first 10 seconds, say what this thing does to a person (kills, takes, erases,
   changes). Explain what it is after that. Not "There is a key that opens every lock", but what happened to the man who
   used it.
2. **Show the threat in the first shot**, not a calm object on black.
3. **Open a question in the cold open that only the last chapter answers**, and say so out loud ("By the end of this
   file, you'll know why they never let him out"). SCP-001 and SCP-004 both had a clear payoff to wait for.
4. **Cut the cold open to 25 to 30 seconds** and keep the title card short. The big drops happen in the first 40
   seconds, before Chapter 1 starts.
5. **Start Chapter 1 with an event, not background.** A person, a date and something going wrong, then the facts.
6. **Keep 8 to 9 minutes.** No reason to shorten.
7. **Titles and thumbnails for strangers:** name the danger in plain words people search for ("SCP-004: 12 Keys, Only 1
   Won't Kill You"), and keep the "(SCP Explained)" suffix for search.
8. **Every Short points to a long:** suggested is our second source of views, so link each Short's Related video to the
   matching long, and add end screens on every long that point to the next episode.
9. **Connect the vidIQ extension** (or sign in to Studio on the built-in browser) so we can read thumbnail click rates
   next time.

## Already published with the old pattern

SCP-007 (published 2026-12-15) opens like SCP-005: a calm, friendly man and a polite request, with no danger in the first
lines. Watch its first-minute retention; if it drops like SCP-005, that confirms rule 1.

## Narration tempo (researched 2026-12-23)

Measured from our own words_en.json and layout_en.json files:

| Long | Words per minute while talking | Words per minute overall (with pauses) | Cold open |
| --- | --- | --- | --- |
| SCP-001 to 005 | 119 to 131 | 109 to 117 | 110 to 119 |
| SCP-006 to 007 | 135 to 139 | 116 to 118 | 123 |
| SCP-008 to 010 | 131 to 141 | 112 to 120 | 143 to 149 |
| SCP-011 to 012 | 149 to 151 | 120 to 122 | 140 to 161 |

What the research says:
- Guo, Kim and Rubin (2014, 6.9 million edX viewing sessions): viewers watched up to 2x longer when the speaker was
  faster, at every video length. The mean was 156 words per minute; for 6 to 12 minute videos the middle speed
  (145 to 165) did worst. This is lecture video, not horror, so read it as a direction, not a rule.
- Creator analyses (Prepublish, 1,290 videos) found almost no pace difference between hits and flops at about 170 to 180
  words per minute; they say changing the pace inside a video matters more than the average.
- Horror narration guides: slow down and leave silence for dread and reveals, speed up for danger, go almost still after
  a shock. Vary, don't hold one speed.

Our gap: even our newest longs average about 120 words per minute overall, slower than the usual 150 to 170. Most of the
time is lost in the pauses (in-take pauses, 1 s between takes), not in the voice itself.

Plan from SCP-013 on (all set in voice/build.py, so it can be retuned after voicing without new takes):
- Cold open: keep COLD 1.12 and the 0.3 s pause cap (about 160 words per minute).
- Facts chapters: cap in-take pauses at about 0.45 s, TEMPO about 1.05, PARA 0.7 s. Target about 150 to 165 while
  talking, about 140 overall.
- Reveals and the last chapter: normal tempo, longer pauses on purpose (GAP) before the big lines. The contrast is the point.
- Check first-minute retention of SCP-013 against SCP-012 once both pass about 300 views.

SCP-013 as built (2026-12-23): the new takes came out slower than SCP-012's, so the plan above only reached 146 while
talking. Final settings: COLD 1.15 (0.3 s cap), TEMPO 1.10 (0.35 s cap), PARA 0.7, reveals at 1.0. Result: cold open
152, facts 156, reveals 137 words per minute while talking; 129 overall with the chapter cards and reveal pauses;
7:45 with the tail. Always measure after the build: the same voice reads at different speeds from take to take.

## Tempo and loudness reset (2026-12-31, the user: "extremely slow, boring, can't hear the sfx")

Average words per minute over the whole video, from each video's own captions (one video per channel, so a direction, not
proof). Ours counts to the last spoken word.

| Channel (video) | Words per minute | Views |
| --- | --- | --- |
| Mr. Nightmare (Garage Sale) | 198 | 1.2 M |
| MrBallen (search for the dead) | 181 | 2.3 M |
| SCP Explained (SCP-096) | 180 | 6.6 M |
| Dr Bob (SCP-096) | 172 | 5.2 M |
| TheRubber (SCP-076) | 147 | 6.2 M |
| **Us, SCP-017** | **125** (slowest chapter, the last: 117) | |

SCP-017 measured: 37% of it is silence, 59 pauses over 1 s, 13 over 2 s. The loudest 1% of the effects sit 5 dB UNDER the
voice, the beds 26 dB under it. That is why nobody hears them.

Rules from SCP-018 on (they replace the 2026-12-23 plan):
- Whole video 165 to 180 words per minute, holds and cards included. No chapter under 155. Measure after every build.
- Pauses inside a take: 0.3 s at most. Between takes: 0.35 to 0.45 s. Chapter card 1.7 s. One real hold (0.6 to 1.2 s) per
  chapter, only where something happens in it (a hit, a reveal). Never an empty one.
- Write for speech: join short sentences, use contractions, one short punch line after a long one. A row of 5-word
  sentences makes the voice stop after each.
- Voice whole paragraphs in one take (stability about 0.35), not one take per picture.
- Mix: main hits 1 to 6 dB OVER the voice, placed in the gaps. Effects under words at least 5 dB below them. Beds about 18 dB
  under the voice. File at about -16 LUFS.
- Check with a transcript of the finished mix: every word must still be understood.
- How it's done (scp018_long/voice): lines.py groups paragraphs into takes of up to 620 characters, build.py cuts them back
  into parts in the silences and brings each slow take towards 180 wpm while talking (at most 1.14x). SCP-018's narration
  came out at 167 wpm overall, no chapter under 163.
- The voice service failed three times on a spoken list of injuries (SCP-018, Ch 4). Say it mildly and show the list on screen.
