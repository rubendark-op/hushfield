--[[
	HUSHFIELD — StoryState
	Per-player story flags and counters, owned by the server.

	- Every player has their own story (co-op friendly: friends share a town, not a save).
	- Flags are mirrored as attributes on a "StoryFlags" folder under the Player so
	  client UI (journal, etc.) can read them without being able to change them.
	- Saved to a DataStore keyed by UserId when API access is available; if not
	  (unpublished place / Studio API access off) it silently works in memory only.
	- Persistent across endings (the "loop" layer): loopsSeen, juneAware, endingsSeen.
]]

local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")

local STORE_NAME = "HushfieldStory_v1"
local PERSIST_ACROSS_LOOPS = { loopsSeen = true, juneAware = true, endingsSeen = true, rungYou1 = true, rungYou2 = true } -- rungYou*: June's once-ever ladder lines

local store: DataStore? = nil
do
	local ok, result = pcall(function()
		return DataStoreService:GetDataStore(STORE_NAME)
	 end)
	if ok then store = result end
end

local StoryState = {}
local states: { [Player]: { [string]: any } } = {}

local function key(player: Player): string
	return "player_" .. player.UserId
end

local function mirror(player: Player, name: string, value: any)
	local folder = player:FindFirstChild("StoryFlags")
	if folder then
		folder:SetAttribute(name, value)
	end
end

function StoryState.load(player: Player)
	local data = {}
	if store then
		local ok, saved = pcall(function()
			return (store :: DataStore):GetAsync(key(player))
		end)
		if ok and type(saved) == "table" then
			data = saved
		end
	end
	states[player] = data

	local folder = Instance.new("Folder")
	folder.Name = "StoryFlags"
	folder.Parent = player
	for k, v in data do
		mirror(player, k, v)
	end

	-- every time you come back to Hushfield, the town has noticed
	StoryState.add(player, "loopsSeen", 1)
	if (tonumber(StoryState.get(player, "loopsSeen")) or 0) >= 2 then
		StoryState.set(player, "looped", true) -- loop 2+ (dialogue gates on this)
	end
end

function StoryState.save(player: Player)
	local data = states[player]
	if not (data and store) then
		return
	end
	pcall(function()
		(store :: DataStore):SetAsync(key(player), data, { player.UserId })
	end)
end

function StoryState.unload(player: Player)
	StoryState.save(player)
	states[player] = nil
end

function StoryState.get(player: Player, name: string): any
	local s = states[player]
	return s and s[name]
end

function StoryState.set(player: Player, name: string, value: any)
	local s = states[player]
	if not s then
		return
	end
	if value == false then
		value = nil
	end
	s[name] = value
	mirror(player, name, value)
end

function StoryState.add(player: Player, name: string, amount: number)
	StoryState.set(player, name, (tonumber(StoryState.get(player, name)) or 0) + amount)
end

-- Conditions: { need = {flags}, without = {flags}, min = {counter = n} }
function StoryState.check(player: Player, cond: { [string]: any }): boolean
	if cond.need then
		for _, f in cond.need do
			if not StoryState.get(player, f) then
				return false
			end
		end
	end
	if cond.without then
		for _, f in cond.without do
			if StoryState.get(player, f) then
				return false
			end
		end
	end
	if cond.min then
		for counter, n in cond.min do
			if (tonumber(StoryState.get(player, counter)) or 0) < n then
				return false
			end
		end
	end
	return true
end

-- Start a new loop after an ending: wipe story flags, keep the meta layer.
function StoryState.newLoop(player: Player, endingId: string)
	local s = states[player]
	if not s then
		return
	end
	local seen = s.endingsSeen or ""
	if not string.find(seen, endingId, 1, true) then
		seen = seen .. endingId .. ";"
	end
	for k in table.clone(s) do
		if not PERSIST_ACROSS_LOOPS[k] then
			StoryState.set(player, k, nil)
		end
	end
	StoryState.set(player, "endingsSeen", seen)
	StoryState.add(player, "loopsSeen", 1) -- an ending is a loop too
	StoryState.set(player, "looped", true) -- loop 2+ (dialogue gates on this)
	StoryState.set(player, "ended" .. endingId, true) -- the ending you just saw; cleared at the next ending
	StoryState.save(player)
end

function StoryState.saveAll()
	for _, p in Players:GetPlayers() do
		StoryState.save(p)
	end
end

return StoryState
