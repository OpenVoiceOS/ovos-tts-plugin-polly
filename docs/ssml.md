# SSML and lexicons
<!-- agent-hint
covers: SSML tags, whisper translation, pronunciation lexicons
source: ovos_tts_plugin_polly/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page shows how the plugin handles Speech Synthesis Markup Language (SSML) and pronunciation lexicons.

## SSML

Send SSML in the sentence:

```xml
<speak>Wait. <break time="1s"/> <whispered>This is a secret.</whispered></speak>
```

The plugin declares these tags to OVOS as supported:

| Tags |
|------|
| `speak`, `say-as`, `voice`, `prosody`, `break`, `emphasis`, `sub`, `lang`, `phoneme`, `w`, `p`, `s`, `mark` |
| `whisper`, `whispered` |
| `amazon:auto-breaths`, `amazon:domain`, `amazon:effect` |

The plugin handles the text in this order:

1. It changes `<whispered>` to `<amazon:effect name="whispered">`.
2. It sends the text as SSML when it finds an SSML tag. These tags count: each tag of the first and third rows of the table.
3. It adds `<speak>` around SSML text that has no `<speak>` tag.
4. It sends all other text as plain text. `2 < 3` and `<tom@example.com>` do not count as SSML.

The plugin does not convert `<whisper>`. A text whose only tag is `<whisper>` goes to AWS as plain text. To whisper, use `<whispered>`.

Each Polly engine supports a different set of tags. AWS returns the error for a tag that the engine does not support.

## Pronunciation lexicons

A lexicon is a list of pronunciations that you store in Amazon Polly. Set `lexicon_names` to the names of up to five lexicons of your AWS region:

```json
{
  "tts": {
    "module": "ovos-tts-plugin-polly",
    "ovos-tts-plugin-polly": {
      "lexicon_names": ["MyNames"]
    }
  }
}
```

A name has from 1 to 20 letters and digits. Polly applies only the lexicons that match the language of the selected voice.

The plugin does not upload lexicons. Make them with the AWS tools.

---
[← Voices and languages](voices.md) · [Home](index.md) · [Streaming playback →](streaming.md)
