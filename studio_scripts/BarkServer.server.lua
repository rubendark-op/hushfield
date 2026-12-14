--[[
	HUSHFIELD — BarkServer
	Every 20-40 s each resident murmurs a short line, shown in a bubble only to players nearby.
	Rules (DIALOGUE.md): never repeat the last line; skip while they're in conversation; react to story state.
	Set workspace attribute BarkDebug = true to shorten the timers while testing.
]]
local Players = game:GetService("Players")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local RunService = game:GetService("RunService")

local StoryState = require(ServerStorage.Hushfield.StoryState)
local Barks = require(ServerStorage.Hushfield.BarkData)

local remote = ReplicatedStorage.Hushfield:FindFirstChild("Bark") :: RemoteEvent
if not remote then
	remote = Instance.new("RemoteEvent")
	remote.Name = "Bark"
	remote.Parent = ReplicatedStorage.Hushfield
end

local RANGE = 32
local rng = Random.new()
local npcs: { [Model]: { id: string, nextAt: number, last: { [Player]: string } } } = {}
local heard: { [Player]: { [string]: boolean } } = {} -- `once` lines already heard this loop

local function delay(): number
	if workspace:GetAttribute("BarkDebug") then
		return rng:NextNumber(2, 4)
	end
	return rng:NextNumber(20, 40)
end

local function register(inst: Instance)
	if not inst:IsA("Model") then
		return
	end
	local id = inst:GetAttribute("NpcId")
	if type(id) ~= "string" or not Barks[id] or npcs[inst] then
		return
	end
	npcs[inst] = { id = id, nextAt = os.clock() + rng:NextNumber(4, 25), last = {} }
end

for _, tag in { "StoryNPC", "TownNPC" } do
	for _, inst in CollectionService:GetTagged(tag) do
		register(inst)
	end
	CollectionService:GetInstanceAddedSignal(tag):Connect(register)
end

local function pick(player: Player, id: string, last: string?): (string?, boolean?)
	local pool = {}
	for _, b in Barks[id] do
		if StoryState.check(player, b) and b.text ~= last then
			if b.once and heard[player] and heard[player][b.text] then
				continue
			end
			table.insert(pool, b)
		end
	end
	if #pool == 0 then
		return nil
	end
	-- a `once` line is rare: only a small chance each time it's eligible
	local b = pool[rng:NextInteger(1, #pool)]
	if b.once and rng:NextNumber() > 0.25 then
		local common = {}
		for _, c in pool do
			if not c.once then
				table.insert(common, c)
			end
		end
		if #common > 0 then
			b = common[rng:NextInteger(1, #common)]
		end
	end
	if b.once then
		heard[player] = heard[player] or {}
		heard[player][b.text] = true
	end
	return b.text, b.quiet
end

local function bark(model: Model, state, player: Player, head: BasePart)
	local text, quiet = pick(player, state.id, state.last[player])
	if not text then
		return
	end
	local note: string? = nil
	local r = Barks.reactions
	if StoryState.check(player, r.dim) and not r.dim.skip[state.id] and rng:NextNumber() < r.dim.chance then
		text = r.dim.text
	elseif StoryState.check(player, r.glance) and rng:NextNumber() < r.glance.chance then
		text = text:gsub("[%.!?]+$", "") .. r.glance.suffix
		note = r.glance.note
	end
	state.last[player] = text
	text = text:gsub("{name}", player.DisplayName)
	remote:FireClient(player, "bark", model, text, { quiet = quiet, note = note })
end

task.spawn(function()
	while true do
		task.wait(1)
		local now = os.clock()
		for model, state in npcs do
			if not model.Parent then
				npcs[model] = nil
				continue
			end
			if now < state.nextAt then
				continue
			end
			state.nextAt = now + delay()
			if (model:GetAttribute("Talking") or 0) > 0 then
				continue
			end
			local head = model:FindFirstChild("Head") :: BasePart?
			if not head then
				continue
			end
			for _, player in Players:GetPlayers() do
				local hrp = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
				if hrp and (hrp.Position - head.Position).Magnitude <= RANGE then
					bark(model, state, player, head)
				end
			end
		end
	end
end)

Players.PlayerRemoving:Connect(function(p)
	heard[p] = nil
	for _, state in npcs do
		state.last[p] = nil
	end
end)
