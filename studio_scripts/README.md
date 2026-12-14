# studio_scripts

Reference copies of the live Roblox Studio scripts for the dialogue pass (place version 67).
**Studio is the source of truth**; these files are exports, so edit in Studio and re-export.

| File | Studio path |
|---|---|
| `DialogueData.lua` | ServerStorage.Hushfield.DialogueData (all 14 residents + tape + memorial, from DIALOGUE.md draft 3) |
| `StoryState.lua` | ServerStorage.Hushfield.StoryState (adds `looped` and `ended<Ending>` flags for June's ladder) |
| `DialogueServer.server.lua` | ServerScriptService.DialogueServer (unchanged this pass) |
| `DialogueClient.client.lua` | StarterPlayer.StarterPlayerScripts.DialogueClient (adds the portrait sprite) |
| `BarkData.lua`, `BarkServer.server.lua`, `BarkClient.client.lua` | ServerStorage.Hushfield / ServerScriptService / StarterPlayerScripts (proximity bark bubbles) |
| `BoothRing.server.lua` | ServerScriptService.BoothRing (phone booth rings for outsiders, sets `boothRinging`) |
| `LamplighterGate.client.lua` | StarterPlayerScripts.LamplighterGate (Lamplighter prompt off until `heardElmRow`) |

Known gaps: nothing sets `caughtByDimmer` (no Dimmer exists in the place yet); no phone-ring sound.
