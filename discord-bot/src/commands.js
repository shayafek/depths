// The list of slash commands that Discord shows. Discord hides each one from members without its permission.
import { PERM, bits } from './discord.js';
const STRING = 3, INT = 4, USER = 6, SUB = 1;
const ping = { type: STRING, name: 'ping', description: 'Who gets a ping', choices: [{ name: 'Nobody', value: 'none' }, { name: 'News Pings role', value: 'news' }, { name: '@everyone', value: 'everyone' }] };
const which = { type: STRING, name: 'giveaway', description: 'Which giveaway', required: true, autocomplete: true };
const user = { type: USER, name: 'user', description: 'Who', required: true };
const reason = { type: STRING, name: 'reason', description: 'Why', max_length: 300 };
const min = (name, m) => ({ name, value: String(m) });

export const COMMANDS = [
  { name: 'giveaway', description: 'Make and manage giveaways', default_member_permissions: bits(PERM.MANAGE_MESSAGES), options: [
    { type: SUB, name: 'start', description: 'Start a giveaway', options: [
      { type: STRING, name: 'prize', description: 'What people can win', required: true, max_length: 200 },
      { type: STRING, name: 'length', description: 'How long it stays open', required: true, choices: [min('10 minutes', 10), min('1 hour', 60), min('6 hours', 360), min('12 hours', 720), min('1 day', 1440), min('3 days', 4320), min('1 week', 10080), min('2 weeks', 20160)] },
      { type: INT, name: 'winners', description: 'How many winners (1 if empty)', min_value: 1, max_value: 20 },
      { type: STRING, name: 'details', description: 'Anything people should know', max_length: 800 },
      ping,
    ] },
    { type: SUB, name: 'end', description: 'Pick the winners now', options: [which] },
    { type: SUB, name: 'reroll', description: 'Pick one new winner', options: [which] },
    { type: SUB, name: 'cancel', description: 'Stop a giveaway without a winner', options: [which] },
  ] },
  { name: 'announce', description: 'Write a message in announcements', default_member_permissions: bits(PERM.MANAGE_GUILD), options: [ping] },
  { name: 'poll', description: 'Ask the server a question', default_member_permissions: bits(PERM.MANAGE_MESSAGES), options: [
    { type: STRING, name: 'question', description: 'The question', required: true, max_length: 300 },
    { type: STRING, name: 'answers', description: 'Two to ten answers with a comma between them', required: true, max_length: 600 },
    { type: INT, name: 'days', description: 'How many days it stays open (1 if empty)', min_value: 1, max_value: 14 },
  ] },
  { name: 'ban', description: 'Ban someone from the server', default_member_permissions: bits(PERM.BAN), options: [user, reason,
    { type: INT, name: 'delete_days', description: 'Also delete their messages from the last days', min_value: 0, max_value: 7 }] },
  { name: 'unban', description: 'Let a banned person come back', default_member_permissions: bits(PERM.BAN), options: [{ type: STRING, name: 'user_id', description: 'Their user ID', required: true, max_length: 20 }] },
  { name: 'kick', description: 'Remove someone. They can join again', default_member_permissions: bits(PERM.KICK), options: [user, reason] },
  { name: 'timeout', description: 'Stop someone from writing for a while', default_member_permissions: bits(PERM.TIMEOUT), options: [user,
    { type: STRING, name: 'length', description: 'For how long', required: true, choices: [min('10 minutes', 10), min('1 hour', 60), min('1 day', 1440), min('1 week', 10080), min('End the timeout now', 0)] }, reason] },
  { name: 'clear', description: 'Delete the newest messages in this channel', default_member_permissions: bits(PERM.MANAGE_MESSAGES), options: [{ type: INT, name: 'count', description: 'How many', required: true, min_value: 1, max_value: 100 }] },
  { name: 'play', description: 'Get the link to the game' },
  { name: 'dig', description: 'Dig a hole and see what you find' },
  { name: 'tip', description: 'Get a tip for the game' },
  { name: 'controls', description: 'See the keys of the game' },
  { name: 'help', description: 'See what this bot can do' },
];
