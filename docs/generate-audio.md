# generate_audio · Text to audio · Draft

Pass one UTF-8 JSON object in a local file of at most 4 MiB (4,194,304 bytes).
This draft renders one fixed plan. Missing fields take the defaults below.
Never generate a different plan, round a duration or silently truncate text.

## One file, two engines

Use the same [piano.json](../examples/piano.json) with either executable
after [discovery](cli.md#discover-before-choosing). These calls illustrate
the draft. Check the [matrix](../COMPATIBILITY.md) for existing CLI support.

```sh
"$vulkan" check --model "$vulkan_model" --request examples/piano.json
"$mlx"    check --model "$mlx_model"    --request examples/piano.json
```

For either verified choice, use its executable and model directory unchanged.

```sh
"$engine" generate_audio --draft --model "$model" --request examples/piano.json --output piano.wav
```

The request asks for 10 seconds at 84 BPM in D minor with seed 42. The
result has 250 music frames and 480,000 stereo sample frames. Equal seeds
do not guarantee identical samples, performance or musical interpretation.

## Fields

The [JSON Schema](../generate_audio.schema.json) covers the common object
shape and value ranges. Also enforce the file, text, capability and tokenizer
rules here. Use decimal arithmetic for the 0.04-second grid.

Bounds are inclusive. An integer uses JSON integer notation without a decimal
point or exponent. A boolean is never a number. Omit unused fields. Reject
`null`, unlisted fields and aliases such as `duration`.

| Key | Type and meaning | Default |
| --- | --- | --- |
| `mode` | String `text` | `text` |
| `caption` | String with at least one character other than space, tab or newline | Required |
| `lyrics` | String, empty for an instrumental | `""` |
| `language` | With lyrics, exactly two lowercase ASCII letters. Otherwise only `zxx`. | Required with nonempty lyrics, otherwise `zxx` |
| `duration_seconds` | Number, 0.04–30.72 seconds in steps of 0.04 (1–768 frames at 25 Hz) | 30 |
| `bpm` | Integer, 1–300 beats per minute | 120 |
| `keyscale` | Single-line string, 1–32 UTF-8 bytes | `C major` |
| `timesignature` | Integer, meter numerator 1–16 | 4 |
| `seed` | Integer, 0–4294967295 | 0 |
| `steps` | Integer, 1–64 diffusion steps | 16 |
| `sampler` | String, `midpoint`, `euler` or `ab3` | `midpoint` |

Normalize CRLF and CR to LF before measuring text. Reject NUL and the exact
markers `<|`, `<think>` and `</think>`. Caption and lyrics together may use
at most 4,000 UTF-8 bytes. With a Flash model, also check the encoded caption
and lyric conditions (512 and 2,048 tokens respectively) and the language
model prompt plus music frames (24,576 tokens). Count the formatted inputs,
including special tokens. A static check cannot establish these counts.

## Independent draft options

These are additional top-level request fields. Only use a field listed in
`operations.generate_audio.options` for the chosen model and target. See the
[fictional engine](../examples/describe/options.json) and a
[request selecting 4-bit DiT](../examples/precision.json).

| Key | Display name | Allowed values | When omitted |
| --- | --- | --- | --- |
| `dit_precision` | DiT precision | `"BF16"`, `"8-bit"`, `"4-bit"` | BF16 if offered, otherwise the declared default |
| `low_vram` | Low VRAM | `true`, `false` | Off |
| `language_model_quantization` | Language model quantization | `"8-bit"`, `"4-bit"` | Use the model as supplied |

Each entry declares `name`, `status: "draft"`, a nonempty `values` array
of supported choices and `default`. The default must be in `values`, except
that language model quantization uses `null` for no override. A DiT declaration
that includes `"BF16"` must use it as its default. A missing entry leaves
that part of the engine fixed.
DiT precision selects diffusion transformer weight storage. Language model
quantization affects only that model. Low VRAM reduces resident device memory
without changing either selection. Never infer one choice from another.

Reject malformed values with `invalid_request`. Reject a well-formed but
undeclared choice (even an explicit default), or an unsupported combination,
with `unsupported_option` in both check and generation. For example, a
text-only engine rejects the known `replay` mode as `unsupported_option`
before checking text fields. An unknown mode is an `invalid_request`.

## Output

Write a new interleaved stereo WAV in an existing writable directory. Never
overwrite a file. The declaration's `output` specifies `format: "wav"`,
`sample_rate_hz: 48000`, `channels: 2` and `encoding` (`f32le` for 32-bit
float or `s24le` for signed 24-bit PCM, both little-endian). Choose a compatible
encoding during discovery. Return the [required report members](../examples/generated.json)
with the actual device, model revision and encoding. `sample_frames` counts
stereo pairs, exactly 1,920 per music frame.
