# How it works

<!-- agent-hint
covers: The path of one reply through the plugin, the output file, the log messages and the order of transformers.
source: ovos_tts_transformer_audiosr/__init__.py, ovos_audio/transformers.py in OpenVoiceOS/ovos-audio
generated: no
verify: python3 docs/check_examples.py
see: docs/engines.md
-->

This page tells you what happens to a reply between the TTS plugin and the speaker.

`ovos-audio` calls the plugin in its playback thread, immediately before playback.
The reply starts after the upscale ends.

```mermaid
flowchart TD
    A[The TTS plugin writes an audio file] --> B{Is the engine available?}
    B -- no --> P[Play the original file]
    B -- yes --> C[Read the file]
    C -- error --> P
    C --> D{48 kHz or more?}
    D -- yes --> P
    D -- no --> E[Upscale to 48 kHz]
    E -- error --> P
    E --> F[Write the _sr.wav file]
    F -- error --> P
    F --> G[Play the _sr.wav file]
```

The plugin loads the engine at the first reply, and keeps it.
It reads its configuration at start, so restart `ovos-audio` after a change.

## The output file

The plugin writes a 16-bit mono WAV file at 48 kHz next to the input file.
The input file stays.

| Input file | Output file |
|---|---|
| `reply.wav` | `reply_sr.wav` |
| `reply.ogg` | `reply.ogg_sr.wav` |

The plugin does not look for an earlier output file.
It upscales a cached reply again each time the reply plays.

## Log messages

An error in the plugin does not stop speech: the original file plays.

| The log contains | Level | Meaning |
|---|---|---|
| `Audio super-resolution enabled` | info | The engine object exists. This message comes before the model download. |
| `audiosronnx is not installed` | warning | Python cannot import `audiosronnx`. The original files play until you restart `ovos-audio`. |
| `Failed to load super-resolution engine` | warning | `audiosronnx` cannot load the engine. The original files play until you restart `ovos-audio`. |
| `Super-resolution failed` | warning | The read, the download, the model or the write failed. The original file plays, and the plugin tries again at the next reply. |
| `Upscaled TTS audio` | debug | The plugin wrote the output file. |

The `not installed` message tells you to run `pip install ovos-tts-transformer-audiosr`.
The package is not on PyPI, so use the [install steps](../README.md#install).

## More than one TTS transformer

Each transformer receives the file that the previous one returns.
This plugin has the priority 50.
The configuration cannot change it.

The order depends on the version of `ovos-audio`:

| `ovos-audio` | Order |
|---|---|
| 1.2.0 to 2.1.1a1 | The higher priority number runs first. |
| 2.1.1a2 and later | The lower priority number runs first. |

From 2.1.1a2, an `order` list in the `tts_transformers` section replaces the priority order.
A plugin that is not in the list does not run.
The `order` list needs a prerelease of `ovos-audio`, because the stable release 1.2.0 does not read it:

```bash
uv pip install --prerelease=allow "ovos-audio>=2.1.1a2" "ovos-plugin-manager<3.0.0"
```

This plugin requires `ovos-plugin-manager` below 3.0.0, so the command sets that limit.

Replace `your-other-tts-transformer` with the name of the other plugin.

```json
{
  "tts_transformers": {
    "order": ["your-other-tts-transformer", "ovos-tts-transformer-audiosr"],
    "your-other-tts-transformer": {},
    "ovos-tts-transformer-audiosr": {}
  }
}
```

---
[← Prev](engines.md) · [Home](index.md)
