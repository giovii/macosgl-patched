# Recovery Manifest

Source artifact:

- `/Users/giovii/Documents/New project 2/GoonerLockSub-3.0.1.dmg`
- SHA-256: `b0fd64294ed1b4fcd9ccca817e95eb31183c42930e59a9848fc6a2dae8cd72a4`
- macOS bundle: `GoonerLockSub.app`
- recovered version: `3.0.1`

Recovered exactly from the app bundle:

- `goonerlock/session/signalling_client.py`
- `goonerlock/i18n/__init__.py`, with PyQt fallback added for tests
- locale JSON files, with onboarding licence sections removed
- HTML/CSS web UI resources
- bundled fonts
- binaural YAML packs
- icons and model resources

Reconstructed from compiled Cython modules:

- application coordinator and startup flow
- config/constants/store
- licence and server-validator compatibility shims
- UI module surfaces
- detection/session/overlay/stat/toy/challenge/webrtc module surfaces

Licensing removal:

- app startup does not construct or show a licence window
- onboarding has no licence page
- locale files no longer expose onboarding licence text
- local store purges old activation state
- validator shims perform no remote activation or entitlement checks

Known limits:

- Cython-compiled modules were not decompiled into exact original source
- PyQt5 is required to run the actual desktop UI
- unsigned app packaging is local-first and not notarized
- third-party asset/model/font licence review is still required before publishing
