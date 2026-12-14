--!strict
--[[
	HUSHFIELD — Dialogue data

	Each NPC id maps to:
		name   = shown speaker name
		entry  = ordered list; the first entry whose conditions pass picks the starting node
		nodes  = node id -> node

	A node:
		text      = line (string). Tokens: {name} = the player's display name
		speaker   = optional override ("" = narration)
		set       = { flagName = true/false }    applied when the node is shown
		add       = { counterName = number }      applied when the node is shown
		next      = node id to go to on "continue" (if there are no choices)
		choices   = { { text, next?, set?, add?, ending?, need?, without?, min? } }
		ending    = ending id (ends the story for this player)
		(no next/choices/ending = conversation closes on continue)

	Conditions (usable on entries and choices):
		need    = { "flagA", "flagB" }   all must be true
		without = { "flagC" }            all must be false
		min     = { counter = n }        counter >= n

	This lives in ServerStorage so clients never see unvisited branches.
]]

local D = {}

---------------------------------------------------------------------------
-- CORE CAST (DIALOGUE.md draft 3). Shared exit lines are the `bye` nodes.
---------------------------------------------------------------------------

---------------------------------------------------------------------------
-- MABEL ORRIN: the Lamplight Diner. The only one who knows.
---------------------------------------------------------------------------
local mabelHub = {
	{ text = "Who's the pie under the glass for?", next = "pie" },
	{ text = "Who sits at the big booth?", next = "booth", set = { askedBooth = true } },
	{ text = "What's in the shadows?", next = "dimmers" },
	{ text = "See you, Mabel.", next = "bye" },
}
local mabelFirst = {
	{ text = "I'm looking for my little brother.", next = "askTheo" },
	{ text = "Why doesn't that clock have hands?", next = "askTime" },
	{ text = "I'm okay, thanks.", next = "bye" },
}
D.Mabel = {
	name = "Mabel",
	entry = {
		{ node = "confront", need = { "hasRouteReport" }, without = { "mabelConfronted" } },
		{ node = "usual", need = { "drankDecaf" } },
		{ node = "again", need = { "metMabel" } },
		{ node = "start" },
	},
	nodes = {
		start = { text = "Oh, look at you. Sit, hon, before you fall over.", set = { metMabel = true }, next = "start2" },
		start2 = {
			text = "You picked the corner booth. Everybody new does. Well— everybody.",
			choices = {
				{ text = "I'm {name}.", next = "introAgain", need = { "looped" } },
				{ text = "I'm {name}.", next = "intro", without = { "looped" } },
				mabelFirst[1], mabelFirst[2], mabelFirst[3],
			},
		},
		intro = { text = "{name}. Pretty. Sit down, {name}, before you fall over.", choices = mabelFirst },
		introAgain = { text = "I know, hon. Sit.", choices = mabelFirst },
		askTheo = { text = "Red jacket? Kids come in off the late buses all the time. They always turn up.", next = "askTheo2" },
		askTheo2 = { text = "Let's get you sorted first. Then we'll find him. Promise.", next = "offer" },
		askTime = { text = "Didn't need 'em. It's always the good minute in here.", next = "askTime2" },
		askTime2 = { speaker = "", text = "She smiles at the clock.", next = "offer" },
		offer = {
			text = "Here. Decaf. You look like you walked a long way.",
			choices = {
				{ text = "Thanks. [Drink it.]", next = "drink", set = { drankDecaf = true }, add = { memoriesLost = 1 } },
				{ text = "I'm good, thanks.", next = "refuse", set = { refusedDecaf = true } },
				{ text = "[Pour it out.]", next = "pour", set = { refusedDecaf = true, defiedMabel = true } },
			},
		},
		drink = {
			text = "There we go. Better? ...Now, what was it you came in for, hon?",
			choices = {
				{ text = "I... don't remember.", next = "drinkForget" },
				{ text = "My brother. Theo.", next = "drinkHold" },
			},
		},
		drinkForget = { text = "That's alright. Nothing here's in a hurry. Least of all you." },
		drinkHold = { text = "Theo. Good name. You hold on to that as long as you can." },
		refuse = { text = "Suit yourself. Pot's always on. It's been on a long while." },
		pour = { speaker = "", text = "The coffee spreads across the checkered tile. Mabel watches it for a long moment.", next = "pour2" },
		pour2 = { text = "...Same spot as last time. Kit, hon? Mop." },
		usual = { text = "There's my regular. Corner booth's yours. Always has been.", choices = mabelHub },
		again = { text = "Back again? Pie's fresh. Pie's always fresh.", choices = mabelHub },
		pie = { text = "My girl. She has pie first, before supper. Don't tell anyone I allow it." },
		booth = { text = "Fair kids. Nine of 'em. They'll be starving when they get in.", next = "booth2" },
		booth2 = { speaker = "", text = "She straightens a napkin that's already straight.", next = "booth3" },
		booth3 = { text = "Any minute now." },
		dimmers = { text = "Nothing worth fussing about. Stay where the lamps are. Humor an old waitress." },
		confront = { text = "...Where'd you get that?", set = { mabelConfronted = true }, next = "confront2" },
		confront2 = { text = "That's tomorrow, hon. Tomorrow doesn't come here. I made sure of that.", next = "confront3" },
		confront3 = {
			text = "Four thousand evenings. Nobody's had to hear it. Not Pearl. Not Hollis. Not me.",
			choices = {
				{ text = "Help me end it.", next = "ally", set = { mabelAlly = true } },
				{ text = "You're feeding my brother to the lamps.", next = "hostile", set = { mabelHostile = true } },
			},
		},
		ally = { text = "If it gets dark, somebody has to call the roll. Agnes always did.", next = "ally2" },
		ally2 = { text = "...Rosie's pie will finally go cold. I'd like to see that, I think." },
		hostile = { text = "Then find him before the lamps do. Kit, show them out. Gently." },
		bye = { text = "Go on, hon. I'll be right here. I'm always right here." },
	},
}

---------------------------------------------------------------------------
-- DEACON PRUITT: WHSH 1170 AM
---------------------------------------------------------------------------
local deaconFirst = {
	{ text = "Who are you talking to?", next = "who" },
	{ text = "What's that humming in the static?", next = "hum", set = { heardHum = true } },
	{ text = "Sorry. I'll go.", next = "bye" },
}
D.Deacon = {
	name = "Deacon",
	entry = {
		{ node = "after", need = { "broadcastTruth" } },
		{ node = "bye", need = { "readScript" } },
		{ node = "letters", need = { "metDeacon" } },
		{ node = "start" },
	},
	nodes = {
		start = { text = "—and that's your weather, golden as ever. ...Oh! Hi. You can't be in here.", set = { metDeacon = true }, next = "start2" },
		start2 = {
			text = "I mean, you can. The light's on, though. That means we're live.",
			choices = { { text = "I'm {name}.", next = "intro" }, deaconFirst[1], deaconFirst[2], deaconFirst[3] },
		},
		intro = { text = "On air I'd say, give it up for {name}! ...Sorry. Habit.", choices = deaconFirst },
		who = { text = "All of Hushfield, friend. Every kitchen radio. Big evening, Founders' Night.", next = "who2" },
		who2 = { text = "Kids are due back any minute. My niece calls in her song request. Every time." },
		hum = { text = "You hear that too? Old timers say it's the church bell. Under the lake.", next = "hum2" },
		hum2 = { text = "Don't, uh. Don't mention it on air. Folks are in a party mood." },
		letters = { text = "It's letters hour. I'm not great at letters hour. My hands do a thing.", next = "letters2" },
		letters2 = { text = "Hold the mic for me? Just for this bit.", next = "letters3" },
		letters3 = {
			speaker = "",
			text = "He gives you two pages. One is neatly typed. One is in a handwriting that leans like it's falling.",
			choices = {
				{ text = "Read the typed one.", next = "script", set = { readScript = true } },
				{ text = "Read the other one. On air.", next = "truth", set = { broadcastTruth = true } },
				{ text = "Why are there two?", next = "whyTwo", need = { "juneToldLetters" }, without = { "askedWhyTwo" }, set = { askedWhyTwo = true } },
			},
		},
		whyTwo = { text = "A listener sends 'em. No return address. Weird stuff. I clean it up before I read it.", next = "whyTwo2" },
		whyTwo2 = { text = "Folks want music on Founders' Night. Not... that.", next = "letters3" },
		script = { speaker = "WHSH 1170", text = "\"A listener writes: lovely evening, Hushfield. Keep the porch lights on for the fair kids.\"", next = "scriptAfter" },
		scriptAfter = { text = "Perfect. Thank you. Calm's the kindest thing a radio can do." },
		truth = { speaker = "WHSH 1170", text = "\"THE LAMPS ARE LOW. BRING ME THE NEW ONE. THE SMALL ONE WHO DRAWS ON WALLS.\"", next = "truth2" },
		truth2 = { speaker = "", text = "All along Main Street, porch lights snap on. People step outside. They look toward the water.", next = "truth3" },
		truth3 = { text = "That's a crank, folks. Just a crank. Stay tuned.", next = "truth4" },
		truth4 = { speaker = "", text = "Off mic, quieter: \"...It signed it with Ellie's song.\"" },
		after = { text = "Phones won't stop. Nobody talks. They just breathe. Then a bell. Way down." },
		bye = { text = "Break's over. Ellie'll be calling in any minute. Same song. Always." },
	},
}

---------------------------------------------------------------------------
-- OFFICER LYLE BRANDT: the cruiser outside the sheriff's office
---------------------------------------------------------------------------
local brandtFirst = {
	{ text = "I'm looking for my brother.", next = "posters" },
	{ text = "Why are your headlights on?", next = "lights" },
	{ text = "Just passing through.", next = "passing" },
}
D.Brandt = {
	name = "Officer Brandt",
	entry = {
		{ node = "loyal", need = { "brandtLoyal" } },
		{ node = "gave", need = { "hasRouteReport" } },
		{ node = "route", need = { "metBrandt", "metMabel" } },
		{ node = "again", need = { "metBrandt" } },
		{ node = "start" },
	},
	nodes = {
		start = {
			text = "Evening. You lost, kid? You've got the lost look.",
			set = { metBrandt = true },
			choices = { { text = "I'm {name}.", next = "intro" }, brandtFirst[1], brandtFirst[2], brandtFirst[3] },
		},
		intro = { text = "{name}. I'll remember that. Probably not. Long evening.", choices = brandtFirst },
		posters = { text = "Little guy? I'll keep an eye out. Busy evening, though. Founders' Night.", next = "posters2" },
		posters2 = { text = "Got a checkpoint on Route 9 till the fair bus is home. Mayor's orders." },
		lights = { text = "So folks know somebody's watching. Shift ends when the bus comes through." },
		passing = { text = "Through to where? Route 9 just bends back around. Try it sometime." },
		again = { text = "Talked to Mabel yet? Do. Everybody talks to Mabel first." },
		route = {
			text = "Mabel's been giving me a look all evening. Like she's sorry for something.",
			choices = {
				{ text = "What's in your glovebox?", next = "glove" },
				{ text = "Never mind.", next = "bye" },
			},
		},
		glove = { speaker = "", text = "The toothpick stops.", next = "glove1" },
		glove1 = { text = "Paperwork. My handwriting. Dated tomorrow.", next = "glove2" },
		glove2 = { text = "Fifteenth of October. I don't do tomorrow's paperwork today. That's a rule.", next = "glove3" },
		glove3 = {
			text = "Haven't read it. Not gonna. You want it? Take it. Or we burn it.",
			choices = {
				{ text = "Let me take it.", next = "take", set = { hasRouteReport = true } },
				{ text = "Let's burn it.", next = "burn", set = { burnedReport = true, brandtLoyal = true } },
				{ text = "Leave it.", next = "bye" },
			},
		},
		take = { speaker = "", text = "He hands it over without looking at it.", next = "take2" },
		take2 = { text = "Don't read it near me. Bad luck." },
		burn = { speaker = "", text = "The paper curls on the hood of the cruiser. Brandt watches until it's ash.", next = "burn2" },
		burn2 = { text = "Huh. Lighter, somehow. Thanks, kid. I owe you." },
		gave = { text = "You read it yet? ...Don't tell me. I'll find out tomorrow. Like everybody." },
		loyal = { text = "Need something? I'm right here. Always right here. Funny, that." },
		bye = { text = "Bus'll be through any minute. Then I'm off. Wife's keeping supper warm." },
	},
}

---------------------------------------------------------------------------
-- JUNE: the swings in Pinecrest Park. Only outsiders can see her.
-- The fourth-wall ladder: each rung plays once as her opening line, then the normal talk.
---------------------------------------------------------------------------
local juneHub = {
	{ text = "Can I read another one?", next = "poem", set = { juneTrust = true } },
	{ text = "Just checking on you.", next = "checking" },
	{ text = "Is any of this worth it?", next = "worth" },
}
local function rung(flag: string, text: string)
	return { text = text, set = { [flag] = true, metJune = true }, choices = juneHub }
end
D.June = {
	name = "June",
	entry = {
		-- rung 3: after an ending (flags set by StoryState.newLoop for the next loop)
		{ node = "endStay", need = { "endedStayAwhile" }, without = { "rungEnd" } },
		{ node = "endLong", need = { "endedLongShift" }, without = { "rungEnd" } },
		{ node = "endQuiet", need = { "endedQuietHours" }, without = { "rungEnd" } },
		-- rung 3: you, not them (these persist across loops)
		{ node = "you2", min = { juneAware = 1, loopsSeen = 3 }, without = { "rungYou2" } },
		{ node = "you1", min = { juneAware = 1 }, without = { "rungYou1" } },
		-- rung 2: futility
		{ node = "loop3", min = { loopsSeen = 3 }, without = { "rungLoop3" } },
		{ node = "loop2clue", need = { "looped", "hasRouteReport" }, without = { "rungLoop2clue" } },
		{ node = "loop2", need = { "looped" }, without = { "rungLoop2" } },
		-- rung 1: risk
		{ node = "riskTruth", need = { "broadcastTruth" }, without = { "rungRiskTruth" } },
		{ node = "riskLamps", need = { "brokeLamps" }, without = { "rungRiskLamps" } },
		{ node = "riskDimmer", need = { "caughtByDimmer" }, without = { "rungRiskDimmer" } }, -- set `caughtByDimmer` from the Dimmer script
		-- the normal states
		{ node = "fading", need = { "drankDecaf", "metJune" }, without = { "juneFadingSeen" } },
		{ node = "knows", need = { "readJunesNotebook" }, without = { "juneKnowsSeen" } },
		{ node = "trusted", need = { "juneTrust" }, without = { "juneToldLetters" } },
		{ node = "trustedLater", need = { "juneTrust" } },
		{ node = "again", need = { "metJune" } },
		{ node = "start" },
	},
	nodes = {
		start = { text = "...You're looking at me.", next = "start2" },
		start2 = { speaker = "", text = "She lowers the notebook.", next = "start3" },
		start3 = {
			text = "Huh. Hi, {name}.",
			set = { metJune = true },
			choices = {
				{ text = "How do you know my name?", next = "how" },
				{ text = "Have you seen my brother?", next = "theo", set = { heardTheoSwings = true } },
				{ text = "What are you writing?", next = "notebook" },
			},
		},
		how = { text = "You were about to tell me. You tell everybody. Very polite.", next = "how2" },
		how2 = { text = "I just skipped the part where you say it. Saves us both time.", next = "unseen" },
		unseen = { text = "Also, nobody else can see me. New girl. I wave, they look past me.", next = "unseen2" },
		unseen2 = { text = "Mr. Pike walked through my shadow once. Said 'chilly evening.'", next = "notebook" },
		theo = { text = "Red jacket? Drew a bus on the slide. He saw me too. So that's two of you.", next = "theo2" },
		theo2 = { text = "You'll find him. You usually do. That's not the hard part.", next = "notebook" },
		notebook = {
			text = "Poems. Bad ones. You can read one if you ask nice.",
			choices = {
				{ text = "Can I read one? Please?", next = "poem", set = { juneTrust = true } },
				{ text = "[Wait for her to look away. Read it.]", next = "snoop", set = { readJunesNotebook = true } },
				{ text = "Maybe later." },
			},
		},
		poem = { speaker = "June's notebook", text = "the bus is late — the town is kind — / it keeps a seat — for me — / behind —", next = "poem2" },
		poem2 = { text = "Don't tell Mabel I write about the bus. She's the only one who flinches." },
		snoop = { speaker = "June's notebook", text = "Your name, over and over, down the page. Each one has a tally mark next to it.", next = "snoop2" },
		snoop2 = { text = "...You read that without asking. Wow.", next = "snoop3" },
		snoop3 = { speaker = "", text = "She closes it.", next = "snoop4" },
		snoop4 = { text = "I count you. Somebody should." },
		again = { text = "Still seeing me? Good. Checking.", choices = juneHub },
		checking = { text = "Nobody checks on me. That's... new. Don't make it weird." },
		worth = { text = "Honestly? You trade memories for clues. Then the town takes the clues back.", next = "worth2" },
		worth2 = { text = "Sooner or later you'll figure it all out. Then you'll forget. Then figure it out again." },
		trusted = { text = "Okay. Real talk. Deacon gets letters he doesn't read out. The real ones.", next = "trusted2" },
		trusted2 = { text = "Make him read one straight. Then watch everyone's faces.", set = { juneToldLetters = true }, next = "trusted3" },
		trusted3 = { text = "And Elm Row's lamps... when they flicker I almost remember my name.", set = { heardElmRow = true } }, -- unlocks the Lamplighter
		trustedLater = { text = "Still here? Good. The swings squeak less when you're around.", choices = juneHub },
		fading = { text = "Hey. You're looking past me. Like they do.", set = { juneFadingSeen = true }, next = "fading2" },
		fading2 = { speaker = "", text = "She waves.", next = "fading3" },
		fading3 = { text = "...Over here.", choices = juneHub },
		knows = {
			text = "I know you read it, {name}. You'll do it again next time. You always do.",
			set = { juneKnowsSeen = true },
			choices = {
				{ text = "Next time?", next = "knows2", add = { juneAware = 1 } },
				{ text = "I'm sorry.", next = "knowsSorry", add = { juneAware = 1 } },
			},
		},
		knows2 = { text = "You leave. You come back. Everything resets except me. I'm keeping count." },
		knowsSorry = { text = "Don't be. Just remember me after you close this. Someone has to." },
		-- the ladder
		riskDimmer = rung("rungRiskDimmer", "Was that worth it? A clue for a memory. You're trading down."),
		riskLamps = rung("rungRiskLamps", "Every lamp you break, the dark gets bigger. You know what lives in the dark."),
		riskTruth = rung("rungRiskTruth", "Everyone's outside now, looking at the water. You did that. Brave. Or dumb."),
		loop2 = rung("rungLoop2", "You learned all of this last time. Then you forgot it. Then you came back."),
		loop2clue = rung("rungLoop2clue", "You knew that already. You're getting faster. That's sort of sad."),
		loop3 = rung("rungLoop3", "Same rock, same hill. You push it up, the town rolls it down."),
		you1 = rung("rungYou1", "Your character forgets every time. You don't, do you? That's cheating. Kind of."),
		you2 = rung("rungYou2", "I don't think you come back for Theo anymore. I think you can't stop."),
		endStay = rung("rungEnd", "You drank it. I watched you stop seeing me."),
		endLong = rung("rungEnd", "Tall looks bad on you."),
		endQuiet = rung("rungEnd", "That was nice. That was the worst part."),
	},
}

---------------------------------------------------------------------------
-- THE LAMPLIGHTER (WALT EMBRY): by the Lamp House
---------------------------------------------------------------------------
local waltFirst = {
	{ text = "Who are you?", next = "who" },
	{ text = "[Back away slowly.]" },
}
D.Lamplighter = {
	name = "The Lamplighter",
	entry = {
		{ node = "angry", need = { "brokeLamps" } },
		{ node = "after", need = { "followedLamplighter" } },
		{ node = "walk", need = { "metLamplighter" } },
		{ node = "start" },
	},
	nodes = {
		start = {
			speaker = "",
			text = "The pole creaks. Far up in the glare, something breathes out. Water drips onto the lamp.",
			set = { metLamplighter = true },
			next = "start2",
		},
		start2 = {
			text = "Running late. My riders are running late.",
			choices = { { text = "I'm {name}.", next = "intro" }, waltFirst[1], waltFirst[2] },
		},
		intro = { text = "Rider's name?", next = "intro2" },
		intro2 = { speaker = "", text = "He checks a list only he can see.", next = "intro3" },
		intro3 = { text = "...Not on my list.", choices = waltFirst },
		who = { text = "Walt. I drive the fair run. Half past one out, home by supper.", next = "who2" },
		who2 = { text = "Lamps help the bus find its way. Got to get 'em home before dark." },
		walk = {
			text = "Bus comes home down Elm Row. Lamps need tending. Walk with me. Mind the step.",
			choices = {
				{ text = "[Follow him.]", next = "follow", set = { followedLamplighter = true } },
				{ text = "[Let him go. Then break the Elm Row lamps.]", next = "smash", set = { brokeLamps = true } },
			},
		},
		follow = { text = "Boy at my house. Draws buses on my walls. I let him.", next = "follow2" },
		follow2 = { text = "Says you're coming. Says you always come. I told him soon.", set = { foundTheoTrail = true } },
		smash = {
			speaker = "",
			text = "The glass breaks like thin ice. One by one, Elm Row goes dark. The sun slips. High above you, something cries out.",
		},
		angry = { text = "It's getting dark. It's getting dark. My riders can't see the road." },
		after = { text = "Your boy drew me a bus. Drew all the windows. Nine faces. And one more." },
	},
}

---------------------------------------------------------------------------
-- STILLMERE MEMORIAL: the finale (an object, not a person). Ending gates unchanged.
---------------------------------------------------------------------------
D.Memorial = {
	name = "",
	entry = {
		{ node = "static", need = { "readJunesNotebook" }, min = { juneAware = 1, loopsSeen = 2 } },
		{ node = "notYet", without = { "metMabel" } },
		{ node = "finale" },
	},
	nodes = {
		notYet = { text = "Nine candles. Nine names on the stone, too worn to read. Nobody in town ever looks at it. Not yet." },
		finale = {
			text = "The water is very still. Nine candles. Under the surface, a bell rings once, slowly.",
			choices = {
				{ text = "Let the sun go down.", ending = "Nightfall", need = { "broadcastTruth", "brokeLamps", "juneTrust", "refusedDecaf" } },
				{ text = "Take the Lamplighter's coat.", ending = "LongShift", need = { "followedLamplighter", "hasRouteReport" }, without = { "broadcastTruth" } },
				{ text = "Sit down. Rest awhile.", ending = "StayAwhile", need = { "drankDecaf" } },
				{ text = "Sit with Theo. Just wait.", ending = "QuietHours", need = { "burnedReport", "readScript" } },
				{ text = "Not yet." },
			},
		},
		static = { speaker = "June", text = "Hi, {name}. Don't look at the water. Look at me. I'm not in the town anymore.", next = "static2" },
		static2 = {
			speaker = "June",
			text = "You can stop coming back for me. Close it. Please.",
			choices = {
				{ text = "Okay.", ending = "Static" },
				{ text = "No.", ending = "Static" },
			},
		},
	},
}

---------------------------------------------------------------------------
-- THE TAPE: plays when you wake at the bus shelter
---------------------------------------------------------------------------
D.Tape = {
	name = "",
	entry = {
		{ node = "again", need = { "looped" } },
		{ node = "wake" },
	},
	nodes = {
		wake = { text = "You wake on a bus shelter bench. The sun sits on the cornfields. It isn't moving.", set = { introSeen = true }, next = "wake2" },
		wake2 = { text = "Your Walkman has a tape in it. The label's in your handwriting. You press play.", next = "wake3" },
		wake3 = { speaker = "The tape", text = "It's me. You. October '94, I think. Theo's here. Find him.", next = "wake4" },
		wake4 = { speaker = "The tape", text = "Don't drink the decaf. And count the marks on the bench." },
		again = { text = "The bench again. More tally marks than you remember. Some look fresh.", set = { introSeen = true }, next = "again2" },
		again2 = { speaker = "The tape", text = "Me again. Trust June. Don't trust the coffee. And don't look back." },
	},
}

---------------------------------------------------------------------------
-- BATCH 1 (from DIALOGUE.md draft 3): Kit, Hollis, Agnes, Silas
---------------------------------------------------------------------------
D.Kit = {
	name = "Kit",
	entry = { { node = "again", need = { "metKit" } }, { node = "start" } },
	nodes = {
		start = { text = "Hiii! Welcome to the Lamplight! I'm Kit.", set = { metKit = true }, next = "start2" },
		start2 = {
			text = "Booth? You're a booth person.",
			choices = {
				{ text = "I'm {name}.", next = "intro" },
				{ text = "Where are you from?", next = "from" },
				{ text = "Have you seen a kid in a red jacket?", next = "theo", set = { heardNapkin = true } },
				{ text = "Just looking around.", next = "bye" },
			},
		},
		intro = { text = "{name}! Love it. I had a name like that once— ha, I mean a friend did.", next = "start3" },
		start3 = {
			text = "Anyway! What can I get you?",
			choices = {
				{ text = "Where are you from?", next = "from" },
				{ text = "Have you seen a kid in a red jacket?", next = "theo", set = { heardNapkin = true } },
				{ text = "Just looking around.", next = "bye" },
			},
		},
		from = { text = "Oh, city. Drove in off Route 9. Had my CD player going and—", next = "from2" },
		from2 = { text = "Mabel says nobody's heard of CDs. Weird, right? I could swear...", next = "from3" },
		from3 = { text = "Anyway! Shift ends at eight. Eighteen minutes, y'know?" },
		theo = { text = "Red jacket! Yes! Drew a bus on a napkin. Mabel took it. She takes all the drawings." },
		again = {
			text = "You keep looking at my apron. Just a ticket stub. Can't read the town on it.",
			choices = {
				{ text = "Where are you from?", next = "from" },
				{ text = "Have you seen a kid in a red jacket?", next = "theo", set = { heardNapkin = true } },
				{ text = "Just looking around.", next = "bye" },
			},
		},
		bye = { text = "Table four's waving. Eighteen minutes, then I'm free! ...Where do I go after, again?" },
	},
}

D.Hollis = {
	name = "Mayor Hollis",
	entry = { { node = "scissors", need = { "metHollis" } }, { node = "start" } },
	nodes = {
		start = {
			text = "Welcome, welcome! Hollis Reed. Mayor. You picked the right evening to visit!",
			set = { metHollis = true },
			next = "start2",
		},
		start2 = {
			text = "Now, what's on your mind?",
			choices = {
				{ text = "I'm {name}.", next = "intro" },
				{ text = "What's happening tonight?", next = "party" },
				{ text = "My brother is missing.", next = "missing" },
				{ text = "Just looking around.", next = "bye" },
			},
		},
		intro = { text = "{name}! Great name. Strong name. You'd win an election with that name!", next = "start3" },
		start3 = {
			text = "So! What can the mayor do for you?",
			choices = {
				{ text = "What's happening tonight?", next = "party" },
				{ text = "My brother is missing.", next = "missing" },
				{ text = "Just looking around.", next = "bye" },
			},
		},
		party = { text = "Founders' Night! The minute the fair bus gets in, my boy Toby gives the welcome.", next = "party2" },
		party2 = { text = "Wrote it himself. Won't let me read it. Gets that from his mother." },
		missing = { text = "Hushfield looks after its own. Ask our deputy. Good man. Follows orders." },
		scissors = { text = "Like my scissors? Ribbon-cutting next spring. Route 9 bypass. Progress!", next = "scissors2" },
		scissors2 = { text = "Our Town, Our Future. I said that in '71. Still true." },
		bye = { text = "Excuse me. Toby'll be here any second, and I've lost his index cards." },
	},
}

D.Agnes = {
	name = "Agnes",
	entry = { { node = "again", need = { "metAgnes" } }, { node = "start" } },
	nodes = {
		start = {
			text = "Young person. You're standing on my step. In or out.",
			set = { metAgnes = true },
			choices = {
				{ text = "I'm {name}.", next = "intro" },
				{ text = "Can I come in?", next = "may" },
				{ text = "What's all the decoration for?", next = "party" },
				{ text = "Sorry, wrong door.", next = "bye" },
			},
		},
		intro = { text = "Thank you, {name}. Introducing oneself is good manners. Most people skip it.", next = "again" },
		again = {
			text = "Well? In or out.",
			choices = {
				{ text = "Can I come in?", next = "may" },
				{ text = "What's all the decoration for?", next = "party" },
				{ text = "Sorry, wrong door.", next = "bye" },
			},
		},
		may = { text = "May I come in. Yes, you may. Wipe your feet." },
		party = { text = "My class is at the county fair. I take attendance the moment they're back.", next = "party2" },
		party2 = {
			text = "Nine desks. Eight names. The new girl; I'll learn hers Monday.",
			choices = {
				{ text = "Who are they?", next = "names", set = { agnesNames = true } },
				{ text = "What's the poster?", next = "comet" },
				{ text = "I'll let you work.", next = "bye" },
			},
		},
		names = { text = "Toby. Owen. Mikey. Danny. Sam. Ellie. Rosie. Lucy.", next = "namesPause" },
		namesPause = { speaker = "", text = "She stops at the blank line.", next = "names2" },
		names2 = { text = "I've never once forgotten a student's name. I'd hate to start now." },
		comet = { text = "Halley's Comet. Back in 1986. I saw it in 1910, as a girl. I intend to see it again." },
		bye = { text = "Excuse me. Attendance is at eight o'clock sharp. I am never late." },
	},
}

D.Silas = {
	name = "Silas",
	entry = { { node = "hub", need = { "metSilas" } }, { node = "start" } },
	nodes = {
		start = { text = "Platform's that way. The 7:43 is due in—", set = { metSilas = true }, next = "startWatch" },
		startWatch = { speaker = "", text = "He checks his watch.", next = "start2" },
		start2 = {
			text = "One minute.",
			choices = {
				{ text = "I'm {name}.", next = "intro" },
				{ text = "What's the 7:43?", next = "bus" },
				{ text = "Can I see your log?", next = "log", need = { "metBrandt" } },
				{ text = "Thanks.", next = "bye" },
			},
		},
		intro = { text = "Noted.", next = "introLog" },
		introLog = { speaker = "", text = "He writes it in the log.", next = "introLog2" },
		introLog2 = {
			text = "Arrival, 7:42. {name}.",
			choices = {
				{ text = "What's the 7:43?", next = "bus" },
				{ text = "Can I see your log?", next = "log", need = { "metBrandt" } },
				{ text = "Thanks.", next = "bye" },
			},
		},
		hub = {
			text = "One minute.",
			choices = {
				{ text = "What's the 7:43?", next = "bus" },
				{ text = "Can I see your log?", next = "log", need = { "metBrandt" } },
				{ text = "Thanks.", next = "bye" },
			},
		},
		bus = { text = "Fair bus. Stops here first. My grandson Owen logs it in himself. Insists.", next = "bus2" },
		bus2 = { text = "They say they'll close this line by '85. They've said that since '58." },
		log = { text = "My log is accurate.", next = "logTurn" },
		logTurn = { speaker = "", text = "He turns it toward you anyway.", next = "log2" },
		log2 = { text = "'7:20 – rerouted, Stillmere Rd.' ...That's my hand. I didn't write that.", set = { sawSilasLog = true }, next = "log3" },
		log3 = { text = "The deputy didn't consult me. Nobody consults me." },
		bye = { text = "One minute out. If you'll excuse me, I like to be on the platform." },
	},
}

---------------------------------------------------------------------------
-- BATCH 2 (from DIALOGUE.md draft 3): Wen, Pearl, Ray and Dot, Hank, Ezra
---------------------------------------------------------------------------
D.Wen = {
	name = "Wen",
	entry = { { node = "hub", need = { "metWen" } }, { node = "start" } },
	nodes = {
		start = { text = "Careful. Floor's slick.", set = { metWen = true }, next = "startNote" },
		startNote = { speaker = "", text = "He doesn't look up from the bench.", next = "start2" },
		start2 = {
			text = "Something you need?",
			choices = {
				{ text = "I'm {name}.", next = "intro" },
				{ text = "Is that a school bus?", next = "bus" },
				{ text = "What are you working on?", next = "work" },
				{ text = "I'll let you work.", next = "bye" },
			},
		},
		intro = { text = "Wen.", next = "introNote" },
		introNote = {
			speaker = "",
			text = "He nods. That's the whole introduction.",
			next = "hub",
		},
		hub = {
			speaker = "",
			text = "He keeps his eyes on the bench.",
			choices = {
				{ text = "Is that a school bus?", next = "bus" },
				{ text = "What are you working on?", next = "work" },
				{ text = "I'll let you work.", next = "bye" },
			},
		},
		bus = { text = "The spare. Brand new. Not a scratch on her.", next = "busNote" },
		busNote = { speaker = "", text = "To you, it's rusted through. Reeds hang from the wheel wells." },
		work = { text = "Main bus pulls left on the bend. Told Walt twice. He'll bring her in Monday.", next = "work2" },
		work2 = { text = "Sam's helping me fix it. Saturday. She's gonna drive one someday. Watch.", set = { wenSteering = true } },
		bye = { text = "Gotta lock up. Sam'll be home soon, starving. Fair food's no food." },
	},
}

D.Pearl = {
	name = "Pearl",
	entry = {
		{ node = "ring", need = { "boothRinging" }, without = { "answeredBooth" } },
		{ node = "hub", need = { "metPearl" } },
		{ node = "start" },
	},
	nodes = {
		start = { text = "Hold, please— oh! Sorry, dear. Thirty years on a switchboard. Habit.", set = { metPearl = true }, next = "start2" },
		start2 = {
			text = "Can I help you?",
			choices = {
				{ text = "I'm {name}.", next = "intro" },
				{ text = "Are you waiting for a call?", next = "who" },
				{ text = "Can I use the phone?", next = "phone" },
				{ text = "Hope it comes.", next = "bye" },
			},
		},
		intro = { text = "Lovely to meet you, {name}. I'll put you through if anyone calls.", next = "hub" },
		hub = {
			text = "Hold, please. Anything else, dear?",
			choices = {
				{ text = "Are you waiting for a call?", next = "who" },
				{ text = "Can I use the phone?", next = "phone" },
				{ text = "Hope it comes.", next = "bye" },
			},
		},
		who = { text = "My Mikey. He promised to call from the fair before the bus left.", next = "who2" },
		who2 = { text = "He's a good boy. A little forgetful. He'll call." },
		phone = { text = "Oh, it doesn't call out, dear. Only rings in. They're putting in touch-tone next spring." },
		-- played when the booth rings near an outsider; set `boothRinging` from the booth script to trigger it
		ring = { text = "...It's for you, dear. Long distance. A little boy.", set = { answeredBooth = true }, next = "ring2" },
		ring2 = { speaker = "Theo (on the line)", text = "Hey! It's me! The tall man's house has SO many lamps—", next = "ring2b" },
		ring2b = { speaker = "", text = "Click.", next = "ring3" },
		ring3 = { text = "...Not Mikey, then. That's alright. He'll call." },
		bye = { text = "I'd better stay by it, dear. He'll call any second." },
	},
}

-- Ray and Dot share one scene; both models open it. The portrait follows whoever is speaking.
D.Ray = {
	name = "Ray",
	entry = { { node = "till", need = { "metKesslers" } }, { node = "start" } },
	nodes = {
		start = { speaker = "Ray", text = "Welcome to Kessler's! If we don't have it, you don't need it!", set = { metKesslers = true }, next = "start2" },
		start2 = { speaker = "Dot", text = "Fourteen, fifteen... We close at eight. Founders' Night.", next = "start3" },
		start3 = {
			speaker = "Dot",
			text = "Help you find something?",
			choices = {
				{ text = "I'm {name}.", next = "intro" },
				{ text = "Have you seen a kid?", next = "kid" },
				{ text = "Big party tonight?", next = "party" },
				{ text = "Just browsing.", next = "bye" },
			},
		},
		intro = { speaker = "Ray", text = "{name}! Welcome!", next = "intro2" },
		intro2 = {
			speaker = "Dot",
			text = "Writing that down. We like to know who's in the store.",
			choices = {
				{ text = "Have you seen a kid?", next = "kid" },
				{ text = "Big party tonight?", next = "party" },
				{ text = "Just browsing.", next = "bye" },
			},
		},
		kid = { speaker = "Dot", text = "Boy in red took crayons off the rack. I let him.", next = "kid2" },
		kid2 = { speaker = "Ray", text = "We're a generous store!" },
		party = { speaker = "Ray", text = "Biggest of the year! Then next year, the new mall out by the interstate!", next = "party2" },
		party2 = { speaker = "Dot", text = "The mall will close us, Raymond.", next = "party3" },
		party3 = { speaker = "Ray", text = "No harm done!" },
		till = { speaker = "Dot", text = "The till's two dollars short. Danny took it for bus fare.", set = { dotTill = true }, next = "till2" },
		till2 = { speaker = "Ray", text = "Boy's ten, Dot.", next = "till3" },
		till3 = { speaker = "Dot", text = "He'll own up at supper. Any minute now." },
		bye = { speaker = "Dot", text = "Excuse us. Danny's home soon, and he and I are discussing two dollars." },
	},
}
D.Dot = D.Ray

D.Hank = {
	name = "Hank",
	entry = { { node = "rows", need = { "metHank" } }, { node = "start" } },
	nodes = {
		start = { text = "Help you, city? You're standin' in my good dirt.", set = { metHank = true }, next = "start2" },
		start2 = {
			text = "Well?",
			choices = {
				{ text = "I'm {name}.", next = "intro" },
				{ text = "Is the corn ready?", next = "corn" },
				{ text = "Big building.", next = "elevator" },
				{ text = "Sorry.", next = "bye" },
			},
		},
		intro = {
			text = "Uh huh. Still callin' you city.",
			choices = {
				{ text = "Is the corn ready?", next = "corn" },
				{ text = "Big building.", next = "elevator" },
				{ text = "Sorry.", next = "bye" },
			},
		},
		corn = { text = "Ready as it gets. Harvest at sunup. Granddaughter's drivin' the tractor.", next = "corn2" },
		corn2 = { text = "Gold now. Won't stay gold. Gotta get it in before it turns." },
		elevator = { text = "Elevator held my daddy's grain in '31. Dust years. We waited out worse." },
		rows = { text = "Lucy named the rows. That one's 'Mister Tall.' After the bus driver.", set = { hankRows = true }, next = "rows2" },
		rows2 = {
			text = "Bank wants the loan come spring. Harvest'll cover it. Always does.",
			choices = {
				{ text = "Is the corn ready?", next = "corn" },
				{ text = "Big building.", next = "elevator" },
				{ text = "Sorry.", next = "bye" },
			},
		},
		bye = { text = "Gotta check the tractor. Lucy'll be home any minute wantin' to see it." },
	},
}

D.Ezra = {
	name = "Ezra",
	entry = {
		{ node = "late", need = { "metEzra", "foundTheoTrail" } },
		{ node = "hub", need = { "metEzra" } },
		{ node = "start" },
	},
	nodes = {
		start = { text = "Pull up a bucket, friend. Fish ain't bitin'. Somethin' else keeps tuggin'.", set = { metEzra = true }, next = "start2" },
		start2 = {
			text = "Sit a spell.",
			choices = {
				{ text = "I'm {name}.", next = "intro" },
				{ text = "What are you catching?", next = "catch" },
				{ text = "What's the green lantern for?", next = "lantern" },
				{ text = "I'll leave you to it.", next = "bye" },
			},
		},
		intro = { text = "{name}. Good fishin' name. Pull up a bucket.", next = "hub" },
		hub = {
			text = "Water's real still.",
			choices = {
				{ text = "What are you catching?", next = "catch" },
				{ text = "What's the green lantern for?", next = "lantern" },
				{ text = "I'll leave you to it.", next = "bye" },
			},
		},
		-- late game: after you've found Theo's trail
		late = { text = "Strangest thing. Some evenings I'm runnin' up that hill and I don't know why.", next = "hub" },
		catch = { text = "Lunchbox, mostly. Little shoe once. Comes up dry as Sunday. Ain't that somethin'.", next = "catch2" },
		catch2 = { text = "Kids droppin' things off the bridge again. Here, keep this one.", next = "catch3" },
		catch3 = { speaker = "", text = "A fair ribbon: \"1st Prize · Poetry · N. Nasralla.\"", set = { hasRibbon = true } },
		lantern = { text = "Wave the fair bus home every year. Hold the light up so they see it 'cross the water.", next = "lantern2" },
		lantern2 = { text = "I fished here when it was a valley, y'know. Church is right under us." },
		bye = { text = "Here she comes round the bend— no. Not yet. Any minute, though." },
	},
}

return D
