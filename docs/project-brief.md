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
