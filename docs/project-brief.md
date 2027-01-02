# Depths: project brief

Add this file and `Depths.html` to the project, so that every new chat starts with the full picture.

## What it is
A 2D pixel-art mining, crafting and survival game for the browser (keyboard and mouse, English). All art, music and code were made for this game. It started as a Scratch project called "מעמקים" (Maamakim) and was rebuilt as an HTML5 canvas game on 31 December 2026.

## Where the source is
`Depths.html` is the whole game in one file. The last `<script>` holds the readable game code. The script before it holds the data: the picture atlas (`ATLAS`, `ATLAS_IMG`) and the sounds (`SOUNDS`).

Upload build: a zip that holds the same file, renamed `index.html`.

## How it works now
- World: 320 x 160 blocks, random each time. Stone from the surface, deep stone from about row 62, basalt from about row 104, a lava sea from row 136.
- Tools: wood, stone, iron, gold, diamond, ruby. Deep stone needs iron, diamonds need gold, basalt needs gold, rubies need diamond.
- Stations: workbench, furnace, anvil. 31 recipes.
- Inventory: 36 slots, 9 of them the hotbar, plus one armor slot.
- Monsters: green, purple and red slimes, bats, zombies (night), skeletons (deep).
- Boss: the Jelly King, summoned on the surface with the Jelly Crown.
- Three difficulties, a day and night cycle, fall damage, and a quest line.
- Saving: automatic, in the player's own browser, under the key `depths-1`. Changing that key or the block numbers breaks old saves.

## Tested
Automatic tests covered chopping, crafting, digging, the boss, saving and dying.

## Not tested yet
- A full run from start to finish by a real player
- How the music and effects sound
- Other browsers than Chrome
- Phones: there are no touch controls

## Next steps
1. Play the first 30 minutes and note every problem.
2. Fix bugs and balance.
3. Add one big feature: chests with loot, a second boss, or new biomes.
4. Options for players: volume, key settings, save export.
5. Get 3 to 5 friends to test it.
6. Pick a unique name, make a store page, publish.

## World update (areas, treasure, home)
- New worlds are 640 x 160 with snow and desert at the sides, green hills in the middle and lava caves below. Older saves keep 320 x 160 and have no areas or treasure; `W` is a variable for this reason.
- Blocks 24 to 59 are new. Chest contents are saved in `chests`, keyed by block position, and are rolled the first time a chest is opened or broken.
- Destroy blocks with `pop(c,r)` or `breakTile(c,r)`, never with `set(c,r,AIR)` alone, so that chests spill and doors and beds vanish whole.
- E uses the nearest station, chest, door, bed or TNT (`NEARBY`, `interact`). Tab always opens the inventory.
- New art is drawn by `tools/make-art.py`, which writes `ATLAS2` into the page. Rules are checked by `node tools/test.js`.

## Interface and reach
- The interface is pixel art too: wood, leather, paper and brass, drawn by `tools/make-art.py` (names that start with `u_`) and placed with `border-image`. `--u` is the screen size of one drawn pixel. Keep it looking made by hand: no gradients, glass, glow or rounded boxes.
- The font is Jersey 10 (license in `docs/jersey-10-font-license.txt`), embedded in the page. Hebrew and other letters fall back to Rubik.
- `reach(c,r)` is the one rule for mining and building: 4.3 blocks away at most, and not behind other blocks (`open2`).
- `sel` is -1 when the hands are empty. Pressing the number of the chosen place again empties them.
- Items in the bag can be dragged, or picked up with a click and put down with another.

## Animals, lakes and fishing
- Animals are in `animals`, with their own table (`ZOO`), spawner (`herd`, `stock`) and limit. They are not in `mobs`, so they never count as monsters. Cats and dogs cannot be hurt, give no food, and are saved once they are tame (`pets`).
- `WATER` is block 60. Its amount is constant: `wake(c,r)` marks an opening and `waterStep` moves the highest water of the lake into it. Use `fluid(t)` where water and lava behave the same.
- `addLakes` puts lakes in new worlds. Worlds saved before the lakes get them once when they are opened, only on ground where nobody has dug or built, and not near the player or the bed.
- Fishing: `cast`, `rodStep`, `reel`; the table `CATCH` says what can be caught.

## Axes, flowers and water caves
- Blocks 61 to 71: seven flowers (`FLOWERS`), pink and gold leaves, the water crystal and its bricks. `isCrown` is true for all three colors of round treetops; their pictures are recolored from the green ones in `paintLeaves`.
- Axes have `axe` and `speed` and are used only for wood. Pickaxes still cut wood at their old pace.
- `addGarden` plants flowers and colors groups of trees, `addWaterCaves` digs the caves and keeps their places in `pools`. Older worlds get both once (`garden` in the save), only where the player placed nothing.
- The hearts are one row to the left of the hotbar. In a narrow window (`.slim`) they move above it.

## People and quests
- `FOLK` holds everything that never changes about a person: name, lines and quests. `folk` says where each one lives in this world and `jobs` how far the player is; both are saved. To add a quest, add it to `FOLK`; the top of that section explains the fields.
- A quest asks for items (`bring`), monsters (`beat`), something that can be counted at any time (`count`), something that happens (`event`, sent with `jobEvent`) or a person (`find`).
- `addFolk` puts everybody in the world. Worlds from before the people get them once, where nobody dug or built. A camp is drawn as pictures, not blocks. Its top row of ground can not be dug (`kept`), and no monsters appear near it.
- `talk(k)` opens the talk window for any person. `ui` is `talk`, `book` or null, and while it is set the player stands still. J opens the quest book.
- People offer quests from the first minute, also during the tutorial. The note shows only the tutorial until the player takes a quest. Nora lives beside the player's own house, and after the first visit home the yellow arrow (`drawWay`) leads to her until they have met. In creative mode she comes first. Their prizes do not count as done in the main quests.
- More kinds of work: `deliver` (take something to other people, who wait with its picture over their head), `visit` (see some places) and `riddles` (answers are buttons or the keys 1 to 3).
- People in houses are not in `folk`. Use `folkAt(k)` for any person and `people()` for everybody in this world: outdoors somebody in a house stands at the door, inside the same house it is the person in the room. A person whose house is missing is left out. Wrap a question about the outdoor world in `outside(...)`, because in a room `tile`, `W` and the animals are those of the room.
- `chatTo` decides between the large window (work, parcels) and the small talk above the head.
- The pictures are in `tools/folk_art.py`, which `tools/make-art.py` runs.

## Houses
- A house is a picture in the world (`houses`: kind, left column `c`, ground row `r`). `HOUSE` holds the kinds, `SETUP` what stands in a new room, `FURN` the furniture. Pictures come from `tools/house-art.py`, which writes `ATLAS3`.
- E at the door puts the whole world away in `outer` and swaps in the room's own small world (`enterNow`, `leaveNow`). `room` is the house the player is in, or null. Code that is only about the outdoors must check `room` first.
- Saving from inside goes through `asOutside`, so the saved world is always the outdoor one. `homeIn` is the house whose bed the player wakes up in.
- Players do not build houses. They place furniture in their own house; the ground under houses and the other houses cannot be changed (`kept`, `mayPlace`).
- Order matters: your own house first, then the camps (`addFolk`), then the other houses, which keep off the camps (`offCamp`). `campAt` is the ground of a camp, `kept` also covers houses. A new world that lacks a person, a house or the flippers is made again.
- Seven kinds: `own`, four in the green hills, `snow` and `sand` in their own areas (`land`). `far` is the least distance from your own house. To add a kind: an entry in `HOUSE`, `SETUP` and `LIVES`, and the pictures `house_`, `room_` and a tone in `TONES`.
- Older worlds get the kinds they lack once, when they are opened (`hk` in the save says how many kinds were tried), only on ground where nobody dug or built (`plot`). A house without room is left out.
- `LIVES` says who lives in each house and what they say: two lines of hello, then small talk, and one line for the night. It has the same fields as `FOLK` (n, job, v, hi, idle). Their quests are in `WORK`, which is added to `LIVES` and to `FOLK` under the name in small letters, with `house` = the kind of house.
- `drawWay` is the yellow arrow to your own house. It shows until you go in for the first time (`made.sawhome`), and then points to Nora. `made.home` is the first step of the tutorial.
