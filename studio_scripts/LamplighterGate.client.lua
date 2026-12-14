--[[
	HUSHFIELD — LamplighterGate
	The Lamplighter can't be talked to until June has mentioned Elm Row (`heardElmRow`).
	The talk prompt is switched off on this client only, so it follows each player's own story.
]]
local Players = game:GetService("Players")
local player = Players.LocalPlayer

local flags = player:WaitForChild("StoryFlags")
local chars = workspace:WaitForChild("Hushfield"):WaitForChild("Characters")
local walt = chars:WaitForChild("Lamplighter")

local function apply()
	local prompt = walt:FindFirstChildWhichIsA("ProximityPrompt", true)
	if prompt then
		prompt.Enabled = flags:GetAttribute("heardElmRow") == true
	end
end

flags:GetAttributeChangedSignal("heardElmRow"):Connect(apply)
walt.DescendantAdded:Connect(function(d)
	if d:IsA("ProximityPrompt") then
		task.defer(apply)
	end
end)
apply()
