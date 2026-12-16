# Hushfield

An original psychological-thriller story game for Roblox. The sun is setting over a small rural town, and it never finishes setting. The full story, town and characters are in [WORLD_BIBLE.md](Documentation/Narrative/WORLD_BIBLE.md). The dialogue scripts are in [DIALOGUE.md](Documentation/Narrative/DIALOGUE.md). How it all plays out is in [STORY_STRUCTURE.md](Documentation/Narrative/STORY_STRUCTURE.md). The journal and the Dimmers are in [JOURNAL.md](Documentation/Narrative/JOURNAL.md).

*Last updated: December 13, 2026*

> **Gameplay is paused (December 13, 2026)** while the story is fleshed out. See [WORLD_BIBLE.md](Documentation/Narrative/WORLD_BIBLE.md) and [DIALOGUE.md](Documentation/Narrative/DIALOGUE.md).

> This file is the single source of truth for the project. Update the **Status**, **Known issues** and **Changelog** sections at the end of every work session.

---

## The game idea

- **Genre:** a narrative psychological thriller. You explore in third person, talk to people and make choices. There's no combat, and the danger is being *noticed*.
- **Mood:** inspired by the storybook dread of Little Nightmares, the "the game knows you're here" feeling of Doki Doki Literature Club, and the lonely small-town feel of Clear Skies Over Milwaukee. Everything in the game is original.
- **Setting:** Hushfield, a town where **every clock reads 7:42 PM and the sun never goes down**. It sits on the cornfields in a permanent golden-hour dusk, with glowing windows, porch lights, a grain elevator, a church, a school, a depot, a water tower, the Lamp House and Stillmere Reservoir.
  - *Direction locked December 13, 2026: the game stays as the frozen sunset. The earlier "3:17 AM, always night" idea is retired.*
- **Premise:** your little brother Theo got off a late bus in a town that isn't on the map anymore. You wake at the Route 9 bus shelter with a cassette tape in your own handwriting that says "DON'T DRINK THE DECAF."
- **The truth underneath:** eleven years ago a school bus went into Stillmere Reservoir. The town made a deal with something under the water, called the Listener, so that the evening would never end and the night would never come. The lamps burn on the memories of outsiders who settle in. You've been here before.
- **The player** plays as their own Roblox avatar.
- **Co-op** is optional. Friends can share a town, and each player has their own story choices.
- **Core loop:** explore, talk to residents, make choices that set hidden story flags, find clues, and reach one of five endings at the Memorial by the reservoir.

### Characters
There are 17 characters (up from 6). Each one's voice card, wants and secrets are in [WORLD_BIBLE.md](Documentation/Narrative/WORLD_BIBLE.md#6-the-cast).

| Core cast | New townsfolk |
|---|---|
| **Mabel Orrin**: owner of the diner, *the only one who knows*; she made the deal | **Kit Moreno**: a waitress who used to be an outsider |
| **Deacon Pruitt**: the WHSH 1170 host who edits the Listener's letters | **Mayor Hollis Reed**: waiting for his son Toby's welcome speech |
| **Officer Lyle Brandt**: the deputy who rerouted the bus | **Agnes Whitlow**: the teacher who knows all nine names |
| **June**: the ninth child; only outsiders can see her | **Silas Crane**: the stationmaster waiting for the 7:43 |
| **The Lamplighter (Walt Embry)**: the bus driver | **Wen Hart**: the mechanic; "the steering pulls left, Monday" |
| **Theo**: your little brother | **Pearl Abernathy**: waiting by the phone booth for her son's call |
| | **Ray and Dot Kessler**: the general store; the till is $2 short |
| | **Hank Dobbs**: the farmer who won't harvest |
| | **Ezra Pike**: the fisherman who saw the bus go in |

### Endings
| Ending | What it means | Needs (story flags) |
|---|---|---|
| **Nightfall** (true ending) | Agnes reads the nine names on air, the sun finally sets, and you walk Theo to the bus | `broadcastTruth`, `brokeLamps`, `juneTrust`, `refusedDecaf` |
| **The Long Shift** | You take the Lamplighter's coat and become him | `followedLamplighter`, `hasRouteReport`, not `broadcastTruth` |
| **Stay Awhile** | You forget, and pour the next stranger a cup | `drankDecaf` |
| **Quiet Hours** | Nothing changes. You stay with Theo. It's nice, and that's the worst part | `burnedReport`, `readScript` |
| **Static** (secret, fourth-wall) | June speaks to the player directly and asks them to stop coming back | `readJunesNotebook`, `juneAware` ≥ 1, `loopsSeen` ≥ 2 |

After an ending, story flags reset for a new loop. `loopsSeen`, `juneAware` and `endingsSeen` carry over.

---

## Status: what's built

**World and look**
- A rebuilt town (`Workspace.Hushfield.Town`, about 3,300 parts): houses with porches, shops, streetlamps, poles and wires, a rail line, vehicles, a cornfield, trees, weeds and a horizon ring.
- Landmarks: Depot, Church, Grain Elevator, School, Town Tank (water tower), Lamp House, Memorial and Bus Shelter, each with glowing window or porch lights.
- The town is generated by `ServerStorage.HushfieldMap.HushfieldSetup` with terrain from `HushTerrain`/`TerrainData`. The old map is kept in `ServerStorage.OldMap_Backup`.
- Dusk lighting (clock about 18:00) with atmosphere, bloom, color grading, depth of field and sun rays. Earlier looks are saved as Configurations in Lighting (`PreLihFolkLook`, `BeforeClaudeLook`, `BeforeAtmospherePass`).

**Characters** *(as of December 14: 17 plain R6 rigs; the notes below describe the older R15 versions, now in `ServerStorage.Characters_R15_Backup`)*
- All NPCs are human R15 characters with their own skin tones, catalog hair and classic 2D clothing, held in story poses (`NpcPoses`), with breathing and swaying (`NpcIdle`).
- Brandt has a Zippo he flicks with real sounds, and a cleaned sheriff's cruiser.

**Dialogue and story system**
- `DialogueServer` (server-authoritative): anything tagged `StoryNPC` with an `NpcId` attribute gets a talk prompt. Choices are validated on the server.
- `DialogueData` holds all lines and branches, server-side only. `StoryState` stores per-player flags in a DataStore (`HushfieldStory_v1`). `Endings` holds the five ending cards.
- `DialogueClient` and `DialogueThemes` draw a unique dialogue box per character (diner, radio, incident log, notebook, lantern, cassette, engraved stone) with typewriter clicks.

**Atmosphere and feel**
- `TitleIntro`: a cinematic flyover title screen ("HUSHFIELD / the sun won't set / 7:42 PM") with a BEGIN button.
- `AreaMood`: mood changes for each area. `LivingWorld`: ambient motion (swings, corn, wind).
- `AmbientClient`: a quiet piano playlist that ducks during dialogue, plus ambient sounds.
- `Footsteps` with `FootstepSounds`: footstep sounds for each surface.

**Marketing**
- A first thumbnail (1920×1080) and a 512×512 icon. *These were made for the night version and need redoing for the sunset.*

---

## Known issues (fix these first)
1. **The Lamplighter is not hidden.** He's visible and talkable at the Lamp House. His unlock still needs deciding and building.
2. **Elm Row doesn't exist on the new map,** but June and the Lamplighter talk about it (and the true ending needs you to break its lamps). Either name a street Elm Row or reword the lines. *(The Lamplight Diner, the radio station, the sheriff's office, the gazebo and the swings are on the map.)*
3. **Mabel and Deacon stand outside, not in their buildings.** The diner is at about (-66, -41) and the radio station at about (74–100, -43 to -54).
4. **Saves don't persist in Studio playtests** because Studio API access is off (`StudioAccessToApisNotAllowed`). The game falls back to memory, so this is fine, but turn on *Game Settings → Security → Enable Studio Access to API Services* to test saving between sessions.
5. **The marketing art shows the old night look.**
6. **Old leftovers:** `ServerStorage.Hushfield.DialogueClient_v1` and `OldMap_Backup` can be deleted once the new map is confirmed.

**Fixed**
- ~~No ending could be reached: the new Memorial had no talk prompt.~~ Fixed December 13, 2026.
- ~~The intro tape was switched off after the title screen was added.~~ Fixed December 13, 2026.

---

## Roadmap (about 12 weeks, a few sessions a week)

**Story pass (now)** ← *current; gameplay paused*
- Grow the town to 17 characters with voice cards, a timeline and a relationship web. *(Draft 2 written.)*
- Rewrite all dialogue to sound natural, using the LihFolk dialogue rules. *(Draft 2 written.)*
- Next: review the drafts, add Elm Row and spots for the new characters on the map, then load the new dialogue into `DialogueData`.

**Phase 1: Lock the prototype** *(paused)*
- ~~Fix the Memorial and re-enable the intro tape.~~ Done.
- Build the Lamplighter's unlock: option (b), after June's Elm Row line (`juneToldLetters`). *(Decided; building paused.)*
- Play the full loop from the title screen to all five endings, and note anything confusing or boring.
- Final wording pass on the dialogue for the sunset version.

**Phase 2: A bigger, real town (weeks 2 to 4)**
- Give each landmark a reason to walk there. Add Elm Row, the diner and the radio station to the new map.
- Interiors for the diner, the radio booth and the sheriff's office.
- Hand-placed clutter: mailboxes, fences, posters about Founders' Night and the missing kids.
- Tune the light for each area as the sun sits on the horizon.

**Phase 3: The story you find (weeks 4 to 6)**
- Collectibles: Theo's missing-poster pieces, cassette tapes, diary pages and radio transcripts.
- A journal screen for clues and the characters you've met.
- The town changes with your story flags: lamps die, posters change, the diner goes cold, the sun slips lower.

**Phase 4: Fear and tension (weeks 6 to 8)**
- The Dimmers, slow threats in the long shadows. The light is safe.
- Scripted scares: the 7:42 clock, the radio turning on by itself, footsteps behind you, June knowing your name.
- Sound pass: room tone and a music cue for each ending. *(Footsteps are already done.)*

**Phase 5: Endings and replay (weeks 8 to 9)**
- A short cutscene for each ending (Nightfall should actually set the sun).
- New dialogue on later loops, with June's fourth-wall lines growing.
- An ending gallery on the title screen.

**Phase 6: Co-op and polish (weeks 9 to 11)**
- Test co-op with 2 to 4 players, and add a "a friend is talking to Mabel" indicator.
- Settings (volume, brightness), and phone and controller support.
- Performance check on phones.

**Phase 7: Launch (weeks 11 to 12)**
- Maturity & Compliance questionnaire (likely "Moderate").
- New sunset thumbnail, icon, trailer clip and description.
- Private test with friends, fixes, then publish.
- Optional light cosmetic monetization that never touches the story.

**After launch:** new chapters (the reservoir and the bus, the Lamp House basement, Theo's side) and seasonal events like a Founders' Night anniversary.

---

## Decisions
**Made**
- December 13, 2026: Hushfield stays as the **frozen 7:42 PM sunset**. The true ending is **Nightfall**.

- December 13, 2026: the Lamplighter unlocks after **June mentions the Elm Row lamps** (option b). Option (c) would have made the true ending impossible on a first playthrough.
- December 13, 2026: **only Mabel knows** about the crash. Everyone else honestly believes the fair bus is about to pull in, and every parent is "any minute now". Every conversation plants hints of the future, history, other people, leaks from "after", and echoes of literature (*Our Town*, Miss Havisham, *Godot*, Lethe, Charon, Orpheus, the Pied Piper, Omelas and more).
- December 13, 2026: **only outsiders can see June**, and she fades as the player loses memories.
- December 13, 2026: the cast grows from 6 to 17. In Nightfall, **Agnes** reads the names (it used to be Mabel). The game is set in October 1994, and the town is stuck at Oct 14, 1983, 7:42 PM.

- December 13, 2026: **the Dimmers can catch you and take a memory.** The newest journal clue you haven't acted on is violently blacked out, and when a conversation needs it you can only say "...I forgot." This can change endings (the new **Eight Names** ending) and makes June fade. Memories can be won back by re-finding the clue, through June, or from a co-op friend.
- December 13, 2026: the player will have a **journal** with one-line, lowercase direction hints.

- December 13, 2026: **June's fourth wall.** Everyone waits for you to introduce yourself, but June already knows your name. She climbs a ladder: risk ("you're trading down"), futility ("same rock, same hill"), then talking to *you* and not your character. She never mentions buttons or the game by name. Between loops the journal resets, leaving faint indentations: you learn it, then forget it all over again.

**Open**
1. **Playthrough length:** 30 to 45 minutes is suggested.

---

## Changelog

### December 16, 2026 (repo reorganized for narrative development)
- Story docs moved into `Documentation/Narrative/`: STORY_BIBLE became WORLD_BIBLE, STORY_FLOW became STORY_STRUCTURE, and DIALOGUE and JOURNAL moved as they were. All links updated.
- New stubs: CANON, CHARACTER_BIBLE, MYSTERY_STRUCTURE and NARRATIVE_ROADMAP.
- New `.claude/skills/hushfield-narrative-design/` skill (SKILL.md plus `references/`, `case-studies/` and `templates/`).

### December 14, 2026 (the town rebuilt in the blocky style)
- **Direction ("Robloxify"):** the town is built the way blocky showcase builds are. That means plain Parts placed by hand at slight off-angles, chunky silhouettes, matte Roblox materials and stepped shapes in place of smooth meshes. Blender meshes and AI textures are out.
- **Trees (178):** `BlockKit.tree`. Each one is a thin bent trunk of 2–3 tilted blocks, branches fanning out, and canopies of flat LeafyGrass slabs stacked at random yaw and tilt. Kinds:
  - Maple (layered, some turning orange);
  - Elm (tall umbrella);
  - Dead (grey, jagged);
  - Horizon (cheap, 4 parts);
  - Reeds (tilted blades).
- **Houses (14):** `HushBuilder.house`. Front-gable plank houses with:
  - stepped clapboard gables and chunky slate roof slabs with fascia and ridge;
  - a brick chimney and slightly crooked shutters;
  - a porch with posts, railing, a shed roof, steps, a chair, a plant and a porch lamp;
  - lit or dark rooms behind the front windows.
- **Main Street, both sides:**
  - South: Kessler's, Hardware & Feed, the Lamplight Diner, the Post Office, Pruitt's Barber and the Public Library.
  - North: The Hushfield Gazette, the County Sheriff, Corner Drug & Soda, Savings & Loan, Five & Dime, the Laundromat and Bait & Tackle.
- **Landmarks:** `BlockLandmarks`.
  - Church: plank nave with stained glass, pews and chandeliers; a belfry with a bell; a stepped spire turned 45° every other block.
  - Water tower: braced legs, catwalk, tank, rust streaks and a red beacon.
  - Grain elevator: four concrete silos, a rusty headhouse, a slanted conveyor and "HUSHFIELD CO-OP".
  - School: brick, with a columned portico, stepped pediment and bell cupola.
  - Depot: big bracketed eaves, a bay window, a platform with lamps and benches, and a clock stopped at 7:42.
  - WHSH 1170: an ON AIR light and a red and white lattice mast.
  - Lamp House: the keeper's house plus a stone tower with a glowing lantern room.
  - **Memorial and Bus Shelter are unchanged,** because they carry story prompts.
- **Rebuild scripts** (edit-time, in `ServerStorage.HushfieldMap`): `BuildMainStreet`, `BuildHouses`, `BuildLandmarks` (each takes an optional single key), and the kits `HushBuilder`, `BlockKit` and `BlockLandmarks`.
  - All replaced meshes are parked in `ServerStorage.OldMeshTown`, so it can be undone.
- The Lamplighter was nudged 3.5 studs back, out of the new cream house's back wall.
- **Playtest:** 60 fps and no new errors. The Town now has about 10.2k parts and 133 lights.
- **Still mesh:** vehicles, poles and wires, lamps, the park gazebo and swing frame, small props, the rail and the ground meshes. These are the next candidates.

### December 14, 2026 (lighting revamp, Roblox-native Main Street) — place v43
- **Lighting was suffocating.** That came from the fog and the colour grade, not from Lighting.Technology:
  - Atmosphere is thinner (Density 0.3, Haze 2.2) with a warmer sky. Exposure is 0.3 and Saturation 0.2.
  - `AreaMood` presets and `SunGlare` are matched to the new values. The old values are kept in `Lighting.BeforeLightRevamp`.
  - Lighting.Technology = **Future** still has to be set by hand; scripts cannot set it. It makes the point lights and the halos look better.
- **Sun shafts:** `SunShafts` (client) adds 34 beams that fan out from the sun. Some are strong and some weak, they breathe slowly, and they fade when you look away from the sun.
- **Character glow:** `CharacterGlow` puts a soft warm `Highlight` halo on the nearest NPCs and players. The coloured rim lights are off (`RIM_LIGHTS = false`); the green and violet were only a reference.
- **Town lights:** 124 lights tagged `HushWindowLight`, cast from the house windows, porches and signs.
- **Look direction: Roblox-native realism.** The Blender town reads as "a Unity game imported into Roblox", and AI re-texturing looked bad, so it was reverted. Buildings are now made from Parts with Roblox materials (Brick, WoodPlanks, Concrete, Glass, Fabric, DiamondPlate), the way the reference games do it:
  - real window openings with frames, sills, lintels and glass, with lit rooms behind them;
  - cornices with dentils, belt courses, pilasters, sign bands with SurfaceGui lettering, and striped awnings;
  - grime at the base, rain streaks under the sills, drainpipes and rooftop HVAC;
  - sidewalk slabs with joints and a curb.
- `ServerStorage.HushfieldMap.HushBuilder` is the kit (`storefront`, `diner`, `sidewalk`, `window`, `room`, `awning`, `sign`). `BuildMainStreet` rebuilds the first block: `require(game.ServerStorage.HushfieldMap.BuildMainStreet:Clone())()`.
- **Main Street south block rebuilt** (`Town.MainStreetSouth`):
  - Kessler's General Store, Hushfield Hardware & Feed, the Lamplight Diner, the Post Office and Pruitt's Barber.
  - The diner has a checker floor, counter, stools, booths and pendant lights, all visible from the street.
  - The 5 old mesh shells are parked in `ServerStorage.OldMeshTown`.
- **Next:** roll the kit out to the north side of Main Street, then the houses (clapboard WoodPlanks, porches, shingle roofs), then the landmarks.

### December 14, 2026 (character idles, swing)
- **Four more animations** from the pipeline:
  - `HushWring` (Mabel): hands knotted at the apron, a snap glance up the road.
  - `HushArmsCrossed` (Brandt, Ray): sizes you up, then looks away.
  - `HushFidget` (Theo): hands behind the back, heel-toe rocking, kicks the dirt.
  - `HushSwingSit` (June).
- **The park swing frame had no seats.** Added `Town.Park.SwingFrame.Swings`: two wooden seats on chains. June now sits on one and the other hangs empty.
- `NpcIdle` falls back to the model's name when its NpcId has no entry. `AnimIds` lists all 9 animations.
- **Studio tip:** the command bar caches `require` results. To rebuild an animation, call `require(AnimBuilder:Clone())`.

### December 14, 2026 (custom R6 animations from Blender)
- **New pipeline in `animation/`** (see `animation/README.md`). Animations are defined in Python, keyed onto the "Blender R6" rig, rendered to `animation/previews/`, and rebuilt in Studio as KeyframeSequences.
- **Five animations** in the reference reels' style (pose-to-pose, holds, head-led acting, relaxed walk): `HushWalk`, `HushIdle`, `HushWait` (watch check, "any minute now"), `HushShadeEyes` and `HushTalk`.
- **In the place:**
  - `ReplicatedStorage.Hushfield.Animations` holds the KeyframeSequences.
  - `AnimIds` holds the published ids.
  - `HushAnims` resolves an animation to its published id, or to a Studio-only temporary id.
  - `ServerStorage.Hushfield.AnimBuilder` rebuilds the KeyframeSequences from the pipeline.
- **`NpcIdle` rewritten:** each NPC gets a fitting idle.
  - Silas, Pearl, Wen, Hollis and Dot wait and check the watch. Ezra, Hank and Agnes shade their eyes. Everyone else breathes and glances.
  - NPCs switch to `HushTalk` while a player talks to them.
- **`DialogueServer`** now sets a `Talking` count on the NPC model, cleared on close, ending, respawn and leave.
- **New `StarterCharacterScripts.HushPlayerAnims`:** gives R6 players the walk and idle. The avatar type is currently **R15**, so this stays dormant until Avatar Settings is switched to R6.
- **Live:** all nine animations are published and `AnimIds` is filled in (ids in `animation/README.md`).

### December 14, 2026 (thick orange air, dust, sun glare)
- **Deep orange, thick air:** Atmosphere Density 0.5, Haze 3, Glare 4, Color (255,128,58), Decay (150,62,58). Sun color (255,118,46) and warm orange ambient. The town feels stuffed with sunset.
- **`AreaMood` is enabled again.** It had been disabled, so the earlier per-area presets never ran. Its presets are now orange variations: Town; Haze (Elm Row and the park, thicker); Reservoir (redder, biggest glare); Outskirts (a wall of orange dust).
- **New `SunDust` LocalScript:** a box of glowing dust motes (fine specks plus bigger soft motes) follows the camera, so sunlit dust hangs in the air everywhere.
  - The buildings are solid shells with no interiors, so the motes float in the streets and in front of the glowing windows.
- **New `SunGlare` LocalScript:** looking toward the sun raises bloom, sun rays and a warm exposure wash (its own `SunGlareGrade`).
  - A raycast cancels the glare when a building blocks the sun. Poles, wires, weeds, corn, lamps and the horizon don't block it.
- Bloom base is 0.9 with threshold 1.0. The reservoir water is darker red-brown.

### December 14, 2026 (sunset lighting pass)
- **Sun:** `ClockTime` 17.86, about 2° above the western horizon. It throws long golden shadows straight down Main Street. Brightness 2.4.
- **Sky:** added a `SunsetSky` (no moon, no stars, sun size 16), so the full moon is gone.
- **Atmosphere:** peach glow toward the sun (252,166,124) and dusk violet away from it (Decay 92,66,140), with Glare 3. The east side used to turn olive-green; it's fixed.
- **Post effects:** Bloom 0.9 / 36 / 1.05, SunRays 0.14, ColorCorrection with +0.14 contrast and saturation and a light rose tint, and a soft far blur (DepthOfField).
- **Reflections:**
  - `EnvironmentSpecularScale` and `EnvironmentDiffuseScale` set to 1.
  - Reflectance on the road (0.12), sidewalks, road lines and car paint (0.22).
  - The reservoir water is a mirror: Reflectance 1, small waves.
- **Lamps:** street lamps are warm amber (255,178,96) and their PointLights are warm.
- **`AreaMood` presets** are rewritten as sunset variations: Town clear gold, Elm Row and the park dreamier, Reservoir pinker with more glare, Outskirts dusty gold haze. The old cold blue night presets are gone.
- The previous values are saved as attributes on `Lighting.BeforeSunsetPass`.

### December 14, 2026 (R6 cast in Studio)
- Replaced the 5 posed R15 NPCs with **17 plain R6 rigs** (no clothing yet), placed where the story bible puts them:
  - Mabel and Kit at the diner, Deacon at WHSH, Brandt at the sheriff's office.
  - Hollis at the gazebo, June at the swings, Agnes at the school, Silas on the depot platform.
  - Wen at the bus yard, Pearl at the phone booth, Ray and Dot at Kessler's (the red-awning store).
  - Hank at the grain elevator, Ezra at the end of the dock.
  - The Lamplighter (about 53 studs tall, in his old spot) and Theo behind the Lamp House.
- Each rig has a placeholder skin tone and body colors (Theo's torso is red for his jacket), plus `NpcId` and `Role` attributes. Names over heads are off.
- The original 5 still talk (tag `StoryNPC`). The 11 new ones are tagged `TownNPC` and have no talk prompt until their dialogue is loaded.
- The Lamplighter's talk prompt sits on a `TalkAnchor` at his feet, so you can reach it.
- `NpcIdle` now plays the R6 idle on R6 rigs and covers `TownNPC` too.
- The old R15 versions (with poses, hair and clothes) are kept in `ServerStorage.Characters_R15_Backup`.

### December 13, 2026 (June and the loop)
- Every first meeting now has "I'm {name}." with a reply from each resident in their own voice. June never gives you the chance: "Huh. Hi, {name}."
- Rewrote June: a futility thread ("Sooner or later you'll figure it all out. Then you'll forget."), a five-rung fourth-wall ladder, and her notebook now holds your name with a tally mark for every loop.
- The journal resets each loop into faint pressed-in indentations, plus "...this feels familiar." Added Sisyphus to the literature echoes.

### December 13, 2026 (journal and Dimmers)
- New **JOURNAL.md**: the journal (about 30 entries in the player's own lowercase voice, each pointing to the next person or place), the Dimmer rules (a silent-lamp tell, no entering lamplight, they give up at the light), how memories are chosen, blacked out and won back, every "...I forgot." moment, and what happens at 1 to 4 memories lost.
- New ending: **Eight Names**, Nightfall when you've forgotten Nora's name.
- Renamed the `sawValeBox` flag to `sawNoraBox`.

### December 13, 2026 (story flow)
- New **STORY_FLOW.md**: three acts (The Evening, Any Minute Now, Not Yet), three clue threads that give every one of the 17 characters a job in the plot, updated ending requirements, the five ending scenes written out, 6 collectible sets and what changes on later loops.
- June's real name is **Nora Nasralla** (renamed from Nora Vale the same day). You piece it together from Toby's speech cards, Ezra's poetry ribbon and a moving box on Elm Row, and say it during Agnes's roll call.

### December 13, 2026 (story pass, Draft 3)
- Reworked the story so Mabel is the only one who knows. The rest of the town lives one minute before the future, and parents leave conversations because "my kid's home any minute."
- June is now only visible to outsiders, and fades as you lose memories.
- Added a *Themes and symbols* section to the bible: five hint threads and 14 literature and myth echoes. Every scene in DIALOGUE.md lists the hints it plants.
- Rewrote all dialogue to match: Brandt's report is now "tomorrow's paperwork", Wen polishes a "brand new" bus that you see as rusted, Kit slips about CDs, and so on.

### December 13, 2026 (story pass)
- Paused gameplay to flesh out the story, using the LihFolk vault's narrative notes (*Writing Dialogue for Roblox Players*, *Lore Delivery Without Walls of Text*, *Genre Playbook: Horror and Story*).
- New **STORY_BIBLE.md**: the core theme, an 1871–1994 timeline, the rules of the evening, 18 places, the nine children, 17 characters with voice cards, a relationship map, a glossary, open questions and retired canon.
- New **DIALOGUE.md**: rewrote every existing conversation in each character's voice, kept the game's flag names, and added first conversations and barks for 11 new characters.
- Decided the Lamplighter's unlock (option b).

### December 13, 2026 (Phase 1 fixes)
- **The Memorial works again.** The new map's `Town.Landmarks.Memorial` is tagged `StoryNPC` with `NpcId = "Memorial"`, prompt "Kneel" and a 12-stud range, so the endings can be reached.
- **The intro tape plays after BEGIN.** `TitleIntro` sends `"titleDone"` to `DialogueServer` when the title closes, and the tape starts 2.5 seconds later. After an ending's respawn it plays again without the title screen. The tape is now anchored to the new `BusShelter`.
- Gave `Memorial` and `BusShelter` a PrimaryPart.
- Tested in a playtest: the tape showed after BEGIN, and the Memorial prompt opened its "Not yet" line. No script errors.

### December 13, 2026 (later)
- Reviewed the live Studio place and rewrote this file to match it. The story is now the frozen sunset, the map was rebuilt, and the title screen, area moods, footsteps and living world were added in an earlier session.
- Logged known issues: the untagged Memorial, the disabled intro tape and the visible Lamplighter.
- Moved this file into the `hushfield` GitHub repo so it stays current.

### December 13, 2026
- Started the project: the story bible, the town layout, the dialogue system, story flags and saving, and the five ending stubs.
- Visual pass: the LihFolk sky, custom materials and lighting.
- Turned the NPCs into real humans with skins, hair, 2D clothes and shoes, and posed them. Gave Brandt a toothpick and Zippo instead of smoking (Roblox rules), plus a police cruiser.
- Background music, ambient sounds and motion.
- A unique themed dialogue box per character, with typewriter clicks.
- First thumbnail and game icon (night version).

---

## Where things are
- **Studio place:** the published "hushfield" place (place ID 122213075158445, universe 10787113728).
- **Server scripts:** `ServerScriptService.DialogueServer`, `NpcIdle`. **Story data:** `ServerStorage.Hushfield` (DialogueData, StoryState, Endings, NpcPoses).
- **Client scripts:** `StarterPlayer.StarterPlayerScripts` (DialogueClient, TitleIntro, AmbientClient, LivingWorld, AreaMood, Footsteps).
- **Map generator:** `ServerStorage.HushfieldMap`.
- **Story:** [WORLD_BIBLE.md](Documentation/Narrative/WORLD_BIBLE.md) (to be added).

## Update 2026-12-14 (place v60)

- **Abernathy interior (house B_House_Abernathy):** de-cluttered and re-scaled for the 5-stud R6 rig. Front door no longer blocks the hall, kitchen reachable, TV unit scaled to 0.55 and aligned with the coffee table and sofa (Panasonic logo shown), dining set replaced by counter stools, stair handrail rebuilt, Mikey's door moved to the stairwell wall, upper front window shifted off the door.
- **Part budget:** 1,497 -> 899 parts in the house. Invisible beads removed, the 449-part ceiling fan and its light kit replaced by a 25-part fan, the 134-part kitchen bowl light replaced by a 5-part one, and the floating wall switch deleted.
- **Animations:** published and wired up (see `animation/README.md`).
- The place file itself is not in this repo; removed parts are kept in ServerStorage (`Removed_INT001`, `Rollback_INT001`) inside the place.
