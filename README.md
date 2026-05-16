# GoonerLockSub 3.0.1 Source Recovery

This repository was reconstructed from the read-only macOS artifact
`GoonerLockSub-3.0.1.dmg`.

Artifact provenance:

- SHA-256: `b0fd64294ed1b4fcd9ccca817e95eb31183c42930e59a9848fc6a2dae8cd72a4`
- Bundle version: `3.0.1`
- Bundle id: `com.goonerlock.sub`

The original repository was not present. Many application modules in the app
bundle were Cython-compiled `.cpython-39-darwin.so` files, so those modules are
reconstructed Python implementations. Plain resources such as HTML, CSS,
locales, fonts, YAML packs, icons, and model assets were copied from the bundle.

## Free Mode

Licensing was removed as product behavior, not bypassed:

- no licence-key entry screen is shown;
- no activation endpoint is called;
- no server entitlement validator or heartbeat can lock the app;
- compatibility classes return a local free entitlement only for old imports.

Pairing/signalling APIs are preserved separately because they are application
features, not licence enforcement.

## Development

```bash
/opt/homebrew/bin/python3.11 -m venv /Users/giovii/.goonerlocksub-venv311
. /Users/giovii/.goonerlocksub-venv311/bin/activate
python -m pip install -e '.[app,test]'
pytest
goonerlocksub
```

The runtime venv is intentionally outside this repo because Qt's macOS plugin
loader is brittle when the virtualenv path contains spaces.

## Local macOS App Bundle

The first packaging target is unsigned:

```bash
python scripts/build_macos_app.py
```

The local app is written to `dist/GoonerLockSub.app`. By default it is a
source-linked app bundle that launches the recovered repo through the external
runtime venv. A self-contained PyInstaller experiment is available with
`python scripts/build_macos_app.py --self-contained`, but PyQtWebEngine still
needs a dedicated packaging pass before that build should be treated as
release-grade.
