# AGENTS.md

`ovos-tts-transformer-audiosr` is an OpenVoiceOS TTS transformer plugin.
It upscales the audio file of a TTS plugin to 48 kHz with `audiosronnx`.

## Map

| Path | Content |
|---|---|
| `ovos_tts_transformer_audiosr/__init__.py` | The plugin class `AudioSRTTSTransformer` |
| `ovos_tts_transformer_audiosr/version.py` | The version block that the release workflows change |
| `pyproject.toml` | Dependencies and the `opm.transformer.tts` entry point |
| `test/test_transformer.py` | Unit tests with a mock engine |
| `test/test_e2e.py` | One upscale with the real `novasr` model |
| `docs/` | User pages and `check_examples.py` |
| `.github/workflows/` | Calls to the shared workflows of `OpenVoiceOS/gh-automations`, and `conventional-label.yml`, which runs `bcoe/conventional-release-labels` |

## Setup and tests

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/python -m pytest test
```

- `build-tests.yml` builds the package, installs it with the `test` extra and runs `test`.
- `coverage.yml` runs `test` with coverage of `ovos_tts_transformer_audiosr`.
- `lint.yml` runs `ruff check`.
- `license_check.yml`, `pip_audit.yml` and `repo-health.yml` check licences, known vulnerabilities and repository files.
- `test/test_e2e.py` downloads a model from Hugging Face, so it needs network access.

Lint:

```bash
ruff check .
```

Docs check. No workflow runs it:

```bash
python3 docs/check_examples.py
```

## Rules that the tests enforce

- The default engine is `novasr`.
- The entry point name is `ovos-tts-transformer-audiosr`.
- The plugin loads the engine once and keeps it.
- `transform` returns the original path when the file is at 48 kHz, or when the load or the upscale fails.
- `transform` keeps the keys of `context`.
- The tests patch `audiosronnx.load_sr`, so keep the import of `load_sr` inside `_load_engine`.

## Release

Do not edit `version.py`.
`release_workflow.yml` changes the version and makes a GitHub prerelease when a pull request merges into `dev`.
A pull request with the label `ignore-for-release` makes no version bump and no prerelease.
A pull request that changes only documentation makes none either.
A script in `docs/`, such as `check_examples.py`, does not count as documentation.

The workflow also tries to publish to PyPI, but the package is not on PyPI.
`publish_stable.yml` runs on a push to `master`.
`conventional-label.yml` labels each pull request from its title, so use conventional titles.
