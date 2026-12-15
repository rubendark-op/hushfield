# Hushfield sound audit, 2026-12-15

Every sound was played through Roblox's AudioAnalyzer in a playtest and measured. Spectrograms: `before/` and `after/` (one PNG each, plus `_sheet*.png`).
Loudness is approximate LUFS at the sound's own volume, right beside it, before distance and walls. Harsh = share of heard energy in 2-6.5 kHz.

## Found
- Character themes played flat in 2D at about -20 to -29 LUFS, 17 dB or more over most of the town.
- Too loud or shrill: booth ring, far bell, elevator groan, garage chain, east chimes, swing, radio static.
- Practically silent: wind, crickets, door opening, bulb buzz.
- One footstep clip, always its first step, on every surface.
- Bug: themes never rose during conversation (`Talking` is a number, the script tested for true).
- Bug: town music was stuck at 40% (the dialogue check was always on).

## Changed
- `ReplicatedStorage.Hushfield.SoundMix`: one table with volume, pitch and EQ for every sound. Edit here.
- `SoundKit`: builds each sound as player -> EQ -> 3D emitter. Roblox acoustic simulation is on (walls muffle, rooms echo).
- `WorldAudio`: station music comes from 10 radios, crickets from grass patches, the train from the end of the line; wind is muffled under a roof.
- `CharacterThemes`: the radio beside a character drifts to their theme. 7 small radios added in `Workspace.Hushfield.Radios`.
- Footsteps use all four steps in the clip, with separate EQ per surface. Doors use the same system.
- Still 2D: notebook paper, typing clicks, wind and the low drone.

## Not changed or not checked
- Default jump, land, fall and climb sounds. `KeyAlt` is in the game but nothing plays it.
- Booth ring, far bell, doors and the train horn were measured as clips, not triggered in play.
- Footsteps are still the built-in Roblox clip: no licensed recordings were found on the Creator Store.

## Undo
Restore the scripts and `HushfieldAudio` from `ServerStorage.Backup_preSoundAudit`, delete `WorldAudio`, `SoundKit`, `SoundMix` and `Workspace.Hushfield.Radios`, and turn off `SoundService.AcousticSimulationEnabled`. Or revert to place version 168.

## Numbers
| Sound | LUFS before | after | Harsh before | after | Centre Hz before | after |
|---|---|---|---|---|---|---|
| AllAlone | -31.2 | -25.2 | 0% | 0% | 628 | 674 |
| BoothRing | -21.4 | -22.8 | 74% | 51% | 3312 | 1611 |
| ChimesEast | -42.7 | -32.9 | 23% | 82% | 6534 | 4350 |
| ChimesWest | -45.4 | -32.4 | 43% | 40% | 1231 | 1333 |
| Crickets | -61.7 | -36.3 | 68% | 88% | 219 | 5852 |
| CruiserRadio | -44.7 | -31.2 | 5% | 4% | 1018 | 1077 |
| DepotCreak | -43.5 | -31.4 | 28% | 17% | 869 | 731 |
| DinerDishes | -36.0 | -30.3 | 15% | 23% | 1187 | 1388 |
| DinerHum | -49.8 | -36.1 | 7% | 6% | 281 | 434 |
| DinerPan | -38.3 | -31.3 | 20% | 16% | 1069 | 774 |
| DockWater | -41.8 | -32.4 | 22% | 26% | 320 | 717 |
| DoorOpen | -58.2 | -32.3 | 69% | 63% | 3203 | 2157 |
| DoorShut | -43.7 | -28.4 | 33% | 22% | 1824 | 1625 |
| ElevatorGroan | -30.6 | -28.1 | 1% | 1% | 212 | 243 |
| EternalIce | -44.3 | -26.8 | 0% | 0% | 638 | 632 |
| FarBell | -29.3 | -25.6 | 39% | 15% | 1308 | 958 |
| FieldWind | -63.1 | -40.1 | 2% | 7% | 40 | 52 |
| GarageChain | -35.1 | -31.0 | 25% | 50% | 8524 | 3487 |
| GazeboCreak | -43.2 | -31.0 | 26% | 19% | 858 | 709 |
| Key | -36.1 | -37.0 | 50% | 38% | 554 | 639 |
| LampBuzz | -49.8 | -38.1 | 7% | 6% | 281 | 431 |
| LampHouseHum | -40.2 | -32.9 | 0% | 0% | 158 | 152 |
| Laundromat | -42.5 | -33.0 | 3% | 4% | 155 | 177 |
| MemorialWater | -48.3 | -34.6 | 10% | 10% | 189 | 454 |
| OminousPiano | -36.5 | -24.9 | 0% | 0% | 273 | 410 |
| PageTurn | -36.6 | -36.5 | 58% | 43% | 1904 | 1454 |
| QuestDone | -42.6 | -36.5 | 40% | 40% | 3124 | 1578 |
| QuestNew | -37.8 | -36.5 | 58% | 45% | 1904 | 1458 |
| RadioStatic | -44.2 | -36.4 | 50% | 30% | 1620 | 1357 |
| RememberingYou | -37.2 | -25.0 | 0% | 0% | 507 | 534 |
| SchoolChalk | -42.6 | -31.5 | 40% | 39% | 3124 | 1554 |
| Step_Cobble | -42.0 | -30.0 | 4% | 34% | 206 | 576 |
| Step_Grass | -42.0 | -33.4 | 4% | 11% | 206 | 221 |
| Step_Gravel | -42.0 | -31.2 | 4% | 44% | 206 | 861 |
| Step_Metal | -42.0 | -32.1 | 4% | 47% | 206 | 1092 |
| Step_Road | -42.0 | -31.2 | 4% | 4% | 206 | 218 |
| Step_Wood | -42.0 | -30.4 | 4% | 9% | 206 | 184 |
| Swing | -42.3 | -33.4 | 39% | 29% | 5768 | 1357 |
| Theme_Agnes | -21.2 | -20.8 | 3% | 1% | 874 | 862 |
| Theme_Hank | -21.2 | -22.1 | 21% | 7% | 768 | 653 |
| Theme_Hollis | -23.3 | -22.9 | 30% | 12% | 761 | 669 |
| Theme_Mabel | -20.5 | -21.0 | 1% | 1% | 398 | 524 |
| Theme_RayDot | -22.2 | -21.1 | 21% | 8% | 703 | 805 |
| Theme_Theo | -25.2 | -21.9 | 22% | 20% | 449 | 504 |
| Theme_Wen | -29.4 | -20.7 | 4% | 4% | 275 | 341 |
| TowerGroan | -33.6 | -28.9 | 2% | 1% | 644 | 607 |
| TrainHorn | -44.0 | -31.3 | 9% | 2% | 1205 | 924 |
