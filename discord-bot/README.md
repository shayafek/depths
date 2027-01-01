# Depths Bot

The Discord bot of [Depths](https://playdepths.web.app). It runs on Cloudflare Workers, inside the free plan, with nothing to keep open on a computer.

[![Deploy to Cloudflare](https://deploy.workers.cloudflare.com/button)](https://deploy.workers.cloudflare.com/?url=https://github.com/shayafek/depths/tree/main/discord-bot)

## Set up
1. Add the bot to the server with Administrator rights.
2. Press the button above, and paste the bot token when Cloudflare asks for `DISCORD_TOKEN`.
3. Open the address of the new Worker once. It registers the commands and says when the bot is ready.

The server needs the channels `welcome`, `new-members` (made if missing), `announcements`, `giveaways`, `discord-notices` and `team-chat`. The bot finds them by name during setup. Open the Worker's address again after you replace one of them.

Resetting the bot token in Discord stops the bot until `DISCORD_TOKEN` is replaced in Cloudflare.

## Commands
| Who | Commands |
|---|---|
| Everyone | `/play` `/dig` `/tip` `/controls` `/help` |
| Moderators | `/giveaway start, end, reroll, cancel` `/poll` `/ban` `/unban` `/kick` `/timeout` `/clear` |
| Owner and Admins | `/announce`, and pinging @everyone |

## How it works
- Discord calls `/interactions` for each command. The signature is checked first.
- A timer runs once a minute. It welcomes new people and closes giveaways that are due, so both can take up to a minute.
- New people: Discord's own join messages go to `discord-notices`. The bot answers each one in `new-members` and marks it with 👋.
- Giveaways keep no database. The message holds the state and the 🎉 reactions are the entries, up to 3,000 people.

Test with `npm test`. It uses a fake Discord and needs no token.
