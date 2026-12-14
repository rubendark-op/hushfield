--[[
	HUSHFIELD — DialogueServer
	Server-authoritative dialogue runner.

	How to add a talkable thing:
		1. Tag any Model or Part with "StoryNPC" (CollectionService / Tag Editor).
		2. Give it a string attribute NpcId matching a key in ServerStorage.Hushfield.DialogueData.
		3. Optional attributes: PromptText (default "Talk"), PromptDistance (default 10).

	Protocol over ReplicatedStorage.Hushfield.Dialogue (RemoteEvent):
		server -> client: "show", {npcId, speaker, text, choices = {string}?}
		                  "close"
		                  "ending", {id, title, text, color}
		client -> server: "advance", choiceIndex?   (nil = continue)
		                  "leave"
		                  "titleDone"                (sent once by TitleIntro after BEGIN; starts the intro tape)
]]

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local HF = ServerStorage:WaitForChild("Hushfield")
local DialogueData = require(HF:WaitForChild("DialogueData"))
local Endings = require(HF:WaitForChild("Endings"))
local StoryState = require(HF:WaitForChild("StoryState"))

local shared = ReplicatedStorage:FindFirstChild("Hushfield")
if not shared then
	shared = Instance.new("Folder")
	shared.Name = "Hushfield"
	shared.Parent = ReplicatedStorage
end
local remote = shared:FindFirstChild("Dialogue") :: RemoteEvent
if not remote then
	remote = Instance.new("RemoteEvent")
	remote.Name = "Dialogue"
	remote.Parent = shared
end

local MAX_TALK_DISTANCE = 22

type Session = { npcId: string, nodeId: string, anchor: BasePart?, source: Instance?, visible: { any }? }
local sessions: { [Player]: Session } = {}
local titleDone: { [Player]: boolean } = {} -- player has pressed BEGIN on the title screen
local playIntro: (Player) -> () -- defined with the player lifecycle below

local function fill(player: Player, text: string): string
	return (string.gsub(text, "{name}", player.DisplayName))
end

local function anchorPart(inst: Instance): BasePart?
	if inst:IsA("BasePart") then
		return inst
	end
	if inst:IsA("Model") then
		return inst.PrimaryPart or inst:FindFirstChildWhichIsA("BasePart", true)
	end
	return nil
end

-- "Talking" attribute on the NPC model = how many players are in conversation with it.
-- NpcAnimator switches the NPC to its talk gesture while it's above 0.
local function setTalking(source: Instance?, delta: number)
	if source and source:IsA("Model") then
		source:SetAttribute("Talking", math.max(0, (source:GetAttribute("Talking") or 0) + delta))
	end
end

-- drop a session without telling the client (respawn, ending, leaving)
local function dropSession(player: Player)
	local s = sessions[player]
	if s then
		setTalking(s.source, -1)
		sessions[player] = nil
	end
end

local function closeSession(player: Player)
	if sessions[player] then
		dropSession(player)
		remote:FireClient(player, "close")
	end
end

local function applyEffects(player: Player, t: { [string]: any })
	if t.set then
		for flag, value in t.set do
			StoryState.set(player, flag, value)
		end
	end
	if t.add then
		for counter, amount in t.add do
			StoryState.add(player, counter, amount)
		end
	end
end

local function triggerEnding(player: Player, endingId: string)
	dropSession(player)
	local e = Endings[endingId]
	if not e then
		warn("[Hushfield] Unknown ending:", endingId)
		remote:FireClient(player, "close")
		return
	end
	remote:FireClient(player, "ending", {
		id = endingId,
		title = e.title,
		text = fill(player, e.text),
		color = e.color,
	})
	StoryState.newLoop(player, endingId)
	-- send them back to the bus shelter for the next loop
	task.delay(14, function()
		if player.Parent then
			player:LoadCharacter()
		end
	end)
end

local function showNode(player: Player, session: Session)
	local npc = DialogueData[session.npcId]
	local node = npc and npc.nodes[session.nodeId]
	if not node then
		warn("[Hushfield] Missing node", session.npcId, session.nodeId)
		closeSession(player)
		return
	end

	applyEffects(player, node)

	if node.ending then
		triggerEnding(player, node.ending)
		return
	end

	local visible = {}
	local labels = {}
	if node.choices then
		for _, choice in node.choices do
			if StoryState.check(player, choice) then
				table.insert(visible, choice)
				table.insert(labels, fill(player, choice.text))
			end
		end
	end
	session.visible = if #visible > 0 then visible else nil

	remote:FireClient(player, "show", {
		npcId = session.npcId,
		speaker = if node.speaker ~= nil then node.speaker else npc.name,
		text = fill(player, node.text),
		choices = if #labels > 0 then labels else nil,
	})
end

local function startDialogue(player: Player, npcId: string, source: Instance)
	if sessions[player] then
		return
	end
	local npc = DialogueData[npcId]
	if not npc then
		warn("[Hushfield] No dialogue for NpcId", npcId)
		return
	end
	local startNode
	for _, entry in npc.entry do
		if StoryState.check(player, entry) then
			startNode = entry.node
			break
		end
	end
	if not startNode then
		return
	end
	local session: Session = { npcId = npcId, nodeId = startNode, anchor = anchorPart(source), source = source }
	sessions[player] = session
	setTalking(source, 1)
	showNode(player, session)
end

local function tooFar(player: Player, session: Session): boolean
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not (root and session.anchor) then
		return false
	end
	return (root.Position - session.anchor.Position).Magnitude > MAX_TALK_DISTANCE
end

remote.OnServerEvent:Connect(function(player: Player, action: any, arg: any)
	if action == "titleDone" then
		if not titleDone[player] then
			titleDone[player] = true
			playIntro(player)
		end
		return
	end
	local session = sessions[player]
	if not session then
		return
	end
	if action == "leave" or tooFar(player, session) then
		closeSession(player)
		return
	end
	if action ~= "advance" then
		return
	end

	local npc = DialogueData[session.npcId]
	local node = npc.nodes[session.nodeId]

	if session.visible then
		-- a choice is required; validate the index against what this player was shown
		local index = tonumber(arg)
		local choice = index and session.visible[index]
		if not choice then
			return
		end
		applyEffects(player, choice)
		if choice.ending then
			triggerEnding(player, choice.ending)
		elseif choice.next then
			session.nodeId = choice.next
			showNode(player, session)
		else
			closeSession(player)
		end
	elseif node.next then
		session.nodeId = node.next
		showNode(player, session)
	else
		closeSession(player)
	end
end)

-- ProximityPrompts on everything tagged StoryNPC
local function setup(inst: Instance)
	local npcId = inst:GetAttribute("NpcId")
	local part = anchorPart(inst)
	if type(npcId) ~= "string" or not part then
		warn("[Hushfield] StoryNPC needs an NpcId attribute and a part:", inst:GetFullName())
		return
	end
	if part:FindFirstChild("TalkPrompt") then
		return
	end
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "TalkPrompt"
	prompt.ActionText = inst:GetAttribute("PromptText") or "Talk"
	local npc = DialogueData[npcId]
	prompt.ObjectText = (npc and npc.name ~= "" and npc.name) or ""
	prompt.MaxActivationDistance = inst:GetAttribute("PromptDistance") or 10
	prompt.RequiresLineOfSight = false
	prompt.HoldDuration = 0
	prompt.Style = Enum.ProximityPromptStyle.Custom -- drawn by DialogueClient to fit the look
	prompt.Parent = part
	prompt.Triggered:Connect(function(player)
		startDialogue(player, npcId, inst)
	end)
end

for _, inst in CollectionService:GetTagged("StoryNPC") do
	setup(inst)
end
CollectionService:GetInstanceAddedSignal("StoryNPC"):Connect(setup)

-- Player lifecycle
-- Opening scene: the tape plays once per loop, when you wake at the bus shelter.
-- On join it waits for the title screen ("titleDone"); after an ending's respawn it plays straight away.
function playIntro(player: Player)
	if StoryState.get(player, "introSeen") then
		return
	end
	local shelter = workspace:FindFirstChild("BusShelter", true) or workspace:FindFirstChild("Route9BusShelter", true)
	task.delay(2.5, function()
		if player.Parent and not sessions[player] then
			startDialogue(player, "Tape", shelter or workspace)
		end
	end)
end

local function onPlayer(player: Player)
	player.CharacterAdded:Connect(function()
		dropSession(player) -- respawn ends any conversation
		if titleDone[player] then
			playIntro(player)
		end
	end)
	StoryState.load(player)
end
for _, p in Players:GetPlayers() do
	task.spawn(onPlayer, p)
end
Players.PlayerAdded:Connect(onPlayer)
Players.PlayerRemoving:Connect(function(player)
	dropSession(player)
	titleDone[player] = nil
	StoryState.unload(player)
end)
game:BindToClose(function()
	StoryState.saveAll()
end)
