# Docker
<!-- agent-hint
covers: the server image, credentials, build arguments, HTTP requests
source: Dockerfile, docker-compose.yml, .github/workflows/docker.yml
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

The image serves the plugin over HTTP with [ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server). The image has no credentials. Supply AWS credentials when you run it.

## Run the image

The `docker` workflow of the repository publishes the `dev` tag from the `dev` branch.

```bash
docker run --rm -p 9666:9666 \
  -e AWS_ACCESS_KEY_ID -e AWS_SECRET_ACCESS_KEY \
  ghcr.io/openvoiceos/ovos-tts-plugin-polly:dev
```

This command passes the variables of your shell into the container. For temporary credentials, add `-e AWS_SESSION_TOKEN`.

Then ask for speech. The default output is MP3.

```bash
curl "http://localhost:9666/synthesize/hello%20world" --output hello.mp3
```

Add `?lang=fr-FR` or `?voice=Joey` to select the [language or the voice](voices.md). The server answers a status request on `/status`. Its ElevenLabs-compatible routes start with `/elevenlabs`.

## Use a configuration file

You can mount a `mycroft.conf` file instead:

```json
{
  "tts": {
    "module": "ovos-tts-plugin-polly",
    "ovos-tts-plugin-polly": {
      "access_key_id": "YOUR_ACCESS_KEY_ID",
      "secret_access_key": "YOUR_SECRET_ACCESS_KEY",
      "region": "us-east-1",
      "voice": "Joanna",
      "engine": "neural"
    }
  }
}
```

```bash
docker run --rm -p 9666:9666 \
  -v "$PWD/mycroft.conf:/home/ovos/.config/mycroft/mycroft.conf:ro" \
  ghcr.io/openvoiceos/ovos-tts-plugin-polly:dev
```

Keep this file out of git. The server runs as user ID `1000`, so that user must be able to read the file.

Your file replaces the file in the image. Set `region`, `voice` and `engine` in it, or the plugin uses its own defaults. The server reads the plugin keys from the `tts.ovos-tts-plugin-polly` section.

## Build the image

The build arguments set the values of the configuration file in the image.

| Build argument | Default |
|----------------|---------|
| `POLLY_VOICE` | `Joanna` |
| `POLLY_ENGINE` | `neural` |
| `POLLY_REGION` | `us-east-1` |

```bash
docker build --build-arg POLLY_VOICE=Joey -t polly-tts .
```

The image configuration sets no `lang`. A voice of another language than the request gets replaced, as [voice selection](voices.md#voice-selection) describes.

## Compose

`docker-compose.yml` runs the `dev` image on port `9666` with a health check on `/status`. The Compose file passes no AWS credentials. To mount your configuration file, remove the comment marks from the `volumes` lines. Then run `docker compose up`.

---
[← Use from Python](python.md) · [Home](index.md)
