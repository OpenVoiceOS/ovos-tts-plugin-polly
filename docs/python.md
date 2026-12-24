# Use from Python
<!-- agent-hint
covers: public methods of PollyTTS, speech marks, errors
source: ovos_tts_plugin_polly/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: bidirectional.md, streaming.md
-->

This page shows how to call the plugin from your own code. Each example needs AWS credentials.

## Write a file

```python
from ovos_tts_plugin_polly import PollyTTS

tts = PollyTTS(config={"engine": "neural", "region": "us-east-1"})
path, phonemes = tts.get_tts("Bonjour", "bonjour.mp3", lang="fr-CA")
```

`get_tts` writes audio in the configured `output_format`, for any file name. It returns the path and `None`, because Polly synthesis gives no phonemes here.

## Read audio while it arrives

```python
import asyncio

from ovos_tts_plugin_polly import PollyTTS


async def main():
    tts = PollyTTS(config={"engine": "neural", "region": "us-east-1"})
    with open("hello.mp3", "wb") as audio:
        async for chunk in tts.stream_tts("Hello world", lang="en-US"):
            audio.write(chunk)


asyncio.run(main())
```

## Methods

| Method | Result |
|--------|--------|
| `get_tts(sentence, wav_file, lang=None, voice=None)` | Writes a file. Returns `(wav_file, None)`. |
| `stream_tts(sentence, lang=None, voice=None)` | Async iterator of audio bytes. |
| `stream_text(text_chunks, lang=None, voice=None)` | [Bidirectional streaming](bidirectional.md). |
| `get_speech_marks(sentence, lang=None, voice=None, mark_types=("sentence", "word", "viseme"))` | List of timing dictionaries. |
| `describe_voices(language_code="en-US", engine=None)` | `{"Voices": [...]}`, with all result pages. |

With `language_code=None`, `describe_voices` returns the voices of all languages.

## Speech marks

Speech marks give the time of each sentence, word or viseme in the audio.

```python
from ovos_tts_plugin_polly import PollyTTS

tts = PollyTTS(config={"engine": "neural", "region": "us-east-1"})
marks = tts.get_speech_marks("Hello world", lang="en-US", mark_types=["word"])
```

- The valid mark types are `sentence`, `word`, `viseme` and `ssml`.
- `get_speech_marks` accepts only the `standard` and `neural` engines. Another engine raises `ValueError`.
- The call is a separate request to AWS.
- OVOS does not use these marks for mouth movement.

## Errors

The plugin raises `ValueError` for an invalid setting, an invalid mark type, or a voice that does not fit the language. AWS errors come from `boto3` and reach your code.

---
[← Bidirectional streaming](bidirectional.md) · [Home](index.md) · [Docker →](docker.md)
