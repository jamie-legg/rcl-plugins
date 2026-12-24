# Changes

## 2026-12-24

- RCL-525: separated Retrocycles Aesthetics 0.3.0 into a standard Rust API 2
  package. Kept appearance assets, native menus and presets, a minimal HUD and
  offline recorded artwork. Removed RCL profiles, leaderboards and hub pages.
  Kept Plugins reachable and verified exit, disable and re-enable behavior.
- RCL-526: preserved the competitive pages under their own `rcl-competitive`
  prototype ID, with the earlier HUD source and API 3 host patch. The prototype
  requires the previous custom host; queues remain future work.
- Added API 2 catalogue checks without changing the signed catalogue or its
  trust configuration. Manual installation works before the upstream maintainer
  merges and publishes the catalogue submission. See
  [validation](aesthetics-validation.md) and the plugin's installation guide.
