# Canyon Air test edit

The original Canyon Air cut, revamped with pop-culture clip inserts. This is a proof run of the
"clips" step: an edit list (`build_edl.py` writes `edl.json`) and a renderer (`render.py`) that
turns it into a finished 720x1280 video in the house style.

```
python3 build_edl.py
python3 render.py ORIGINAL.mp4 CLIPS_DIR VO_DIR SFX_DIR OUT.mp4
ONLY=s11,s13 python3 render.py ...   # render just some segments to check them
```

## Inserts

| At (original) | Clip | How | Sound |
|---|---|---|---|
| 3:27 "Hold up." | The Matrix, Morpheus close-up | covers the picture, VO keeps going | bass drop |
| 3:37 after "got the calls" | NBC Today 1994, "What is internet?" | insert | its own |
| 3:46 after "your phone rings" | Ballmer laughing at the iPhone, 2007 | insert | its own |
| 3:59 "a stupid number of zeros" | DuckTales, Scrooge dives into the coins | covers the picture | VO |
| 5:01 "Losers get cut" | The Apprentice, "You're fired." | insert | its own |
| 7:05 quarterback line | **Replaced.** Fish: "That's Conor McGregor with no left hook." Real-time KO, record scratch, freeze, VHS rewind, 30% slow-mo with a boom on the hit, then Fish: "Thirteen seconds. One punch. Fight's over. The ad's the jab. The page is the left hook..." | rebuilt | Fish + clip + SFX |
| 7:25 "its own receiver" | **Replaced.** Fish: "So every new ad gets its left hook back. Its own page." Then McGregor: "The Mac is back, baby, well and truly." | rebuilt + insert | Fish, clip, crowd |
| 7:52 after "some lead broker" | SpongeBob, Mr. Krabs "Me Money" | insert | its own |
| 9:07 "speed to lead" | Usain Bolt | covers the picture | VO |
| 9:34 "They go quiet." | Adele live, "Hello, it's me" | insert | its own |
| 10:06 "booked jobs" | Jerry Maguire, "Show me the money!" | insert | its own |
| 11:45 "then we go beat them" | McGregor, UFC 205: "apologize to absolutely nobody" | insert | its own |

## Notes

- Cut points sit in measured silences of the original VO, not on transcript word ends.
- Fish lines use the house voice (2a43b7f8098e45fc94bde2ff4170530c, s3-pro, speed 1.05). Every
  source is matched to the original VO's loudness, and the master is normalised to -14 LUFS.
- The record scratch, boom and bass drop are synthesised (`sfx`). The crowd is from the Fish
  sound library.
- Clip sources for this run came from Dailymotion, because YouTube refuses cloud servers. The
  real pipeline pulls from the clip vault.
- Not found for this run: McGregor's "Surprise, surprise, the king is back" and "We're not here
  to take part, we're here to take over". "The Mac is back" and "apologize to absolutely
  nobody" stand in for them.
