# Existing command lines

The [source records](../references) summarize the commands and fields found at
specific commits for the [matrix](../COMPATIBILITY.md). `source` pins the code,
`has_describe` records whether discovery exists, and `checks` lists implemented
scopes. The [example descriptions](../examples/describe) illustrate the new
wire contract. All example reports are synthetic.

## Flash Vulkan

The [pinned CLI](https://github.com/OpenNativeEngines/ace-music-flash/blob/e7c507fe401262098e96adc219d119c42837139f/src/main.cpp)
supports `describe`, `check [--device NAME] [--model DIR]` and
`generate_audio --draft`. The [piano request](../examples/piano.json) is copied
unchanged from [that commit](https://github.com/OpenNativeEngines/ace-music-flash/blob/e7c507fe401262098e96adc219d119c42837139f/examples/piano.json).
Its text mode supplies the defaults, units and bounds for this draft.

- [Discovery](https://github.com/OpenNativeEngines/ace-music-flash/blob/e7c507fe401262098e96adc219d119c42837139f/src/describe.cpp)
  already reports a draft operation, model revision, target, modes and output.
  The new `checks`, `default_device` and per-operation `options` fields are absent.
  `vulkan_compiled` describes a build. Radeon and GeForce validation is pending.
- `check` defaults to `Vulkan0`. Success reports `available` and `model_verified`.
  `check --request` returns `invalid_request` (exit 2). A client cannot substitute
  `check --model` for request verification. Generation does validate its input.
- [Legacy errors](https://github.com/OpenNativeEngines/ace-music-flash/blob/e7c507fe401262098e96adc219d119c42837139f/docs/requests.md)
  have `code` and `message`. Missing files use `model_invalid`. Unsupported
  fields use `invalid_request`. Preserve these less specific errors when
  adapting old reports. Never guess a more precise code from prose.
- Read `f32le` from the description. The old generation report omits
  `encoding`. Replay, `--mode replay` and `--latents` remain engine extensions.
  A BF16 checkpoint does not imply a selectable DiT precision.
- The [legacy parser](https://github.com/OpenNativeEngines/ace-music-flash/blob/e7c507fe401262098e96adc219d119c42837139f/src/request.cpp)
  tolerates floating-point error up to 10⁻⁸ music frames. Use exact multiples
  of 0.04 seconds for portable requests.

## Flash MLX

The [initial import](https://github.com/OpenNativeEngines/ace-music-flash-mlx/blob/f28258015967620a42495dfa571cd5861d68eb3d/src/lib.rs)
uses `--models`, `--bits`, `--request`, `--out` and `--report` with a separate
report file. `--self-test` prints a protocol identifier. It cannot establish
device or model readiness. This snapshot has no shared discovery or check.

The [plan](https://github.com/OpenNativeEngines/ace-music-flash-mlx/blob/f28258015967620a42495dfa571cd5861d68eb3d/src/plan.rs)
uses `duration` and a string meter. Other differences include a required
64-bit seed, automatic planning, sampler-specific step counts and
[24-bit PCM output](https://github.com/OpenNativeEngines/ace-music-flash-mlx/blob/f28258015967620a42495dfa571cd5861d68eb3d/src/audio.rs).
Sending the piano JSON to that interface risks losing its duration.
An implementation of the draft must honor the shared fields and defaults.
`--bits` couples the language model and text encoders. It cannot stand in for
an independent language model option, DiT precision or Low VRAM.

## Text2midi cross-check

The local pilot illustrates a different operation. Its interface is outside
the Flash contract and has no published compatibility row here.

| Pilot | Consequence for a client |
| --- | --- |
| `draft capabilities --json`, `draft generate-midi --model-dir DIR` | Draft prefix, one operation per description and a different model flag. A provider list still needs a local probe. |
| T5 prompt, REMI token budget, random seed by default, tempo rules (40–250 BPM) | Do not map token count to seconds, or required/preferred tempo ranges to a single audio BPM. |
| `require` / `prefer` | A preference may be reported as unsupported. Flash options are explicit requirements. |
| SMF 1, JSON errors on stderr, exit 1 for failed requests | Different result type and error transport. Static validation still cannot count tokens without the tokenizer. |
