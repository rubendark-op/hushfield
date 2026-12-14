--[[
	HUSHFIELD — BoothRing
	The phone booth only rings for outsiders. Once you've met Pearl and walk up to the booth, it rings
	(bubble over the booth) and sets `boothRinging`; Pearl's next conversation opens with the call (DialogueData Pearl.ring).
	`answeredBooth` is set by that scene, which ends the ringing for this loop.
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local StoryState = require(ServerStorage.Hushfield.StoryState)
local bark = ReplicatedStorage:WaitForChild("Hushfield"):WaitForChild("Bark") :: RemoteEvent
local booth = workspace:WaitForChild("Hushfield"):WaitForChild("Town"):WaitForChild("Props"):WaitForChild("PhoneBooth") :: Model

local RANGE = 14
local lastRing: { [Player]: number } = {}

while true do
	task.wait(1)
	local center = booth:GetPivot().Position
	for _, player in Players:GetPlayers() do
		local hrp = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not hrp or (hrp.Position - center).Magnitude > RANGE then
			continue
		end
		if not (StoryState.get(player, "metPearl") or workspace:GetAttribute("BoothDebug")) or StoryState.get(player, "answeredBooth") then -- BoothDebug: testing aid
			continue
		end
		if not StoryState.get(player, "boothRinging") then
			StoryState.set(player, "boothRinging", true)
		end
		local now = os.clock()
		if now - (lastRing[player] or 0) >= 7 then
			lastRing[player] = now
			bark:FireClient(player, "bark", booth, "*ring... ring...*", { quiet = true })
		end
	end
end
