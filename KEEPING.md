# Keeping the list

`list.txt` is what the game reads: every plugin with its size and SHA-256, signed. The game uses nothing that isn't in it. The packages it names are in `packages/`.

## Once

`python tools/rclp.py keygen <private.pem>` makes the signing key and prints its public half, which goes into `st_pluginKey` in the client's `src/tools/tPluginRepo.cpp`. Whoever has the private file can give every player any plugin, so it stays out of this repository and out of GitHub. If it is lost, players need a new client.

## For each pull request

1. The check has to pass. Read the change: `plugin.json`, and every line of a script.
2. Someone else's plugin id is changed only with their word for it.
3. For ranked servers, a plugin must not tell more than the game's own screen does. Add its version to `reviewed.json`: `{ "speed-dial": ["1.0.0"] }`.
4. Merge, then `python tools/rclp.py publish <private.pem>` and commit `list.txt` and `packages/`.

A version that is out never changes. Keep old packages: a player may still have the list that names them.

To withdraw a plugin, delete its folder and publish. It leaves the page, but stays on the PCs that have it. To take only the ranked approval back, remove its version from `reviewed.json` and publish.

The number `serial` in the list goes up each time. A client refuses a list with a lower one than it has seen, so never go back to an old `list.txt`.
