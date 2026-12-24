# Wayfinder · internal stress fixture

Keep this mod in tests. Do not bundle it with Echo, publish it as an example or include it in normal verification packs. It has its own test pin. Its only library dependency besides the SDK is Echo.

Run from the repository root with the [pinned SDK](../../README.md#versions-and-upgrades):

```sh
python3 scripts/verify_pack.py --case wayfinder --prepare --out dist/test-only
```

For a disposable live world use the [development host](../../docs/field-guide.md#live-prerequisites), a new output path and `--channel nightly` instead of `--prepare`. Only the driver teleports the player. The fixture reads the client camera, not an authoritative server pose.

- `wayfinder.marker` exercises two publishers. The zero-radius offer must show its specific error and preserve the active destination. A valid selection must clear the warning even when the bearing does not change.
- `wayfinder.placement` exercises left, right, above-bar and hidden states. The fixture supplies its own 48-pixel test strip; it does not read or replace the actual hotbar. The SDK tests also shrink the viewport below the minimum and restore it without reloading.
