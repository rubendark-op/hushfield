# Hushfield: Dialogue Scripts

Draft 2 of the voice pass. Who these people are is in [STORY_BIBLE.md](STORY_BIBLE.md).

*Last updated: December 13, 2026 · not in the game yet (gameplay is paused for the story pass)*

## House rules (from the LihFolk dialogue notes)
- **18 words or fewer per screen.** Sentences under 12 words.
- **At most 3 screens before the player acts.** First meetings stay under about 50 words.
- **People talk *to* you.** They react to what you said. They don't monologue or recite lore.
- **Every choice gets a different reply, and there's always a way out.** The likely choice goes first.
- **The player stays neutral.** Choices are plain and short. The townsfolk carry the personality.
- **Use the player's name only at the big moments.** At most once per character.
- **Nobody says "night".** It's always "the evening" or "this evening".

## How to read this
`[node]` is the node id for `DialogueData`. **→ sets:** lists the story flags a line or choice sets. Flag names match the current game, so the scripts drop straight in. New flags are marked *(new)*. *Italics* are narration (`speaker = ""`).

---

# The core cast

## The tape (wake at the bus shelter)

`[wake]` *You wake up on a bus shelter bench. The sun is sitting on the cornfields.*
`[wake2]` *It isn't moving. Your watch says 7:42. So does the clock on the depot.*
`[wake3]` *There's a cassette in your pocket. The label's in your handwriting.*
`[wake4]` **The tape:** "It's me. You. Theo's here somewhere. Find him. And don't drink the decaf." → sets `introSeen`

**Second loop and later**
`[again]` *The bench again. 7:42 again. There are more tally marks scratched into the wood than you remember.*
`[again2]` **The tape:** "Okay. It's me again. Trust June. Don't trust the coffee. And count the marks."

---

## Mabel Orrin: the Lamplight Diner
*Warm. Everything's an offer. Food instead of answers.*

**First meeting**
`[start]` "Oh, look at you. Sit, hon, before you fall down." → sets `metMabel`
`[start2]` "First cup's on the house. Second one too, honestly."
- "I'm looking for my little brother." → `[askTheo]`
- "Why does every clock say 7:42?" → `[askTime]`
- "I'm okay, thanks." → `[leave]`

`[askTheo]` "Little guy, red jacket? Kids wander in off the late bus all the time."
`[askTheo2]` "They always turn up. Usually hungry. Let's get you sorted first." → `[offer]`

`[askTime]` "That old thing? Been stuck since before Kit started. Nobody's in a hurry here." → `[offer]`

`[offer]` "Here. Decaf. You've got that look like you haven't slept in a week."
- "Thanks." *(drink it)* → `[drink]` · sets `drankDecaf`, adds `memoriesLost +1`
- "I'm good, thanks." → `[refuse]` · sets `refusedDecaf`
- *[Pour it out.]* → `[pour]` · sets `refusedDecaf`, `defiedMabel`

`[drink]` "There we go. Better, right? ...Now, what were you looking for, hon?"
- "I... don't remember." → `[drinkForget]`
- "My brother. Theo." → `[drinkHold]`

`[drinkForget]` "That's alright. It'll come back. Or it won't, and you'll be fine."
`[drinkHold]` "Theo. That's a good name. You hang onto that, okay?"
`[refuse]` "Suit yourself. Pot's always on. You'll want it eventually."
`[pour]` *The coffee spreads across the checkered tile. Mabel watches it for a long moment.*
`[pour2]` "...You did that last time, too. Same spot. Kit, hon, grab a mop?"

**Coming back**
`[usual]` *(after drinking)* "There's my regular. Your booth's open. It's always open."
`[again]` "Back again? Sit down. Pie's fresh. It's always fresh."
- "What's in the shadows?" → `[dimmers]`
- "Who sits at the big empty booth?" → `[booth]` *(new)*
- "See you, Mabel." → `[leave]`

`[dimmers]` "Nothing worth worrying about. Just stay where the lamps are, hon. Humor me."
`[booth]` "Nobody, hon. It's reserved." *She straightens a napkin that's already straight.* → sets `askedBooth` *(new)*

**The confrontation** (after Brandt gives you the report)
`[confront]` "...Where'd you get that?" → sets `mabelConfronted`
`[confront2]` "Lyle. Of course. That man can't throw away a receipt."
`[confront3]` "Four thousand evenings I've poured coffee in this room. Rosie's seat's still warm."
- "Help me end it." → `[ally]` · sets `mabelAlly`
- "You're feeding my brother to the lamps." → `[hostile]` · sets `mabelHostile`

`[ally]` "If the sun goes down, somebody has to say their names. ...Agnes should. She knew them best."
`[hostile]` "Then you'd better find him before the lamps do. Kit, show them out."

**Barks** (as you pass): "Coffee's on, hon." · "Mind the step, it's wet." · "Kit, table four!" · "You look peaky. Eat something."

---

## Deacon Pruitt: WHSH 1170 AM
*On air: smooth and folksy. Off air: jittery, starts sentences twice, jokes to cope.*

**First meeting**
`[start]` "—and that's the weather, same as always. ...Oh! Oh. Hi. You can't be in here." → sets `metDeacon`
`[start2]` "I mean, you *can*. It's just— the light's on. That means live."
- "Who are you talking to?" → `[who]`
- "What's that humming in the static?" → `[hum]` · sets `heardHum`
- "Sorry. I'll go." → `[leave]`

`[who]` "Hushfield, friend. Every radio in town. Whole town listens to me. ...Some of it listens back."
`[hum]` "You— you hear that too?" *He turns the volume down.* "Let's keep that between us. Please."

**Coming back**
`[letters]` "Okay. It's letters hour. I'm, uh. I'm not great at letters hour."
`[letters2]` "Could you hold the mic? My hands do a thing."
`[letters3]` *He gives you two pages. One is neatly typed. The other is in a handwriting that leans like it's falling.*
- "Read the typed one." → `[script]` · sets `readScript`
- "Read the other one. On air." → `[truth]` · sets `broadcastTruth`
- "Why are there two?" *(only if June told you)* → `[whyTwo]` · sets `askedWhyTwo`

`[whyTwo]` "June told you. Course she did. ...I clean them up. The real ones would scare folks."
`[whyTwo2]` "And scared people run. And there's nowhere to run here, friend." → back to `[letters3]`

`[script]` **WHSH 1170:** "A listener writes: lovely evening, Hushfield. Keep your porch lights on. Be kind to new folks."
`[scriptAfter]` "Thank you. Really. Calm's the kindest thing we've got."

`[truth]` **WHSH 1170:** "THE LAMPS ARE LOW. BRING ME THE NEW ONE. THE SMALL ONE WHO DRAWS ON WALLS."
`[truth2]` *All along Main Street, porch lights snap on. Doors open. People come out to listen.*
`[truth3]` "Oh no. Oh, they *heard* that." *He laughs, and it cracks.* "Eleven years. Thank you."

`[after]` "Phones won't stop ringing. Nobody's saying anything. Just... breathing. Progress?"

**Barks:** "And now a song for a caller." · "Stay tuned, friend." · "That's not static. Don't listen to it." · "Dead air is bad air."

---

## Officer Lyle Brandt: the cruiser outside the sheriff's office
*Tired. Short sentences. Toothpick when he's dodging. Calls you "kid".*

**First meeting**
`[start]` "Evening. You lost, kid? You've got the lost look." → sets `metBrandt`
- "I'm looking for my brother." → `[posters]`
- "Why are your headlights on?" → `[lights]`
- "Just passing through." → `[passing]` *(new)*

`[posters]` "Join the club." *He nods at the poster board.* "I put those up every evening."
`[posters2]` "Every evening they're gone. Then they're back. Same nine faces. Your brother's not one of 'em."
`[lights]` "So folks know somebody's watching. Doesn't fix anything. Makes 'em feel better."
`[passing]` "Nobody passes through Hushfield, kid. Route 9 just loops back. Try it."

**Coming back**
`[again]` "Talked to Mabel yet? Talk to Mabel. Everyone talks to Mabel first."

`[route]` *(after meeting Mabel)* "You've been to the diner. You've got coffee breath and that look."
- "What happened on Route 9?" → `[route2]`
- "Never mind." → `[leave]`

`[route2]` *He chews the toothpick for a while.* "Founders' Night. I put a checkpoint on Route 9."
`[route3]` "Bus came through at 7:20. I waved it onto Stillmere Road. Along the water."
`[route4]` "The report's in my glovebox. Eleven years. Can't read it. Can't toss it."
- "Let me take it." → `[take]` · sets `hasRouteReport`
- "Let's burn it. Together." → `[burn]` · sets `burnedReport`, `brandtLoyal`

`[take]` "Okay. Okay." *He hands it over without looking at it.* "Don't read it near me."
`[burn]` *The paper curls on the hood of the cruiser. Brandt watches until it's ash. He looks ten years younger.*
`[burn2]` "...Thanks, kid. I mean it. I owe you one."

`[gave]` "Still got it? Make it count."
`[loyal]` "Need something? I'm right here. I'm always right here. That's sort of the problem."

**Barks:** *(flick, snap of the Zippo)* · "Evening." · "Stay in the light, kid." · "Don't go near the water."

---

## June: the swings in Pinecrest Park
*Sharp, dry, sideways. Deflects with jokes. Notices everything.*

**First meeting**
`[start]` "New face. You've got the 'what day is it' look." → sets `metJune`
- "...What day is it?" → `[day]`
- "What are you writing?" → `[notebook]`
- "Have you seen my brother?" → `[theo]` · sets `heardTheoSwings`

`[day]` "Ha. Same one as yesterday. Don't bother asking about tomorrow." → `[notebook]`
`[theo]` "Red jacket? Draws on stuff? He was on these swings. An hour ago. Or a year."
`[theo2]` "Time's weird here. You'll notice." → `[notebook]`
`[notebook]` "Poems. Bad ones. You can read one if you ask nice."
- "Can I read one? Please?" → `[poem]` · sets `juneTrust`
- *[Wait for her to look away. Read it.]* → `[snoop]` · sets `readJunesNotebook`
- "Maybe later." → `[leave]`

`[poem]` **June's notebook:** "the lamps don't hold the sun up / we do / i counted elm row's windows / one counted back"
`[poem2]` "Don't tell Mabel I write about the lamps. She gets *so* weird about it."

`[snoop]` **June's notebook:** "{name}. that's what it says above your head. white letters. i can see them now."
`[snoop2]` "...Did you just read that without asking? Wow. Okay. Noted."

**Coming back**
`[again]` "Back for another bad poem?"
- "Yeah. Can I read one?" → `[poem]` · sets `juneTrust`
- "Just checking on you." → `[checking]`

`[checking]` "Nobody checks on me. That's... new. Don't make it weird."

`[trusted]` *(after a poem)* "Okay, real talk. Deacon doesn't read the real letters. He edits them."
`[trusted2]` "Make him read one straight. You'll hear what's under this town." → sets `juneToldLetters`
`[trusted3]` "And Elm Row's lamps... I think if they went out, I'd remember my real name."
`[trustedLater]` "Still here? Good. The swings squeak less when you're around."

`[knows]` *(after you snooped)* "I know you read it, {name}. It's fine. You'll do it again next time."
- "Next time?" → `[knows2]` · adds `juneAware +1`
- "I'm sorry." → `[knowsSorry]` · adds `juneAware +1`

`[knows2]` "You leave. You come back. Everything resets except me. I notice now. Funny, right?"
`[knowsSorry]` "Don't be. Just remember me when you close this. Someone should."

**Barks:** "Squeak, squeak." · "You again." · "The other swing's moving. Don't look." · "Write that down."

---

## The Lamplighter (Walt Embry): by the Lamp House
*Slow, heavy, plain. Bus-driver words. Not cryptic, just exhausted.*

**First meeting** *(unlocked after June's Elm Row line)*
`[start]` *The pole creaks. Far up in the glare, something breathes out.* → sets `metLamplighter`
`[start2]` "You're late. Everybody's late."
- "Who are you?" → `[who]`
- *[Back away slowly.]* → `[leave]`

`[who]` "I drove the 4:15. County fair and back. Nine riders."
`[who2]` "I got off. They didn't. I've been running the route since."

**Coming back**
`[walk]` "Elm Row lamps need tending. Walk with me. Mind the step."
- *[Follow him.]* → `[follow]` · sets `followedLamplighter`
- *[Let him go. Then break the Elm Row lamps.]* → `[smash]` · sets `brokeLamps`

`[follow]` "Your boy's at my house. Drawing on my walls. I let him. They used to."
`[follow2]` "He asked when the next bus is. I said soon. I always say soon." → sets `foundTheoTrail`
`[smash]` *The glass breaks like thin ice. One by one, Elm Row goes dark. The sun slips. Somewhere high above you, something cries out.*
`[angry]` "...The sun moved. Eleven years, and it moved. I can see all nine seats now."
`[after]` "He asked about you. I told him you were running late."

---

## Stillmere Memorial: the finale
`[notYet]` *Nine candles. Nine names on the stone, too worn to read. Not yet.*
`[finale]` *The water is very still. Nine candles. Under the surface, something hums your name.*
- "Let the sun go down." → **Nightfall**
- "Take the Lamplighter's coat." → **The Long Shift**
- "Sit down. Rest awhile." → **Stay Awhile**
- "Sit with Theo. Just wait." → **Quiet Hours**
- "Not yet." → `[leave]`

`[static]` **June:** "Hi, {name}. Don't look at the water. Look at me. I'm not in the town anymore."
`[static2]` **June:** "You can stop coming back for me. Close it. Please."
- "Okay." → **Static**
- "No." → **Static**

---

# The new townsfolk
First conversations, the clue each one gives, and barks. *New flags are proposed, not final.*

## Kit Moreno: waitress, Lamplight Diner
*Bright, over-sharing, "y'know?". Her stories trail off where her memories should be.*

`[start]` "Hiii, welcome to the Lamplight! I'm Kit. Booth or counter? Booth. You're a booth person." → sets `metKit`
- "Where are you from?" → `[from]`
- "Have you seen a kid in a red jacket?" → `[theo]`
- "Just looking around." → `[leave]`

`[from]` "Oh, I'm from... um. Ha. Big city. Bus came in off Route 9 and..."
`[from2]` *She laughs. It goes on a beat too long.* "Anyway! Mabel's basically my mom now, y'know?"
`[theo]` "Red jacket? Yes! He drew a bus on a napkin. Mabel took it. Weird, right?" → sets `heardNapkin`
`[again]` *(if you've seen her ticket)* "You keep looking at my apron. It's just a ticket stub. Can't read the town."

**Barks:** "Refill?" · "Love your outfit, y'know?" · "Mabel says don't go out back." · "Wait, have we met?"

---

## Mayor Hollis Reed: the gazebo
*Campaign smile. Slogans. Uses your name too soon. Turns everything into "community".*

`[start]` "{name}! Welcome, welcome. Hollis Reed. Mayor. Founders' Night is tomorrow, you'll stay?" → sets `metHollis`
- "Tomorrow? It's always this evening." → `[tomorrow]`
- "My brother is missing." → `[missing]`
- "Maybe." → `[leave]`

`[tomorrow]` *The smile holds.* "Ha! And what a long, lovely evening it's been."
`[missing]` "Hushfield takes care of its own. If he's here, he's safe. That's community."
`[toby]` *(after Agnes tells you about Toby)* "I don't... discuss the unfortunate business. Enjoy the bunting." → sets `hollisDodged`

**Barks:** "Big night tomorrow!" · "Smile, it's Hushfield!" · "Have you met our deputy? Good man." · *(practicing)* "Friends, neighbors..."

---

## Agnes Whitlow: Hushfield School
*Precise, stern, dry wit. Complete sentences. Corrects your grammar. Never lies.*

`[start]` "Young person. You're standing on the step. Either come in or don't." → sets `metAgnes`
- "Can I come in?" → `[may]`
- "Is this a school?" → `[school]`
- "Sorry, wrong door." → `[leave]`

`[may]` "*May* I come in. Yes, you may. Wipe your feet."
`[school]` "It was. It's a classroom with nine desks. I keep them dusted."
`[desks]` "Field trip. October 14th, 1983. I signed every permission slip myself."
- "What happened to them?" → `[happened]`
- "Who were they?" → `[names]` · sets `agnesNames` *(new)*

`[happened]` "Nobody in this town will say it. I won't say it first. Ask the deputy."
`[names]` "Toby. Owen. Mikey. Danny. Sam. Ellie. Rosie. Lucy. And..." *She stops.* "And one more."
`[names2]` "I've never once forgotten a student's name. Isn't that strange."

**Barks:** "Walk, don't run." · "Posture." · "That's 'whom', young person." · "Nine desks. Still nine."

---

## Silas Crane: the depot
*Fussy, exact. Times and platforms. Checks his watch mid-sentence. Never says "late".*

`[start]` "Platform's that way. The 7:43 is due in..." *He checks his watch.* "One minute." → sets `metSilas`
- "What's the 7:43?" → `[bus]`
- "What does the log say?" → `[log]` *(after Brandt's route talk)*
- "Thanks." → `[leave]`

`[bus]` "School bus. County fair run. On time. It's always on time."
`[log]` "My log is *accurate*." *There's a page with the eraser marks rubbed almost through.*
`[log2]` "...7:20. Rerouted, Stillmere Road. Deputy's orders. I wrote it. I keep un-writing it." → sets `sawSilasLog` *(new)*

**Barks:** "On time." · "One minute out." · "Mind the yellow line." · "Owen would've known the number."

---

## Wen Hart: Hart's Garage, by the old school bus
*Quiet, practical. Talks about parts, never feelings. Wipes his hands.*

`[start]` "Careful. Floor's slick." *He doesn't look up from the engine.* → sets `metWen`
- "Is that a school bus?" → `[bus]`
- "What are you fixing?" → `[fixing]`
- "I'll let you work." → `[leave]`

`[bus]` "Was. Pulled her out of the reservoir myself. Took a while."
`[fixing]` "Steering column. Third time. Thing is—" *He stops.* "Steering was fine. Always was."
`[fixing2]` "Walt didn't steer into that water. Something pulled her. Nobody asks me." → sets `wenSteering` *(new)*

**Barks:** "Hand me that wrench." · "Almost done." · "Sam wanted to drive her." · "Don't touch the seats."

---

## Pearl Abernathy: the phone booth
*Sweet, patient switchboard voice. Brittle underneath. Keeps one eye on the booth.*

`[start]` "Hold, please— oh! Sorry, dear. Habit. Waiting on a call." → sets `metPearl`
- "From who?" → `[who]`
- "Can I use the phone?" → `[phone]`
- "Hope it comes." → `[leave]`

`[who]` "My Mikey. He promised he'd call from the fair. He's a good boy. He'll call."
`[phone]` "Oh, it doesn't call *out*, dear. It only rings in. Never for me, though."
`[ring]` *(the booth rings when you're near)* "...It's for you, dear. It's always for the new ones." → sets `answeredBooth` *(new)*

**Barks:** "Hold, please." · "Any minute now." · "Putting you through." · "That ring wasn't for me."

---

## Ray and Dot Kessler: Kessler's General Store
*Ray: loud, punny, "no harm done". Dot: clipped, counts out loud, the honest one. Both talk in the same scene.*

`[start]` **Ray:** "Welcome to Kessler's! If we don't have it, you don't need it!" → sets `metKesslers`
`[start2]` **Dot:** "We have everything. Fourteen, fifteen... the bunting is not for sale."
- "Why all the bunting?" → `[bunting]`
- "Have you seen a kid?" → `[kid]`
- "Just browsing." → `[leave]`

`[bunting]` **Ray:** "Founders' Night! Big order. Any day now. No harm done!"
`[bunting2]` **Dot:** "It's been 'any day now' for a very long time, Raymond."
`[kid]` **Dot:** "A boy took crayons off the rack. I let him." **Ray:** "We're a generous store!"
`[till]` *(talk again)* **Dot:** "Till's two dollars short. Every evening. I count it every evening." → sets `dotTill` *(new)*
`[till2]` **Ray:** "Dot." **Dot:** "Danny took it for fair tickets. I never said a word."

**Barks:** **Ray:** "Bargains!" · **Dot:** "Don't touch that." · **Ray:** "No harm done!" · **Dot:** "Sixteen. Seventeen."

---

## Hank Dobbs: the grain elevator and cornfield
*Gruff, slow, all farm talk. Calls you "city".*

`[start]` "Help you, city? You're standin' in my good dirt." → sets `metHank`
- "Is the corn ready?" → `[corn]`
- "Big building." → `[elevator]`
- "Sorry." → `[leave]`

`[corn]` "Nope. Won't be. Not harvesting this year."
`[corn2]` "Harvest means the season's over. Season ends, the year moves. I ain't ready."
`[elevator]` "Elevator holds grain. Holds nothin' now. Good echo, though."
`[rows]` *(talk again)* "Granddaughter named the rows. That one's 'Mister Tall.' Don't go in there." → sets `hankRows` *(new)*

**Barks:** "Dry evening." · "Stay out of the rows, city." · "Corn don't lie." · *(to himself)* "Lucy'd laugh."

---

## Ezra Pike: the boat dock
*Gentle, rambling, old-timer drawl. Fishing stories that turn out to be about the crash. Kind about the truth.*

`[start]` "Pull up a bucket, friend. Fish ain't bitin'. Somethin' else is." → sets `metEzra`
- "What are you catching?" → `[catch]`
- "Did you see what happened here?" → `[saw]`
- "I'll leave you to it." → `[leave]`

`[catch]` "Lunchbox, mostly. Little shoe once. Comes up dry as a bone. Ain't that somethin'."
`[catch2]` "Here. You keep this one. Somebody oughta." → gives a **fair ribbon** · sets `hasRibbon` *(new)*
`[saw]` "Saw the bus come round the bend. Saw it go in. Ran for Mabel."
`[saw2]` "And somethin' under there opened its eyes. You believe me? Most don't."

**Barks:** "Bitin' tonight— this evenin'. Pardon." · "Water's real still." · "Don't lean over, friend." · "Got another one."

---

## Theo (heard on tapes, met at the end)
*Fast, run-on, excited, not scared enough.*

`[tape1]` "Okay so this town is SO cool, the sun's stuck, I'm drawing it before it moves."
`[tape2]` "The tall man's nice, he let me draw on his walls, he's really sad though."
`[end]` "You came! You always come. I finished the town. Look, I drew you in it."

---

## Barks: some shared rules
- Each character has 4 or more barks, shown in a bubble near the NPC to nearby players only.
- 20 to 40 seconds between barks per NPC. Never repeat the last one.
- Barks react to story state. Examples: Mabel says "Rosie's booth..." after `mabelConfronted`, Brandt says "Lighter feels lighter" after `burnedReport`, and Silas says "...late" after `broadcastTruth`.
