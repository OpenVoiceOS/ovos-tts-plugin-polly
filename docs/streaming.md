# Streaming playback
<!-- agent-hint
covers: enable_streaming, players, stop, partial downloads
source: ovos_tts_plugin_polly/__init__.py, ovos_tts_plugin_polly/playback.py
generated: no
verify: python3 docs/check_examples.py
see: bidirectional.md, python.md
-->

With streaming playback, OVOS plays the audio while it arrives from AWS. You send the full sentence at the start.

```json
{
  "tts": {
    "module": "ovos-tts-plugin-polly",
    "ovos-tts-plugin-polly": {
      "enable_streaming": true,
      "output_format": "mp3"
    }
  }
}
```

```mermaid
flowchart LR
    A[Sentence] --> B{In the cache?}
    B -- yes --> C[Playback queue]
    B -- no --> D[Amazon Polly]
    D --> E[Player]
    D --> F[Temporary file]
    F -- complete --> G[Audio file and cache]
```

*Diagram:* A cached sentence goes to the normal playback queue. For other sentences, each audio part goes to the player and to a file.

## Players

The default player is the first of `ffplay`, `paplay` and `aplay` that is installed. The OVOS audio service prepares this player when it loads the plugin, also with streaming off. With no player and no `play_args`, that step fails.

Use `ffplay` for `mp3`, `ogg_vorbis` and `ogg_opus`. The `pcm` stream starts with a WAV header.

`mulaw` and `alaw` are raw data at 8000 Hz. For them, set `play_args` to a player command that reads this format from standard input. `ovos-plugin-manager` reads this key from version `3.3.3a1`.

## Stop and errors

- `stop()` and `shutdown()` cancel the active stream and end the default player.
- The plugin writes to a temporary file. It renames the file only when the audio is complete.
- A stopped or failed stream leaves no partial file and no cache entry.
- After a stop, the plugin does not start to listen.
- One plugin instance plays one stream at a time. A second one raises `RuntimeError`.
- The plugin does not play a partly spoken sentence again.

## Custom players

`init()` takes a `callbacks` object of the `StreamingTTSCallbacks` class of `ovos-plugin-manager`. Give it a `stream_abort()` method that stops the player at once.

The method must be thread-safe and must not block. It must also end a `stream_start`, `stream_chunk` or `stream_stop` call that waits. These calls run outside the event loop.

---
[← SSML and lexicons](ssml.md) · [Home](index.md) · [Bidirectional streaming →](bidirectional.md)
