# Voices and languages
<!-- agent-hint
covers: language selection, voice selection, voice catalog, voice presets
source: ovos_tts_plugin_polly/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page shows which language and which voice the plugin uses for a request.

## Language selection

For OVOS speech and for `synth()`, the first value in this list wins:

1. The language of the request.
2. The language of the OVOS session.
3. The `lang` key of the plugin.
4. The global OVOS language.

A direct call of `get_tts()`, `stream_tts()`, `stream_text()` or `get_speech_marks()` does not read the session. It uses the `lang` argument, then the `lang` key.

The plugin writes the tag in the form that Polly uses, for example `fr_ca` becomes `fr-CA`. It changes `zh-CN` and `zh-ZH` to `cmn-CN`.

The accepted languages are the `LanguageCode` values of the installed AWS SDK. When OVOS loads the plugin, it rejects a configured language that is not in that list. This command prints the list:

```bash
python3 -c 'from ovos_tts_plugin_polly import PollyTTS; print(sorted(PollyTTS.available_languages))'
```

## Voice selection

The plugin asks AWS for the voices of the region, the engine and the language. The answer includes bilingual voices. The plugin keeps it for five minutes.

Then it takes the first of these that applies:

1. The `voice` argument of the request. It must be in the answer, or the request fails.
2. The entry of the `voices` key for the language. It must be in the answer, or the request fails.
3. The `voice` key, when it is in the answer.
4. The first voice of the answer in alphabetical order.

A request with no language has no step 4. Its voice must be in the catalog of the engine. Voice names ignore letter case.

When the answer has no voice, the request fails with `ValueError`. Then set another `engine` or another `region`.

Use `voices` to set one voice for each language. Write each tag in the form `fr-CA`.

```json
{
  "tts": {
    "module": "ovos-tts-plugin-polly",
    "ovos-tts-plugin-polly": {
      "engine": "neural",
      "voices": {
        "fr-CA": "Gabrielle",
        "en-US": "Joanna"
      }
    }
  }
}
```

To print the voices of one language, use `describe_voices`:

```python
from ovos_tts_plugin_polly import PollyTTS

tts = PollyTTS(config={"engine": "neural", "region": "us-east-1"})
for voice in tts.describe_voices("pt-PT")["Voices"]:
    print(voice["Id"])
```

## Voice presets

The plugin registers the voice presets below, so that a tool can offer them. A preset names a voice and a language. It does not name an engine. When a preset sets the `voice` key and that voice is not in the answer of AWS, the plugin selects another voice of the answer.

The table puts first the languages that have an OVOS language leader. The `LanguageCode` list of the AWS SDK does not contain `es-CO`, `kab`, `bn-IN` or `mwr`. OVOS does not load the plugin when the configured language is one of these. A language with no row in this table can work. The command in [language selection](#language-selection) prints all the accepted languages.

| Language | Preset voices |
|----------|---------------|
| pt-PT | Ines, Cristiano |
| pt-BR | Vitoria, Ricardo, Camila |
| es-CO | no preset |
| fr-FR | Mathieu, Lea, Celine, Remi |
| it-IT | Bianca, Giorgio, Carla |
| de-DE | Vicki, Marlene, Hans, Daniel |
| nl-NL | Ruben, Lotte |
| da-DK | Naja, Mads |
| kab | no preset |
| hi-IN | Aditi, Kajal, Raveena |
| bn-IN | no preset |
| mwr | no preset |
| arb | Zeina |
| ca-ES | Arlet |
| cmn-CN | Zhiyu |
| cy-GB | Gwyneth |
| de-AT | Hannah |
| en-AU | Russell, Nicole, Olivia |
| en-GB | Emma, Brian, Amy, Arthur |
| en-GB-WLS | Geraint |
| en-IN | Raveena |
| en-NZ | Aria |
| en-US | Kevin, Salli, Matthew, Kimberly, Kendra, Justin, Joey, Joanna, Danielle, Ivy, Ruth, Gregory, Stephen |
| en-ZA | Ayanda |
| es-ES | Lucia, Enrique, Conchita |
| es-MX | Mia |
| es-US | Penelope, Miguel, Lupe, Pedro |
| fr-CA | Chantal, Gabrielle, Liam |
| is-IS | Karl, Dora |
| ja-JP | Takumi, Mizuki |
| ko-KR | Seoyeon |
| nb-NO | Liv |
| pl-PL | Maja, Jan, Jacek, Ewa |
| ro-RO | Carmen |
| ru-RU | Tatyana, Maxim |
| sv-SE | Astrid |
| tr-TR | Filiz |

The presets under `hi-IN` carry the `lang` value `en-IN`. If you copy one of them and you want Hindi, set `lang` to `hi-IN`.

---
[← Configuration](configuration.md) · [Home](index.md) · [SSML and lexicons →](ssml.md)
