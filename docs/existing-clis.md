# Existing command lines

The [source records](../references) summarize the commands and fields found at
specific commits for the [matrix](../COMPATIBILITY.md). `source` pins the code,
`has_describe` records whether discovery exists, and `checks` lists implemented
scopes. The [example descriptions](../examples/describe) illustrate the new
wire contract. All example reports are synthetic.

## Flash Vulkan

The [pinned CLI](https://github.com/OpenNativeEngines/ace-music-flash/blob/863b7be6d7a4503d365d06418018d4e81e07e7d3/src/main.cpp)
supports all three draft checks and `generate_audio --draft` with stereo
48 kHz WAV (`f32le`). A request alone skips the device and checkpoint.
Adding `--device` probes that adapter. Adding `--model` verifies the checkpoint,
checks text token limits and probes the selected device (default `Vulkan0`).
The pinned build reports Radeon and GeForce validation as pending.

Set `vulkan` to the executable built from that commit. Run each command
from the spec root.

```sh
"$vulkan" describe
"$vulkan" check --request examples/piano.json             # 0, static, available null
"$vulkan" check --request examples/invalid-duration.json  # 2, invalid_request, duration_seconds
"$vulkan" check --request examples/precision.json         # 2, unsupported_option, dit_precision
```

For text requests, omit `language_model_quantization` for `lm` or select
`"8-bit"` for `lm-int8` or `"4-bit"` for `lm-int4`. The null default in
[discovery](https://github.com/OpenNativeEngines/ace-music-flash/blob/863b7be6d7a4503d365d06418018d4e81e07e7d3/src/describe.cpp)
means no override. An explicit JSON null is invalid. The legacy
`--language-model` flag remains available. Supplying both selectors returns
`invalid_request`, even when they agree. Valid `dit_precision` and `low_vram`
selections return `unsupported_option`.

[Replay, `--mode` and `--latents`](https://github.com/OpenNativeEngines/ace-music-flash/blob/863b7be6d7a4503d365d06418018d4e81e07e7d3/docs/requests.md)
are Vulkan extensions. Replay uses no language model and rejects the
quantization field. Missing checkpoint files return `model_missing`.
Damaged or incompatible checkpoints return `model_invalid`.

## Flash MLX

The [pinned ONE CLI](https://github.com/OpenNativeEngines/ace-music-flash-mlx/blob/2379ae88bb9a02c42881e4d0a6c725ecc1ef2191/docs/requests.md)
declares device, model and request checks and `generate_audio --draft` in text
mode with stereo 48 kHz WAV (`s24le`). The [source record](../references/flash-mlx.json)
retains the matrix fields from `describe`, using the keys of `checks` and
`modes` as names. The model revision is a declaration. No local model or
device was checked.

To reproduce the comparison, set `mlx` to the executable built from that commit.
Run these commands individually from the spec root.

```sh
"$mlx" describe
"$mlx" check --request examples/piano.json             # 0, static, available null
"$mlx" check --request examples/invalid-duration.json  # 2, invalid_request, duration_seconds
"$mlx" check --request examples/precision.json         # 0, static, available null
```

The legacy desktop call uses `--models`, `--bits`, `--request`, `--out` and
`--report` with automatic planning, `duration`, a string meter and a required
64-bit seed. Its `--bits` couples the language model, drafter and text encoders.
In the MLX draft, the checkpoint variant sets their precision together, so
`language_model_quantization` returns `unsupported_option`. The request fields
`dit_precision` and `low_vram` are independent of that variant. The flags
`--dit-precision` and `--low-vram` (`serve` only) belong to the desktop interface.

## Text2midi cross-check

The local pilot illustrates a different operation. Its interface is outside
the Flash contract and has no published compatibility row here.

| Pilot | Consequence for a client |
| --- | --- |
| `draft capabilities --json`, `draft generate-midi --model-dir DIR` | Draft prefix, one operation per description and a different model flag. A provider list still needs a local probe. |
| T5 prompt, REMI token budget, random seed by default, tempo rules (40–250 BPM) | Do not map token count to seconds, or required/preferred tempo ranges to a single audio BPM. |
| `require` / `prefer` | A preference may be reported as unsupported. Flash options are explicit requirements. |
| SMF 1, JSON errors on stderr, exit 1 for failed requests | Different result type and error transport. Static validation still cannot count tokens without the tokenizer. |
