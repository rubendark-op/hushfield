--[[
	HUSHFIELD — DialogueClient
	Draws the dialogue box, choices, talk prompts and ending cards.
	All story logic lives on the server (DialogueServer); this only displays and sends input.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local ProximityPromptService = game:GetService("ProximityPromptService")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")

local player = Players.LocalPlayer
local remote = ReplicatedStorage:WaitForChild("Hushfield"):WaitForChild("Dialogue") :: RemoteEvent
local Themes = require(ReplicatedStorage.Hushfield:WaitForChild("DialogueThemes"))

local FONT = Font.new("rbxasset://fonts/families/SpecialElite.json")
local FONT_BOLD = Font.new("rbxasset://fonts/families/SpecialElite.json", Enum.FontWeight.Bold)
local INK = Color3.fromRGB(222, 212, 196)
local DIM = Color3.fromRGB(140, 128, 120)
local ACCENT = Color3.fromRGB(255, 150, 70)
local CHARS_PER_SEC = 45

---------------------------------------------------------------------------
-- UI
---------------------------------------------------------------------------
local gui = Instance.new("ScreenGui")
gui.Name = "HushfieldDialogue"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.DisplayOrder = 10
gui.ZIndexBehavior = Enum.ZIndexBehavior.Global -- so each theme can layer decoration behind and in front of the text
gui.Parent = player:WaitForChild("PlayerGui")

-- Holder: transparent frame the size of the box.
--   Back (z1)      background, gradient, border
--   DecorLayer     theme decoration (z2 behind the text, z4-5 in front)
--   Box (z3)       transparent button with the text; clicking it continues
--   Plate (z6-7)   nameplate tab sitting on the top edge
local HOLDER_Y = -30
local holder = Instance.new("Frame")
holder.Name = "DialogueHolder"
holder.BackgroundTransparency = 1
holder.AnchorPoint = Vector2.new(0.5, 1)
holder.Position = UDim2.new(0.5, 0, 1, HOLDER_Y)
holder.Size = UDim2.new(0.62, 0, 0, 160)
holder.Visible = false
holder.Parent = gui
local sizeLimit = Instance.new("UISizeConstraint")
sizeLimit.MinSize = Vector2.new(320, 0)
sizeLimit.MaxSize = Vector2.new(900, math.huge)
sizeLimit.Parent = holder

local back = Instance.new("Frame")
back.Name = "Back"
back.Size = UDim2.fromScale(1, 1)
back.BackgroundColor3 = Color3.new(1, 1, 1)
back.BackgroundTransparency = 0.06
back.ZIndex = 1
back.Parent = holder
local backCorner = Instance.new("UICorner")
backCorner.Parent = back
local backGradient = Instance.new("UIGradient")
backGradient.Rotation = 90
backGradient.Parent = back
local stroke = Instance.new("UIStroke")
stroke.Thickness = 2
stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
stroke.Parent = back

local decorLayer = Instance.new("Frame")
decorLayer.Name = "DecorLayer"
decorLayer.BackgroundTransparency = 1
decorLayer.Size = UDim2.fromScale(1, 1)
decorLayer.ZIndex = 2
decorLayer.Parent = holder

local box = Instance.new("TextButton") -- a button so clicking/tapping the box continues
box.Name = "Box"
box.AutoButtonColor = false
box.Text = ""
box.BackgroundTransparency = 1
box.Size = UDim2.fromScale(1, 1)
box.ZIndex = 3
box.Parent = holder
local pad = Instance.new("UIPadding")
pad.PaddingLeft = UDim.new(0, 26)
pad.PaddingRight = UDim.new(0, 70)
pad.PaddingTop = UDim.new(0, 26)
pad.PaddingBottom = UDim.new(0, 16)
pad.Parent = box

local plate = Instance.new("Frame")
plate.Name = "Plate"
plate.AnchorPoint = Vector2.new(0, 0.5)
plate.Position = UDim2.new(0, 18, 0, 0)
plate.Size = UDim2.fromOffset(0, 30)
plate.AutomaticSize = Enum.AutomaticSize.X
plate.ZIndex = 6
plate.Parent = holder
local plateCorner = Instance.new("UICorner")
plateCorner.Parent = plate
local plateStroke = Instance.new("UIStroke")
plateStroke.Thickness = 1.5
plateStroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
plateStroke.Parent = plate
local platePad = Instance.new("UIPadding")
platePad.PaddingLeft = UDim.new(0, 12)
platePad.PaddingRight = UDim.new(0, 12)
platePad.Parent = plate
local plateList = Instance.new("UIListLayout")
plateList.FillDirection = Enum.FillDirection.Horizontal
plateList.VerticalAlignment = Enum.VerticalAlignment.Center
plateList.Padding = UDim.new(0, 10)
plateList.SortOrder = Enum.SortOrder.LayoutOrder
plateList.Parent = plate

local speakerLabel = Instance.new("TextLabel")
speakerLabel.BackgroundTransparency = 1
speakerLabel.AutomaticSize = Enum.AutomaticSize.X
speakerLabel.Size = UDim2.fromOffset(0, 28)
speakerLabel.FontFace = FONT_BOLD
speakerLabel.TextSize = 20
speakerLabel.TextColor3 = ACCENT
speakerLabel.LayoutOrder = 1
speakerLabel.ZIndex = 7
speakerLabel.Parent = plate

local tagLabel = Instance.new("TextLabel")
tagLabel.BackgroundTransparency = 1
tagLabel.AutomaticSize = Enum.AutomaticSize.X
tagLabel.Size = UDim2.fromOffset(0, 28)
tagLabel.TextSize = 13
tagLabel.LayoutOrder = 2
tagLabel.ZIndex = 7
tagLabel.Parent = plate

local textLabel = Instance.new("TextLabel")
textLabel.BackgroundTransparency = 1
textLabel.ZIndex = 3
textLabel.Position = UDim2.new(0, 0, 0, 0)
textLabel.Size = UDim2.new(1, 0, 1, 0)
textLabel.FontFace = FONT
textLabel.TextSize = 20
textLabel.TextWrapped = true
textLabel.TextColor3 = INK
textLabel.TextXAlignment = Enum.TextXAlignment.Left
textLabel.TextYAlignment = Enum.TextYAlignment.Top
textLabel.Parent = box

local moreHint = Instance.new("TextLabel")
moreHint.BackgroundTransparency = 1
moreHint.ZIndex = 5
moreHint.AnchorPoint = Vector2.new(1, 1)
moreHint.Position = UDim2.new(1, 50, 1, 6)
moreHint.Size = UDim2.new(0, 200, 0, 18)
moreHint.FontFace = FONT
moreHint.TextSize = 14
moreHint.TextColor3 = DIM
moreHint.TextXAlignment = Enum.TextXAlignment.Right
moreHint.Text = "▼"
moreHint.Parent = box

local choiceFrame = Instance.new("Frame")
choiceFrame.BackgroundTransparency = 1
choiceFrame.AnchorPoint = Vector2.new(0.5, 1)
choiceFrame.Position = UDim2.new(0.5, 0, 1, -212)
choiceFrame.Size = UDim2.new(0.5, 0, 0, 0)
choiceFrame.AutomaticSize = Enum.AutomaticSize.Y
choiceFrame.Visible = false
choiceFrame.Parent = gui
local choiceLimit = sizeLimit:Clone()
choiceLimit.MaxSize = Vector2.new(640, math.huge)
choiceLimit.Parent = choiceFrame
local list = Instance.new("UIListLayout")
list.Padding = UDim.new(0, 6)
list.VerticalAlignment = Enum.VerticalAlignment.Bottom
list.SortOrder = Enum.SortOrder.LayoutOrder
list.Parent = choiceFrame

-- ending card
local ending = Instance.new("Frame")
ending.Size = UDim2.fromScale(1, 1)
ending.BackgroundColor3 = Color3.new(0, 0, 0)
ending.BackgroundTransparency = 1
ending.Visible = false
ending.ZIndex = 20
ending.Parent = gui
local endTitle = Instance.new("TextLabel")
endTitle.BackgroundTransparency = 1
endTitle.AnchorPoint = Vector2.new(0.5, 0.5)
endTitle.Position = UDim2.fromScale(0.5, 0.32)
endTitle.Size = UDim2.new(0.8, 0, 0, 60)
endTitle.FontFace = FONT_BOLD
endTitle.TextSize = 48
endTitle.TextTransparency = 1
endTitle.ZIndex = 21
endTitle.Parent = ending
local endText = Instance.new("TextLabel")
endText.BackgroundTransparency = 1
endText.AnchorPoint = Vector2.new(0.5, 0)
endText.Position = UDim2.fromScale(0.5, 0.42)
endText.Size = UDim2.new(0.6, 0, 0.45, 0)
endText.FontFace = FONT
endText.TextSize = 22
endText.TextWrapped = true
endText.TextColor3 = INK
endText.TextYAlignment = Enum.TextYAlignment.Top
endText.TextTransparency = 1
endText.ZIndex = 21
endText.Parent = ending

---------------------------------------------------------------------------
-- Input (Input Action System: works on keyboard, gamepad; box/buttons cover touch)
---------------------------------------------------------------------------
local context = Instance.new("InputContext")
context.Name = "DialogueContext"
context.Priority = 1000
context.Sink = true -- while talking, Space/A don't also jump
context.Enabled = false
context.Parent = player:WaitForChild("PlayerScripts")

local function makeAction(name: string, keys: { Enum.KeyCode }): InputAction
	local action = Instance.new("InputAction")
	action.Name = name
	for _, key in keys do
		local binding = Instance.new("InputBinding")
		binding.KeyCode = key
		binding.Parent = action
	end
	action.Parent = context
	return action
end

local continueAction = makeAction("Continue", { Enum.KeyCode.Space, Enum.KeyCode.Return, Enum.KeyCode.E, Enum.KeyCode.ButtonA })
local leaveAction = makeAction("Leave", { Enum.KeyCode.Escape, Enum.KeyCode.ButtonB })
local numberKeys = { Enum.KeyCode.One, Enum.KeyCode.Two, Enum.KeyCode.Three, Enum.KeyCode.Four, Enum.KeyCode.Five }
local choiceActions = {}
for i, key in numberKeys do
	choiceActions[i] = makeAction("Choice" .. i, { key })
end

---------------------------------------------------------------------------
-- Dialogue display
---------------------------------------------------------------------------
local open = false
local typing = false
local skipTyping = false
local currentChoices: { string }? = nil
local waitingForServer = false
local blur = Lighting:FindFirstChild("DialogueBlur") :: BlurEffect?

---------------------------------------------------------------------------
-- Themes: every character gets their own look
---------------------------------------------------------------------------
local theme = Themes.get(nil)
local themeId: string? = ""
local animateDecor: ((number, number) -> ())? = nil

local function applyTheme(npcId: string?)
	if npcId == themeId then
		return
	end
	themeId = npcId
	theme = Themes.get(npcId)
	backGradient.Color = ColorSequence.new(theme.bg, theme.bg2)
	backCorner.CornerRadius = UDim.new(0, theme.corner)
	stroke.Color = theme.stroke
	stroke.Transparency = 0
	plate.BackgroundColor3 = theme.plate
	plateCorner.CornerRadius = UDim.new(0, math.min(theme.corner, 10))
	plateStroke.Color = theme.stroke
	speakerLabel.FontFace = theme.nameFont
	speakerLabel.TextColor3 = theme.plateInk or theme.name
	tagLabel.FontFace = theme.textFont
	tagLabel.TextColor3 = theme.plateInk or theme.dim
	tagLabel.Text = theme.tag or ""
	tagLabel.Visible = theme.tag ~= nil
	textLabel.FontFace = theme.textFont
	textLabel.TextSize = theme.textSize
	moreHint.TextColor3 = theme.name
	decorLayer:ClearAllChildren()
	animateDecor = Themes.buildDecor(theme, decorLayer)
end
applyTheme(nil)

local decorClock = 0
RunService.RenderStepped:Connect(function(dt)
	if not holder.Visible then
		return
	end
	decorClock += dt
	if animateDecor then
		animateDecor(dt, decorClock)
	end
	-- the continue arrow bobs
	moreHint.Position = UDim2.new(1, 50, 1, 6 + math.sin(decorClock * 4) * 2)
end)

---------------------------------------------------------------------------
-- Typing sound: a soft typewriter key, pitched a little per character
---------------------------------------------------------------------------
local keys: { AudioPlayer } = {}
task.spawn(function()
	local ui = SoundService:WaitForChild("HushfieldAudio", 20)
	ui = ui and ui:WaitForChild("UI", 10)
	if not ui then
		return
	end
	for _, p in ui:GetChildren() do
		if p:IsA("AudioPlayer") and p.Name:match("^Key%d") then
			table.insert(keys, p)
		end
	end
end)
local keyIndex = 0
local clickRng = Random.new()
local function click()
	if #keys == 0 then
		return
	end
	keyIndex = keyIndex % #keys + 1
	local p = keys[keyIndex]
	p.PlaybackSpeed = theme.clickPitch * clickRng:NextNumber(0.9, 1.1)
	p.Volume = clickRng:NextNumber(0.22, 0.32)
	p.TimePosition = 0
	p:Play()
end

local function setBlur(size: number)
	if blur then
		TweenService:Create(blur, TweenInfo.new(0.4), { Size = size }):Play()
	end
end

local function clearChoices()
	for _, c in choiceFrame:GetChildren() do
		if c:IsA("GuiButton") then
			c:Destroy()
		end
	end
	choiceFrame.Visible = false
end

local function send(action: string, arg: any?)
	if waitingForServer then
		return
	end
	waitingForServer = true
	remote:FireServer(action, arg)
end

local function choose(index: number)
	if not open or typing or not currentChoices or not currentChoices[index] then
		return
	end
	clearChoices()
	send("advance", index)
end

local function showChoices(choices: { string })
	clearChoices()
	for i, label in choices do
		local b = Instance.new("TextButton")
		b.Name = "Choice" .. i
		b.LayoutOrder = i
		b.AutoButtonColor = false
		b.Size = UDim2.new(1, 0, 0, 0)
		b.AutomaticSize = Enum.AutomaticSize.Y
		b.BackgroundColor3 = theme.bg
		b.BackgroundTransparency = 0.08
		b.FontFace = theme.textFont
		b.TextSize = theme.textSize - 1
		b.TextWrapped = true
		b.RichText = true
		b.TextColor3 = theme.ink
		b.TextXAlignment = Enum.TextXAlignment.Left
		local function render(hot: boolean)
			local c = if hot then theme.name else theme.dim
			b.Text = string.format('<font color="#%s">%d</font>   %s', c:ToHex(), i, label)
		end
		render(false)
		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(0, math.min(theme.corner, 10))
		corner.Parent = b
		local p = Instance.new("UIPadding")
		p.PaddingLeft = UDim.new(0, 16)
		p.PaddingRight = UDim.new(0, 16)
		p.PaddingTop = UDim.new(0, 9)
		p.PaddingBottom = UDim.new(0, 9)
		p.Parent = b
		local s = Instance.new("UIStroke")
		s.Color = theme.stroke
		s.Transparency = 0.5
		s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		s.Parent = b
		-- slide in one after another
		b.Position = UDim2.fromOffset(-12, 0)
		b.TextTransparency = 1
		task.delay(0.05 * i, function()
			TweenService:Create(b, TweenInfo.new(0.25, Enum.EasingStyle.Quad), { TextTransparency = 0 }):Play()
		end)
		b.MouseEnter:Connect(function()
			render(true)
			b.TextColor3 = theme.name
			TweenService:Create(s, TweenInfo.new(0.12), { Transparency = 0, Color = theme.name }):Play()
		end)
		b.MouseLeave:Connect(function()
			render(false)
			b.TextColor3 = theme.ink
			TweenService:Create(s, TweenInfo.new(0.12), { Transparency = 0.5, Color = theme.stroke }):Play()
		end)
		b.Activated:Connect(function()
			choose(i)
		end)
		b.Parent = choiceFrame
	end
	choiceFrame.Visible = true
end

---------------------------------------------------------------------------
-- Portrait sprite: the speaker's real R6 rig in a ViewportFrame (idle loop, talk animation, little hop while typing)
---------------------------------------------------------------------------
local HushAnims = require(ReplicatedStorage.Hushfield:WaitForChild("HushAnims"))
local slot = Instance.new("Frame")
slot.Name = "PortraitSlot"
slot.BackgroundTransparency = 1
slot.AnchorPoint = Vector2.new(0, 1)
slot.Size = UDim2.fromOffset(210, 250)
slot.Position = UDim2.new(0, 14, 0, -20)
slot.ZIndex = 2
slot.Visible = false
slot.Parent = holder
local portrait = Instance.new("ViewportFrame")
portrait.Name = "Portrait"
portrait.BackgroundTransparency = 1
portrait.Size = UDim2.fromScale(1, 1)
portrait.ZIndex = 2
portrait.Ambient = Color3.fromRGB(150, 118, 96)
portrait.LightColor = Color3.fromRGB(255, 196, 130)
portrait.LightDirection = Vector3.new(0.7, -0.35, 0.75)
portrait.Parent = slot
local pWorld = Instance.new("WorldModel")
pWorld.Parent = portrait
local pCam = Instance.new("Camera")
pCam.FieldOfView = 30
pCam.CFrame = CFrame.lookAt(Vector3.new(0, 1.05, -6.4), Vector3.new(0, 1.05, 0))
portrait.CurrentCamera = pCam
pCam.Parent = portrait

local pName: string? = nil
local pIdle: AnimationTrack?, pTalk: AnimationTrack? = nil, nil
local pTalking = false

local function loadTrack(animator: Animator, name: string, priority: Enum.AnimationPriority): AnimationTrack?
	local id = HushAnims.resolve(name)
	if not id then
		return nil
	end
	local a = Instance.new("Animation")
	a.AnimationId = id
	local ok, t = pcall(function()
		return animator:LoadAnimation(a)
	end)
	if not ok then
		return nil
	end
	t.Looped = true
	t.Priority = priority
	return t
end

local function setTalking(on: boolean)
	pTalking = on
	if pTalk and pIdle then
		if on then
			pIdle:Stop(0.2)
			pTalk:Play(0.2)
		else
			pTalk:Stop(0.3)
			pIdle:Play(0.3)
		end
	end
end

local function setPortrait(npcId: string?, speaker: string)
	if speaker == "" or not npcId then
		slot.Visible = false
		return
	end
	local chars = workspace:FindFirstChild("Hushfield") and workspace.Hushfield:FindFirstChild("Characters")
	local src = chars and (chars:FindFirstChild(speaker) or chars:FindFirstChild(npcId))
	if not src then
		slot.Visible = false
		return
	end
	if pName ~= src.Name then
		pName = src.Name
		pWorld:ClearAllChildren()
		pIdle, pTalk = nil, nil
		local ok, clone = pcall(function()
			return src:Clone()
		end)
		if not ok or not clone then
			slot.Visible = false
			pName = nil
			return
		end
		for _, d in clone:GetDescendants() do
			if d:IsA("Script") or d:IsA("LocalScript") or d:IsA("ProximityPrompt") or d:IsA("BillboardGui") or d:IsA("Sound") then
				d:Destroy()
			elseif d:IsA("BasePart") then
				d.Anchored = false
			end
		end
		local hrp = clone:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not hrp then
			slot.Visible = false
			pName = nil
			return
		end
		hrp.Anchored = true
		clone:PivotTo(CFrame.new(0, 0, 0) * CFrame.Angles(0, math.rad(-22), 0)) -- three-quarter turn toward the box
		clone.Parent = pWorld
		local hum = clone:FindFirstChildOfClass("Humanoid")
		local animator = hum and hum:FindFirstChildOfClass("Animator")
		if animator then
			for _, t in animator:GetPlayingAnimationTracks() do
				t:Stop(0)
			end
			pIdle = loadTrack(animator, "HushIdle", Enum.AnimationPriority.Idle)
			pTalk = loadTrack(animator, "HushTalk", Enum.AnimationPriority.Action)
			if pIdle then
				pIdle:Play(0)
			end
		end
	end
	if not slot.Visible then
		slot.Visible = true
		slot.Position = UDim2.new(0, -26, 0, -20)
		TweenService:Create(slot, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = UDim2.new(0, 14, 0, -20) }):Play()
	end
end

-- choices sit to the right of the portrait, aligned with the box's right edge
choiceFrame.AnchorPoint = Vector2.new(1, 1)
choiceLimit.MinSize = Vector2.new(200, 0)
RunService.RenderStepped:Connect(function()
	if not choiceFrame.Visible then
		return
	end
	local right = holder.AbsolutePosition.X + holder.AbsoluteSize.X
	local w = math.min(640, holder.AbsoluteSize.X - (if slot.Visible then 240 else 0))
	choiceFrame.Position = UDim2.new(0, right, 1, -212)
	choiceFrame.Size = UDim2.new(0, w, 0, 0)
end)

local portraitClock = 0
RunService.RenderStepped:Connect(function(dt)
	if not slot.Visible then
		return
	end
	portraitClock += dt
	local y = if pTalking then -math.abs(math.sin(portraitClock * 9)) * 3 else math.sin(portraitClock * 1.6) * 1.2
	portrait.Position = UDim2.fromOffset(0, y)
end)

local function typeText(text: string)
	typing = true
	setTalking(true)
	skipTyping = false
	textLabel.Text = text
	local total = utf8.len(text) or #text
	textLabel.MaxVisibleGraphemes = 0
	local chars = {}
	for _, code in utf8.codes(text) do
		table.insert(chars, code)
	end
	local shown, clicked = 0, 0
	local carry = 0
	while shown < total and not skipTyping and open do
		carry += CHARS_PER_SEC * task.wait()
		local step = math.floor(carry)
		if step > 0 then
			carry -= step
			shown = math.min(total, shown + step)
			textLabel.MaxVisibleGraphemes = shown
			-- one key click for roughly every other letter; spaces are silent
			if shown - clicked >= 2 then
				clicked = shown
				local c = chars[shown]
				if c and c ~= 32 then
					click()
				end
			end
		end
	end
	textLabel.MaxVisibleGraphemes = -1
	typing = false
	setTalking(false)
end

local function openBox()
	if open then
		return
	end
	open = true
	holder.Visible = true
	holder.Position = UDim2.new(0.5, 0, 1, HOLDER_Y + 24)
	TweenService:Create(holder, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = UDim2.new(0.5, 0, 1, HOLDER_Y) }):Play()
	context.Enabled = true
	ProximityPromptService.Enabled = false
	setBlur(6)
end

local function closeBox()
	open = false
	typing = false
	setTalking(false)
	currentChoices = nil
	holder.Visible = false
	clearChoices()
	context.Enabled = false
	ProximityPromptService.Enabled = true
	setBlur(0)
end

local function onContinue()
	if not open then
		return
	end
	if typing then
		skipTyping = true
		return
	end
	if currentChoices then
		return -- must pick a choice
	end
	send("advance")
end

box.Activated:Connect(onContinue)
continueAction.Pressed:Connect(onContinue)
leaveAction.Pressed:Connect(function()
	if open then
		send("leave")
	end
end)
for i, action in choiceActions do
	action.Pressed:Connect(function()
		choose(i)
	end)
end

local function showEnding(data)
	closeBox()
	ProximityPromptService.Enabled = false
	ending.Visible = true
	endTitle.Text = data.title
	endTitle.TextColor3 = data.color or INK
	endText.Text = data.text
	TweenService:Create(ending, TweenInfo.new(2.5), { BackgroundTransparency = 0 }):Play()
	task.wait(2.5)
	TweenService:Create(endTitle, TweenInfo.new(2), { TextTransparency = 0 }):Play()
	task.wait(1.5)
	TweenService:Create(endText, TweenInfo.new(2.5), { TextTransparency = 0 }):Play()
	task.wait(9)
	for _, inst in { endTitle, endText } do
		TweenService:Create(inst, TweenInfo.new(1.5), { TextTransparency = 1 }):Play()
	end
	task.wait(1.5)
	TweenService:Create(ending, TweenInfo.new(2), { BackgroundTransparency = 1 }):Play()
	task.wait(2)
	ending.Visible = false
	ProximityPromptService.Enabled = true
end

remote.OnClientEvent:Connect(function(kind: string, data: any)
	waitingForServer = false
	if kind == "show" then
		applyTheme(data.npcId)
		openBox()
		clearChoices()
		currentChoices = data.choices
		local speaker = data.speaker or ""
		setPortrait(data.npcId, speaker)
		speakerLabel.Text = string.upper(speaker)
		plate.Visible = speaker ~= "" -- narration has no nameplate
		textLabel.TextColor3 = if speaker ~= "" then theme.ink else theme.dim -- narration is dimmer
		moreHint.Visible = false
		typeText(data.text)
		if not open then
			return
		end
		if data.choices then
			showChoices(data.choices)
		else
			moreHint.Visible = true
		end
	elseif kind == "close" then
		closeBox()
	elseif kind == "ending" then
		task.spawn(showEnding, data)
	end
end)

---------------------------------------------------------------------------
-- Custom talk prompts (ProximityPrompt.Style = Custom)
---------------------------------------------------------------------------
local function keyLabel(prompt: ProximityPrompt): string
	local pref = UserInputService.PreferredInput
	if pref == Enum.PreferredInput.Touch then
		return "TAP"
	elseif pref == Enum.PreferredInput.Gamepad then
		return UserInputService:GetStringForKeyCode(prompt.GamepadKeyCode)
	end
	return UserInputService:GetStringForKeyCode(prompt.KeyboardKeyCode)
end

local promptGuis: { [ProximityPrompt]: BillboardGui } = {}

ProximityPromptService.PromptShown:Connect(function(prompt: ProximityPrompt)
	if prompt.Style ~= Enum.ProximityPromptStyle.Custom then
		return
	end
	local bb = Instance.new("BillboardGui")
	bb.Name = "HushfieldPrompt"
	bb.Adornee = prompt.Parent :: any
	bb.Size = UDim2.fromOffset(240, 44)
	bb.StudsOffsetWorldSpace = Vector3.new(0, 3.5, 0)
	bb.AlwaysOnTop = true
	bb.Active = true
	local b = Instance.new("TextButton")
	b.Size = UDim2.fromScale(1, 1)
	b.BackgroundTransparency = 1
	b.FontFace = FONT
	b.TextSize = 18
	b.TextColor3 = INK
	b.TextStrokeTransparency = 0.4
	local obj = if prompt.ObjectText ~= "" then "  ·  " .. prompt.ObjectText else ""
	b.Text = "[" .. keyLabel(prompt) .. "]  " .. prompt.ActionText .. obj
	b.Activated:Connect(function()
		prompt:InputHoldBegin()
		prompt:InputHoldEnd()
	end)
	b.Parent = bb
	bb.Parent = gui
	promptGuis[prompt] = bb
end)

ProximityPromptService.PromptHidden:Connect(function(prompt: ProximityPrompt)
	local bb = promptGuis[prompt]
	if bb then
		bb:Destroy()
		promptGuis[prompt] = nil
	end
end)

-- if the character resets mid-conversation, tidy up
player.CharacterAdded:Connect(function()
	if open then
		closeBox()
	end
end)
