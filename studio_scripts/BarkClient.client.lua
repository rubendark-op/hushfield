--[[
	HUSHFIELD — BarkClient
	Draws the short bubble above a resident's head when the server sends a bark.
	Hidden while a conversation box is open.
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local player = Players.LocalPlayer
local remote = ReplicatedStorage:WaitForChild("Hushfield"):WaitForChild("Bark") :: RemoteEvent

local FONT = Font.new("rbxasset://fonts/families/SpecialElite.json")
local INK = Color3.fromRGB(235, 224, 205)
local DIM = Color3.fromRGB(165, 150, 135)
local current: { [Model]: BillboardGui } = {}

local function dialogueOpen(): boolean
	local g = player.PlayerGui:FindFirstChild("HushfieldDialogue")
	local h = g and g:FindFirstChild("DialogueHolder")
	return h ~= nil and (h :: GuiObject).Visible
end

local function show(model: Model, text: string, opts: { quiet: boolean?, note: string? }?)
	if dialogueOpen() then
		return
	end
	local head = (model:FindFirstChild("Head") or model.PrimaryPart or model:FindFirstChildWhichIsA("BasePart", true)) :: BasePart?
	if not head then
		return
	end
	opts = opts or {}
	if current[model] then
		current[model]:Destroy()
	end
	local bb = Instance.new("BillboardGui")
	bb.Name = "Bark"
	bb.Adornee = head
	bb.Size = UDim2.fromOffset(340, 140)
	bb.StudsOffsetWorldSpace = Vector3.new(0, 2.4, 0)
	bb.MaxDistance = 45
	bb.LightInfluence = 0
	bb.Parent = player.PlayerGui
	current[model] = bb

	local frame = Instance.new("Frame")
	frame.AnchorPoint = Vector2.new(0.5, 1)
	frame.Position = UDim2.fromScale(0.5, 1)
	frame.AutomaticSize = Enum.AutomaticSize.XY
	frame.Size = UDim2.fromOffset(0, 0)
	frame.BackgroundColor3 = Color3.fromRGB(20, 14, 16)
	frame.BackgroundTransparency = 1
	frame.Parent = bb
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 10)
	corner.Parent = frame
	local stroke = Instance.new("UIStroke")
	stroke.Color = Color3.fromRGB(255, 160, 90)
	stroke.Transparency = 1
	stroke.Thickness = 1.2
	stroke.Parent = frame
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 12), UDim.new(0, 12)
	pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 7), UDim.new(0, 7)
	pad.Parent = frame
	local size = Instance.new("UISizeConstraint")
	size.MaxSize = Vector2.new(320, 120)
	size.Parent = frame
	local list = Instance.new("UIListLayout")
	list.Padding = UDim.new(0, 2)
	list.Parent = frame

	local function label(t: string, color: Color3, sz: number, order: number)
		local l = Instance.new("TextLabel")
		l.BackgroundTransparency = 1
		l.AutomaticSize = Enum.AutomaticSize.XY
		l.Size = UDim2.fromOffset(0, 0)
		l.FontFace = FONT
		l.TextSize = sz
		l.TextColor3 = color
		l.TextWrapped = true
		l.TextTransparency = 1
		l.Text = t
		l.LayoutOrder = order
		l.Parent = frame
		return l
	end
	local labels = { label(text, if opts.quiet then DIM else INK, if opts.quiet then 15 else 17, 1) }
	if opts.note then
		table.insert(labels, label(opts.note, DIM, 13, 2))
	end

	local fade = TweenInfo.new(0.35)
	TweenService:Create(frame, fade, { BackgroundTransparency = 0.2 }):Play()
	TweenService:Create(stroke, fade, { Transparency = 0.45 }):Play()
	for _, l in labels do
		TweenService:Create(l, fade, { TextTransparency = 0 }):Play()
	end
	task.delay(3 + #text * 0.045, function()
		if current[model] ~= bb or not bb.Parent then
			return
		end
		local out = TweenInfo.new(0.5)
		TweenService:Create(frame, out, { BackgroundTransparency = 1 }):Play()
		TweenService:Create(stroke, out, { Transparency = 1 }):Play()
		for _, l in labels do
			TweenService:Create(l, out, { TextTransparency = 1 }):Play()
		end
		task.wait(0.55)
		if current[model] == bb then
			current[model] = nil
		end
		bb:Destroy()
	end)
end

remote.OnClientEvent:Connect(function(kind: string, model: Model, text: string, opts)
	if kind == "bark" and typeof(model) == "Instance" and model:IsA("Model") then
		show(model, text, opts)
	end
end)
