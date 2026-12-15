# Hushfield: Journal and Investigation System. Phase 1 Audit + Phase 2 Design

*2026-12-14. Sources: live place `hushfield` (placeId 122213075158445, Edit mode, read via script), plus HUSHFIELD / STORY_BIBLE / STORY_FLOW / JOURNAL / DIALOGUE markdown (latest copies, git `d73d01b`). Nothing in the place was modified.*
*Not inspected: the Obsidian vault notes (no path found on this machine). Not done: any playtest.*

---

# PART 1: AUDIT

## 1.1 What the live game actually contains

| Area | Live state |
|---|---|
| Story state | `ServerStorage.Hushfield.StoryState`: per-player flag table, mirrored as attributes on `Player.StoryFlags`, DataStore `HushfieldStory_v1`, saved only on leave / `BindToClose` / `newLoop` (no autosave). Co-op safe by construction: each player has their own table. |
| Dialogue | `DialogueServer` + `DialogueData` (15 talkable residents + Tape + Memorial). Server validates choices; effects are `set` / `add`. No `lost_*` handling, no `forgot` branch support. |
| Endings | `Endings` module has 5 cards: Nightfall, StayAwhile, LongShift, QuietHours, Static. **No Eight Names.** |
| Journal | **Does not exist.** `StarterGui` is empty, no journal remote, no journal data module. |
| Dimmers | **Do not exist.** `caughtByDimmer` and `lost_*` are never set; `memoriesLost` is only incremented by drinking the decaf. |
| Physical evidence | **None.** The place has zero non-NPC `ProximityPrompt`s and no clue props (drawings, ribbon, cards, Nora box, paint can, cassettes). 7 `TheoPoster` props exist but are inert. |
| Environment reacting to flags | None. Streetlamps (44) are tagged `Streetlamp` but nothing reads story flags. |

So this project is not "expand the journal"; it is **build the journal, the evidence layer and the Dimmer layer, on top of a dialogue system that already works**.

## 1.2 Flag audit

**Documented but not in the live game (never set by anything):**
`leaks` (counter), `knowsJuneName`, `hasTobyCards`, `sawNoraBox`, `foundDrawings`, `foundPaint`, `lost_<flag>`, `caughtByDimmer`, plus the "checkpoint" clue Brandt is supposed to give (no flag exists), the Kit CD-player leak and Ezra's dry lunchbox leak (no flags), and `sawValeBox` (stale name in HUSHFIELD.md; should be `sawNoraBox`).

**Live flags the docs never mention** (so the journal needs a decision on each): `heardElmRow`, `heardHum`, `heardTheoSwings`(documented in JOURNAL only), `foundTheoTrail`, `askedWhyTwo`, `defiedMabel`, `brandtLoyal`, `dotTill`, `hankRows`, `metKesslers`, `juneFadingSeen`, `juneKnowsSeen`, the `rung*` ladder flags, `boothRinging`.

**Set but never read by anything** (fine, but they are the cheapest journal triggers): `wenSteering`, `sawSilasLog`, `hasRibbon`, `agnesNames`, `heardNapkin`, `askedBooth`, `heardTheoSwings`, `heardElmRow`, `metWen/Ray/Dot/Hank/Hollis`.

## 1.3 Discrepancies between documents and the live scripts

| # | Docs say | Live does | Impact |
|---|---|---|---|
| D1 | Nightfall needs `broadcastTruth, brokeLamps, mabelAlly, juneTrust, knowsJuneName, refusedDecaf`, ends with Agnes's roll call and Nora's "...Here." | Memorial Nightfall needs only `broadcastTruth, brokeLamps, juneTrust, refusedDecaf`. No roll call, no name check. Ending card says **Mabel** reads the nine names. | The whole "name is the key" payoff and Thread B are decorative today. Must pick one canon. |
| D2 | "Eight Names" ending when `knowsJuneName` was stolen | Not implemented | Dimmer memory-loss has no ending payoff yet |
| D3 | Act 2 ends when Mabel is confronted *or* Elm Row lamps broken | No act model exists. Memorial offers endings at any time after `metMabel`. | Journal "current thoughts" needs an explicit derived act |
| D4 | Mabel confrontation losing `hasRouteReport` clears it | Not implemented | See 1.4-S5, I recommend *not* clearing it |
| D5 | Thread B needs three non-June clues (ribbon, Toby cards, Nora box) | Only the ribbon exists (Ezra.catch3). Hollis mentions "cards" only as flavor. | Name can only be partially assembled |
| D6 | Thread C: drawings in the back room, paint can | Neither exists; Kit's "drawing" line has no follow-up object | Thread C has no physical evidence |
| D7 | "17 characters, 16 you can talk to, plus Theo" | Bible lists 16 headings (Ray and Dot counted separately); live has 15 talkable people + Memorial. Theo is not an NPC. | The People page needs a final roster. I propose 16 pages + Theo as the 17th entry (see 2.3) |
| D8 | `loopsSeen` counts loops | `StoryState.load` adds +1 on **every join**, and `newLoop` adds +1 again | Rejoining mid-playthrough flips `looped` and unlocks "me again" lines; a normal ending jumps `loopsSeen` by 2 and can skip June's `loop2` rung |
| D9 | Lost memories blacked out in the journal | No journal | n/a until built |

## 1.4 Progression hazards (silent lockouts and unfairness)

| ID | Hazard | Evidence | Severity |
|---|---|---|---|
| **S1** | **Lamplighter fork is one-shot.** `walk` offers *Follow him* (→ `followedLamplighter`, LongShift) or *Break the lamps* (→ `brokeLamps`, Nightfall). After either choice the entry list switches to `after`/`angry`, which never re-offers the other. Following first permanently closes Nightfall. | `Lamplighter.entry` order: angry → after → walk | **Critical.** Nothing tells the player. |
| **S2** | **Deacon letters is one-shot.** Reading the typed script (→ `readScript`) switches entry to `bye`, so `broadcastTruth` can never be set that loop. "Read the typed one" is the obvious, polite choice. | `Deacon.entry` | **Critical** |
| **S3** | Memorial **hides** unavailable endings, so a player who is missing a requirement sees a shorter list and cannot tell why. | `Memorial.finale` choices use `need` only | High |
| S4 | The decaf is the first choice and a permanent Nightfall lock (`refusedDecaf`). The tape does warn ("don't drink the decaf"), so this is *fair*; it only needs the journal's first line to repeat it, and a consequence line afterwards. | `Mabel.offer#1` | Low (by design) |
| S5 | Brandt report: *take* vs *burn* is one-shot. Burning closes Mabel's confrontation and LongShift, but not Nightfall, so it is a safe fork. But the live Nightfall doesn't need `mabelAlly` while the docs do. If D1 resolves to the docs, burning becomes a Nightfall lock too. | `Brandt.glove3` | Depends on D1 |
| S6 | Thread A has no flag for Brandt's checkpoint, so Silas's log lead can't be conditioned on it. | no `heardCheckpoint` | Medium |
| S7 | `StoryState.save` is `SetAsync` with no autosave and no session lock. A crash loses the whole session; two servers (a co-op friend joining another server) can overwrite each other. | `StoryState.save` | High before shipping, not for the prototype |
| S8 | `newLoop` wipes all non-persistent keys. Any future journal/evidence/`lost_*` keys are wiped automatically **if** they are flat keys in the same table. Anything stored elsewhere would leak across loops. | `PERSIST_ACROSS_LOOPS` | Design constraint |
| S9 | `StoryState.set` silently drops writes when `states[player]` is nil (before `load` finishes). A very fast first talk can lose a flag. | `StoryState.set` | Low |
| S10 | Co-op: story flags are per player (good). But the sun/lamp/Dimmer environment is global, so one player's progress would change another's world. | n/a | Design constraint, see 2.6 |

**Rule I'm proposing for S1/S2/S3:** *No single irreversible choice may silently close the true ending.* Either (a) the choice can be retaken later in the same loop, or (b) the journal states the consequence in the player's voice before they commit. I recommend (a) for both the Lamplighter and Deacon, and a "what's unfinished" hint at the Memorial (2.7).

## 1.5 Dependency map (as live today)

```
TAPE ─ introSeen
MABEL.offer ─┬ drankDecaf (+memoriesLost) ──► StayAwhile            ✗ closes Nightfall
             └ refusedDecaf ───────────────────────────────► Nightfall
JUNE (swings) ─ metJune ─ juneTrust (many lines) ──────────► Nightfall
                 └ juneToldLetters ─► Deacon "why two?"      (optional hint)
                 └ heardElmRow ─► unlocks Lamplighter prompt (client LamplighterGate)
DEACON.letters3 ─┬ broadcastTruth ────────────────────────► Nightfall; ✗ LongShift
                 └ readScript ───────────────► QuietHours;  ✗ (S2) closes broadcast
LAMPLIGHTER.walk ┬ followedLamplighter ───────────────────► LongShift; ✗ (S1) closes brokeLamps
                 └ brokeLamps ────────────────────────────► Nightfall
BRANDT.glove3 ──┬ hasRouteReport ─► MABEL.confront ─► mabelConfronted ─► mabelAlly/Hostile
                │                              └────► LongShift
                └ burnedReport ──────────────────────────► QuietHours (with readScript)
READ JUNE'S NOTEBOOK + juneAware≥1 + loopsSeen≥2 ────────► Static
Thread A/B/C clue flags (sawSilasLog, hasRibbon, agnesNames, heardNapkin, askedBooth …)
      ────► currently feed NOTHING. They are flavor only, which is exactly what the journal will fix.
```

---

# PART 2: DESIGN

## 2.1 Principles that fell out of the audit

1. **One source of truth on the server.** A `JournalData` module (ServerStorage, like `DialogueData`) maps *flag → entry*. A `JournalServer` turns the player's flags into a view and sends only earned content. The client never sees an unearned entry or a locked hint.
2. **The journal is derived, not stored.** Everything it shows is computed from `StoryState`. The only new persistent state is flat keys (`lost_*`, `ev_*`, `seq_*`, `leaks`), so `newLoop` wipes them for free (S8) and co-op stays per-player.
3. **Losing knowledge ≠ losing progress.** A stolen memory sets `lost_<flag>`. The flag itself is **never cleared**, so ending requirements don't change. The only effect is that dialogue shows *"...I forgot."* and the journal entry is blacked out. Recovery clears `lost_<flag>`. (This replaces the doc's idea of deleting `hasRouteReport`; D4.)
4. **Every clue entry names a next lead** that is validated at build time to point at a real NPC/place that exists.

## 2.2 Journal structure: four tabs, one notebook

| Tab | Content | Built from |
|---|---|---|
| **now** (current thoughts) | One line, lowercase, player voice, names the next person/place + one subtle observation. | First matching lead in a priority list (2.4) |
| **people** | One page per townsperson. Name, a small sketched portrait, "met / not yet met" (unmet = pencil outline + "?"), one-line impression that rewrites as you learn more, a "new" ink dot on update. | `met*` flags + per-person impression tiers |
| **evidence** | Chronological taped-in items. States below. | Evidence table (2.5) |
| **investigation** | Three pages: *the bus*, *june*, *the evening*. Each page shows crossed-out guesses, ink "?" for missing links, pencil lines between related notes, and a boxed conclusion only when earned. | Thread tables (2.4) |

That is two taps deep at most. No nested menus; the thread pages are scrolled, not opened.

**Input:** `J` on PC, a notebook button above the jump button on mobile, and the controller's Select/Back button, all through the Input Action System (`InputContext` / `InputAction`). Opening is also available through a notebook prompt at the bus shelter during onboarding.

**Look:** cream aged paper with a slight vignette, lowercase handwriting font, uneven pencil rules, tape corners, a few ink smudges, a torn-edge blackout shader for lost entries (overlapping jagged bars, one surviving half-word). Page turn is a short horizontal flip with a paper sound. No glow, no rounded-card UI.

## 2.3 People page

Roster for the 17: **Mabel, Kit, Pearl, Deacon, Brandt, Silas, Wen, Ray, Dot, Hank, Hollis, Agnes, Ezra, June, Walt (Lamplighter), Theo**, plus **Toby**, who is the missing seventeenth and exists only as a name on a speech card. Proposal: Toby appears as a page only once `hasTobyCards` is set; Theo is always present as the first page, never "met" until the end.
Each person gets 3 impression tiers (first meet, after their clue, after the player connects it), taken from JOURNAL.md section 3's table where it exists and written to match for the rest. Hidden secrets are gated by the tier flags, never by page-open.

## 2.4 Investigation threads and lead generation

Every row is `trigger flag → entry written → next lead`. **New flags in bold.**

### Thread A: *where did the bus go?*
| Trigger | Journal entry (draft) | Next lead |
|---|---|---|
| **`heardCheckpoint`** (Brandt, first talk) | "brandt mentioned a checkpoint. silas might have written something down." | Silas |
| `sawSilasLog` | "silas's log says stillmere road. why would a bus go that way?" | Wen or Ezra |
| `wenSteering` | "wen says it pulls left on the bend. which bend?" | Ezra's dock |
| `metEzra` + **`sawDryLunchbox`** | "ezra fishes up dry things. who drops a lunchbox in a lake?" | the dock, the bend |
| `hasRouteReport` / `burnedReport` | "dated tomorrow. his handwriting. mabel should see this." / "we burned it. i'll never know." | Mabel |
| *Conclusion (derived: ≥3 of the above)* | boxed: "the bus took the water road." | Memorial |

### Thread B: *who is june?*
| Trigger | Entry | Next lead |
|---|---|---|
| `agnesNames` | "nine desks, eight names. a new girl nobody knows." | Ezra / Hollis |
| `hasRibbon` | "n. nasralla. june writes poems..." | Hollis |
| **`hasTobyCards`** | "toby's speech: 'welcome to the new girl, nora.'" | Elm Row |
| **`sawNoraBox`** | "elm row, last house. NORA'S ROOM, still taped shut." | June (don't say it yet) |
| **`knowsJuneName`** *(derived: any 2 of ribbon / cards / box)* | the name appears **only here**, written once in pencil and then crossed with a tentative line: "nora?" | roll call (Act 3) |

The journal never writes the full name before the player has two clues, and never writes it into a *lead* line (June's "not yet" rule is preserved).
**Design change:** `knowsJuneName` as a flag set by saying "Nora" to June (STORY_FLOW) is replaced by two flags: `suspectsJuneName` (any two clues, derived) and `knowsJuneName` (all three clues, or the earned confirmation scene with June). Nightfall's roll call then gates on `knowsJuneName` and is *not* lost to a guess.

### Thread C: *who is keeping the evening?*
| Trigger | Entry | Next lead |
|---|---|---|
| `heardNapkin` | "kit says mabel takes all of theo's drawings. where does she put them?" | diner back room |
| `answeredBooth` | "the booth rang for me. theo. so many lamps." | Elm Row |
| **`foundDrawings`** | "dozens of drawings in mabel's back room. she's been keeping him." | Mabel |
| `askedBooth` | "a booth for nine. 'any minute now.'" | Mabel |
| **`foundPaint`** | "paint behind the diner. the same color as SOON on the tank." | Mabel |
| `mabelConfronted` → ally/hostile | "mabel's going to help." / "mabel threw me out." | Deacon / Walt |

### The "now" line
A priority list per act; the first lead whose `when` is true and `until` is false wins, and a lead is hidden if its target person/place doesn't exist (build-time validator, S: "journal entries do not point to unavailable NPCs"). If two threads are equally open, the **least recently touched** wins, so players don't tunnel and don't wander.
Derived act: **1** until `metMabel ∧ metJune ∧ leaks≥1`; **2** until `mabelConfronted ∨ brokeLamps`; **3** after.
`leaks` is derived, not hand-counted: count of `{hasRouteReport|burnedReport, sawSilasLog, wenSteering, sawDryLunchbox, sawKitCD}`.

## 2.5 Evidence states and the Dimmer system (fairness rules)

Per item: `ev_<id>` ∈ **found → studied → linked**, plus overlay states **lost** and **recovered**.
* *found*: picked up or learned. *studied*: opened the page once (not a second read). *linked*: the player has used it in a dialogue or it completes a thread conclusion.
* *anchored* = studied+linked or the dialogue that consumed it has fired. **Anchored memories can't be stolen** (preserves the existing rule).
* Dimmer takes the **newest unanchored clue** by `seq_<flag>`; never the tape or "find theo" until `memoriesLost ≥ 4`.
* Lost → blacked out + one surviving half-word, `lost_<flag>`, `memoriesLost+1`. **Underlying flag untouched.**
* Recovery paths: re-interact with the prop twice, ask June (`juneTrust`, once per loop), co-op friend "tells you". Recovered entries get the shaky hand and keep the scar. `memoriesLost−1`.
* Co-op: `lost_*` and `seq_*` are per player. A friend's recovery reads *their* journal entry list and writes only to the requester's `lost_*`, never touching the friend's table.
* Every theft opens the journal by itself on the blacked page, so the player always *sees* what they lost.

## 2.6 The world confirms progress (per-player, client-side)

Because the story is per-player, environmental changes are **driven on the client from `StoryFlags` attributes**, not by editing the shared world. Co-op friends then see their own sun and lamps (S10).

| Flag / state | Subtle world change |
|---|---|
| `metMabel` | diner clock hands stay missing; nothing else (first "off" detail) |
| `leaks≥1` | one Main Street lamp flickers once per minute |
| `mabelConfronted` or `brokeLamps` | sun drops one finger-width; residents stop mid-bark and look up |
| `broadcastTruth` | porch lights snap on; barks switch to "is the bus late?" |
| `memoriesLost` 1/2/3 | June's transparency steps; at 3 she is gone and her swing moves |
| Act | Dimmer count 0 / a few / many |
| `foundDrawings`, `hasTobyCards` | the matching poster/prop is gone from its spot afterward (you took it) |

## 2.7 Memorial hint (fixes S3)
At the Memorial, locked endings are not hidden; instead one lowercase line appears in the journal's *now* tab: "something's not finished. the lamps. the radio." Only the **flag categories** missing, never the answer. The ending list itself remains as is.

## 2.8 Onboarding (no tutorial)
1. Wake at the shelter, the tape plays (existing). 2. The notebook is on the bench: *interacting with it is the tutorial*; its first page already reads "find theo. don't drink the decaf. count the marks." 3. The **people** tab unlocks silently at the first met resident, **investigation** at the first leak, **evidence** at the first physical item, and the lost-memory blackout only when it first happens. The tab strip simply grows.

## 2.9 Proposed implementation (Phase 3, nothing built yet)
* `ServerStorage.Hushfield.JournalData` (entries, leads, evidence, person tiers) and `JournalServer` (builds view, `RemoteFunction` `GetJournal`, `RemoteEvent` `JournalChanged`; fires on every `StoryState.set` via a small hook).
* `StarterGui` journal ScreenGui + `JournalClient`, using Input Action System.
* A build-time validator script that fails if any lead points at an NPC id missing from `DialogueData`, or any `need` flag has no setter.
* Add the missing flags with their setters, starting with Thread A (all four NPCs exist already) to prototype end to end.
* Replace the hard-coded `loopsSeen` +1 on join (D8).
* Fix S1/S2 by making the entry lists re-offer the unchosen branch.

## 2.10 Decisions I need from you before Phase 3
1. **Nightfall canon (D1):** Agnes's roll call with Nora's name (docs) or Mabel reads the names (live card)? I recommend the docs version, which makes Thread B matter.
2. **S1/S2:** make the Lamplighter and Deacon choices re-offerable in the same loop (recommended), or keep one-shot and make the journal warn instead?
3. **D4:** keep `hasRouteReport` set when Mabel "takes" it (recommended), or really clear it?
4. **Scope of live edits:** this place is cloud-saved. Do you want me to edit it directly, or build the journal first into a duplicate place?
