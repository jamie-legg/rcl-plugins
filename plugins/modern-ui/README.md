# Retrocycles Aesthetics

A visual skin for the **standard Armagetron Advanced 0.2.9-r Rust client,
plugin API 2**. No replacement executable is required. The plugin ID stays
`modern-ui`, so this replaces the earlier Modern UI or combined preview.

Version **0.3.1** corrects the undersized title and menu text in 0.3.0 and restores
the source client's left margin. The plugin details show the installed version.

Manrope, compact mouse-enabled menus, recorded menu artwork, the source client's
UI sounds, wall and camera presets, and a minimal HUD come from Ellis's client.
There are no leaderboards, RCL profiles, account dashboards, queues, HTTP requests
or credential storage. The original game's login and team settings remain game
settings. The game's own scoreboard supplies match and team scores.

## Install

1. Download [**modern-ui.rclp**](https://github.com/jamie-legg/rcl-plugins/releases/download/modern-ui-v0.3.1/modern-ui.rclp).
   Keep that exact filename.
2. Put it in **plugins/** beside your existing **rcl.exe**. Replace an older
   `modern-ui.rclp` if present; keep your existing `user.cfg`.
3. Start the game and open **Plugins → Retrocycles Aesthetics → Use This Plugin**.
   Switch it on, then press **Back** or **Esc** to return.

The installed plugin stays listed when disabled. **Back only closes a menu**;
use **Use This Plugin: Off** to restore the default presentation. Open Plugins
on the main menu to enable it again. During a game, enabling waits for the next
round, as in the standard host.

After replacing a package, restart the game or use **Plugins → Load Again**.
**Find More** opens the online catalogue; **Load Again** rescans your local files.
A developer folder `plugins/modern-ui/` takes precedence over the package: move
that folder out of `plugins/` when testing a downloaded package. If recovering
from the old combined preview, close the client before replacing its package.

**Find Plugins** uses Syn's signed catalogue. This source submission appears
there only after the maintainer merges and publishes it. Manual installation
works independently of catalogue publication. A server may restrict plugins
under its normal policy.

## Appearance options

Settings contains **appearance presets** for walls and cameras and **interface
options** for meter size, exact values, menu hints, animation and the original
HUD. The original sound settings remain accessible. Turning the skin off
restores your previous appearance and preset settings.

The API 2 host controls menu geometry, font metrics, its opening title and
server browser. Those parts cannot reproduce every C++ or custom API 3 detail.
In particular, individual menu rows cannot have different type sizes, help text
uses the host's small fixed size, and per-page title positions and illustrated
preset cards from the earlier custom preview are unavailable. This release
corrects the scale and margin; it does not claim exact presentation parity.
The recorded menu walls use 128 cached trajectory plots with a cross-fade;
rider markers follow the original samples. This keeps rendering within API 2's
frame budget without requiring its host to add line batching.
Camera presets use the supported Rust settings. API 2 does not expose watched
spectator resources or authoritative team totals to scripts: the HUD shows
available local resources, and the standard scoreboard is retained.

## Build

From this repository's root:

```sh
python tools/build_modern_ui.py --check
python tools/rclp.py check plugins/modern-ui
python tools/rclp.py pack plugins/modern-ui dist
```

The versioned build output must be renamed to `modern-ui.rclp` for manual
installation. `python tools/build_modern_ui.py --font` regenerates the native
font atlases from the supplied Manrope font and needs Pillow. Edit Lua under
`src/modern-ui/`, then run the generator without `--check`.
`python tools/build_modern_ui.py --art` regenerates the cached replay plots and
dashed circle from the supplied data and also needs Pillow.

`ASSETS.json` records the original assets and hashes; CREDITS.txt, LICENSE.txt,
OFL.txt and data provenance files retain their attribution. The separate
competitive prototype is preserved under `prototypes/rcl-competitive`.
