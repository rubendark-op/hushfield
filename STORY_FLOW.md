# Hushfield: Story Flow

How the story actually plays out: the acts, how every character feeds the plot, the five ending scenes, the collectibles and what changes on later loops.

*Last updated: December 13, 2026 · Draft 1*

The people are in [STORY_BIBLE.md](STORY_BIBLE.md). Their lines are in [DIALOGUE.md](DIALOGUE.md).

---

## 1. The shape of one playthrough (30 to 45 minutes)

| Act | Name | The player's question | Feels like | Ends when |
|---|---|---|---|---|
| **1** | **The Evening** | "Where's Theo?" | A friendly town on a lovely evening, with something slightly off | You've met Mabel, and something from "after" has made you doubt the evening |
| **2** | **Any Minute Now** | "What is everyone waiting for?" | The cracks: the leaks pile up, June gets more important, the town gets more insistent | You know the bus isn't coming, and you know Mabel knows |
| **3** | **Not Yet** | "Do I let the evening end?" | Pressure: the town pushes back, the sun slips, choices close off | You kneel at the Memorial |

**Tension and release** (from the vault's horror playbook: build, spike, release). Every spike is followed by somewhere warm and safe.

```
Act 1:  calm ─ calm ─ small wrong thing ─ calm (diner) ─ the booth rings ─ calm (June)
Act 2:  leak ─ leak ─ June fades? ─ Dimmers in the long shadows ─ the Lamplighter ─ calm (June)
Act 3:  letters on air ─ the town comes outside ─ lamps break ─ dark ─ the Memorial
```

---

## 2. Act 1: The Evening

**Goal:** fall a little in love with the town before it frightens you.

| Beat | Where | What happens | Sets |
|---|---|---|---|
| 1.1 Wake | Bus shelter | The tape in your Walkman, the tally marks, a sun that doesn't move. | `introSeen` |
| 1.2 Main Street | Main Street | The bunting and the WELCOME HOME, FAIR KIDS banner, which looks bleached and old to you. Ray calls out from the store, and Hollis waves from the gazebo. | — |
| 1.3 The diner | Lamplight Diner | Mabel. The decaf offer is the game's **first real choice**. Kit chatters. | `metMabel`, then `drankDecaf` or `refusedDecaf` |
| 1.4 The girl nobody sees | Pinecrest Park | June, who's surprised you can see her. A resident walks straight through her. | `metJune` |
| 1.5 Free roam | Anywhere | Meet the townsfolk. Each one is waiting for a kid. Every exit line is "home any minute." | `met*` flags |
| 1.6 The first leak | Any **one** of these | Brandt's report dated tomorrow, Silas's log, Wen's rusted bus, Kit's CD player or Ezra's dry lunchbox. | The first `leak` counter +1 |

**Act 1 ends when** you've met Mabel, met June, and found at least **one** leak (`leaks ≥ 1`). June says: "You noticed something. I can tell. You've got the face."

---

## 3. Act 2: Any Minute Now

**Goal:** piece together that the bus is never coming, and that one person knows.

There are three threads, done in any order. Each one has a few clues from different people, so every character matters to the plot.

### Thread A: "Where did the bus go?" *(the route)*
| Clue | From | How you get it | Sets |
|---|---|---|---|
| The checkpoint at 7:20 | Brandt | He mentions it in his first talk | — |
| "7:20 – rerouted, Stillmere Rd." | Silas | Ask to see his log after talking to Brandt | `sawSilasLog` |
| "Pulls left on the bend" | Wen | Ask what he's working on | `wenSteering` |
| A green lantern at the bend; the dry lunchbox | Ezra | Talk at the dock | `metEzra` |
| **The report dated tomorrow** | Brandt | Glovebox, after you've met Mabel | `hasRouteReport` *or* `burnedReport` |

**What it adds up to:** the bus took the water road and never came round the bend.

### Thread B: "Who is June?" *(the ninth name)*
| Clue | From | How you get it | Sets |
|---|---|---|---|
| Nine desks, eight names, one blank line | Agnes | Ask about the decorations | `agnesNames` |
| A fair ribbon: "1st Prize · Poetry · N. Nasralla" | Ezra | He gives it to you from his bucket | `hasRibbon` |
| Toby's speech cards: "...and welcome to the new girl, Nora" | Hollis | Find the index cards he keeps losing (under the gazebo stage) | `hasTobyCards` *(new)* |
| A moving box marked **NORA'S ROOM** | Elm Row | The last house, through the window | `sawNoraBox` *(new)* |
| June's notebook, first page: the name is scribbled out | June | Only if you snooped | `readJunesNotebook` |

**What it adds up to:** her name is **Nora Nasralla**. Two clues are enough to *suspect* it. All three non-June clues let you say it to her, and that's a Nightfall requirement (`knowsJuneName`).

> **The rule:** never tell June her name until Act 3. If you try earlier, she says: "Don't. Not yet. If you're wrong, I don't think I get another one."

### Thread C: "Who's keeping the evening?" *(Mabel)*
| Clue | From | How you get it | Sets |
|---|---|---|---|
| "I pour her coffee in the planter" | Pearl | Gossip line | — |
| The booth rings for *you*: Theo on the line | Pearl | Stand near the booth after `metPearl` | `answeredBooth` |
| "Mabel takes all the drawings" | Kit | Ask about Theo | `heardNapkin` |
| Theo's drawings in the diner's back room | The diner | Go out back (Kit warned you not to) | `foundDrawings` *(new)* |
| The pie for "my girl" and the booth for nine | Mabel | Ask her | `askedBooth` |
| The paint can by the diner's back door, the same color as **SOON** on the tank | The diner | Search out back | `foundPaint` *(new)* |
| **The confrontation** | Mabel | Bring her the report | `mabelConfronted`, then `mabelAlly` or `mabelHostile` |

**What it adds up to:** Mabel knows, and she's the one holding the evening in place.

### Theo's trail (runs through all of Act 2)
- **The booth call** (Pearl) → "the tall man's house has SO many lamps."
- **June's Elm Row line** → **unlocks the Lamplighter** (`juneToldLetters`).
- **The Lamplighter** → "Boy at my house. Draws buses on my walls."
- **Following him** (`followedLamplighter`) → the Lamp House. You see Theo through the window, drawing. The door won't open. "Not before the bus, little one."

**Act 2 ends when** Mabel is confronted, **or** you've broken the Elm Row lamps. Either way the sun slips for the first time, and every resident stops mid-bark to look at the sky.

---

## 4. Act 3: Not Yet

**Goal:** choose what the evening is worth.

| Beat | What happens |
|---|---|
| 3.1 The sky moves | The sun drops a finger's width. Lamps flicker. The Dimmers get bolder in the long shadows. |
| 3.2 Letters hour | Deacon asks you to hold the mic. **Typed letter** (`readScript`) or **the real one** (`broadcastTruth`). |
| 3.3 The town comes outside | If the truth was read: porch lights snap on, and residents stand in the street looking toward the water. Their barks change. "Is that... is the bus late?" For the first time, someone says *late*. Silas, of all people. |
| 3.4 Elm Row | Follow Walt to Theo, or break the lamps (`brokeLamps`). |
| 3.5 Mabel's last stand | If `mabelHostile`: she stands between you and the water. "Sit down, hon. Please. One more cup." If `mabelAlly`: she walks to the station with Agnes's attendance sheet. |
| 3.6 The Memorial | Kneel. The endings you've earned show up as choices. |

---

## 5. Ending requirements (updated)

| Ending | Needs | Locked out by |
|---|---|---|
| **Nightfall** | `broadcastTruth`, `brokeLamps`, `mabelAlly`, `juneTrust`, `knowsJuneName`, `refusedDecaf` | Drinking the decaf (`drankDecaf`) |
| **The Long Shift** | `followedLamplighter`, `hasRouteReport` | `broadcastTruth` |
| **Stay Awhile** | `drankDecaf` | — (always open once you've drunk it) |
| **Quiet Hours** | `burnedReport`, `readScript` | — |
| **Eight Names** *(variant)* | Everything Nightfall needs, but choosing "...I forgot" at the roll call (`knowsJuneName` was stolen) | — |
| **Static** *(secret)* | `readJunesNotebook`, `juneAware ≥ 1`, `loopsSeen ≥ 2` | — |

**Memory loss changes all of this.** A Dimmer catch or the decaf can black out a clue the endings depend on. At `memoriesLost` 3, June disappears and Nightfall closes. At 4, "find theo" is erased. See [JOURNAL.md](JOURNAL.md).

**New flags** that need adding to the game: `knowsJuneName` (set when you say "Nora" to June in Act 3), `hasTobyCards`, `sawNoraBox`, `foundDrawings`, `foundPaint`, plus a `leaks` counter.

---

## 6. The five ending scenes

These are written as short cutscene beats, one screen each, in the same 18-word budget. In the game they play over camera shots, then the ending card.

### Nightfall (the true ending)
1. *WHSH 1170. Deacon's hands are shaking. Agnes takes the mic from him, gently.*
2. **Agnes (on air):** "This is Mrs. Whitlow. I am taking attendance. Please answer when called."
3. *All over town, kitchen radios. Porch lights. Everyone stops.*
4. **Agnes:** "Toby Reed. Owen Crane. Mikey Abernathy. Danny Kessler."
5. *At the gazebo, Hollis lowers his index cards. At the depot, Silas closes his watch.*
6. **Agnes:** "Sam Hart. Ellie Pruitt. Rosie Orrin. Lucy Dobbs."
7. *At the phone booth, Pearl finally hangs up the receiver she's been holding.*
8. **Agnes:** "...And the new girl." *She looks at you.*
9. *You say it. June, on the swings, mouths it with you.* **"Nora Nasralla."**
10. **Nora:** "...Here." *She laughs. It sounds surprised.*
11. *At the diner, Mabel lifts the glass dome off the pie. It's cold.*
12. *One by one, the lamps go out. The sun touches the corn, and goes down.*
13. *Somewhere far off, a church bell. Then nothing. Then crickets, for the first time in eleven years.*
14. *Theo takes your hand at the Lamp House door.* **Theo:** "Is it nighttime? It's actually nighttime!"
15. *A real bus waits at the Route 9 shelter, its headlights on. You walk Theo to it. You don't look back.*

**Ending card:** *"Hushfield went dark on October 14, 1983. Route 9 bypassed it in 1985. It isn't on the map anymore. But for one evening, everyone heard."*

### The Long Shift
1. *Walt's coat hangs on the Lamp House hook. It's wet. It's always wet.*
2. **Walt:** "Route's long. Somebody has to keep the lights on for them."
3. *You put it on. It's heavy. The sleeves are far too long, and then they aren't.*
4. *Theo walks out the front door. He doesn't recognize the tall shape on the porch.*
5. *At 7:43, for the first time, a bus comes. Theo gets on. He waves at the lamps.*
6. **You (far above, slowly):** "Mind the step."

**Card:** *"The lamps on Elm Row are very well kept. Nobody knows who tends them."*

### Stay Awhile
1. *The booth is soft. The coffee is warm. You can't remember what you came in for.*
2. **Mabel:** "There. Isn't that better, hon?"
3. *June is at the window. She's knocking. You look right through her.*
4. *Kit sets down a second apron.* **Kit:** "You're gonna love it here. Shift ends at eight!"
5. *A stranger wakes at the bus shelter with a tape in their pocket. Your handwriting.*
6. *You pour them a cup.*

**Card:** *"Any minute now."*

### Quiet Hours
1. *You sit on the bench at the Route 9 shelter. Theo sits next to you.*
2. **Theo:** "Is the bus coming?" **You don't answer.** *He draws on your arm with a pen.*
3. *Main Street hums. Ray laughs too long. Pearl's phone almost rings.*
4. *Nothing changes. It's nice. It's actually really nice.*

**Card:** *"That's the worst part."*

### Static (secret)
1. *The water goes flat as glass. June stands on it.*
2. **June:** "Hi, {name}. You, not the avatar. The one holding the controls."
3. **June:** "Every time you close this, I stay. Every time you open it, I'm still here."
4. **June:** "You can let me go. Just— don't come back for a while. Please."
5. *The screen fills with static. In the static, very faintly, a girl reading a poem.*

**Card:** *"goodbye, {name}. the swings are empty when you come back. check your journal."*

---

## 7. Collectibles (the curious and obsessed layers)

Each one is **one line** of text, and every set fills one hint thread. They're stored on the server and shown in the journal.

| Set | Count | Where | What they do |
|---|---|---|---|
| **Theo's drawings** | 9 | Walls, napkins, the slide, the Lamp House | Each one shows a place and points to a clue. The last one shows the bus with nine faces, plus June waving. |
| **Your old tapes** | 3 | Hidden around town | Messages from your earlier loops: "Third time. Don't trust Mabel's kindness. It's real. That's the trap." |
| **Listener letters** | 5 | The radio station drawer | The un-softened letters. Each one gets a little more specific about Theo. |
| **Toby's speech cards** | 3 | Under the gazebo, Hollis's coat, the school | A kid's handwriting. The third card names Nora. |
| **Founders' Night items** | 8 | Ezra's bucket and around the dock | One per child: Danny's ticket stub, Rosie's pie fork, Owen's timetable, Lucy's corn-row map and so on. Each one makes its parent's bark change slightly. |
| **Posters** | 4 | The Main Street board | WELCOME HOME, FAIR KIDS, the Founders' Night schedule, "Route 9 Bypass: Our Future!", and an ad for Hollis's 1971 centennial speech. |

**Line examples:**
- *Owen's timetable:* "Every bus in the county, in pencil. The 7:43 is circled twice."
- *Rosie's pie fork:* "Tiny. Bent from being used as a catapult."
- *Danny's ticket stub:* "Admit one. Paid for with two dollars that weren't his."

---

## 8. Later loops

`loopsSeen`, `juneAware` and `endingsSeen` carry over between loops. The town resets. June doesn't.

| Loop | What changes |
|---|---|
| **Every loop** | The journal resets to its first line. Last loop's entries are faint indentations in the paper, and rediscovered clues are written on top of them ("...this feels familiar"). See JOURNAL.md. |
| **2** | The tape says "Me again." Mabel: "There's my regular." Without being asked, she pours you a cup you didn't order. June remembers you. There are more tally marks on the bench. |
| **3** | Kit says "Wait, have we met?" and means it. The empty swing has a notebook on it. Pearl's booth rings the moment you arrive. |
| **After any ending** | The ending card for that ending can be replayed from the title screen's gallery. June comments on the ending you chose. |
| **After Stay Awhile** | Kit's apron has *two* ticket stubs in it. |
| **After Static** | The swings really are empty. June's journal entries are blank. She's gone until you clear your journal. |

---

## 9. What each character does in the plot

This is a check that nobody is just decoration.

| Character | Role in the plot | Required for |
|---|---|---|
| Mabel | The antagonist and the key | Nightfall (ally), confrontation |
| June | Guide, heart, the ninth name | Nightfall, Static |
| Brandt | The report | Long Shift, Quiet Hours, confrontation |
| Deacon | Letters hour | Nightfall, Quiet Hours |
| Walt | Theo's location, the Elm Row lamps | Long Shift, Nightfall |
| Agnes | The names; the roll call | Nightfall (Thread B) |
| Hollis | Toby's cards (Nora's name) | Thread B |
| Ezra | The ribbon, the bend in the road | Threads A and B |
| Silas | Rerouted log | Thread A |
| Wen | The steering | Thread A (optional) |
| Pearl | The booth call from Theo | Thread C, Theo's trail |
| Kit | "Mabel takes the drawings" | Thread C |
| Ray and Dot | Danny's $2, the fare | Flavor; a Founders' Night item |
| Hank | Lucy's corn-row map leads to a drawing in "Mister Tall" row | Collectible route |
| Theo | The goal | Every ending |
