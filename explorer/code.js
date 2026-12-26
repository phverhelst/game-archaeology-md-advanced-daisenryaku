/* Catalogue of the program and map of the cartridge: addresses, names and roles. No game data. */
(function (root) {
'use strict';
const rows = s => s.trim().split('\n').map(l => l.split('|'));
/* address | state | name | role — V: rewritten or executed, then compared with the game; R: read in the code; ?: role uncertain */
const ROUTINES = rows(`
200|R|Boot|Entry point at power-on.
224|R|Initialise|Sega's start-up program: TMSS lock, processors, video memory.
3f2|V|LoadSoundDriver|Copies the Z80 music driver and its tables, then starts it.
478|V|LoadSecondDriver|Loads the driver of the recorded sounds, bank $C8000.
4d6|V|LoadUnusedSound|The same, bank $D0000. Nothing calls it.
18ee|R|AnimatedText|Writes a line in Japanese, letter by letter.
1912|R|Pause2s|Waits 120 frames.
191c|R|Pause1s|Waits 60 frames.
1926|R|Pause82|Waits 82 frames.
195c|R|ClearEndingText|Clears the text lines of the ending screen ($151E).
1bb0|R|Credits|Displays one card of the credits.
1ccc|R|TextSlideRight|Animation: a text comes in from the left.
1cee|R|TextSlideLeft|Animation: a text comes in from the right.
1d1c|R|SlideCard|Credits: pushes the card by 4 dots per frame.
2006|R|MissionScene|Presentation of the mission before a scenario.
20ec|R|ShowMission|Displays the map of Europe and the text of the mission.
23f4|R|MissionMap|Loads the scenario's map of Europe.
2460|R|MissionArrows|Places the arrows of the offensive.
24d4|R|ArrowStart|Animation: an arrow waits for its turn.
24f0|R|ArrowBlink|Animation: the arrow blinks, then stays.
281e|R|CopyRectangle|Copies a block of cells into a screen plane.
2834|R|CopyRectangleFront|Copies a block with high priority. Nothing calls it.
284e|R|CopyWords|Copies D0 + 1 words.
2856|R|ClearRectangle|Clears a block of cells.
286e|R|ClearBothPlanes|Clears both screen planes.
2888|R|ClearPlaneA|Clears the screen plane at $FF8000.
289e|R|ClearSprites|Clears the object memory.
342a|R|FadeWhite|Raises the colours in four steps.
34a2|R|FadeWhiteReverse|Brings the colours back down.
3512|R|AnimateObjects|Animates the 80 objects of the presentation screens.
355e|R|MoveObject|Adds its speed to an object, switches it off if it leaves.
35d6|R|DrawObject|Adds an object's sprites to the list.
3644|R|NextImage|Moves to the next image of the animation.
36a0|R|ClearObjects|Clears the object table.
36b6|R|FillPlane|Fills a rectangle with one pattern. Nothing calls it.
36da|R|Kosinski|A fourth decompressor, which nothing calls.
4fc0|R|InitVideo|Sets up the video chip.
503c|R|InitPads|Prepares the three ports.
5052|R|ClearVideo|Zeroes the 64 KB of video memory.
5072|R|SendPlane|Sends a screen plane. Nothing calls it.
50b2|R|SwapRectangle|Swaps a block with its backup, for windows.
50d4|R|FillRectangle|Fills a block of cells.
50f0|R|ReadPads|Reads both pads, 60 times per second.
511e|R|ReadPad|Reads one pad: buttons held and buttons pressed.
514e|R|FillVideo|Fills an area of video memory by DMA.
518c|R|Interrupt|60 times per second: sends palettes, sprites and patterns, reads the pads.
59be|R|ScrollRain|Scrolls the rain or snow over the map.
5ac6|R|WaitFrame|Raises flag $FF0120 and waits for the next interrupt.
5ae2|R|ForgetPads|Clears the buttons.
5af4|V|Random|Number sequence: seed at $FF0020, multiplied by 41 at each draw.
5b1e|V|PatternsToVideo|Decompresses patterns (Nemesis) to video memory.
5b30|V|PatternsToRam|The same, to work memory.
5b6a|R|NemesisPattern|Decodes a run of dots.
5c0e|R|NemesisTable|Builds the code table.
5c60|V|Tilemap|Decompresses a screen plane (Enigma).
5d26|R|EnigmaLiteral|Reads a cell written out in full.
5daa|R|EnigmaBits|Advances in the bit stream.
5dba|R|FadeIn|Brings the picture up in 21 steps.
5df2|R|FadeInStep|One step of the fade-in.
5e16|R|FadeColour|Brings a colour closer to its final value.
5e42|R|FadeOut|Darkens the picture in 21 steps.
5e5e|R|FadeOutStep|One step of the fade-out.
5e7a|R|DarkenColour|Darkens one colour.
5fda|R|SwapAC|Swaps buttons A and C, a setting kept in save memory.
603c|R|MenuContinue|CONTINUE: resumes a save.
6088|R|MenuCampaign|CAMPAIGN: starts the campaign at Case White.
60c0|R|DefaultSettings|Medium spotting, weather on, sound on.
60ea|R|MenuStandard|STANDARD: sets up a scenario of your choice.
627a|R|SetupStatus|Setup: opens 状況表.
62b8|R|SetupControls|Setup: opens 操作.
62cc|R|SetupSound|Setup: opens サウンド.
62da|R|SetupSpotting|Setup: opens 索敵.
62e8|R|SetupWeather|Setup: opens 天候.
62f6|R|SetupSystem|Setup: opens システム.
6304|R|OpenEditor|エディト: the hidden editor.
632e|R|StartGame|開始: starts the game and removes absent sides.
63c0|R|ChooseScenario|ロード: list of the 44 scenarios.
6488|V|LoadScenario|Loads a scenario; in campaign, goes through NextArmy.
64f0|R|CopyRecord|Copies the scenario record and decompresses its map.
66f0|R|ScenarioRow|Writes one row of that list.
6758|R|PlaceStartingUnits|Creates the units planned by the scenario.
6820|R|SkipStartingUnits|Skips the player's list: in campaign they keep their army.
6832|V|NextArmy|Keeps the surviving units, puts them in reserve and restores them.
68e0|R|ClearUnits|Clears D7 + 1 units.
690c|R|RestoreUnits|Between two scenarios: reserve, free refuel and replacements.
698e|R|EditorScreen|設定: names, nations, quotas, funds, alliances, date, length, climate.
7b98|V|LZSS|Decompresses maps and texts, 4 KB window.
7c4e|R|DrawMenu|Displays the rows of a menu.
7cf8|R|MenuFromList|Adds the rows of a list to the menu.
7d22|R|MenuRow|Places a row and moves to the next.
7d40|R|SecretCode|Compares the buttons pressed with a secret sequence.
7d5e|R|ForgetChoice|Puts the menu cursor back at the start.
7d64|R|ChooseWithCancel|Choice in a menu, with cancel.
7d6a|R|Choose|Choice loop in a menu.
7f2e|R|MenuUp|Moves up one row.
7f6c|R|MenuDown|Moves down one row.
7f92|R|MenuLeft|Moves left.
7faa|R|MenuRight|Moves right.
7fd6|R|RedrawMenu|Rewrites the visible rows.
80be|R|ChosenRow|Finds the row under the cursor.
8104|R|LatinText|Writes a text in small characters.
8124|R|LatinText8|The same, for an 8-letter name.
8166|R|JapaneseText|Writes a text in large 16 × 16 characters.
81b8|R|TextCode|Reads one text code, over one or two bytes.
81fe|R|LoadSmallFont|Sends the small font to video memory.
820c|R|DrawCharacter|Turns a character into coloured patterns.
8284|R|LoadPalette|First colour, count, then the colours.
829a|R|PlaceWindow|Decompresses a frame and puts it on screen.
82c0|R|WriteSpaces|Clears a line of text by writing spaces over it.
82d8|R|JapaneseNumber|Writes a right-aligned number.
8338|R|CompactNumber|Writes a number in little space.
83ac|R|NumberToText|Converts a number to decimal digits.
842c|R|FindByte|Position of a byte in a list.
8444|R|SendBlock|Sends a block straight to the screen.
8480|R|CopyBlock|Copies a block of cells.
8496|R|CopyBlockMirrored|The same, flipped left to right.
84b8|R|WaitButton|Waits for the player's answer.
84e2|R|ReadButtons|Buttons pressed, A and C swapped according to the setting.
8510|R|ScreenAddress|Address of a text cell on screen.
8542|R|SideMusic|Starts the music of the side that plays.
8564|R|PlaySound|Leaves a sound number for the Z80, at $A01C0A.
8592|R|ClearScreen|Clears both planes.
869a|R|RingTurnStart|Plays the start-of-turn signal.
86be|R|MapLoop|Waits for the player on the map.
88c2|R|TurnSave|End of turn by save or modem.
899a|V|StartOfTurn|Surrounded capital, fuel of the planes, units ready to act.
8b1a|R|NewTurnScreen|Announces the side, the date and the weather.
8bd8|R|WriteJapaneseDate|Writes the date in large characters.
8c1a|R|NextSide|Moves to the next side; after the last one, changes the day.
8c5a|R|OpenTurn|Music, announcement, and map centred on the capital.
8c78|R|NextSideEditor|Editor: next side, without ending the day.
8cb0|R|HideComputerTurn|Hides the computer's turn if there is fog.
8cdc|R|NextDate|Advances the date by one day, leap years included.
8d5e|R|NewDay|End of the time limit, towns repaired by 10, date and weather.
8eba|R|ComputeWeather|Sets the weather and the state of the ground from the snow or mud accumulated.
8fb2|R|CentreCapital|Centres the map on the capital.
8fd0|R|CentreAndDraw|Centres on a unit and redraws its cell.
8fde|R|CentreUnit|Centres the map on a unit.
8fea|R|CentreCell|Centres the map on a cell.
909c|R|ShowCell|Scrolls the map to a cell.
90de|R|ShowCellSmoothly|The same, step by step.
90f0|R|CellVisible|Is this cell on screen?
915e|R|ScrollUp|Scrolls the map up.
91fa|R|ScrollDown|Scrolls the map down.
9298|R|ScrollLeft|Scrolls the map left.
9348|R|ScrollRight|Scrolls the map right.
93fc|R|OfferDevelopment|Offers a model to develop, at random, once its date is reached.
95b0|R|NationPlayed|Does a player lead this nation?
95e8|R|DevelopmentScreen|Screen of the model offered, with its price.
971e|R|RefuseDevelopment|Closes the screen.
972c|R|AcceptDevelopment|Pays for the development.
982c|R|StartingModels|At the start of a game, gives the models already out.
9868|R|NewModels|Makes available the models whose date has passed.
989a|V|PurchaseList|For each type, the models the side's nation can build.
9a06|V|ReadModel|State of a model: 0 to come, 1 available.
9a28|R|TickModel|Changes the state of a model.
9a52|R|MapInfo|Writes the information line under the map.
9bd8|R|WriteDate|Writes the date in small characters.
9c14|R|CellInfo|Terrain, protection and coordinates under the cursor.
9cae|R|TerrainName|Writes the name of the terrain.
9cc8|R|MoveCursor|Places the cursor and refreshes the information.
9cd8|R|PlaceCursor|Places the cursor on the hexagon.
9d90|R|LoadMapPatterns|Loads all the patterns of the map.
9e3c|R|RoadPatterns|Prepares the patterns with or without a grid.
9ee4|R|WriteIntent|During the computer's turn, writes the current pass.
9f0a|R|WriteNumber|Next to it, writes the unit's number.
9f38|R|MapScreen|Prepares the map screen: palettes, patterns, frame.
a0b8|R|InfoBar|Loads the information bar.
a0ee|R|DrawBar|Draws the bar and the weather picture.
a138|R|ClearPlanes|Clears the screen planes.
a192|R|CursorCell|Address of the cell under the cursor.
a1b4|R|UnitCell|Address of the chosen unit's cell.
a1d0|R|DurabilityBar|Draws the durability bar of a town.
a210|R|TerrainMenu|Editor: choice among 68 terrains.
a666|R|MainButton|Main button, depending on what is being done.
a686|R|SecondButton|Second button, depending on what is being done.
a6a6|R|NextUnit|Moves to the next unit that has not acted.
a9c2|R|UnitMenuFrame|Draws the menu frame, at the right height.
aa2a|V|MenuConditions|Computes which commands the unit can receive.
aada|R|CmdMove|Command 移動.
ab34|V|AdvanceUnit|Moves the unit along its path, ambushes included.
ad92|V|ReversePath|Rebuilds the path from the arrival.
ae40|R|CmdBomb|Command 爆撃.
b126|V|FindBombable|Marks the cells in reach that can be bombed.
b328|R|BombingScene|Shows the bombing and applies its damage.
b3fa|V|CmdCapture|Command 占領: damage to the town, experience, change of side; a side without a capital disappears.
b540|V|BreakAlliance|Attacking an ally breaks the alliance on both sides.
b56a|V|OtherCapital|Looks for the nearest fallback capital and moves the side there.
b616|V|EliminateSide|Wipes out a side, gives its towns to the winner, checks whether the game is over.
b730|R|VictoryScreen|Victory or defeat screen.
b80a|V|AllAllied|Are only allied sides left?
b83a|V|TownToTake|Is the cell another side's town?
b88c|R|CmdWorks|Command 工事.
bad6|V|OwnBuilding|Is the unit on one of its buildings?
bb1a|R|ReinforceBuilding|Works 建物増築.
bbda|V|ReinforceOptions|Prepares the possible reinforcements, 5 points at a time.
bc52|R|ReinforceRow|Writes points and price.
bc74|V|ApplyReinforcement|Pays and reinforces; the unit gains experience from it.
bcc8|V|RaiseFort|Works 要塞設置, 400.
bce8|V|RemoveFort|Works 要塞撤去, 100.
bd08|V|LayRail|Works 鉄道設置, 150.
bd52|V|RemoveRail|Works 鉄道撤去, 100.
bd72|R|ThrowBridge|Works 架橋工事, 300.
bd7a|V|PlaceBridge|Places the bridge on the chosen cell.
be5c|V|PlaceRoad|Works 道路設置, 100.
be7c|V|RebuildBuilding|Works 建物修復, 500.
bf24|V|WorksAI|Has works carried out by the computer.
bf66|V|ReinforceAI|Reinforces a building for the computer.
bfc6|V|CmdBoard|Command 搭載.
c062|R|CmdUnload|Command 降車, with the glider rule.
c246|V|UnitAboard|Finds a passenger from its number.
c302|R|CmdTakeOff|Command 発進.
c3d8|R|TakeOutPassenger|Makes the passenger the chosen unit.
c444|V|CanDrop|Is there a glider left, and does the terrain suit it?
c496|R|PassengerList|Prepares the list of passengers.
c51a|R|ChooseNeighbour|Chooses one of the six cells around.
c612|V|NeighbourCell|Coordinates of neighbour number D0.
c6ac|R|CmdConfirm|Command 決定: ends the unit's turn.
c6b0|R|FinishAction|End of the action; also lets the player interrupt the computer.
c706|V|MarkActed|Marks the unit as having acted.
c766|V|MovePassengers|Gives the passengers the transport's position.
c7b4|R|UnitWindow|Unit window, at the bottom of the screen.
c7da|R|UnitWeapons|Writes its weapons and ammunition.
c8a0|R|UnitSummary|Writes name, strength, movement, fuel.
c968|R|WriteStrength|Writes the strength, in colour if it is low.
c9b0|R|UnitRecord|Finds a unit's record in the cartridge.
c9c2|V|FlightFuel|A plane in flight burns at least half its speed.
ca00|V|TownDurability|Finds a town's points from its cell.
ca50|R|WeaponName|Writes the name of a weapon.
ca58|R|WeaponNameAddress|Finds the name of a weapon.
ca80|R|WriteAmmo|Writes a weapon's ammunition.
ca90|R|RememberUnit|Keeps a copy of the unit, to be able to cancel.
cad2|R|CmdMarch|Command 行軍.
cb20|R|SetMarch|設定: chooses the goal of the march.
cb70|R|ClearMarch|消去: forgets the goal.
cb88|R|CheckMarch|確認: shows the goal.
cc70|R|CmdPerformance|Command 性能.
cc7c|R|PerformanceScreen|Draws the 性能 sheet.
cf2a|R|SheetTitles|Writes the titles of the sheet.
d060|V|WeaponSheet|Prepares a weapon's values for display.
d176|R|ObstacleMessage|Displays error 47: an obstacle blocks the way.
d1bc|R|ErrorMessage|Error sound, then a window with one of the 49 messages.
d1e4|R|WaitMessage|Leaves a message up for 90 frames.
d1f4|R|MessageWindow|Displays a message in the same window.
d212|R|ChooseWeapon|Lets the player choose the attack weapon.
d326|R|WeaponRow|Writes a weapon of that list.
d3bc|R|CmdAttack|Command 攻撃.
da28|R|IndirectFire|Prepares a shot from a distance.
da5c|V|MissedShot|The shot falls beside: it hits a random neighbour.
db7e|R|ShotArrow|Shows the cell that was hit.
dbae|R|PrepareShooter|Fills in the combat record of one side.
dc22|R|PrepareTarget|Fills in the record of the one that does not retaliate.
dc6c|V|FireRounds|Fires all the rounds and removes the vehicles lost.
dd7e|V|ChooseRetaliation|Chooses the retaliation weapon.
dd82|V|BestAttack|Computer: best weapon against a target, and its damage.
de4a|V|CanAttack|Weather and type of weapon: is the attack allowed?
dea0|V|HitChance|Chance to hit from weapon, defence, experience and terrain.
deba|R|ComputeChance|Computes the chance to hit.
df4a|R|LaunchAttack|The computer shows both units, then attacks.
df82|R|AddExperience|Experience gained in combat.
dff8|V|CapExperience|Experience does not exceed 250.
e012|R|PassengerLosses|Spreads the losses among the passengers.
e0e0|R|ShowCombat|Should the combat be shown? According to REAL, AUTO or FAST.
e110|R|CmdLoadout|Command 武装.
e26c|R|NuclearLoadout|Does this loadout hold an atomic bomb?
e32a|R|DrawLoadout|Draws the ammunition of a loadout.
e38c|R|CmdResupply|Command 補給.
e3c2|V|ResupplyAtBase|Fuel, ammunition and replacements at a base, paid for.
e550|V|ResupplyPrice|Computes the price of the resupply.
e618|V|FillWeapon|Fills a weapon while there are funds left.
e686|V|SuitableBase|Checks that the cell is the right base for the unit.
e720|V|NeighbourSupplier|Looks for a supply truck or ship around.
e7e8|R|CmdRemove|Command 処分.
e81c|V|RemoveUnit|Takes the unit off the map.
e842|V|RemoveWithPassengers|Removes it with all its passengers.
e88c|R|CmdMerge|Command 合流.
edd4|V|MergeAI|Merges two units for the computer.
eddc|V|MergeAmmo|Ammunition after merging, for the four weapons.
ee02|V|MergeAverage|Average weighted by strength.
ee48|R|EvolutionsAI|The computer evolves its units.
eeb8|R|CmdEvolve|Command 進化.
ef30|R|CanEvolve|Enough experience, base, model and funds?
eff8|R|ChangeModel|Replaces the model, pays and fills the weapons.
f092|R|CmdImprove|Command 改良.
f3e8|V|UnitPicture|Displays the large picture of a unit.
f3f8|R|DrawUnitPicture|Decompresses and displays a unit's picture.
f52a|R|UnitDistance|Distance between two units.
f53a|V|CellDistance|Distance between two cells.
f6bc|R|TownIncome|Adds the durability of its towns and capitals to its funds.
f708|R|TownMenu|Town menu: deploy or build.
f78e|R|MenuWindow|Opens the small window of a menu.
f81c|R|ProductionScreen|Prepares the production screen.
f8ba|R|ProductionList|Fills the list of models to build.
fb78|R|ProductionRow|Draws a model with its small picture.
fc96|V|CreateUnit|Pays for and creates a brand new unit.
fd64|R|BuildOnMap|Creates the unit and shows it.
fdbe|R|ModelPage|Screen of the models of one type.
fe98|R|WholeMap|Overview of the map.
ff98|R|ViewUp|Moves the frame up.
ffa2|R|ViewDown|Moves the frame down.
ffb2|R|ViewLeft|Moves the frame left.
ffbc|R|ViewRight|Moves the frame right.
100ca|R|GeneralMenu|Map menu.
101a8|V|NearCapital|Cell less than 6 cells from the capital?
10502|R|Deploy|配置: takes a unit out of reserve.
10564|R|ConfirmRemoval|Asks before removing.
105a4|R|UnitsInReserve|Lists the reserve units that can come out here.
105fe|R|UnitList|部隊表: list of units.
10674|R|ListScreen|Loads the list screen.
106cc|R|ListFrame|Writes the column titles.
10778|R|SortMenu|Choice of the list order.
107fa|R|AllUnits|Prepares the full list.
10834|R|UnitsNotActed|Keeps those that have not acted.
1087e|R|SortByType|Sorts the list by type.
108f8|R|UnitRow|Writes one row of the list.
10b0e|R|ExperienceGrade|Turns experience into a letter, in steps of 50.
10b62|R|ListPassengers|Writes the types of the passengers.
10bc0|R|StatusMenu|Opens the status screen.
10bea|R|StatusScreen|状況表: sides, weather, curves.
10f2e|R|WriteWeather|Writes the weather and the accumulation.
10fe6|R|DrawCurve|Draws a curve of the status screen.
11096|R|TypeTable|Table of the number of units per type.
112c0|R|AutomaticMenu|全自動: settings of automatic play.
11428|R|RunAutomatic|Runs the automatic actions that are ticked.
11498|V|AutomaticWorks|Carries on with the reinforcement works.
11518|V|AutomaticCaptures|Carries on with the captures under way.
1159c|V|AutomaticRefuels|Resupplies everything that is on a base.
11652|V|AutomaticMarches|Moves the marching units forward.
11750|V|MarchStep|Chooses this turn's step.
117aa|R|SaveMenu|記録: save, load, surrender.
11860|R|SurrenderMenu|Asks before surrendering.
1189e|R|Surrender|Eliminates the player's side.
118f2|R|LoadGame|Reloads a game.
11946|R|RestoreGame|Puts the game back in memory, or reports that it is damaged.
119aa|R|ReadSave|Reads the save and checks its sums.
11aae|R|WriteSave|Writes the game, one byte in two.
11bb4|R|ReadLong|Reads four bytes of the save.
11bce|R|WriteLong|Writes four bytes.
11be8|R|ValidSignature|Checks the signature "SUPER DAISENRYAK…".
11c06|R|WriteSignature|Writes that signature.
11c66|R|ChooseSave|Choice of one of the saves.
11e2c|R|SoundMenu|サウンド: music and sounds.
12064|R|ControlsMenu|操作: player or computer for each side.
12234|R|ControlsRow|Writes NOT, USER or COM.
1226e|R|SpottingMenu|索敵: fog level.
12360|R|NextSpotting|Moves to the next level.
12386|R|WeatherMenu|天候: weather on or off.
1245a|R|SystemMenu|システム: combats, grid, sheets, retaliation.
125ee|R|FreeSlotInSide|Is there a slot left in the army?
12620|R|CursorUnit|Unit under the cursor.
12630|R|UnitOnCell|Unit standing on a cell.
126d2|V|ClearSpotting|Clears the spotting map.
126e4|V|ApplyFog|Hides or shows each unit depending on what the playing side sees.
12776|V|ComputeSpotting|Redoes the map of what the alliance sees, towns included.
1280a|V|SightRange|Spotting of a unit: 1 cell for a plane in bad weather, or a ship in a storm.
1284c|V|SeeAround|Marks every cell within a radius.
1287e|V|WalkRing|Goes round a ring of hexagons.
128c6|V|MarkSeen|Marks a cell as seen.
128fe|V|FogActive|Depending on the spotting level: no one, everyone, the player only or the computer only.
1293e|R|DrawUnits|Draws the units on screen.
12a30|R|UnitAtEdge|Draws a unit entering the screen.
12b3a|R|DrawUnit|Draws a unit, its side and its state.
12d00|R|UnitIcon|Sends the small picture of a unit.
12d4a|R|FindVisibleUnits|Sorts the units by screen cell.
12dc0|R|DrawCell|Redraws one cell of the map.
12eda|V|CellPatterns|Chooses the patterns of a cell: season, links, bridges.
1307a|R|Links|Compares a cell with its six neighbours.
130ac|R|BridgeDirection|Chooses the orientation of a bridge or port.
1342c|R|MiniaturePlane|Prepares the miniature map.
134ac|R|DrawMiniature|Draws the miniature map.
13518|R|MiniatureUnits|Adds the units to it.
136fa|R|LoadWholeMap|Loads the whole map.
137c6|R|MapScrolling|Sets the screen scrolling.
138c0|R|TerrainColours|One coloured dot per terrain.
1399e|R|EnlargePicture|Enlarges a picture. Overflows for the Me 163C, hence the crash.
13a9e|R|CosSin|Reads sine and cosine.
13cd2|R|AngleTo|Angle towards a point.
13e54|R|ShrinkPicture|Prepares the picture at the wanted size.
13eea|R|SendPicture|Sends the picture to video memory.
13f6e|R|SendPattern|Sends a pattern, flipped if needed.
14040|R|FlipDots|Reverses eight dots.
1405a|R|ScreenSprites|Prepares the sprite list from the objects.
14150|R|MoveSprite|Adds its speed to a combat object.
1416a|R|DrawSprite|Adds an object to the sprite list.
143bc|R|ShiftObjects|Shifts the objects when the map scrolls.
143e6|R|EmptyObjects|Frees every object.
1440c|R|EmptyUnitObjects|Frees the unit objects.
14432|R|TakeObject|Takes a free object.
14444|R|ReturnObject|Returns an object to the pool.
14456|R|CombatSky|Loads the sky for the weather.
144a4|?|WeaponEffect|Loads the pictures of a weapon's effect.
1459c|R|CombatUnit|Loads a unit's picture for the combat.
146be|R|InitiativeWindow|Shows who fires first.
149c4|R|PrepareCombatScene|Prepares the combat screen.
14cb0|R|CombatPause|Waits one second.
14cbe|R|OpenCombatScene|Clears the screen before the combat.
14d34|R|BombScene|Scene of a bombing.
14e5c|R|CombatScene|Runs the scene of a combat.
157e0|R|ChooseBackdrop|Joins the two half backdrops, table of 15 by 15.
15908|R|CombatBackdrop|Composes the left half, the defender's terrain.
159cc|R|CombatBackdropRight|Composes the right half, the attacker's terrain.
15a8c|R|BackdropPatterns|Loads the patterns and colours of a backdrop.
15ae8|R|BackdropVariant|Backdrop colours for rain, storm or snow.
15b10|R|BackdropPiece|Advances in the description of the backdrop.
15b2c|R|PlaceFormation|Places the attacker's vehicles, on the right.
15c64|R|PlaceEnemyFormation|Places the defender's, on the left.
15dd8|R|AirCombat|Is one of the two a plane?
15dfc|R|FireProjectile|A vehicle launches its projectile.
1626e|R|AimAtVehicle|Chooses the target of a projectile.
16628|R|ProjectileImage|Rotates the projectile's picture to its angle.
16bc0|R|CountLoss|Takes a vehicle off the displayed counter.
17378|R|AdvanceVehicleLeft|Moves a vehicle forward to the left.
1739e|R|AdvanceVehicleRight|Moves a vehicle forward to the right.
17564|V|StillObject|A plain return: object without movement.
17566|R|AtRandom|Draws a number for a movement.
193e2|V|ReachedCells|Computes every cell the unit can reach.
1940a|V|FreeDeparture|Makes the departure cell usable.
19420|V|SortCells|Once the reach is known: where to stop, board or attack.
19534|V|EnoughVehicles|Does the transport have enough vehicles? A land vehicle counts for two.
19564|V|CanBoardHere|Does the transport have a slot for it?
195ac|V|DropTerrain|Terrain allowed for unloading or dropping.
195f0|V|CountSlots|Counts the slots already taken.
19630|V|MarkNeighbours|Marks the cells from which this enemy can be attacked.
196e8|V|ControlZones|Marks the enemy zones of control.
19710|V|ControlZone|Zone of an enemy, if it can hurt the unit.
197de|V|Spread|Extends the cells reached, step by step.
19894|V|TryStep|Tries a step: cost, fuel, zone of control.
198e4|V|InitReach|Prepares the costs from the movement mode and the ground.
19962|V|SetDeparture|Starts from the unit's cell.
1999c|V|SixNeighbours|Computes the six neighbours of a cell.
19b26|R|ReadTerrain|Terrain code of the cell (D1, D2).
19b40|R|ReadTerrainAndSeason|Terrain of the cell, given the state of the ground.
19e7a|V|ComputerTurn|The computer's whole turn: some thirty passes, then the purchases.
19fc8|V|PassTransportCapture|占領: loaded transports head for the towns to take.
1a02e|V|PassCapture|占領: the infantry goes to take towns.
1a080|V|ScoreTowns|Scores the towns to take: close to the unit, then to the capital.
1a23a|V|TownAlreadyTargeted|Is other infantry already close enough to this town?
1a30a|V|TownSurroundings|Spreads a town's score to its six neighbours.
1a37e|V|GoCapture|Goes to the town, captures, or drops the infantry.
1a414|V|ShouldUnload|Should the transport drop its infantry here?
1a4fc|V|InfantryAboard|Looks for infantry among the passengers.
1a5ea|V|ReasonToUnload|Out of fuel, enemy capital less than 6 cells away, or town in reach.
1a67c|V|InfantryAlreadyThere|Is other infantry already there?
1a73c|V|UnloadingCell|Chooses a neighbouring cell to unload.
1aa3e|V|TooFarFromTowns|Rules out a cell too far from any town to take.
1aac0|V|PassableGround|Rules out a cell where infantry cannot get off.
1aae0|V|HasGlider|Does the transport still have a glider?
1ab1a|V|IsGlider|Is this weapon a glider?
1ab60|V|CarriesInfantry|Does the unit have infantry aboard?
1ab90|V|IsInfantry|Is this passenger infantry?
1abb4|V|SameAlliance|Is side D0 in the alliance of the one playing?
1abe6|V|PassAttack|攻撃: each unit looks for its target.
1ac78|V|ScoreTargets|Scores every visible enemy unit in reach.
1ade6|V|TargetValue|Value of a target: close to my capital, loaded transport, capturing infantry, bomber.
1af8e|V|CaptureThreat|Is this infantry reported as threatening a town?
1afae|V|GiveUpAttack|Tank destroyers and antitank guns: no outing without a target in reach.
1aff2|V|GoAttack|Moves next to the target and attacks.
1b0b4|V|MarchTowards|Advances towards a distant goal by the best path.
1b136|V|PassBoard|乗車: infantry and guns look for a transport.
1b242|V|TownInReach|A town to take less than three turns away? Then no point boarding.
1b286|V|EnemyTownReached|Is an enemy town among the cells reached?
1b2fa|V|ScoreTransports|Scores the transports that have a slot.
1b37a|V|ClimbAboard|Boards, or waits for the transport.
1b3b8|V|PassPickUp|迎え: empty transports go to fetch those who are waiting.
1b438|V|ScorePassengers|Scores the units waiting for a transport.
1b59c|V|GoToMeeting|Goes to fetch the waiting unit.
1b5bc|V|PassIndirectFire|射撃: the artillery fires without moving.
1b606|V|FireFromAfar|Fires at the best target.
1b678|V|ScoreDistantTargets|Loaded transport 8, infantry 6, other 2, times the strength, plus a random amount.
1b7a4|V|WeaponInRange|Chooses a long-range weapon usable on the target.
1b858|V|WeatherAllowsFire|Does the weather allow this shot?
1b898|V|PassResupply|補給: those short of fuel or ammunition go home.
1b8c6|V|WhoNeedsSupplies|Less than 2 turns of fuel, or less than a third of the ammunition.
1b9ca|V|ScoreBases|Scores the bases, and the cells next to a supply truck.
1bb5e|V|NearestFirst|Turns the scores into closeness.
1bb98|V|GoResupply|Goes to the base or the truck.
1bf56|V|PassEngineers|工事: the engineers repair and build.
1bfe2|V|ScoreWorks|Scores the damaged towns and the structures to rebuild.
1c0ca|V|ScoreBridges|Looks for places where a bridge shortens the way between the capitals.
1c1f8|V|DoWorks|Goes there and starts the works.
1c256|V|GoToBridge|Goes to the bridge to build.
1c28e|V|BuildBridge|Looks for water around and throws the bridge.
1c40e|V|PassMerge|合流: joins damaged units of the same model.
1c4a2|V|ScorePartners|Scores the units to merge with.
1c526|V|ChoosePartner|Finds the partner around the arrival cell, sometimes the unit itself, and keeps the better terrain of the two.
1c5dc|V|ProtectionHere|Protection of the cell.
1c5ec|V|DoMerge|Goes to merge, on the better of the two cells.
1c62a|V|PassSuppliers|移動: the suppliers go to those who need them.
1c6c2|V|ScoreNeedy|Scores the units to resupply, away from their bases.
1c85c|V|MarkServed|Keeps two suppliers from going to the same place.
1c8d8|V|GoServe|The supplier moves.
1c94a|V|PassBombing|爆撃: the bombers aim for towns and bases, in sun or clouds.
1c9b8|V|ScoreBombing|Scores the enemy buildings; the capital is worth 250.
1ca2e|V|CanBomb|Does it have a bomb? Always reads the first loadout, probably a mistake.
1ca7e|V|GoBomb|Goes to the objective and bombs.
1cab6|V|PassTransportPlanes|輸送: the transport planes.
1cb58|V|LoadedEnough|Enough passengers to leave: the useful maximum, capped at two.
1cbc2|V|PassengerCount|Counts the passengers.
1cbee|V|TransportFull|Is one of the categories full? Always yes if it has no room for infantry.
1cc78|V|CountByCategory|Counts the passengers by category.
1ccc2|V|PassengerCategory|Category of a passenger.
1ccec|V|ScoreAirfields|Scores at random the airfields near the goal.
1cd8e|V|ScoreReturnAirfield|Scores the airfields near its capital.
1cdf0|V|ArriveAirfield|The plane lands and unloads.
1ce0c|V|ReturnAirfield|The plane goes back to its base.
1ce2c|V|PassLanding|揚陸: the landing ships.
1cf2c|V|ScoreBeaches|Scores the coasts near the target capital.
1d022|V|FreeCellAround|A free neighbouring cell where to drop a passenger.
1d056|V|FreeCellTrain|Free cell to unload a train.
1d1f2|V|FreeCell|Is the cell free and passable?
1d22c|V|ScoreReturnPort|Scores the ports of its capital.
1d2ba|V|UnloadAI|Unloads, except in a storm.
1d3a6|V|ReturnToPort|The ship goes back to port.
1d43a|V|PassTrains|鉄道: trains leave loaded and come back empty.
1d500|V|ScoreRailToEnemy|Railway towards the target capital.
1d54a|V|ScoreRailToBase|Railway towards its own capital.
1d5c0|V|UnloadTrain|The train advances and unloads.
1d726|V|ReturnToStation|The train goes home.
1d746|V|PassFreeTown|移動: an empty vehicle leaves a town the infantry wants to take.
1d7c2|V|HindersCapture|Does it occupy an enemy town with infantry less than 4 cells away?
1d85e|V|ScoreRandomNeighbours|Scores the six neighbours at random.
1d8ea|V|LeaveTown|The vehicle makes room.
1d908|V|PassReconnaissance|索敵: if there is fog, sends light armour and fighters to look.
1d98a|V|ScoreReconnaissance|Aims halfway to the enemy capital.
1d9f4|V|GoodScout|Armoured vehicle, light tank, or one fighter in two if it has at least three.
1da3c|V|GoLook|The scout advances.
1da42|V|PassInvasion|戦場: the main force advances to the front.
1db5a|V|PrepareFront|Computes the front before the invasion.
1dbc6|V|AdvanceAndDrop|Advances, then drops the guns near the front.
1dc70|V|ScoreFront|Zone of influence of the target side's units.
1dd18|V|BestScoreReached|Is there a scored cell in reach?
1dd6a|V|CanInvade|Without an alert, everyone; capital threatened, only the artillery keeps advancing.
1dda4|V|UnlimitedReach|Every cell that will be reached in the end.
1ddce|V|GunAboard|Looks for a towed gun among the passengers.
1de34|V|DropGun|Drops that gun.
1de5c|V|IsAntiaircraft|Does it have a weapon against planes?
1de92|V|PassLoadout|武装: chooses each unit's loadout at its base.
1dfc8|V|AtItsBase|Can it change its loadout here?
1e09e|V|LoadoutForTarget|Combat loadout if there is a target, otherwise drop tanks.
1e0d2|V|FighterBomberLoadout|Bombs or missiles depending on the enemy planes.
1e148|V|TorpedoBomberLoadout|Torpedoes if the enemy has ships.
1e164|V|AntishipLoadout|The same, if it has no torpedo bombers.
1e242|V|LoadoutExists|Does this loadout hold anything?
1e28c|V|CountEnemyPlanes|Planes of the target side.
1e2be|V|GroundThreat|Many enemies on the ground near the capital?
1e32a|V|CountShips|Large ships of the target side.
1e364|V|ChangeLoadout|Applies the chosen loadout and refuels.
1e39a|V|TargetSide|Record of the side whose capital is nearest.
1e48c|V|PassHoldPosition|陣地: artillery on a fortification stays there.
1e4d6|V|TypeThatHolds|Is it artillery that holds its position?
1e4e8|V|OnFortification|Is the unit on a fortification?
1e53e|V|PassWithdrawal|補充: weakened units go home to recover.
1e580|V|DecideWithdrawal|Withdrawal possible under 4 vehicles, at random: the more experienced, the more it goes home.
1e650|V|ScoreRefuges|Scores the bases where to get replacements.
1e6e6|V|GoRecover|Goes to the base.
1e706|V|EndOfWithdrawal|A restored unit returns to combat.
1e7e8|V|PassFollowFront|侵攻: the trucks follow the most advanced unit.
1e846|V|ScoreFriendlyFront|Looks for the friendly unit farthest from the capital, then its surroundings.
1e964|V|FriendlyDistances|Distance of each friendly unit to its capital.
1ea02|V|PassRemoval|処分: removes useless units.
1ea10|V|RemoveEngineers|Removes the engineers if they have nothing left to do.
1ea66|V|RemoveStranded|Removes a supplier that can no longer reach a base.
1eaca|V|RemoveIsolated|Same fate for a blocked unit, with no target in reach.
1eb48|V|CanStillMove|Can it still reach terrain where it can stay?
1ebb2|V|BaseReachable|Can it reach a base?
1ec1c|V|PassGarrison|防衛: units guard the capital.
1ec84|V|ScorePosts|Scores the surroundings of its unguarded capitals.
1ed32|V|OwnOtherCapital|Is this a fallback capital of its own?
1ed6e|V|AlreadyGuarded|Is a guarding unit already there?
1edac|V|GuardType|Is it a type of unit that guards?
1edbe|V|InGarrison|Is the unit already at its post?
1edf2|V|GoGuard|Takes its post, attacks if the chance arises.
1ee6e|V|ChooseUnit|Prepares the unit and displays the current intent.
1eec8|V|ComputeReach|Cells reached this turn, or up to 250 points for a distant goal.
1ef38|V|DistantGoal|Remembers a goal and advances one turn towards it.
1f056|V|LastStep|Finds on the path the last cell possible this turn.
1f0d0|V|BestShelter|Looks for a better protected neighbouring cell; outside a detour, the result is written to the wrong place and lost.
1f316|V|OnTownToTake|Is the cell a town to capture?
1f338|V|CaptureAI|Captures the town.
1f348|V|AllowBoarding|Also allows entering a transport.
1f36c|V|BestCell|Chooses the cell with the best score; among equals, at random.
1f446|V|NeighbouringCells|The six cells around a cell, and what is there.
1f6b0|V|ClearScores|Computer: clears the scores of the cells ($FF3000).
1f6ce|V|ClearFlags|Clears the flag map ($FF1000).
1f70a|V|CanAct|On the map and not yet acted?
1f730|V|RecordOf|Computer: record of unit A0.
1f74c|V|RecordOfA1|Computer: record of unit A1.
1f768|V|UnitAddress|Unit D1 of side D2.
1f78c|V|UnitAt|Which unit occupies this cell?
1f810|V|DescribeNeighbour|Terrain, reach and occupant of a neighbour.
1f8b6|V|InsideMap|Rules out the cells off the map.
1f8ea|V|CellIndex|Computer: turns X, Y into a cell number.
1f8fe|V|ScoreNeighbours|Gives a score to the six neighbours.
1f994|V|AddNeighbours|Adds a score to the six neighbours.
1fa30|V|TracePath|Rebuilds the path to the goal.
1fa46|V|ReachedAI|Computer: calls ReachedCells while keeping the registers.
1fa56|V|Move|Moves the unit, unloading it first if needed.
1faa6|V|Distance|Distance between two cells.
1fad0|V|Select|Makes A0 the chosen unit.
1faec|V|CentreUnitAI|Centres the map on the unit.
1fb08|V|RandomAI|Computer: draws a random number.
1fb18|V|PickNeighbour|Chooses which neighbouring enemy to attack.
1fdf0|V|AttackWorth|Expected damage, minus a third of the retaliation, plus the value of the target, minus 10% per vehicle of difference.
1fee8|V|CompareForces|Reads the preference table ($22D54, type against type), then compares damage and retaliation.
1ffba|V|EstimateExchange|Damage done, and retaliation. Game mistake: the retaliation reads the attacker's weapons.
20022|V|BestWeapon|Best effectiveness against a type of target.
200ee|V|BestRetaliation|The opponent's best weapon.
20124|V|WeaponRecordAI|Computer: record of weapon D0.
20138|V|ScoreSurroundings|Scores the six neighbours by their protection.
201ba|V|ScoreShelterCell|Scores a cell by its protection.
201f8|V|CellProtection|Computer: protection of the cell's terrain.
20214|V|TerrainAI|Computer: terrain of the cell.
20226|V|TerrainByGround|Terrain of the cell, given the state of the ground.
20236|V|ReadSide|Reads a side's army, maximum and alliance.
2025c|V|SideRecord|Address of side D3.
2026a|V|AvoidOccupied|Clears the cells occupied by a visible unit.
20316|V|ZoneUnderFire|Cells within 3 steps of another side's gun that fires from afar, even hidden; the review stops too early.
2039c|V|FireZone|The cells within 3 steps of that gun.
203e8|V|SafeReach|Reach avoiding those cells.
20434|V|TotalReach|Every cell that can be reached, with no limit on turns.
20462|V|ChooseCapital|Targets the enemy capital nearest to its own.
204d0|V|FinishUnit|Ends the unit's turn.
204f2|V|FindTransport|Finds the transport of a unit aboard.
20558|V|ForgetRoles|At the end of the turn, clears the roles, except withdrawal and works.
205a4|V|FollowPath|Follows the path to this turn's step.
20602|V|PathAI|Rebuilds the path from the goal.
206b0|V|LastStop|Last possible cell on that path.
207ee|V|PassPurchases|Buys, type by type, in an order that changes if the capital is threatened.
208fa|V|BuyWarships|Purchases: warships.
20960|V|BuyHelicopters|Purchases: helicopters.
209c6|V|BuyTransportPlanes|Purchases: transport planes.
20a2c|V|BuyAircraftCarriers|Purchases: aircraft carriers.
20a92|V|BuyTrains|Purchases: trains.
20af8|V|BuyLandingShips|Purchases: landing ships.
20b52|V|BuyInterceptors|Purchases: interceptors.
20bb8|V|BuyFlamethrowers|Purchases: flamethrower tanks.
20c1e|V|BuyDiveBombers|Purchases: dive bombers.
20c84|V|BuyAttackPlanes|Purchases: attack planes.
20cea|V|BuyFighterBombers|Purchases: fighter-bombers.
20d50|V|BuyBombers|Purchases: bombers.
20db4|V|BuySelfPropelledGuns|Purchases: self-propelled guns and rocket launchers.
20e6a|V|BuyGuns|Purchases: towed artillery, or heavy self-propelled artillery if it is poor.
20f32|V|BuySelfPropelledAntitank|Purchases: self-propelled antitank guns.
20f98|V|BuyTankDestroyers|Purchases: tank destroyers.
20ffc|V|BuyTowedAntitank|Purchases: towed antitank guns.
21060|V|BuyTorpedoBombers|Purchases: torpedo bombers.
210ee|V|BuyAntiaircraftTanks|Purchases: antiaircraft tanks.
21150|V|BuyFlak|Purchases: self-propelled flak, otherwise towed.
211c6|V|BuySupplyShips|Purchases: supply ships.
2122a|V|BuySubmarines|Purchases: submarines.
2128e|V|BuyFighters|Purchases: fighters.
2131c|V|BuyTanks|Purchases: tanks.
213de|V|BuyCruiserTanks|Purchases: cruiser tanks.
21444|V|BuyInfantryTanks|Purchases: infantry tanks.
214aa|V|BuyArmour|Purchases: armoured vehicles.
2150e|V|BuyLightTanks|Purchases: light tanks.
21572|V|BuySuppliers|Purchases: suppliers.
215cc|V|BuyEngineers|Purchases: engineers.
21632|V|BuyTransports|Purchases: transports.
2168e|V|BuyInfantry|Purchases: infantry.
216f2|V|WantWarships|Needed? Depends on the enemy submarines and ships.
217e2|V|WantHelicopters|Needed? Fewer than 2.
2180a|V|WantTransportPlanes|Needed? Enemy capital unreachable by land.
218ec|V|WantAircraftCarriers|Needed? More than 20,000 in funds and few airfields.
21992|V|WantTrains|Needed? A railway leads towards the enemy.
21a9c|V|WantLandingShips|Needed? Target capital out of reach by land.
21ad2|V|WantInterceptors|Needed? At least 4 enemy planes nearby.
21b0c|V|WantFlamethrowers|Needed? It has none.
21b28|V|WantDiveBombers|Needed? Less than a tenth of the army.
21b5a|V|WantAttackPlanes|Needed? Less than a tenth of the army.
21b8c|V|WantFighterBombers|Needed? Less than a tenth of the army.
21bbe|V|WantBombers|Needed? More than 10,000 in funds, less than a tenth of the army.
21c02|V|WantSelfPropelledGuns|Needed? Artillery under a fifth of the army.
21c56|V|WantSelfPropelledAntitank|Needed? The enemy has tanks.
21c86|V|WantTankDestroyers|Needed? Enemy armour is approaching the capital.
21cce|V|WantTowedAntitank|Needed? Enemy armour is approaching the capital.
21d16|V|WantTorpedoBombers|Needed? The enemy has ships.
21d5e|V|WantAntiaircraftTanks|Needed? Less flak than enemy planes, and under a sixth of the army.
21dda|V|WantSupplyShips|Needed? A ship is short of fuel.
21e34|V|WantSubmarines|Needed? The enemy has large ships.
21e86|V|WantFighters|Needed? Fewer than enemy planes.
21f20|V|WantTanks|Needed? Less than half of the army.
21f60|V|WantCruiserTanks|Needed? Tanks under half of the army.
21fa4|V|WantInfantryTanks|Needed? Tanks under half of the army.
21fe8|V|WantSuppliers|Needed? One per six ground units.
2204c|V|WantArmour|Needed? Fewer than 3 armoured vehicles or light tanks.
2207c|V|WantLightTanks|Needed? Fewer than 3 armoured vehicles or light tanks.
220ac|V|WantEngineers|Needed? Works to do and no alert.
220f2|V|CountWorks|Works to do over the whole map.
221a0|V|WorksReachable|Works these engineers can reach.
2227a|V|WantInfantry|Needed? Fewer than 4, or no armour available.
222ca|V|WantTransports|Needed? Fewer than one per two passengers.
22330|V|FreeSlot|Is there a slot left in the army?
22358|V|AirBases|Free airfields less than 6 cells from the capital.
223ec|V|PortsToEnemy|Free ports that lead to the open sea.
224a8|V|FreePorts|Free ports less than 6 cells from the capital.
2253c|V|FreeTowns|Free towns less than 6 cells away, and cells around the capital.
2260a|V|FreeStations|Production cells a train can leave from.
22684|V|RandomCell|Draws one of the possible cells.
226d4|V|OccupiedCells|Map of the occupied cells.
22714|V|CountInfantry|Counts its infantry.
22746|V|CountTransports|Counts its transport vehicles.
22784|V|CountEnemies|Counts the enemies of each type.
227b6|V|UnitPrice|Can it pay for the whole unit?
227f0|V|CountEnemyType|Counts a type of unit among the enemies.
22890|V|CountInSide|Units of a type in one side.
228be|V|CountNearby|Counts the enemies of a class near its capital.
22964|V|CountNearbySide|Units of a class of one side, near the capital.
229bc|V|CountType|Counts its units of a type.
229f4|V|CountOutsideFort|Units of a type that are not in a fort.
22a3c|V|MeasureAlert|0 calm, 1 enemy less than 18 steps away, 2 less than 6.
22aa8|V|SideAlert|Measures the threat of one side.
22b36|V|MeasureBudget|0 above 8,000, 1 above 3,000, otherwise 2 one time in two.
22b72|V|NoArmour|Is it unable to build any armour?
22bba|V|Buy|Builds the unit and places it.
22bd2|V|ShipsNeeded|Is the target capital out of reach by land?
fa020|R|StartModem|Starts modem mode.
fa18e|R|InitVideoModem|Sets up the video chip.
fa3a6|R|PatternsModem|Copy of the Nemesis decompressor, private to modem mode.
fa4e0|R|ReadPadsModem|Reads the pads.
fa5bc|R|PlaySoundModem|Modem mode: leaves a sound number.
fa73c|R|WaitModem|Modem mode: waits one frame.
fa770|R|LeaveModem|Leaves the modem mode display.
fa86c|R|EnigmaModem|Copy of the Enigma decompressor.
faa24|R|CloseModem|Hangs up and hands back to the game.
faa9e|R|MessageModem|Displays one of the modem mode messages.
faba4|R|ReadDirectory|Reads back a phone number kept in save memory.
fabfc|R|KeepNumber|Keeps the dialled number.
fac24|R|BackgroundModem|Draws the blue background of modem mode.
faca4|R|ExchangeBytes|At each frame: advances the protocol and gives a received byte.
fae18|R|AbandonLink|Too many errors: warns and closes the link.
fae2a|R|WaitEndOfExchange|Waits for the end of the exchange, unless cut.
fae42|R|OpenLongLink|Establishes the link, waiting 3 minutes at most.
fae54|R|ResumeLink|Restores the link after a cut, 30 seconds at most.
fae66|R|OpenLink|Waits for the two consoles to agree.
faeb0|R|CloseLink|Announces the end of the exchange.
faf2e|R|WaitCarrier|Waits for the chip to report the other modem.
faf94|R|SetCallVolume|Sets the sound of the line.
fb00c|R|ExchangeBlock|Exchanges a block and checks that the other plays the same game.
fb0ce|R|ReceiveBlock|Stores the received bytes, from the announced position.
fb184|R|SendBytes|Gives the next byte to send.
fb20a|R|PrepareIdentity|Prepares the game code, taken from the header.
fb83a|R|WriteFrameModem|Writes a text in the modem window.
fbf88|R|ExchangeDirection|Chooses sending or receiving.
fbf9c|R|PrepareSave|Prepares the exchange of 10,880 bytes.
fc004|R|PrepareAgreement|Announces who sends and to which slot.
fc040|R|CopySave|Copies the save to $FF4000 before sending.
fc062|R|ErrorMessageModem|Transmission error message.
fc068|R|ChooseGameModem|Choice of the game to send.
fc174|R|SignatureModem|Checks the signature of a save.
fc190|R|WriteSignatureModem|Signs the received save.
fc1e6|R|MenuModem|Copy of the menu drawing.
fd80e|R|ModemFunction|Routes to one of the driver's 16 functions.
fde80|R|StartLine|Prepares the line.
fdeca|R|ClearModemState|Clears the state of the line.
fdfda|R|WaitDelay|Waiting loop.
fe90c|R|WaitTone|Checks the line between two digits.
fe998|R|CountRings|Counts the rings.
feaaa|R|AnswerTone|Sets the chip while waiting for an answer.
feaee|R|WatchLine|Watches the carrier and the handset.
fec3a|R|InitModemChip|Sets the registers of the chip.
fed7c|R|HangUp|Opens the line.
fed9a|R|PickUp|Closes the line.
fedfa|R|IncomingRing|Is the line ringing?
fee52|R|HandsetUp|Is the handset off the hook?
feed6|R|WriteModem|Writes a register of the modem chip.
fef8e|R|ReadModem|Reads a register of the modem chip.
ff216|R|PulseClosed|Dial: line closed.
ff226|R|PulseOpen|Dial: line open.
ff236|R|WaitMilliseconds|Waits about D0 milliseconds.
ff25e|R|StartProtocol|Prepares the protocol and its queues.
ff2e4|R|ReadReceivedByte|Gives the received byte.
ff2f0|R|GiveByte|Hands over a byte to send.
ff306|R|ProtocolState|0 under way, 1 finished, carry set on error.
ff326|R|AdvanceProtocol|Runs the next step of the protocol.
ff760|R|RequestedPacket|Finds the packet the other asks for again.
ff794|R|SortReceived|Separates bytes and protocol orders.
ff934|R|PrepareSending|Chooses what leaves: byte, request or end.
ffa48|R|WrapByte|Adds check bits and sum to a byte.
ffb10|R|SimpleSum|Another, simpler checksum.
ffb1e|V|CRCSum|CRC-CCITT sum, by table.
ffd42|R|AddCheck|Computes the 4 check bits of a byte.
ffd56|V|RepairByte|Finds and repairs a wrong bit.
ffe92|R|OpenSerialPort|Sets pad port 3 to 1,200 bits per second.
fff0c|R|SerialPort|Takes the byte that arrived and sends the next one.
fff88|R|InitQueue|Empties a queue.
fffa4|V|AddToQueue|Adds a byte to the queue.
fffc2|V|TakeFromQueue|Takes a byte from the queue.
`);
/* every entry point found, as differences (in words, hexadecimal) */
const ENTRIES = `100 3 f e7 43 2f a0c 12 5 5 c f 12a 80 e 11 11 6 13b 1a 20 73 184 36 3a e 22 26 f 20 2a 27 27 3 b 35 e 24 2 3 1b 13 b d 4 c d b a 33 1e 4 10 23 39 21 55 2d 15 37 26 21 5c eb 29 19 29 29 29 71 29 49 25 25 25 25 25 25 3c 38 26 3c 37 2e b 12 c73 3e b 10 15 b 11 e 17 18 1f 59 3 3 3 3 3 3 3ae 1d 5b c b 3 9 15 9 1d 3c 5 6 5 6 29 4f 1 1 1 1 1 1 1 d 42 8 1c 12 16 e e b0 15 11 b 26 1c 15 c8 1f a 7 7 7 7 15 49 64 34 100 34 64 9 57 16 41 830 1 8 e a 9 12 8 5 a c c d 14 6 f d d d d 5b 55 15 d 2 f 3 3 cb 2 2 2 2 2 2 2 2 2 2 3 1f 13 c c 3 5 2 74 23 2 e 2 1d 2 2 27 23 7 3c b 13 c 30 3a 3a 6 c 1e b 11 15 17 19 11 17 2 a 78 12 100 2 4c 2 2 2 1a c0 5f 21 20 f 19 3 16 41 ae 7c f 7 6 53 6 1b 6 9 37 4e 4f 58 5a da 1c 9b 7 11 17 1a 36 8 1e 19 b6 11 15 c3 1e 4d d 4 4 22 1d 1d 56 54 13 17 c0 1b 25 2d 11 e 20 38 1e9 2 2 2 2 2 6 2 2 2 2 2 6 2 2 2 2 2 18e 34 58 2d 12f 57 173 101 69 a3 15 56 8d 6d 18 29 10a 1b 22 60 3c 11 2a 10 10 25 10 4 71 10 54 21 30 4e f2 5e 6b 36 29 42 7c 4d 2 2b 30 2 25 13 63 64 24 9 1f 28 4 14 8 21 27 28 c 74 6 157 9b 30 5b 23 14 8 e 1 89 1 4b 10e 228 1a 91 18 3a 25 89 2 64 2b d 48 16 6 3b d 50 17 18 ae 17 48 31 1b c7 64 37 2a 2 2 2 d 8 8 64 b f 13 25 2a4 4 13 23 38 2a f 3 64 4d 102 a9 8 99 8 1e a3 26 2f 14 47 4f 47 9c 64 18 80 f 67 9 24 6d 58 27 1 5 8 5 8 2 2 2 79 6f 6c e4 5d 31 c f 5 2d 3b 2c 56 41 1d 25 3d ef e e 2a 10 1f 15 176 2c 3d 1f 2a 2e d2 43 68 c c c c 7 7 7 7 38 40 42 54 7 7f 2d 5b 11 e c b e 5 2a 32 82 83 d d f 30 5e 52 22 3 e c2 d 7 14 d 10 15 be e 11 b 1d 5d 1c 13 54 f 7 e 67 f f f f a 5 5 5 4 15 8 22 2d 2 9 49 4a 21 19 24 1c 20 17 18 17 1a 19 85 e3 25 3b 2a 18 1a 18 19 d0 19 192 2e 40 36 41 1f 91 66 55 8 8 8 10 6f 45 20 1b c 6 108 b3 e 4b 1c c c e 69 d 7b d c0 69 15 13 13 9 8 1 27 7c 91 da a9 148 e 20 7 3b 94 2eb 2c 1a 11 1a 12 c0 94 13 8 79 62 60 2e 14 e 9c b1 9 12 e 7 7 c5 18 2a 1e 10 a 7 5 13 9 7 7 c 1a b a 12 3 2a b 23 49 2b 16 24 3 d 13 d d 1e 1a 15 3a c 24 3b 1f 2d 4b 11 30 27 1b 2d a a a a a a 3 33 a a a a a 3 1e a 37 a 3 9 2 2 2 11 a a 21 a a 9 22 9 31 37 16 20 b b b 8 b b a a5 25 6 6 6 2a 5 5 5 5 3b b b 16 a d 13 16 15 13 19 6 6 6 6 6 6 6 c 9 9 9 13 9 9 9 13 6 6 6 6 6 6 6 c 13 e3 1 24 f1a 14 b 8a 18 24 22 20 5c 14 67 5b 28 3f 1d c5 d 19d a7 33 29 dd 68 3a 4b 74 77 49 60 11c 65 41 10 1d 23 18 12 19 49 b7 6c 1e 4a 10 22 61 41 86 22 23 17 40 1f 40 91 21 10 25 39 96 5a 20 17 82 ca 1d 2b 1b4 46 74 97 2f 1c c0 4a 42 5b 8 1f 4c cd 2e 10 39 37 3b 28 1c 51 35 16 45 25 15 51 31 e 10 80 7b 1a ce 1d 47 76 10 3a 63 25 3b b3 10 3e 4e 46 f 41 35 24 3 4d 3f 5 31 55 54 16 13 1d 15 1b 18 14 f c 26 1 b b 10 14 3a 6b 1a 3b e 12 5d 25 19 36 1d 1b a 6f 25 9 10 1b 21 68 4b 10 71 2f 8f 4f 7 2b 32 3f 35 35 34 50 7 1e 1f 9 9 11 3e 2d 38 8f 3d 123 11 8 12 6d 135 f f f 13 e e 11 1 42 46 d 10 a a 4b 4b 3 b 8 28 15 e e 8 16c 7c 69 34 66 1b a 41 1f e 9 8 13 7 25 31 43 26 26 17 37 11 33 1c a 2f 57 9f 86 33 33 33 33 33 2d 33 33 33 33 33 32 5b 64 33 32 32 47 31 3b 32 32 47 61 33 33 32 32 2d 33 2e 32 78 14 71 53 85 1b 1d e 19 19 19 22 2a 18 24 24 24 3e 2d 29 4d 20 22 22 32 18 18 23 57 6d 28 33 14 4a 5e 4a 67 3d 28 20 19 1f 19 1d 50 17 53 2c 1c 24 36 47 1e 24 c 6ba17 3 6 3 4 26 2 2 2 2 80 2 2 2 3 53 e e 6 4 23 10 5 13 10 38 9 1b 3c b b 27 f 9 15 b 3 33 10 d 7 d 1e 3c 2f 2 2 2 1a a e e b b 13 1 9 9 13 9 4f 1 1 1 1 1 1 1 d 42 8 1f 6 a 17 b 10 3 8 35 14 d e 14 b 2c 14 1c 11 5 4 a 24 2 2 2 2f 61 9 c 9 9 25 9 16 9 17 13 20 1a 22 58 9 40 2 2 2 2 13 29 2 2 2 2 12 46 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 ac 1d 22 4 e1 d8 6a 2 2 2 2 2 2 2 2 2 2 2 16a 36 60 9b 82 a a 34 1e 11 3 3c 4a e 2b 46 14 d 2 3 47 2 2 2 2 2b 4e 25 2 5 a d 2 22 b 13 76 19 c a 4f 1 1 1 1 1 1 1 d 42 7f1 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 10 3 3 3 320 25 30 58 7 2 2 2 2 2 2 1a1 1f8 2 2 2 e7 46 89 11 11 a6 1c 3c 49 f f 21 2c 2c 16 5c 3b 6a 9f 8 8 14 43 3 3 3 8 a 6 1d 8 2 2 2 2 2 2 2 2 1a 7 2 2 2 2 2 2 2 2 161 1f 37 1a 35 c 2 2 2 2 2 2 2 2 2 2 2 2 2 2 73 84 6 4d 3 14 7 112 a 9e 3d 3e e f`;
/* start | family | name | detail | c observed, d deduced; each zone ends where the next one begins */
const MAP = rows(`
0|sys|Header and vectors|Start address, interrupts, then the cartridge's identity record from $100|c
200|prog|Boot, presentation, campaign scenes||c
377a|screen|Tables of the presentation screens|Uncompressed planes, framing of each scenario ($4A22)|d
4fc0|prog|Library: video, decompression, randomness, fades||c
5eaa|prog|Setting up a game|Loading scenarios, moving from one scenario to the next|c
6a48|text|Screen of the hidden editor|List of fields to fill in; description in work memory of the eight sides|d
79ee|prog|Texts, menus, pads, game turns||c
9000|prog|Map, development, price settings||c
aa2a|prog|Unit commands|Move, capture, works, bomb, board, sheet|c
d3bc|prog|Combat, resupply, evolution||c
f53a|prog|Towns, production, menus, saves||c
12a00|prog|Drawing the map||c
14040|prog|Staging of the combats||c
175ba|screen|Movement tables of the combats||d
193e2|prog|Movement reach||c
19b7c|prog|The computer's thinking|36 KB, nearly twice the space of the commands|c
22c28|rule|Movement costs and rule tables||d
23250|empty|Empty||c
233f0|text|Names: sides, movements, types||c
23e5e|text|Mission presentations|Index, then a single compressed block|c
252de|text|Texts of the campaign scenes and endings|Index of 93 texts, then a single compressed block|c
280ec|rule|Models: dates, evolutions, improvements|690 records of 12 bytes, then the improvement groups|c
2ab3a|rule|Terrains: codes, names, protection||c
2b1f2|rule|690 units|34 bytes each|c
30d96|rule|880 weapons|14 bytes each|c
33db6|text|159 weapon names||c
342b0|map|Animated sea and rivers|Uncompressed patterns|c
3540e|map|Map patterns, palettes and cells||c
3840a|screen|Window descriptions||d
3850e|text|Small font|8 × 8 dots|c
38a56|screen|Frames and windows||c
3c86a|text|Large font|862 characters of 16 × 16 dots|c
4342a|map|Cell links|Rivers, roads, coasts: each neighbourhood has its drawing|c
4852a|unit|Small pictures of the units|Uncompressed patterns, then their assembly ($5B42A)|c
5cea6|map|Rain and snow on the map||d
5e2ac|screen|Combat backdrops|Composition, planes and palettes per weather|c
63456|screen|Patterns of the combat backdrops|14 compressed blocks|c
6f9d0|map|44 maps|Index, then compressed maps of 64 × 64 cells|c
7eeb8|map|44 scenarios|112 bytes each, preceded by a test scenario|c
8026c|map|Starting units|Index, then 3 bytes per unit|c
857e6|empty|Empty||c
85800|unit|Palettes and views of the units||c
899b4|unit|Ships, trains and structures in combat|16 compressed blocks|c
92930|unit|Their palettes||d
92b74|unit|Pictures of the units|323 compressed blocks: the largest piece of the cartridge|c
bff3a|empty|Empty||c
c0000|sound|Scores|10 pieces of music, 41 effects, instruments|c
c3e78|sound|Z80 program|4,373 bytes copied to $A00000 at start-up|c
c4f8c|sound|Sound tables|2,073 bytes copied to $A01200|c
c57a4|sound|Second Z80 program|353 bytes, loaded separately|c
c5905|screen|Windows and palettes||c
c7eff|empty|Empty||c
c8000|sound|Recorded sounds|Three sounds of the intro, 15,000 per second, 4 bits|c
cf978|empty|Empty||c
cf980|screen|Title and logo||c
cffee|empty|Empty||c
d0000|sound|Unused recorded sound|A 2-second sound that nothing loads|c
d3c04|screen|Pictures of the presentation and scenes||c
ef062|empty|Empty||c
ef080|text|Interface texts|Menus, messages, campaign endings|c
eff98|empty|Empty||c
f0000|unit|Sizes and assembly of the pictures|337 compressed planes|c
f3c0e|screen|Weapon effects, skies, explosions||d
f7500|empty|Empty||c
f7800|modem|Modem mode screens||d
f8000|modem|Modem mode font||d
f9d4a|empty|Empty||c
fa000|modem|Modem mode program||c
fc7fc|empty|Empty||c
fd714|modem|Modem driver|Signed "RS232C__SYS". CRC-CCITT table at $FFB32 to check each packet|c
`);
const RAM = rows(`
a00000|Z80 memory
a01c0a|sound number
a10009|pad 1 port
a11100|Z80 stop
a11200|Z80 reset
c00000|video: data
c00004|video: commands
ff0020|random seed
ff0110|work requested from the interrupt
ff0120|frame wait
ff0136|credits card
ff0141|buttons pressed
ff0150|countdown
ff0210|first colour of the fade
ff0212|number of colours of the fade
ff0300|palettes displayed
ff0380|palettes wanted
ff0400|sprite list
ff0800|computer: side that is thinking
ff0802|computer: its capital
ff0804|computer: its army
ff0808|computer: distant goal
ff0810|computer: current unit
ff0814|computer: current unit
ff0820|computer: size of its army
ff0821|computer: its alliance
ff0830|computer: result
ff0838|computer: chosen cell
ff085a|computer: alert
ff085e|computer: budget
ff0868|computer: target side
ff086a|computer: target capital
ff3000|computer: cell scores
ff5000|cells reached
ff7000|flags of the cells reached
ff8000|screen plane
ffa000|map
ffb000|units
ffc800|sides
ffc900|durability of the towns
ffcc10|side playing
ffcc14|year
ffcc15|month
ffcc16|day
ffcc27|spotting level
ffcc37|scenario
ffcc38|Standard mode
ffcc39|hidden ending counter
ffcd04|colour and pattern of the text
ffcd0c|chosen unit
ffcd10|its record
ffcd32|menu row
ffcd34|display limit
ffcd74|open menu
ffcd7c|chosen cell
ffcda0|sprites suspended
ffcda6|emergency stack
ffcdaa|current weather
ffcdab|state of the ground
ffcdc3|first scenario
ffcdd2|automatic animation
ffcde7|buttons A and C swapped
ffd000|copy of the chosen unit
ffd100|animated objects
`);
root.AD_CODE = { ROUTINES, ENTRIES, MAP, RAM };
if (typeof module !== 'undefined') module.exports = root.AD_CODE;
})(typeof window === 'undefined' ? globalThis : window);
