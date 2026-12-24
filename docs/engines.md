# Engines

<!-- agent-hint
covers: The engine config key, the part of the input that each model gets, the licences and the model cache.
source: ovos_tts_transformer_audiosr/__init__.py, audiosronnx/engines/ in TigreGotico/audiosronnx
generated: no
verify: python3 docs/check_examples.py
see: docs/how-it-works.md
-->

This page helps you select the `engine` value.
Each engine is a model in `audiosronnx` that gives 48 kHz audio.

```json
{
  "tts_transformers": {
    "ovos-tts-transformer-audiosr": {"engine": "lavasr"}
  }
}
```

## The engines

The source of the plugin names these four engines.
`novasr` is the default.

| `engine` | Part of the input that reaches the model | Model repository | Model licence |
|---|---|---|---|
| `novasr` | Up to 8 kHz. The engine first resamples the input to 16 kHz. | [novasr](https://huggingface.co/OpenVoiceOS-Model-Exports/novasr) | Apache-2.0 |
| `lavasr` | Up to 8 kHz. The engine first resamples the input to 16 kHz. | [lavasr](https://huggingface.co/OpenVoiceOS-Model-Exports/lavasr) | Apache-2.0 |
| `hifiganbwe` | The full band. The engine resamples the input to 48 kHz. | [hifiganbwe](https://huggingface.co/OpenVoiceOS-Model-Exports/hifiganbwe) | MIT |
| `apbwe` | Up to 6 kHz. The engine first resamples the input to 12 kHz. | [apbwe](https://huggingface.co/OpenVoiceOS-Model-Exports/apbwe) | MIT |

If your voice has content above the limit in the table, the model generates the content of that band again.

The source of the plugin gives two reasons for the default: `novasr` sounds natural on wideband speech, and it is lightweight.
`audiosronnx` describes `novasr` as a model of about 229 KB, with a lower fidelity than `lavasr`.
It describes `lavasr` as a model of about 52 MB.

## Other engine names

The plugin gives the `engine` value to `load_sr` of `audiosronnx`.
Thus it accepts each super-resolution engine of the installed `audiosronnx`, for example `sidon`, `flowhigh` and `callenhancer`.

- `audiosronnx` states that these three engines are generative. The detail that they add is invented, not recovered.
- The model of `callenhancer` has the CC-BY-NC-4.0 licence, which does not permit commercial use.

To see each engine and its licence, run this command in the environment of the plugin:

```bash
audiosronnx list
```

An unknown name, or the name of an engine that is not a super-resolution engine, gives a warning.
The original file then plays.

The plugin gives only the engine name to `audiosronnx`.
You cannot set other engine options in `mycroft.conf`, and the model runs on the CPU.

## Model download and cache

If a model is not in the cache, `audiosronnx` downloads it from Hugging Face at the first upscale.
Each of the four engines in the table asks for a fixed revision of its model repository.

The cache directory is `$XDG_DATA_HOME/audiosronnx`.
If `XDG_DATA_HOME` is not set, it is `~/.local/share/audiosronnx`.

To download a model before the first reply, run the [README example](../README.md#example) once with your `engine` value.
Run it as the user that runs `ovos-audio`.

---
[← Prev](index.md) · [Home](index.md) · [Next →](how-it-works.md)
