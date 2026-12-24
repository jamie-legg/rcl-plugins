# Rust client plugins

`plugins/modern-ui` is an aesthetics-only plugin for the standard Rust client
API 2. Its reference is Ellis's competitive C++ CLIENT at 8a573fb0; that name
does not authorize adding competitive functionality to this skin.

- No RCL accounts, profiles, leaderboards, dashboards, queues or web access in
  modern-ui. Preserve that work in `prototypes/rcl-competitive` (RCL-526).
- Keep an unconditional `! plugins` action in the skin's main menu, including
  during games. Back closes a menu; only Use This Plugin changes enabled state.
- Edit `src/modern-ui/*.lua`, then run `python tools/build_modern_ui.py`.
- Test the packed file on the unmodified API 2 Rust client. A custom executable
  is not a substitute for plugin compatibility.
- Retain source attribution and ASSETS.json. Do not reconstruct source audio.
- Prototypes stay outside `plugins/` and the signed catalogue until compatible.
- Catalogue publication uses the maintainer's established signing procedure.
  Never replace the trusted key, bypass verification or mark a release reviewed
  without its maintainer's review.
