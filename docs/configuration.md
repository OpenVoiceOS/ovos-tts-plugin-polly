# Configuration
<!-- agent-hint
covers: config keys and defaults, credentials, output formats, sample rates, cache, transport
source: ovos_tts_plugin_polly/__init__.py, ovos_tts_plugin_polly/bidirectional.py
generated: no
verify: python3 docs/check_examples.py
see: voices.md, ssml.md, streaming.md
-->

This page lists each setting of the plugin. Put the keys in the `tts.ovos-tts-plugin-polly` section of `mycroft.conf`.

```json
{
  "tts": {
    "module": "ovos-tts-plugin-polly",
    "ovos-tts-plugin-polly": {
      "region": "us-east-1",
      "engine": "neural",
      "output_format": "mp3"
    }
  }
}
```

The plugin checks `engine`, `output_format`, `sample_rate`, `lexicon_names`, `chunk_size` and the key pair when it loads. An invalid value raises `ValueError`.

## Plugin keys

| Key | Default | Effect |
|-----|---------|--------|
| `access_key_id` | none | AWS access key ID. |
| `key_id` | none | Alias of `access_key_id`. It has priority when you set both. |
| `secret_access_key` | none | AWS secret access key. |
| `secret_key` | none | Alias of `secret_access_key`. It has priority when you set both. |
| `session_token` | none | Token of temporary credentials. The plugin reads it only with a key pair. |
| `profile_name` | none | Name of an AWS profile. |
| `region` | `us-east-1` | AWS region of Amazon Polly. |
| `engine` | `standard` | `standard`, `neural`, `long-form` or `generative`. |
| `voice` | `Matthew` | Preferred voice. See [voice selection](voices.md#voice-selection). |
| `voices` | `{}` | Map from a language tag to a voice. |
| `lang` | none | Language to use when the request and the session give none. See [language selection](voices.md#language-selection). |
| `output_format` | `mp3` | See [audio formats](#audio-formats). |
| `sample_rate` | see below | See [audio formats](#audio-formats). |
| `lexicon_names` | `[]` | Up to five [pronunciation lexicons](ssml.md#pronunciation-lexicons). |
| `enable_streaming` | none | Set `true` for [streaming playback](streaming.md). |
| `preloaded_cache` | none | Root directory of the persistent audio cache. |
| `chunk_size` | `4096` | Size in bytes of one audio read. From 256 to 1048576. |
| `connect_timeout` | `5` | Seconds to connect to AWS. |
| `read_timeout` | `30` | Seconds to wait for data from AWS. |
| `max_attempts` | `3` | Total attempts of one AWS request. |
| `max_pool_connections` | `10` | Size of the HTTP connection pool. |
| `bidirectional_command` | none | Command of the [bidirectional helper](bidirectional.md), as a list of arguments. |
| `bidirectional_timeout` | `30` | Seconds without audio before the helper stops with an error. |

The plugin also turns on TCP keepalive and the `standard` retry mode of the AWS SDK.

## Keys of ovos-plugin-manager

The base classes of `ovos-plugin-manager` read these keys.

| Key | Effect |
|-----|--------|
| `enable_cache` | Default `true`. Set `false` to synthesize each sentence again. |
| `persist_cache` | Default `false`. Set `true` to keep audio for the next start. |
| `persist_thresh` | Default `1`. With `persist_cache`, the number of uses of a sentence before the persistent cache keeps it. `ovos-plugin-manager` counts a use of cached audio from version `3.2.2a1`. |
| `min_free_percent` | Default `75`. The OVOS audio service deletes the oldest temporary audio when the free disk space is under this percentage and also under 50 MB. |
| `sentence_tokenize` | Default off. Set `true` so that OVOS speech synthesizes each sentence of a text separately. Streaming playback does not use it. |
| `play_args` | Command of the [streaming player](streaming.md#players). |
| `pulse_duck` | Default `false`. Set `true` so that streaming playback does not send the duck and unduck messages. |
| `log_timestamps` | Default `false`. Set `true` to write timing data to the debug log. |

## Credentials

The plugin takes credentials in one of two ways:

- Set `access_key_id` and `secret_access_key`. Add `session_token` for temporary credentials.
- Set neither. The AWS credential provider chain of `boto3` then finds them, for example in environment variables or in a workload role.

`profile_name` selects an AWS profile. The plugin always sends the `region` key to AWS, so set the region there.

The AWS identity needs these permissions:

| Permission | Needed for |
|------------|------------|
| `polly:DescribeVoices` | Voice selection. |
| `polly:SynthesizeSpeech` | Synthesis and speech marks. |
| `polly:StartSpeechSynthesisStream` | [Bidirectional streaming](bidirectional.md). |

## Audio formats

The default `sample_rate` of `mp3` and `ogg_vorbis` depends on the engine.

| `output_format` | File extension | Allowed `sample_rate` | Default `sample_rate` |
|-----------------|----------------|-----------------------|-----------------------|
| `mp3` | `mp3` | 8000, 16000, 22050, 24000, 44100, 48000 | 22050 (`standard`), 24000 (other engines) |
| `ogg_vorbis` | `ogg` | 8000, 16000, 22050, 24000, 44100, 48000 | 22050 (`standard`), 24000 (other engines) |
| `ogg_opus` | `opus` | 48000 | 48000 |
| `pcm` | `wav` | 8000, 16000 | 16000 |
| `mulaw` | `ul` | 8000 | 8000 |
| `alaw` | `al` | 8000 | 8000 |

Write `sample_rate` as a number or as a string. AWS can reject a combination that the plugin accepts.

The plugin saves `pcm` audio as a mono 16-bit WAV file. `mulaw` and `alaw` files hold raw telephony data with no header, so they need a compatible player.

## Audio cache

The plugin keeps a separate cache for each combination of these settings: voice, language, region, engine, format, sample rate, lexicon names and cache root.

With `preloaded_cache`, the plugin makes one hashed subdirectory of that root for each combination. It does not read audio files that are directly in the root.

The cache does not see a change in the content of a lexicon. After you change a lexicon, delete the cached audio.

---
[Home](index.md) · [Voices and languages →](voices.md)
