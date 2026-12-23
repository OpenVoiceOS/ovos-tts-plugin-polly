# ovos-tts-plugin-polly

An OVOS TTS plugin that sends synthesis to Amazon Polly. Class `PollyTTS`, a `StreamingTTS` of `ovos-plugin-manager`.

## Map

| Path | Content |
|------|---------|
| `ovos_tts_plugin_polly/__init__.py` | `PollyTTS`, cache context, validator, voice presets |
| `ovos_tts_plugin_polly/playback.py` | Default streaming player with `stream_abort()` |
| `ovos_tts_plugin_polly/bidirectional.py` | `stream_text`: starts the Node.js helper |
| `ovos_tts_plugin_polly/bridge/` | The Node.js helper and its npm files |
| `ovos_tts_plugin_polly/version.py` | Version. The release workflows write it |
| `tests/` | pytest files, and `bridge.test.mjs` for the helper |
| `Dockerfile`, `docker-compose.yml` | `ovos-tts-server` image with this plugin |
| `docs/` | User documentation and `check_examples.py` |

## Setup and tests

The commands of `.github/workflows/unit-tests.yml`, with `uv` and a local `.venv`:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e . pytest pytest-asyncio
.venv/bin/python -m pytest -q
npm ci --ignore-scripts --prefix ovos_tts_plugin_polly/bridge
node --test tests/bridge.test.mjs
```

`.github/workflows/lint.yml` runs ruff through the shared `gh-automations` workflow. A ruff finding does not fail that job.

```bash
ruff check .
```

Check the documentation tables against the source:

```bash
python3 docs/check_examples.py
```

## Rules

- Tests use a `botocore` stub (`tests/conftest.py`). They need no AWS credentials and send no request.
- An invalid `engine`, `output_format`, `sample_rate` or `lexicon_names` must fail before the plugin makes an AWS session (`tests/test_features.py`).
- Text with angle brackets that are not SSML stays plain text (`tests/test_correctness.py`).
- The audio cache must not cross engines, rates, lexicons, voices, languages or regions (`tests/test_features.py`).
- A stopped or failed stream leaves no partial file (`tests/test_streaming.py`).
- Change `docs/` with the code: `check_examples.py` compares keys, defaults, formats, SSML tags, presets and signatures.
