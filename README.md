# Depths

A pixel-art mining and crafting game for the browser. The whole game is one file: `public/index.html`.
`firebase.json` holds the hosting settings. More about the game is in `docs/project-brief.md`.

## Version numbers

The version has three numbers, for example `1.4.2`.

| Number | When it goes up |
|---|---|
| First (major) | Only when the owner says so. It starts at 1. |
| Second (regular) | Each regular release. The third number goes back to 0. |
| Third (hotfix) | Hotfixes and small changes. |

The version is written in one place, the `<meta name="version">` line at the top of `public/index.html`.
The title screen and the pause screen show it.

## Releasing

1. Change the version in `public/index.html` and add an entry to `CHANGELOG.md`.
2. Commit to `main`, and push.
3. Deploy that exact commit, never uncommitted files.
4. Run `./check-version.sh <live address>` to confirm that the live version matches.
5. Tag the commit that is live, for example `v1.0.0`, and push the tag.

Deploy with `firebase deploy --only hosting --project playdepths`. Always name the project.

`public/robots.txt` and the `X-Robots-Tag` header in `firebase.json` keep search engines away until the game is marked live. Remove both at launch.
