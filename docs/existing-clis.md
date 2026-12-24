# Existing command lines

The [source records](../references) summarize the commands and fields found at
specific commits for the [matrix](../COMPATIBILITY.md). `source` pins the code,
`has_describe` records whether discovery exists, and `checks` lists implemented
scopes. The [example descriptions](../examples/describe) illustrate the new
wire contract. All example reports are synthetic.

## Flash Vulkan

The [pinned CLI](https://github.com/OpenNativeEngines/ace-music-flash/blob/9d0ba10bebd76dfa2fd3a0432421271c5d821c12/src/main.cpp)
supports `describe`, `check [--device NAME] [--model DIR]` and
`generate_audio --draft`. The [piano request](../examples/piano.json) is copied
unchanged from [that commit](https://github.com/OpenNativeEngines/ace-music-flash/blob/9d0ba10bebd76dfa2fd3a0432421271c5d821c12/examples/piano.json).
Its text mode supplies the defaults, units and bounds for this draft.

- [Discovery](https://github.com/OpenNativeEngines/ace-music-flash/blob/9d0ba10bebd76dfa2fd3a0432421271c5d821c12/src/describe.cpp)
  already reports a draft operation, model revision, target, modes and output.
  The new `checks`, `default_device` and per-operation `options` fields are absent.
  `vulkan_compiled` describes a build. Radeon and GeForce validation is pending.
- `check` defaults to `Vulkan0`. Success reports `available` and `model_verified`.
  `check --request` returns `invalid_request` (exit 2). A client cannot substitute
  `check --model` for request verification. Generation does validate its input.
- [Legacy errors](https://github.com/OpenNativeEngines/ace-music-flash/blob/9d0ba10bebd76dfa2fd3a0432421271c5d821c12/docs/requests.md)
  have `code` and `message`. Missing files use `model_invalid`. Unsupported
  fields use `invalid_request`. Preserve these less specific errors when
  adapting old reports. Never guess a more precise code from prose.
- Read `f32le` from the description. The old generation report omits
  `encoding`. Replay, `--mode replay` and `--latents` remain engine extensions.
  A BF16 checkpoint does not imply a selectable DiT precision.
- `--language-model` selects the `lm` (default), `lm-int8` or `lm-int4` folder
  for `check` and `generate_audio`. Discovery lists these names in
  `language_models`, outside `options`. The matrix therefore shows no option.
  This flag is an engine extension. The request field
  `language_model_quantization` is not supported.
- The [legacy parser](https://github.com/OpenNativeEngines/ace-music-flash/blob/9d0ba10bebd76dfa2fd3a0432421271c5d821c12/src/request.cpp)
  tolerates floating-point error up to 10⁻⁸ music frames. Use exact multiples
  of 0.04 seconds for portable requests.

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
