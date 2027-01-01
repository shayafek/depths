// Everything the bot says about the game.
export const GAME = 'https://playdepths.web.app';
export const GOLD = 0xFFCB3D, GREEN = 0x5DBB3F, BLUE = 0x4FA3F0, GREY = 0x6B7280;

export const WELCOMES = [
  'Grab a pickaxe. The caves are waiting.',
  'Mind the lava, and say hi before you dig.',
  'The Jelly King already knows you are here.',
  'There is a spot by the campfire with your name on it.',
  'First rule of mining: show us your best find.',
];
export const TIPS = [
  'Deep stone needs an iron pickaxe, and diamonds need a gold one.',
  'An axe cuts wood much faster than a pickaxe.',
  'Give a cat a fish or a dog some meat, and it becomes your friend.',
  'Dogs fight monsters with you, and cats help you heal.',
  'Green slimes leave you alone unless you hit them.',
  'If you die, your ore, gems and gel wait in a bag at that spot.',
  'Cook your meat at a campfire.',
  'Press E next to a workbench, chest, door or bed to use it.',
  'Press the number of the item you hold again to empty your hands.',
  'Water caves hide glowing crystals and sunken treasure.',
  'Your world is saved in your browser. Clearing the browser data deletes it.',
];
// [chance, text]: the chances add up to 100
export const FINDS = [
  [30, 'a pile of plain stone. Every miner starts somewhere. 🪨'],
  [24, 'some iron ore. Time to heat up the furnace! ⚙️'],
  [16, 'a shiny vein of gold! ✨'],
  [10, 'an old chest. It creaks as you open it... 🧰'],
  [8, 'a diamond! Show-off. 💎'],
  [6, 'a grumpy slime. It was sleeping. 🟢'],
  [4, 'a RUBY! The rarest gem down here! ❤️‍🔥'],
  [2, 'the Jelly King himself. RUN! 👑'],
];
export const pick = list => list[Math.floor(Math.random() * list.length)];
export function dig(roll = Math.random() * 100) { for (const [chance, text] of FINDS) { if (roll < chance) return text; roll -= chance; } return FINDS[0][1]; }
