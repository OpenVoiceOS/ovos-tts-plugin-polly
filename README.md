# Amazon Polly TTS plugin for OVOS
<!-- agent-hint
covers: install, mycroft.conf block, main config keys, one Python example, links into docs/
source: ovos_tts_plugin_polly/__init__.py, pyproject.toml, Dockerfile
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) plugin gives OVOS a text-to-speech (TTS) voice from [Amazon Polly](https://aws.amazon.com/polly/). Amazon Polly is a cloud service of Amazon Web Services (AWS). The plugin needs AWS credentials and a network connection.

## Install

```bash
uv pip install --prerelease=allow ovos-tts-plugin-polly
```

Use `--prerelease=allow`, because these pages describe features that only the prereleases have.

Install the plugin in the environment that runs OpenVoiceOS. Then restart OpenVoiceOS.

The OVOS audio service also needs an audio player for this plugin: `ffplay`, `paplay` or `aplay`.

## Configuration

Add this block to `mycroft.conf`:

```json
{
  "tts": {
    "module": "ovos-tts-plugin-polly",
    "ovos-tts-plugin-polly": {
      "access_key_id": "YOUR_ACCESS_KEY_ID",
      "secret_access_key": "YOUR_SECRET_ACCESS_KEY",
      "region": "us-east-1",
      "engine": "neural"
    }
  }
}
```

Set the two keys together, or set neither. Without them, the plugin uses the AWS credential provider chain of `boto3`. Do not commit credentials to a repository.

Give the AWS identity the permissions `polly:DescribeVoices` and `polly:SynthesizeSpeech`.

| Key | Default | Effect |
|-----|---------|--------|
| `access_key_id` | none | AWS access key ID. |
| `secret_access_key` | none | AWS secret access key. |
| `region` | `us-east-1` | AWS region of Amazon Polly. |
| `engine` | `standard` | `standard`, `neural`, `long-form` or `generative`. |
| `voice` | `Matthew` | Preferred Polly voice. |
| `output_format` | `mp3` | Audio format. |
| `enable_streaming` | none | Set `true` to play audio while it arrives. |

`Matthew` is an `en-US` voice. For a language that the preferred voice does not speak, the plugin selects a voice of that language. [Configuration](docs/configuration.md) lists all the keys.

## Example

This code writes one MP3 file. It needs AWS credentials.

```python
from ovos_tts_plugin_polly import PollyTTS

tts = PollyTTS(config={"engine": "neural", "region": "us-east-1"})
tts.get_tts("Hello world", "hello.mp3", lang="en-US")
```

## Docker

The repository has a `Dockerfile` that serves the plugin with [ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server) on port `9666`. See [Docker](docs/docker.md).

## Documentation

| Page | What you get there |
|------|--------------------|
| [Configuration](docs/configuration.md) | All the keys, credentials, audio formats and the cache. |
| [Voices and languages](docs/voices.md) | How the plugin selects a voice, and the voice presets. |
| [SSML and lexicons](docs/ssml.md) | The SSML tags and pronunciation lexicons. |
| [Streaming playback](docs/streaming.md) | Audio that plays while it arrives. |
| [Bidirectional streaming](docs/bidirectional.md) | Text that arrives in parts, with the Node.js helper. |
| [Use from Python](docs/python.md) | The methods, and speech marks. |
| [Docker](docs/docker.md) | The HTTP server image. |
| [OVOS technical manual: TTS plugins reference](https://openvoiceos.github.io/beta-technical-manual/tts-plugins-reference/) | This plugin among the other OVOS TTS plugins. |

## License

[Apache-2.0](LICENSE)
