# OVOS AudioSR TTS Transformer

<!-- agent-hint
covers: What the plugin does, how to install and configure it, and one Python example.
source: ovos_tts_transformer_audiosr/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) TTS transformer plugin upscales synthesized speech to 48 kHz before playback.
The [`audiosronnx`](https://github.com/TigreGotico/audiosronnx) library does the upscale with ONNX models.
The plugin works on the audio file, not on the text, so it does not depend on the TTS plugin.

## Install

The package is not on PyPI.
Install it from a clone of the repository, in the environment that runs `ovos-audio`.
You need `git`, because the `audiosronnx` dependency comes from the `dev` branch of its GitHub repository.

```bash
git clone https://github.com/OpenVoiceOS/ovos-tts-transformer-audiosr
uv pip install ./ovos-tts-transformer-audiosr
```

The plugin requires `ovos-plugin-manager` below 3.0.0.
If the environment has version 3.x, the install replaces it with a 2.x version.
If `ovos-audio` is a prerelease, add `--prerelease=allow`.
From 2.0.0a1, `ovos-audio` does not accept the stable `ovos-plugin-manager` 2.2.0.

```bash
uv pip install --prerelease=allow ./ovos-tts-transformer-audiosr
```

Add the configuration block below, then restart `ovos-audio`.
The first upscale downloads the model if it is not in the cache.
That reply needs internet access and starts late.

## Configuration

Add the plugin name to the `tts_transformers` section of `mycroft.conf`:

```json
{
  "tts_transformers": {
    "ovos-tts-transformer-audiosr": {}
  }
}
```

| Key | Default | Effect |
|---|---|---|
| `engine` | `"novasr"` | The super-resolution engine of `audiosronnx`. See [Engines](docs/engines.md). |
| `active` | `true` | `false` stops `ovos-audio` from loading the plugin. |

## Example

`reply.wav` is a file that you supply, with a sample rate below 48 kHz.

```python
from ovos_tts_transformer_audiosr import AudioSRTTSTransformer

transformer = AudioSRTTSTransformer(config={"engine": "novasr"})
path, context = transformer.transform("reply.wav")
print(path)  # reply_sr.wav
```

`transform` returns the path of the upscaled file.
It returns `reply.wav` when that file is already at 48 kHz or more, or when the upscale fails.

## Documentation

| Page | What you get there |
|---|---|
| [Engines](docs/engines.md) | The engines, the part of the input that each model gets, the licences and the model cache |
| [How it works](docs/how-it-works.md) | The output file, the log messages and the order of transformers |
| [TTS transformers, OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/tts-transformers/) | TTS transformers in OpenVoiceOS |

## Credits

[TigreGótico](https://tigregotico.pt) develops this plugin for [OpenVoiceOS](https://openvoiceos.org).

## License

[Apache-2.0](LICENSE).
Each model has its own licence.
See [Engines](docs/engines.md).
