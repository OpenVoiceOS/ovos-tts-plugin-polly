# Amazon Polly TTS plugin documentation
<!-- agent-hint
covers: reading order of the documentation pages
source: ovos_tts_plugin_polly/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

Give your OpenVoiceOS assistant a cloud voice from Amazon Polly. The plugin has voice presets for 33 language tags.

The [README](../README.md) shows how to install the plugin.

| Page | What you get there |
|------|--------------------|
| [Configuration](configuration.md) | All the keys, credentials, audio formats and the cache. |
| [Voices and languages](voices.md) | How the plugin selects a voice, and the voice presets. |
| [SSML and lexicons](ssml.md) | The SSML tags and pronunciation lexicons. |
| [Streaming playback](streaming.md) | Audio that plays while it arrives. |
| [Bidirectional streaming](bidirectional.md) | Text that arrives in parts, with the Node.js helper. |
| [Use from Python](python.md) | The methods, and speech marks. |
| [Docker](docker.md) | The HTTP server image. |
