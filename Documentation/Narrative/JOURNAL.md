# Hushfield: The Journal and the Dimmers

The journal is the player's sense of direction. The Dimmers are how the town takes it away.

*Last updated: December 13, 2026 · Draft 1*

See also [STORY_STRUCTURE.md](STORY_STRUCTURE.md) for the clue threads, and [DIALOGUE.md](DIALOGUE.md) for the lines.

---

## 1. The journal

A notebook the player carries from the bus shelter. It's the **only place the player has their own voice**, written in lowercase, half-thinking, like real notes. Every entry is one line of direction with a small hint in it.

**What it does:**
- **Gives direction.** Every new clue writes a line that points to someone or somewhere. ("hmm... june mentioned i should talk to silas...")
- **Tracks people.** There's a page for each person you've met, with a one-line impression that changes as you learn more.
- **Holds the collectibles.** Theo's drawings get taped in, and tapes are listed by their labels.
- **Shows what you've lost.** Stolen memories stay on the page, blacked out.

**Writing rules for entries:**
- One line, under 15 words. Lowercase. Thinking out loud, not instructions.
- Always name the **next person or place**, so the player knows where to go.
- Include one small extra observation: a hint the player might not have connected yet.
- Never state the truth outright. The journal guesses; it doesn't know.

---

## 2. The Dimmers

### What they are
They're what's left of outsiders who settled in until there was almost nothing left of them. Now they're shapes in long shadows, hungry for exactly what they lost: memories.

### Their rules (learnable and fair)
Built on the vault's horror rules: senses, memory, search, give up, and one clear tell.

| Rule | Detail |
|---|---|
| **Where** | Only in long shadows, away from lamplight. They can't enter a lamp's circle of light. Lamplight is always safe. |
| **The tell** | The nearest streetlamp's buzz goes **silent**. Then you hear a soft, wet hum, like someone humming a song they've forgotten the words to. |
| **Senses** | They hear running and see movement. Walking slowly in shadow makes you harder to notice. Standing still in shadow does *not* hide you. |
| **The chase** | They're slow at first and speed up the longer you stay in shadow. They stop at the edge of the light and wait there a moment, then give up. |
| **More of them later** | Act 1 has almost none. Act 2 has a few on the edges of town. Act 3, once the sun slips and the shadows get longer, has many more. |
| **No killing** | They never kill you. Getting caught means losing a memory. |

### What happens when one catches you
1. The screen goes almost black. You hear your journal's pages flipping fast, then a pen scratching *hard*.
2. A short flash of the memory being taken. It's a shot of the person or place from the clue, and it smears like wet ink.
3. You wake at the nearest lamp. A Dimmer that just fed fades out for a while.
4. The journal opens by itself to the stolen entry, which is now **blacked out**.
5. `memoriesLost +1`, so **June gets fainter**.

### Which memory they take
Learnable on purpose, so getting caught feels fair.

- **They take the newest clue you haven't acted on yet.** Fresh memories are the easiest to steal.
- **Clues you've already used are safe.** If you've talked to Silas about what June said, that memory is "anchored." The lesson for the player: act on what you learn.
- **They can never take the tape or the first line ("find theo")** until `memoriesLost` reaches 4. *(See section 5.)*

### What the blackout looks like
It isn't neat. It's *violent*:
- The entry is scribbled over in heavy, overlapping strokes of black ink. The pen has torn the paper in places.
- One word sometimes survives, smeared at the edge, a cruel half-hint. *(Examples below.)*
- Ink has bled through and stained the next page.
- Opening the page gives a soft paper-tearing sound and a short dip in the music.

### Getting a memory back
It's possible, but it costs something. This keeps getting caught scary without ruining a run.

| How | Cost |
|---|---|
| **Find the clue again in the world.** The object is still there, but it reads as "familiar." Interact with it twice. | Time, and the walk through shadow to get there |
| **Ask June.** If `juneTrust` is set, she can remind you of one memory per loop: "You knew this. Here." | It only works while she's still visible to you |
| **A co-op friend who still has it.** A friend whose journal still has that entry can "tell you." Stand together and pick it from their journal. | They have to have found it themselves |

Recovered entries come back **rewritten in a shakier hand**, with the blackout still visible underneath.

---

## 3. The journal entries

Each clue in [STORY_STRUCTURE.md](STORY_STRUCTURE.md) writes one entry. Below each entry is the half-word that survives if a Dimmer takes it.

### Always there
| Flag | Entry | Survives a blackout |
|---|---|---|
| `introSeen` | "find theo. don't drink the decaf. count the marks." | *(protected until memoriesLost 4)* |

### Act 1: The Evening
| Flag | Entry | Survives |
|---|---|---|
| `metMabel` | "mabel's diner. everyone's so nice. the clock there has no hands?" | "...hands" |
| `refusedDecaf` | "said no to the coffee. she didn't push. she just smiled. weird." | "...smiled" |
| `drankDecaf` | "drank the coffee. it was good. i don't remember what i— whatever." | *(written shakily from the start)* |
| `metJune` | "girl on the swings. june. nobody else looks at her. why?" | "...june" |
| `metKit` | "kit at the diner. she mentioned a cd player. nobody knew what that was." | "...cd" |
| `metBrandt` | "deputy at the cruiser. checkpoint on route 9. 'till the bus is home.'" | "...route 9" |
| `metPearl` | "pearl, by the phone booth. waiting on her son's call. 'any second.'" | "...any second" |
| `heardTheoSwings` | "june saw theo. he drew a bus on the slide. go look?" | "...slide" |

### Thread A: Where did the bus go?
| Flag | Entry | Survives |
|---|---|---|
| *(Brandt's checkpoint)* | "brandt sent the fair bus down 'stillmere road'. ask silas about the timetable?" | "...silas" |
| `sawSilasLog` | "silas's log: '7:20 rerouted.' his handwriting. he swears he didn't write it." | "...7:20" |
| `wenSteering` | "wen says the bus pulls left on the bend. which bend? ask the old fisherman." | "...bend" |
| `metEzra` | "ezra fishes up dry things. a lunchbox. who drops things in a lake?" | "...dry" |
| `hasRouteReport` | "brandt's report. dated tomorrow. his handwriting. mabel should see this." | "...mabel" |
| `burnedReport` | "we burned it. brandt looked lighter. i'll never know what it said." | "...lighter" |

### Thread B: Who is June?
| Flag | Entry | Survives |
|---|---|---|
| `agnesNames` | "mrs. whitlow's class: nine desks, eight names. a new girl nobody knows." | "...new girl" |
| `hasRibbon` | "ezra's ribbon: '1st prize, poetry, n. nasralla.' june writes poems..." | "...poetry" |
| `hasTobyCards` | "toby's speech: 'welcome to the new girl, nora.' nora." | "...n—" |
| `sawNoraBox` | "elm row, last house. a box: NORA'S ROOM. still taped shut." | "...taped" |
| `knowsJuneName` | "her name is nora nasralla. don't tell her yet. she said not yet." | *(see section 4)* |

### Thread C: Who's keeping the evening?
| Flag | Entry | Survives |
|---|---|---|
| `answeredBooth` | "the booth rang for me. it was theo. 'the tall man's house, so many lamps.'" | "...lamps" |
| `heardNapkin` | "kit says mabel takes all of theo's drawings. where does she put them?" | "...drawings" |
| `foundDrawings` | "theo's drawings in mabel's back room. dozens. she's been keeping him." | "...keeping" |
| `askedBooth` | "the big booth is for nine kids. 'any minute now.' mabel's eyes said never." | "...nine" |
| `foundPaint` | "paint can behind the diner. same color as SOON on the water tower." | "...SOON" |
| `mabelAlly` | "mabel's going to help. she said agnes should call the roll." | "...roll" |
| `mabelHostile` | "mabel threw me out. kit looked sorry. find theo before the lamps do." | "...lamps" |

### Theo's trail
| Flag | Entry | Survives |
|---|---|---|
| `juneToldLetters` | "june says deacon doesn't read the real letters. make him read one straight." | "...deacon" |
| *(June's Elm Row line)* | "june almost remembers her name when elm row flickers. who lights those lamps?" | "...elm row" |
| `metLamplighter` | "the tall man. walt. he's soaking wet. he thinks he's still driving." | "...driving" |
| `followedLamplighter` | "theo's at walt's house. drawing on the walls. the door won't open." | "...walls" |
| `brokeLamps` | "i broke the lamps on elm row. the sun moved. everyone looked up." | "...moved" |

### People pages
These one-line impressions update as you learn more. They can't be stolen; you can't forget a face, only what it told you.

| Person | First impression | After learning more |
|---|---|---|
| Mabel | "kindest person i've ever met." | "kindest person i've ever met. that's the problem." |
| June | "funny. sad. invisible?" | "nora. i'm the only one who sees her." |
| Brandt | "tired cop." | "tired cop who doesn't read tomorrow's paperwork." |
| Silas | "train guy. very punctual." | "waiting for a bus that he knows isn't coming. maybe." |
| Kit | "chatty waitress." | "she's from outside. like me. she forgot." |
| Agnes | "scary teacher." | "she'd never lie to me. she's the only one." |

---

## 4. "...I forgot."

When a conversation reaches a choice that needs a stolen memory, **the choice still shows up, but it only says "...I forgot."** The player has to pick it, or pick something else. Picking it gets a different, usually worse, reply.

| Moment | The choice you'd have had | What happens with "...I forgot." |
|---|---|---|
| **Silas, asking about the log** (lost: Brandt's checkpoint) | "Can I see your log?" | **Silas:** "Then it can't have been important. One minute out." You can't see the log until you get the memory back. |
| **Deacon, letters hour** (lost: `juneToldLetters`) | "Why are there two?" | **Deacon:** "Folks forget things here. Read the typed one. It's easier." The "truth" choice moves to the bottom of the list. |
| **Mabel, the confrontation** (lost: `hasRouteReport`) | *[Show her the report.]* | You hold out a paper you don't recognize. **Mabel:** "Then it's just paper, hon. Here, I'll take that." She takes the report. `hasRouteReport` is cleared. |
| **Walt, Theo's trail** (lost: `answeredBooth` *and* `followedLamplighter`) | "Is my brother at your house?" | **Walt:** "Boy says you're coming." **You:** "...What boy?" *He looks at you a long time.* "Oh. Oh, not you too." |
| **June, after Thread B** (lost: any name clue) | "I think I know your name." | **June:** "You *think*? ...Don't. Not until you're sure." |
| **The roll call (Nightfall)** (lost: `knowsJuneName`) | "Nora Nasralla." | **You:** "...I forgot." **Agnes:** "...Then she stays a blank line." Goes to the **Eight Names** ending. |

### The new ending: Eight Names
The variant of Nightfall you get when you forget the ninth name at the roll call.

1. *The sun goes down. Crickets. The bell. The town hears.*
2. *Theo takes your hand. A real bus waits at the shelter.*
3. *You look back at the park. You weren't supposed to look back.*
4. *June is on her swing. The sun is still on her, only her. She waves.*
5. **June:** "It's okay. Somebody had to stay."

**Card:** *"Eight names were read on WHSH 1170. The ninth seat is still waiting."*

It's the Pied Piper's child left behind, and Orpheus looking back. It's the most painful ending in the game, and you can only get it by **almost** making it.

---

## 5. When it gets too far

`memoriesLost` counts *every* lost memory: decaf, Dimmers, everything.

| memoriesLost | What happens |
|---|---|
| 1 | June flickers once when you first see her afterwards. "...Hey. You still with me?" |
| 2 | June is see-through. Her text box is paler. The Dimmers hum louder. |
| 3 | **June is gone from your sight.** Her swing moves on its own. Nightfall and Eight Names are locked. Ask June to remind you → no one answers. |
| 4 | The Dimmers can now take the first line. **"find theo"** is blacked out. Theo's drawings in your journal turn blank. Only **Stay Awhile** and **Quiet Hours** are left. Mabel: "There you are, hon. Your usual?" |

Recovering memories lowers the count, so June can come back. *She'll mention it: "You left. Then you came back. That's new."*

---

## 6. Learning it all again (between loops)

The loop's cruelest rule: **you learn it, and then you forget it all over again.**

- When a loop ends, **the journal resets** to the first line, "find theo. don't drink the decaf. count the marks."
- The old entries aren't gone. They're **pressed into the paper**, like writing that went through from the page above. The player can just barely see faint indentations where last loop's lines were.
- When you rediscover a clue, the new entry is written **on top of its own indentation**, with a small extra line: *"...this feels familiar."*
- Last loop's blackouts leave **scars**: patches where the paper is rough and grey. They're memories the Dimmers took for good.
- The *player* remembers, even though the character doesn't. June calls that out: "Your character forgets every time. You don't, do you? That's cheating. Kind of."

This is where the futility theme lives: the knowledge is always half there, and never quite yours.

## 7. Notes for building it (later, when gameplay resumes)

- Journal entries are **data on the server** (flag → entry text, survives text), the same way `DialogueData` is. Clients only get entries they've earned. The vault note *Lore Delivery Without Walls of Text* warns against shipping secrets to the client.
- Lost memories are stored as `lost_<flag>` flags. Dialogue choices with `need = { flag }` check for `lost_<flag>`, and when it's set they show "...I forgot." with a `forgot` branch.
- The Dimmer AI follows the vault's fair-monster rules: senses, search, give up at the light. It's tuned so that someone moving carefully in Act 2 gets caught about once.
- Co-op: each player loses memories separately. Reminding a friend is a two-player interaction.
