# Bidirectional streaming
<!-- agent-hint
covers: stream_text, the Node.js helper, its install, limits and credentials
source: ovos_tts_plugin_polly/bidirectional.py, ovos_tts_plugin_polly/bridge/stream.mjs, ovos_tts_plugin_polly/bridge/package.json
generated: no
verify: python3 docs/check_examples.py
see: streaming.md, configuration.md
-->

Use bidirectional streaming when your text arrives in parts, for example from a language model. Audio comes back while you still send text. This API is for your own code. OVOS speech does not use it.

The AWS SDK for Python does not have `StartSpeechSynthesisStream`. The plugin starts a small Node.js helper that uses the AWS SDK for JavaScript over HTTP/2.

## Install the helper

You need Node.js 22 or later. Install the helper dependencies in the package directory:

```bash
cd "$(python3 -c 'import pathlib, ovos_tts_plugin_polly; print(pathlib.Path(ovos_tts_plugin_polly.__file__).parent / "bridge")')"
npm ci --ignore-scripts
```

## Example

This needs `engine` set to `generative`, and a voice that your region offers for that engine.

```python
import asyncio

from ovos_tts_plugin_polly import PollyTTS


async def text_parts():
    yield "Hello, "
    yield "this text arrives in two parts."


async def main():
    tts = PollyTTS(config={"engine": "generative", "region": "us-east-1"})
    with open("speech.mp3", "wb") as audio:
        async for chunk in tts.stream_text(text_parts(), lang="en-US"):
            audio.write(chunk)


asyncio.run(main())
```

```mermaid
flowchart LR
    A[Text parts] --> B[PollyTTS.stream_text]
    B --> C[Node.js helper]
    C <--> D[Amazon Polly]
    C --> E[Audio bytes]
```

*Diagram:* The plugin sends each text part to the helper. The helper sends it to Amazon Polly and returns audio bytes.

## Rules

- `stream_text(text_chunks, lang=None, voice=None)` takes an async iterator and yields audio bytes.
- Each part is a nonempty string of plain text. Keep the spaces between parts. One part must fit in a 64 KiB input line.
- The audio has the configured `output_format`. `pcm` audio is raw 16-bit mono, with no WAV header.
- There is no audio cache and there are no speech marks.
- The AWS identity needs `polly:StartSpeechSynthesisStream` and `polly:DescribeVoices`.
- [Voice selection](voices.md#voice-selection) is the same as for other requests.
- The plugin does not send a request again. A helper error raises `RuntimeError`.
- When you close the iterator or cancel the task, the plugin stops the helper.

## Helper settings

`bidirectional_timeout` is the longest time in seconds without audio. A longer silence raises a timeout error. The default is `30`. Increase it when your text source has long pauses.

`bidirectional_command` runs another helper, as a list of arguments. The plugin starts it without a shell.

## Credentials

For each stream, the plugin takes the credentials of its Python AWS session and gives them to the helper in environment variables. It removes `AWS_PROFILE`, `AWS_DEFAULT_PROFILE` and old session tokens, so the helper uses the same AWS identity. A stream that already runs keeps its credentials.

The tests of the helper use simulated SDK event streams. For the engines and regions that support this API, see the [AWS documentation](https://docs.aws.amazon.com/polly/latest/dg/bidirectional-streaming.html).

---
[← Streaming playback](streaming.md) · [Home](index.md) · [Use from Python →](python.md)
