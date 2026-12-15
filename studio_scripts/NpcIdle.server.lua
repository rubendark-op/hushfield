--[[
	HUSHFIELD — NpcIdle (NPC animator)
	Every StoryNPC / TownNPC gets a custom R6 idle from the Blender pipeline (hushfield repo,
	animation/), chosen to fit who they are:
	  HushWait      — looks down the road, checks the watch ("any minute now")
	  HushShadeEyes — shades the eyes against the sun
	  HushIdle      — breathing, weight shift, a glance
	Now and then (every 14–32 s, never mid-conversation) a standing NPC plays one of its idle
	variants once, then settles back into its main idle:
	  HushLookAround, HushStretch, HushHipsTap, HushYawn, HushScratchHead,
	  HushSkyGlance, HushHugSelf, HushLaugh
	While a player talks to them (attribute Talking > 0, set by DialogueServer) they gesture
	with HushTalk on top.
	Overrides: attribute IdleAnim (asset id) or IdleName (one of the names above);
	IdleVariants = "HushYawn,HushStretch" (comma list) or "" for none.
	Attribute Still = true keeps an NPC frozen (creepier for some).
	If an animation has no published id (see ReplicatedStorage.Hushfield.AnimIds) and this isn't
	Studio, the NPC falls back to Roblox's default idle.
]]

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local HushAnims = require(ReplicatedStorage:WaitForChild("Hushfield"):WaitForChild("HushAnims"))

local IDLE_R15 = "rbxassetid://507766388" -- Roblox default R15 idle
local IDLE_R6 = "rbxassetid://180435571" -- Roblox default R6 idle

-- who waits, who squints into the sun; everyone else just breathes
local IDLE_FOR = {
	Silas = "HushWait", -- the depot: the train is due
	Pearl = "HushWait", -- the phone booth: it's going to ring
	Wen = "HushWait", -- the bus yard: the bus is late
	Hollis = "HushWait", -- the gazebo
	Dot = "HushWait",
	Ezra = "HushShadeEyes", -- end of the dock, sun across the water
	Hank = "HushShadeEyes", -- the grain elevator, looking west
	Agnes = "HushShadeEyes",
	Mabel = "HushWring", -- hands knotted in the apron; she knows
	Brandt = "HushArmsCrossed",
	Ray = "HushArmsCrossed",
	Theo = "HushFidget", -- a kid who can't stand still
	-- June: IdleName attribute = HushSwingSit (she's placed on the park swing)
}

-- the little moments each of them drifts into now and then
local VARIANTS_FOR = {
	Mabel = { "HushSkyGlance", "HushLookAround", "HushHugSelf" },
	Brandt = { "HushHipsTap", "HushLookAround", "HushStretch" },
	Ray = { "HushLaugh", "HushScratchHead", "HushHipsTap" },
	Dot = { "HushLaugh", "HushYawn", "HushLookAround" },
	Silas = { "HushYawn", "HushLookAround", "HushSkyGlance" },
	Pearl = { "HushHugSelf", "HushLookAround" },
	Wen = { "HushYawn", "HushStretch", "HushHipsTap" },
	Hollis = { "HushSkyGlance", "HushScratchHead" },
	Ezra = { "HushStretch", "HushYawn", "HushSkyGlance" },
	Hank = { "HushStretch", "HushScratchHead", "HushHipsTap" },
	Agnes = { "HushHugSelf", "HushSkyGlance" },
	Theo = { "HushLookAround", "HushScratchHead" },
	Lamplighter = {}, -- stays as he is
}
local DEFAULT_VARIANTS = { "HushLookAround", "HushStretch", "HushYawn", "HushScratchHead", "HushSkyGlance" }

local function load(animator: Animator, id: string): AnimationTrack?
	local anim = Instance.new("Animation")
	anim.AnimationId = id
	local ok, track = pcall(function()
		return animator:LoadAnimation(anim)
	end)
	return if ok then track else nil
end

local function variantNames(inst: Model, npcId: string?): { string }
	local attr = inst:GetAttribute("IdleVariants")
	if type(attr) == "string" then
		local list = {}
		for name in string.gmatch(attr, "[^,%s]+") do
			table.insert(list, name)
		end
		return list
	end
	return VARIANTS_FOR[npcId] or VARIANTS_FOR[inst.Name] or DEFAULT_VARIANTS
end

-- Most NPCs carry BOTH tags. Set each one up once: two copies of an idle at the same priority
-- split the pose 50/50 and water the variants down.
local active: { [Instance]: boolean } = {}

local function setup(inst: Instance)
	if active[inst] or not inst:IsA("Model") or inst:GetAttribute("Still") or not inst:IsDescendantOf(workspace) then
		return
	end
	local humanoid = inst:FindFirstChildOfClass("Humanoid")
	if not humanoid then
		return
	end
	active[inst] = true
	local animator = humanoid:FindFirstChildOfClass("Animator")
	if not animator then
		animator = Instance.new("Animator")
		animator.Parent = humanoid
	end
	local isR6 = humanoid.RigType == Enum.HumanoidRigType.R6

	local npcId = inst:GetAttribute("NpcId")
	local idleName = inst:GetAttribute("IdleName") or IDLE_FOR[npcId] or IDLE_FOR[inst.Name] or "HushIdle"
	local idleId = inst:GetAttribute("IdleAnim")
		or (isR6 and HushAnims.resolve(idleName))
		or (if isR6 then IDLE_R6 else IDLE_R15)

	local speed = 0.92 + math.random() * 0.16 -- slightly different speeds so they don't sync
	local idle = load(animator, idleId)
	if idle then
		idle.Looped = true
		idle:Play(0.5, 1, speed)
		task.defer(function()
			if idle.Length > 0 then
				idle.TimePosition = math.random() * idle.Length
			end
		end)
	end

	-- talk gesture while someone is in conversation with them
	-- seated NPCs (June on the swing) keep their pose: the standing talk gesture would pull her upright
	local seated = idleName == "HushSwingSit" or inst:GetAttribute("NoTalkGesture") == true
	local talkId = isR6 and not seated and HushAnims.resolve("HushTalk")
	local talk = talkId and load(animator, talkId)
	local function talking()
		return (inst:GetAttribute("Talking") or 0) > 0
	end
	if talk then
		talk.Looped = true
		talk.Priority = Enum.AnimationPriority.Action
		local function update()
			if talking() and not talk.IsPlaying then
				talk:Play(0.4)
			elseif not talking() and talk.IsPlaying then
				talk:Stop(0.6)
			end
		end
		inst:GetAttributeChangedSignal("Talking"):Connect(update)
		update()
	end

	-- idle variants: a standing NPC now and then does one of its little moments, then settles back
	if not (isR6 and idle) or seated or inst:GetAttribute("IdleAnim") then
		return
	end
	local variants = {}
	for _, name in variantNames(inst, npcId) do
		local id = HushAnims.resolve(name)
		local track = id and load(animator, id)
		if track then
			track.Looped = false
			track.Priority = Enum.AnimationPriority.Idle
			table.insert(variants, track)
		end
	end
	if #variants == 0 then
		return
	end
	task.spawn(function()
		local last
		task.wait(6 + math.random() * 20) -- spread the first ones out across the town
		while inst.Parent and inst:IsDescendantOf(workspace) do
			if not talking() then
				local pick = variants[math.random(#variants)]
				if pick == last and #variants > 1 then
					pick = variants[(table.find(variants, pick) % #variants) + 1]
				end
				last = pick
				idle:AdjustWeight(0.01, 0.6)
				pick:Play(0.6, 1, speed)
				-- wait for the moment to finish (or a player to start talking), then settle back
				local t0 = os.clock()
				while pick.IsPlaying and not talking() and os.clock() - t0 < 20 do
					if pick.Length > 0 and pick.TimePosition >= pick.Length - 0.7 then
						break
					end
					task.wait(0.1)
				end
				pick:Stop(0.7)
				idle:AdjustWeight(1, 0.7)
			end
			task.wait(14 + math.random() * 18)
		end
	end)
end

for _, tag in { "StoryNPC", "TownNPC" } do
	for _, inst in CollectionService:GetTagged(tag) do
		if inst:IsDescendantOf(workspace) then
			task.spawn(setup, inst)
		end
	end
	CollectionService:GetInstanceAddedSignal(tag):Connect(setup)
	CollectionService:GetInstanceRemovedSignal(tag):Connect(function(inst)
		active[inst] = nil
	end)
end
