# Hushfield: Dialogue Scripts

Draft 3. Only Mabel knows; everyone else is about to have a future. Who these people are is in [STORY_BIBLE.md](STORY_BIBLE.md).

*Last updated: December 14, 2026 · coded into the game (see `studio_scripts/`); `caughtByDimmer` and the ring sound are still unwired*

## House rules
**From the LihFolk dialogue notes**
- **18 words or fewer per screen.** Sentences under 12 words.
- **At most 3 screens before the player acts.** First meetings stay under about 50 words.
- **People talk *to* you.** They react to what you said. No monologues and no lore dumps.
- **Every choice gets a different reply, and there's always a way out.** The likely choice goes first.
- **The player stays neutral.** The townsfolk carry the personality.

**Hushfield's own rules**
- **Nobody but Mabel knows.** Residents are sincere. They're not hiding the crash; they just don't know it happened.
- **Everyone leans toward the future.** Every resident mentions something about to happen. Parents often leave a conversation because their kid is "home any minute."
- **Every conversation plants at least two hints.** The kinds are: **F**uture, **H**istory, **P**eople, **L**eak (from "after"), and **E**cho (literature or myth). Each scene lists them under *Hints*, so they can be checked during the review.
- **Nobody says "night"** (except Hank, once, and it lands).

## How to read this
`[node]` is the node id for `DialogueData`. **→ sets:** lists the story flags. Flag names match the current game. New flags are marked *(new)*. *Italics* are narration.

---

## Introductions
Every first meeting has the choice **"I'm {name}."** It goes first, because introducing yourself is what a polite stranger does. Each resident answers in their own voice, and then the scene goes on as written. That's the one time each of them says your name.

**June is the exception.** You never get the chance. She says your name before you can.

| Who | After "I'm {name}." |
|---|---|
| Mabel | "{name}. Pretty. Sit down, {name}, before you fall over." *(loop 2+: "I know, hon. Sit.")* |
| Deacon | "On air I'd say, give it up for {name}! ...Sorry. Habit." |
| Brandt | "{name}. I'll remember that. Probably not. Long evening." |
| Kit | "{name}! Love it. I had a name like that once— ha, I mean a friend did." |
| Hollis | "{name}! Great name. Strong name. You'd win an election with that name!" |
| Agnes | "Thank you, {name}. Introducing oneself is good manners. Most people skip it." |
| Silas | "Noted." *He writes it in the log.* "Arrival, 7:42. {name}." |
| Wen | "Wen." *He nods. That's the whole introduction.* |
| Pearl | "Lovely to meet you, {name}. I'll put you through if anyone calls." |
| Ray and Dot | **Ray:** "{name}! Welcome!" **Dot:** "Writing that down. We like to know who's in the store." |
| Hank | "Uh huh. Still callin' you city." |
| Ezra | "{name}. Good fishin' name. Pull up a bucket." |
| Walt | "Rider's name?" *He checks a list only he can see.* "...Not on my list." |
| June | *(You don't get to. "Hi, {name}.")* |

---

# The core cast

## The tape (wake at the bus shelter)
`[wake]` *You wake on a bus shelter bench. The sun sits on the cornfields. It isn't moving.*
`[wake2]` *Your Walkman has a tape in it. The label's in your handwriting. You press play.*
`[wake3]` **The tape:** "It's me. You. October '94, I think. Theo's here. Find him."
`[wake4]` **The tape:** "Don't drink the decaf. And count the marks on the bench." → sets `introSeen`

**Second loop and later**
`[again]` *The bench again. More tally marks than you remember. Some look fresh.*
`[again2]` **The tape:** "Me again. Trust June. Don't trust the coffee. And don't look back."

*Hints:* L (1994 Walkman in a 1983 town) · E (*Rip Van Winkle*: waking with time out of joint; Orpheus: "don't look back") · P (June)

---

## Mabel Orrin: the Lamplight Diner. *The only one who knows.*
*Warm, everything's an offer, food instead of answers. To the town she means "soon." To you, now and then, she means "never."*

**First meeting**
`[start]` "Oh, look at you. Sit, hon, before you fall over." → sets `metMabel`
`[start2]` "You picked the corner booth. Everybody new does. Well— everybody."
- "I'm looking for my little brother." → `[askTheo]`
- "Why doesn't that clock have hands?" → `[askTime]`
- "I'm okay, thanks." → `[leave]`

`[askTheo]` "Red jacket? Kids come in off the late buses all the time. They always turn up."
`[askTheo2]` "Let's get you sorted first. Then we'll find him. Promise." → `[offer]`
`[askTime]` "Didn't need 'em. It's always the good minute in here." *She smiles at the clock.* → `[offer]`

`[offer]` "Here. Decaf. You look like you walked a long way."
- "Thanks." *(drink it)* → `[drink]` · sets `drankDecaf`, adds `memoriesLost +1`
- "I'm good, thanks." → `[refuse]` · sets `refusedDecaf`
- *[Pour it out.]* → `[pour]` · sets `refusedDecaf`, `defiedMabel`

`[drink]` "There we go. Better? ...Now, what was it you came in for, hon?"
- "I... don't remember." → `[drinkForget]`
- "My brother. Theo." → `[drinkHold]`

`[drinkForget]` "That's alright. Nothing here's in a hurry. Least of all you."
`[drinkHold]` "Theo. Good name. You hold on to that as long as you can."
`[refuse]` "Suit yourself. Pot's always on. It's been on a long while."
`[pour]` *The coffee spreads across the checkered tile. Mabel watches it for a long moment.*
`[pour2]` "...Same spot as last time. Kit, hon? Mop."

**Coming back**
`[usual]` *(after drinking)* "There's my regular. Corner booth's yours. Always has been."
`[again]` "Back again? Pie's fresh. Pie's always fresh."
- "Who's the pie under the glass for?" → `[pie]` *(new)*
- "Who sits at the big booth?" → `[booth]` · sets `askedBooth` *(new)*
- "What's in the shadows?" → `[dimmers]`
- "See you, Mabel." → `[leave]`

`[pie]` "My girl. She has pie first, before supper. Don't tell anyone I allow it."
`[booth]` "Fair kids. Nine of 'em. They'll be starving when they get in."
`[booth2]` *She straightens a napkin that's already straight.* "Any minute now."
`[dimmers]` "Nothing worth fussing about. Stay where the lamps are. Humor an old waitress."

**Confrontation** (after you take Brandt's report)
`[confront]` "...Where'd you get that?" → sets `mabelConfronted`
`[confront2]` "That's tomorrow, hon. Tomorrow doesn't come here. I made sure of that."
`[confront3]` "Four thousand evenings. Nobody's had to hear it. Not Pearl. Not Hollis. Not me."
- "Help me end it." → `[ally]` · sets `mabelAlly`
- "You're feeding my brother to the lamps." → `[hostile]` · sets `mabelHostile`

`[ally]` "If it gets dark, somebody has to call the roll. Agnes always did."
`[ally2]` "...Rosie's pie will finally go cold. I'd like to see that, I think."
`[hostile]` "Then find him before the lamps do. Kit, show them out. Gently."

**Barks:** "Coffee's on, hon." · *(to Pearl)* "Any minute now, Pearl." · "Kit, table four!" · "Mind the step. It's always wet." · *(after `mabelConfronted`)* "Rosie's booth..."

*Hints:* L (clock with no hands; "same spot as last time") · F ("any minute now", said by the only one who knows it's a lie) · P (Rosie, Kit, Pearl, Hollis, Agnes) · E (Miss Havisham: the stopped clock and the pie under glass; Lethe: the coffee that makes you forget)

---

## Deacon Pruitt: WHSH 1170 AM
*On air: smooth, folksy, "friend". Off air: jittery, starts sentences twice, jokes to cope.*

**First meeting**
`[start]` "—and that's your weather, golden as ever. ...Oh! Hi. You can't be in here." → sets `metDeacon`
`[start2]` "I mean, you *can*. The light's on, though. That means we're live."
- "Who are you talking to?" → `[who]`
- "What's that humming in the static?" → `[hum]` · sets `heardHum`
- "Sorry. I'll go." → `[leave]`

`[who]` "All of Hushfield, friend. Every kitchen radio. Big evening, Founders' Night."
`[who2]` "Kids are due back any minute. My niece calls in her song request. Every time."
`[hum]` "You hear that too?" *He turns it down.* "Old timers say it's the church bell. Under the lake."
`[hum2]` "Don't, uh. Don't mention it on air. Folks are in a party mood."

**Coming back**
`[letters]` "It's letters hour. I'm not great at letters hour. My hands do a thing."
`[letters2]` "Hold the mic for me? Just for this bit."
`[letters3]` *He gives you two pages. One is neatly typed. One is in a handwriting that leans like it's falling.*
- "Read the typed one." → `[script]` · sets `readScript`
- "Read the other one. On air." → `[truth]` · sets `broadcastTruth`
- "Why are there two?" *(only if June told you)* → `[whyTwo]` · sets `askedWhyTwo`

`[whyTwo]` "A listener sends 'em. No return address. Weird stuff. I clean it up before I read it."
`[whyTwo2]` "Folks want music on Founders' Night. Not... that." → back to `[letters3]`

`[script]` **WHSH 1170:** "A listener writes: lovely evening, Hushfield. Keep the porch lights on for the fair kids."
`[scriptAfter]` "Perfect. Thank you. Calm's the kindest thing a radio can do."

`[truth]` **WHSH 1170:** "THE LAMPS ARE LOW. BRING ME THE NEW ONE. THE SMALL ONE WHO DRAWS ON WALLS."
`[truth2]` *All along Main Street, porch lights snap on. People step outside. They look toward the water.*
`[truth3]` "That's a crank, folks. Just a crank. Stay tuned." *Off mic:* "...It signed it with Ellie's song."

`[after]` "Phones won't stop. Nobody talks. They just breathe. Then a bell. Way down."

**Leaving** *(his exit line)*: "Break's over. Ellie'll be calling in any minute. Same song. Always."

**Barks:** "And now one for a caller." · "Stay tuned, friend." · "Dead air is bad air." · "Some new song Kit asked for. Never heard of it."

*Hints:* F (Ellie's call, "the kids are due back") · H (the 1958 church bell under the lake) · P (Ellie, Kit) · L (letters from the Listener) · E (*Our Town*: the narrator voice of the town)

---

## Officer Lyle Brandt: the cruiser outside the sheriff's office
*Tired, short sentences, gallows humor. Toothpick when he's dodging. "Kid."*

**First meeting**
`[start]` "Evening. You lost, kid? You've got the lost look." → sets `metBrandt`
- "I'm looking for my brother." → `[posters]`
- "Why are your headlights on?" → `[lights]`
- "Just passing through." → `[passing]` *(new)*

`[posters]` "Little guy? I'll keep an eye out. Busy evening, though. Founders' Night."
`[posters2]` "Got a checkpoint on Route 9 till the fair bus is home. Mayor's orders."
`[lights]` "So folks know somebody's watching. Shift ends when the bus comes through."
`[passing]` "Through to where? Route 9 just bends back around. Try it sometime."

**Coming back**
`[again]` "Talked to Mabel yet? Do. Everybody talks to Mabel first."

`[route]` *(after meeting Mabel)* "Mabel's been giving me a look all evening. Like she's sorry for something."
- "What's in your glovebox?" → `[glove]` *(replaces "What happened on Route 9?")*
- "Never mind." → `[leave]`

`[glove]` *The toothpick stops.* "Paperwork. My handwriting. Dated tomorrow."
`[glove2]` "Fifteenth of October. I don't do tomorrow's paperwork today. That's a rule."
`[glove3]` "Haven't read it. Not gonna. You want it? Take it. Or we burn it."
- "Let me take it." → `[take]` · sets `hasRouteReport`
- "Let's burn it." → `[burn]` · sets `burnedReport`, `brandtLoyal`
- "Leave it." → `[leave]`

`[take]` *He hands it over without looking at it.* "Don't read it near me. Bad luck."
`[burn]` *The paper curls on the hood of the cruiser. Brandt watches until it's ash.*
`[burn2]` "Huh. Lighter, somehow. Thanks, kid. I owe you."
`[gave]` "You read it yet? ...Don't tell me. I'll find out tomorrow. Like everybody."
`[loyal]` "Need something? I'm right here. Always right here. Funny, that."

**Leaving:** "Bus'll be through any minute. Then I'm off. Wife's keeping supper warm."

**Barks:** *(Zippo flick, snap)* · "Evening." · "Stay in the light, kid." · "Bus'll be through soon."

*Hints:* L (the report dated Oct 15) · F ("shift ends when the bus comes through") · P (Mabel, the mayor, his wife) · H (the Route 9 checkpoint, rerouting onto Stillmere Road) · E (the guard who sent the riders down the wrong road)

---

## June: the swings in Pinecrest Park. *Only outsiders can see her. She already knows your name.*
*Sharp, dry, sideways. Deflects with jokes. Poems in lowercase with dashes. She's the voice of the loop: tired, fond and honest that this might be pointless.*

**First meeting** *(you never get to introduce yourself to June. She says it first.)*
`[start]` "...You're looking at me." *She lowers the notebook.* "Huh. Hi, {name}." → sets `metJune`
- "How do you know my name?" → `[how]` *(new)*
- "Have you seen my brother?" → `[theo]` · sets `heardTheoSwings`
- "What are you writing?" → `[notebook]`

`[how]` "You were about to tell me. You tell everybody. Very polite."
`[how2]` "I just skipped the part where you say it. Saves us both time." → `[unseen]`
`[unseen]` "Also, nobody else can see me. New girl. I wave, they look past me."
`[unseen2]` "Mr. Pike walked through my shadow once. Said 'chilly evening.'" → `[notebook]`
`[theo]` "Red jacket? Drew a bus on the slide. He saw me too. So that's two of you."
`[theo2]` "You'll find him. You usually do. That's not the hard part." → `[notebook]`
`[notebook]` "Poems. Bad ones. You can read one if you ask nice."
- "Can I read one? Please?" → `[poem]` · sets `juneTrust`
- *[Wait for her to look away. Read it.]* → `[snoop]` · sets `readJunesNotebook`
- "Maybe later." → `[leave]`

`[poem]` **June's notebook:** "the bus is late — the town is kind — / it keeps a seat — for me — / behind —"
`[poem2]` "Don't tell Mabel I write about the bus. She's the only one who flinches."
`[snoop]` **June's notebook:** *Your name, over and over, down the page. Each one has a tally mark next to it.*
`[snoop2]` "...You read that without asking. Wow." *She closes it.* "I count you. Somebody should."

**Coming back**
`[again]` "Still seeing me? Good. Checking."
- "Can I read another one?" → `[poem]` · sets `juneTrust`
- "Just checking on you." → `[checking]`
- "Is any of this worth it?" → `[worth]` *(new)*
`[checking]` "Nobody checks on me. That's... new. Don't make it weird."
`[worth]` "Honestly? You trade memories for clues. Then the town takes the clues back."
`[worth2]` "Sooner or later you'll figure it all out. Then you'll forget. Then figure it out again."

`[trusted]` *(after a poem)* "Okay. Real talk. Deacon gets letters he doesn't read out. The real ones."
`[trusted2]` "Make him read one straight. Then watch everyone's faces." → sets `juneToldLetters`
`[trusted3]` "And Elm Row's lamps... when they flicker I almost remember my name."
`[trustedLater]` "Still here? Good. The swings squeak less when you're around."

`[fading]` *(after you drink the decaf, or memoriesLost goes up)* "Hey. You're looking past me. Like they do." *She waves.* "...Over here."
`[notYetName]` *(if you try to say her name before Act 3)* "Don't. Not yet. If you're wrong, I don't think I get another one."

`[knows]` *(after you snooped)* "I know you read it, {name}. You'll do it again next time. You always do."
- "Next time?" → `[knows2]` · adds `juneAware +1`
- "I'm sorry." → `[knowsSorry]` · adds `juneAware +1`
`[knows2]` "You leave. You come back. Everything resets except me. I'm keeping count."
`[knowsSorry]` "Don't be. Just remember me after you close this. Someone has to."

### June's fourth-wall ladder
She never mentions buttons, servers or the game by name. She talks about *you*: the person who keeps coming back. Each rung unlocks once and plays as her opening line the next time you talk to her.

| Rung | When | Line |
|---|---|---|
| **0. She knows your name** | First meeting | "Huh. Hi, {name}." |
| **1. Risk** | After your first Dimmer catch | "Was that worth it? A clue for a memory. You're trading down." |
| **1. Risk** | After `brokeLamps` | "Every lamp you break, the dark gets bigger. You know what lives in the dark." |
| **1. Risk** | After `broadcastTruth` | "Everyone's outside now, looking at the water. You did that. Brave. Or dumb." |
| **2. Futility** | Loop 2, first talk | "You learned all of this last time. Then you forgot it. Then you came back." |
| **2. Futility** | Loop 2, after a clue | "You knew that already. You're getting faster. That's sort of sad." |
| **2. Futility** | Loop 3 | "Same rock, same hill. You push it up, the town rolls it down." |
| **3. You, not them** | `juneAware ≥ 1` | "Your character forgets every time. You don't, do you? That's cheating. Kind of." |
| **3. You, not them** | `juneAware ≥ 1`, Loop 3 | "I don't think you come back for Theo anymore. I think you can't stop." |
| **3. You, not them** | After any ending | Short and specific: Stay Awhile → "You drank it. I watched you stop seeing me." · Long Shift → "Tall looks bad on you." · Quiet Hours → "That was nice. That was the worst part." |
| **4. Static** | The secret ending | She speaks straight to the player. *(See STORY_FLOW, the Static scene.)* |

**In co-op,** June only ever says the name of the player she's talking to, and her ladder follows that player's own loops.

**Barks:** "Squeak, squeak." · "You can still see me, right?" · "Don't look at the other swing." · *(when a resident walks past)* "See? Nothing." · *(loop 2+)* "Hi again, {name}."

*Hints:* P (Mr. Pike, Deacon, Mabel; Theo saw her) · L (she knows your name; the tally marks next to it) · F ("sooner or later you'll figure it out") · E (the Pied Piper's child left behind; Emily Dickinson; Eurydice; Sisyphus: "same rock, same hill")

---

## The Lamplighter (Walt Embry): by the Lamp House
*Slow, heavy, plain. Bus-driver words. Not cryptic: lost. He thinks he's still on the route.*

**First meeting** *(unlocked after June's Elm Row line)*
`[start]` *The pole creaks. Far up in the glare, something breathes out. Water drips onto the lamp.* → sets `metLamplighter`
`[start2]` "Running late. My riders are running late."
- "Who are you?" → `[who]`
- *[Back away slowly.]* → `[leave]`

`[who]` "Walt. I drive the fair run. Half past one out, home by supper."
`[who2]` "Lamps help the bus find its way. Got to get 'em home before dark."

**Coming back**
`[walk]` "Bus comes home down Elm Row. Lamps need tending. Walk with me. Mind the step."
- *[Follow him.]* → `[follow]` · sets `followedLamplighter`
- *[Let him go. Then break the Elm Row lamps.]* → `[smash]` · sets `brokeLamps`

`[follow]` "Boy at my house. Draws buses on my walls. I let him."
`[follow2]` "Says you're coming. Says you always come. I told him soon." → sets `foundTheoTrail`
`[smash]` *The glass breaks like thin ice. One by one, Elm Row goes dark. The sun slips. High above you, something cries out.*
`[angry]` "It's getting dark. It's getting dark. My riders can't see the road."
`[after]` "Your boy drew me a bus. Drew all the windows. Nine faces. And one more."

*Hints:* L (always wet) · F ("home by supper", "before dark") · H (the 1:30 fair run) · P (Theo, the riders) · E (Charon: the driver who carries riders over water; the Pied Piper leading by light)

---

## Stillmere Memorial: the finale
`[notYet]` *Nine candles. Nine names on the stone, too worn to read. Nobody in town ever looks at it. Not yet.*
`[finale]` *The water is very still. Nine candles. Under the surface, a bell rings once, slowly.*
- "Let the sun go down." → **Nightfall**
- "Take the Lamplighter's coat." → **The Long Shift**
- "Sit down. Rest awhile." → **Stay Awhile**
- "Sit with Theo. Just wait." → **Quiet Hours**
- "Not yet." → `[leave]`

`[static]` **June:** "Hi, {name}. Don't look at the water. Look at me. I'm not in the town anymore."
`[static2]` **June:** "You can stop coming back for me. Close it. Please."
- "Okay." → **Static**
- "No." → **Static**

*Hints:* L (a memorial that shouldn't exist yet) · H (the drowned bell) · E (Orpheus and Eurydice) · "Not yet" echoes Mabel's words at the water

---

# The new townsfolk

## Kit Moreno: waitress, Lamplight Diner. *An outsider from the future.*
*Bright, over-sharing, "y'know?". Her stories trail off where the memories should be.*

`[start]` "Hiii! Welcome to the Lamplight! I'm Kit. Booth? You're a booth person." → sets `metKit`
- "Where are you from?" → `[from]`
- "Have you seen a kid in a red jacket?" → `[theo]` · sets `heardNapkin`
- "Just looking around." → `[leave]`

`[from]` "Oh, city. Drove in off Route 9. Had my CD player going and—"
`[from2]` *She stops.* "Mabel says nobody's heard of CDs. Weird, right? I could swear..."
`[from3]` "Anyway! Shift ends at eight. Eighteen minutes, y'know?"
`[theo]` "Red jacket! Yes! Drew a bus on a napkin. Mabel took it. She takes all the drawings."
`[again]` "You keep looking at my apron. Just a ticket stub. Can't read the town on it."

**Leaving:** "Table four's waving. Eighteen minutes, then I'm free! ...Where do I go after, again?"

**Barks:** "Refill?" · "Love your outfit. Very... future?" · "Mabel says don't go out back." · "Wait, have we met?"

*Hints:* L (CD player, "future" outfit: she's from after) · F ("shift ends at eight") · P (Mabel takes Theo's drawings) · E (the Lotus-Eaters: she ate, forgot, and stayed)

---

## Mayor Hollis Reed: the gazebo
*Campaign smile. Slogans. Uses your name too soon. "Community."*

`[start]` "Welcome, welcome! Hollis Reed. Mayor. You picked the right evening to visit!" → sets `metHollis`
- "What's happening tonight?" → `[party]`
- "My brother is missing." → `[missing]`
- "Just looking around." → `[leave]`

`[party]` "Founders' Night! The minute the fair bus gets in, my boy Toby gives the welcome."
`[party2]` "Wrote it himself. Won't let me read it. Gets that from his mother."
`[missing]` "Hushfield looks after its own. Ask our deputy. Good man. Follows orders."
`[scissors]` *(talk again)* "Like my scissors? Ribbon-cutting next spring. Route 9 bypass. Progress!"
`[scissors2]` "Our Town, Our Future. I said that in '71. Still true."

**Leaving:** "Excuse me. Toby'll be here any second, and I've lost his index cards."

**Barks:** "Big evening!" · "Smile, it's Hushfield!" · *(rehearsing)* "Friends, neighbors, fair kids..." · "Where are those index cards?"

*Hints:* F (Toby's speech; the 1985 bypass, which will kill the town) · H (the 1971 centennial) · P (Toby, the deputy, his wife) · E (*Our Town*'s slogan; *The Lottery*: civic smiles)

---

## Agnes Whitlow: Hushfield School
*Precise, stern, dry wit. Complete sentences. Corrects your grammar. Never lies.*

`[start]` "Young person. You're standing on my step. In or out." → sets `metAgnes`
- "Can I come in?" → `[may]`
- "What's all the decoration for?" → `[party]`
- "Sorry, wrong door." → `[leave]`

`[may]` "*May* I come in. Yes, you may. Wipe your feet."
`[party]` "My class is at the county fair. I take attendance the moment they're back."
`[party2]` "Nine desks. Eight names." *She taps the sheet.* "The new girl. I'll learn hers Monday."
- "Who are they?" → `[names]` · sets `agnesNames` *(new)*
- "What's the poster?" → `[comet]`
- "I'll let you work." → `[leave]`

`[names]` "Toby. Owen. Mikey. Danny. Sam. Ellie. Rosie. Lucy." *She stops at the blank line.*
`[names2]` "I've never once forgotten a student's name. I'd hate to start now."
`[comet]` "Halley's Comet. Back in 1986. I saw it in 1910, as a girl. I intend to see it again."

**Leaving:** "Excuse me. Attendance is at eight o'clock sharp. I am never late."

**Barks:** "Walk, don't run." · "Posture." · "That's 'whom', young person." · "Nine desks."

*Hints:* F (attendance at eight; Halley's Comet in '86) · H (Halley's last visit in 1910) · P (all eight names; the blank ninth) · L (the blank line is June) · E (Dickinson: "the School, where Children strove / At Recess")

---

## Silas Crane: the depot
*Fussy, exact. Times and platforms. Checks his watch mid-sentence. Never says "late".*

`[start]` "Platform's that way. The 7:43 is due in—" *He checks his watch.* "One minute." → sets `metSilas`
- "What's the 7:43?" → `[bus]`
- "Can I see your log?" → `[log]` *(after talking to Brandt)*
- "Thanks." → `[leave]`

`[bus]` "Fair bus. Stops here first. My grandson Owen logs it in himself. Insists."
`[bus2]` "They say they'll close this line by '85. They've said that since '58."
`[log]` "My log is *accurate*." *He turns it toward you anyway.*
`[log2]` "'7:20 – rerouted, Stillmere Rd.' ...That's my hand. I didn't write that." → sets `sawSilasLog` *(new)*
`[log3]` "The deputy didn't consult me. Nobody consults me."

**Leaving:** "One minute out. If you'll excuse me, I like to be on the platform."

**Barks:** "On time." · "One minute out." · "Mind the yellow line." · "Owen'll want the pencil."

*Hints:* F (one minute out, forever) · H (rail lines closing in the '80s; 1958) · L (the log entry he didn't write) · P (Owen, Brandt) · E (*Waiting for Godot*)

---

## Wen Hart: Hart's Garage
*Quiet, practical. Parts, not feelings. Wipes his hands. Never looks at the bus while he talks about it.*

`[start]` "Careful. Floor's slick." *He doesn't look up from the bench.* → sets `metWen`
- "Is that a school bus?" → `[bus]`
- "What are you working on?" → `[work]`
- "I'll let you work." → `[leave]`

`[bus]` "The spare. Brand new. Not a scratch on her." *To you, it's rusted through. Reeds hang from the wheel wells.*
`[work]` "Main bus pulls left on the bend. Told Walt twice. He'll bring her in Monday."
`[work2]` "Sam's helping me fix it. Saturday. She's gonna drive one someday. Watch." → sets `wenSteering` *(new)*

**Leaving:** "Gotta lock up. Sam'll be home soon, starving. Fair food's no food."

**Barks:** "Hand me that wrench." · "Pulls left." · "Monday." · "Sam's gonna love this."

*Hints:* F (Monday, Saturday, "someday") · L (the rusted bus he sees as new) · P (Walt, Sam) · H (the bend on Stillmere Road)

---

## Pearl Abernathy: the phone booth
*Sweet, patient operator voice, brittle underneath. Keeps one eye on the booth.*

`[start]` "Hold, please— oh! Sorry, dear. Thirty years on a switchboard. Habit." → sets `metPearl`
- "Are you waiting for a call?" → `[who]`
- "Can I use the phone?" → `[phone]`
- "Hope it comes." → `[leave]`

`[who]` "My Mikey. He promised to call from the fair before the bus left."
`[who2]` "He's a good boy. A little forgetful. He'll call."
`[phone]` "Oh, it doesn't call out, dear. Only rings in. They're putting in touch-tone next spring."
`[ring]` *(the booth rings near you)* "...It's for you, dear. Long distance. A little boy." → sets `answeredBooth` *(new)*
`[ring2]` **Theo (on the line):** "Hey! It's me! The tall man's house has SO many lamps—" *Click.*
`[ring3]` **Pearl:** "...Not Mikey, then. That's alright. He'll call."

**Leaving:** "I'd better stay by it, dear. He'll call any second."

**Barks:** "Hold, please." · "Any second now." · "Putting you through." · "That ring wasn't for me."

*Hints:* F (Mikey's call; touch-tone phones next spring) · H (thirty years on a switchboard) · P (Mikey; Theo on the line) · L (the booth only rings for outsiders)

---

## Ray and Dot Kessler: Kessler's General Store
*Ray: loud, punny, "no harm done". Dot: clipped, counts out loud, the honest one. One scene, two voices.*

`[start]` **Ray:** "Welcome to Kessler's! If we don't have it, you don't need it!" → sets `metKesslers`
`[start2]` **Dot:** "Fourteen, fifteen... We close at eight. Founders' Night."
- "Have you seen a kid?" → `[kid]`
- "Big party tonight?" → `[party]`
- "Just browsing." → `[leave]`

`[kid]` **Dot:** "Boy in red took crayons off the rack. I let him." **Ray:** "We're a generous store!"
`[party]` **Ray:** "Biggest of the year! Then next year, the new mall out by the interstate!"
`[party2]` **Dot:** "The mall will close us, Raymond." **Ray:** "No harm done!"
`[till]` *(talk again)* **Dot:** "The till's two dollars short. Danny took it for bus fare." → sets `dotTill` *(new)*
`[till2]` **Ray:** "Boy's ten, Dot." **Dot:** "He'll own up at supper. Any minute now."

**Leaving:** **Dot:** "Excuse us. Danny's home soon, and he and I are discussing two dollars."

**Barks:** **Ray:** "Bargains!" · **Dot:** "Don't touch that." · **Ray:** "No harm done!" · **Dot:** "Sixteen. Seventeen."

*Hints:* F (supper; the mall coming) · H (1980s malls emptying small-town main streets) · P (Danny) · E (Charon's fare: Danny's $2 is the coin for the crossing)

---

## Hank Dobbs: the grain elevator and cornfield
*Gruff, slow, all farm talk. Calls you "city".*

`[start]` "Help you, city? You're standin' in my good dirt." → sets `metHank`
- "Is the corn ready?" → `[corn]`
- "Big building." → `[elevator]`
- "Sorry." → `[leave]`

`[corn]` "Ready as it gets. Harvest at sunup. Granddaughter's drivin' the tractor."
`[corn2]` "Gold now. Won't stay gold. Gotta get it in before it turns."
`[elevator]` "Elevator held my daddy's grain in '31. Dust years. We waited out worse."
`[rows]` *(talk again)* "Lucy named the rows. That one's 'Mister Tall.' After the bus driver." → sets `hankRows` *(new)*
`[rows2]` "Bank wants the loan come spring. Harvest'll cover it. Always does."

**Leaving:** "Gotta check the tractor. Lucy'll be home any minute wantin' to see it."

**Barks:** "Dry evenin'." · "Stay outta the rows, city." · "Sunup." · *(once, quietly)* "Gettin' on toward night."

*Hints:* F (sunup harvest; the spring loan) · H (the 1931 dust years; the 1980s farm crisis) · P (Lucy, Walt as "Mister Tall") · E (Frost's *Nothing Gold Can Stay*) · L (the only person who says "night")

---

## Ezra Pike: the boat dock
*Gentle, rambling, old-timer drawl. The kindest man in town. He saw it, and forgot.*

`[start]` "Pull up a bucket, friend. Fish ain't bitin'. Somethin' else keeps tuggin'." → sets `metEzra`
- "What are you catching?" → `[catch]`
- "What's the green lantern for?" → `[lantern]`
- "I'll leave you to it." → `[leave]`

`[catch]` "Lunchbox, mostly. Little shoe once. Comes up dry as Sunday. Ain't that somethin'."
`[catch2]` "Kids droppin' things off the bridge again. Here, keep this one." *A fair ribbon: "1st Prize · Poetry · N. Nasralla."* → sets `hasRibbon` *(new)*
`[lantern]` "Wave the fair bus home every year. Hold the light up so they see it 'cross the water."
`[lantern2]` "I fished here when it was a valley, y'know. Church is right under us."

`[late]` *(late game, new)* "Strangest thing. Some evenings I'm runnin' up that hill and I don't know why."

**Leaving:** "Here she comes round the bend— no. Not yet. Any minute, though."

**Barks:** "Bitin' tonight— this evenin'. Pardon." · "Water's real still." · "Don't lean over, friend." · "Got another one."

*Hints:* F (waving the bus home) · H (Stillmere was a valley; the 1958 flooding) · L (the dry things; running up the hill) · P (the fair kids) · E (Gatsby's green light across the water)

---

## Theo (heard on tapes and the phone; met at the end)
*Fast, run-on, excited, not scared enough.*

`[tape1]` "Okay so this town is SO cool, the sun's stuck, I'm drawing it before it moves."
`[tape2]` "The tall man's nice, he's always wet though, he let me draw on his walls."
`[tape3]` "There's a girl on the swings nobody talks to so I talked to her. She's funny."
`[end]` "You came! You always come. I finished the town. Look, I drew you in it. And her."

*Hints:* P (the tall man; June) · L (he always comes back) · E (Omelas: the child who pays for the town's good evening)

---

## Exit lines (one per parent)
"Home soon" is said by every resident who's waiting for one of the nine. Rotate these as the closing line when the player picks the exit choice.

| Who | Line |
|---|---|
| Hollis | "Toby'll be here any second. Where are those index cards?" |
| Silas | "One minute out. I like to be on the platform." |
| Pearl | "I'd better stay by it, dear. He'll call any second." |
| Ray & Dot | "Danny's home soon. He and I are discussing two dollars." |
| Wen | "Sam'll be home soon, starving." |
| Deacon | "Ellie'll call in any minute. Same song. Always." |
| Hank | "Lucy'll be home any minute wantin' to see the tractor." |
| Ezra | "Here she comes round the bend— not yet. Any minute." |
| Agnes | "Attendance is at eight o'clock sharp. I am never late." |
| Brandt | "Bus'll be through any minute. Then I'm off." |
| Mabel *(never leaves)* | "Go on, hon. I'll be right here. I'm always right here." |

## Barks: shared rules
- Each character has 4 or more barks, shown in a bubble near the NPC to nearby players only.
- 20 to 40 seconds between barks per NPC. Never repeat the last one.
- Barks react to story state. After `broadcastTruth`, residents glance at the water mid-line. After `brokeLamps`, someone says "Getting a little dim, isn't it?" and laughs it off. After `mabelConfronted`, Mabel's barks drop the "any minute now."
