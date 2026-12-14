--[[
	HUSHFIELD — Bark lines (DIALOGUE.md draft 3, "Barks").
	id -> list of { text, need?, without?, min?, once?, glance? }
	  need/without/min follow the same rules as DialogueData conditions (checked per player).
	  once   = a player hears it at most once per loop.
	  {name} = the listener's display name.
	Residents that never bark are simply left out (the Lamplighter stays silent).
]]
local B = {}

B.Mabel = {
	{ text = "Coffee's on, hon." },
	{ text = "Kit, table four!" },
	{ text = "Mind the step. It's always wet." },
	{ text = "Any minute now, Pearl.", without = { "mabelConfronted" } }, -- she stops saying it once the secret is out
	{ text = "Rosie's booth...", need = { "mabelConfronted" } },
}
B.Deacon = {
	{ text = "And now one for a caller." },
	{ text = "Stay tuned, friend." },
	{ text = "Dead air is bad air." },
	{ text = "Some new song Kit asked for. Never heard of it." },
}
B.Brandt = {
	{ text = "*Zippo flick, snap*" },
	{ text = "Evening." },
	{ text = "Stay in the light, kid." },
	{ text = "Bus'll be through soon." },
}
B.June = {
	{ text = "Squeak, squeak." },
	{ text = "You can still see me, right?" },
	{ text = "Don't look at the other swing." },
	{ text = "See? Nothing." },
	{ text = "Hi again, {name}.", need = { "looped" } },
}
B.Kit = {
	{ text = "Refill?" },
	{ text = "Love your outfit. Very... future?" },
	{ text = "Mabel says don't go out back." },
	{ text = "Wait, have we met?" },
}
B.Hollis = {
	{ text = "Big evening!" },
	{ text = "Smile, it's Hushfield!" },
	{ text = "Friends, neighbors, fair kids..." },
	{ text = "Where are those index cards?" },
}
B.Agnes = {
	{ text = "Walk, don't run." },
	{ text = "Posture." },
	{ text = "That's 'whom', young person." },
	{ text = "Nine desks." },
}
B.Silas = {
	{ text = "On time." },
	{ text = "One minute out." },
	{ text = "Mind the yellow line." },
	{ text = "Owen'll want the pencil." },
}
B.Wen = {
	{ text = "Hand me that wrench." },
	{ text = "Pulls left." },
	{ text = "Monday." },
	{ text = "Sam's gonna love this." },
}
B.Pearl = {
	{ text = "Hold, please." },
	{ text = "Any second now." },
	{ text = "Putting you through." },
	{ text = "That ring wasn't for me." },
}
B.Ray = {
	{ text = "Bargains!" },
	{ text = "No harm done!" },
}
B.Dot = {
	{ text = "Don't touch that." },
	{ text = "Sixteen. Seventeen." },
}
B.Hank = {
	{ text = "Dry evenin'." },
	{ text = "Stay outta the rows, city." },
	{ text = "Sunup." },
	{ text = "Gettin' on toward night.", once = true, quiet = true }, -- the one time anyone says it
}
B.Ezra = {
	{ text = "Bitin' tonight— this evenin'. Pardon." },
	{ text = "Water's real still." },
	{ text = "Don't lean over, friend." },
	{ text = "Got another one." },
}

-- Story reactions, layered on top of an NPC's own barks (per listener).
B.reactions = {
	-- after you broadcast the truth, residents glance toward the water mid-line
	glance = { need = { "broadcastTruth" }, chance = 0.4, suffix = " ...", note = "(glances toward the water)" },
	-- after the Elm Row lamps break, somebody laughs it off
	dim = { need = { "brokeLamps" }, chance = 0.2, text = "Getting a little dim, isn't it? Ha. Never mind.", skip = { June = true, Lamplighter = true } },
}

return B
