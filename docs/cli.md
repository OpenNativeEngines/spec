# Local CLI · Draft

Run the engine's own executable. In the examples, `$engine` is its path and
`$model` is a local checkpoint directory. No service or common launcher is needed.

| Call | What the caller opts into | Success (exit 0) |
| --- | --- | --- |
| `describe` | Read declarations only | One description |
| `check [--device NAME]` | Probe the selected or default device | Device report |
| `check --model DIR [--device NAME]` | Also verify the selected model | Device and model report |
| `check --request FILE [--device NAME] [--model DIR]` | Validate that request without generating | Check report, scoped below |
| `generate_audio --draft --model DIR --request FILE --output FILE [--device NAME]` | Run this draft operation once | [Audio report](generate-audio.md#output) |

Each row is a separate draft. Naming a check opts into that check only.
Generation always requires `--draft`. Check that flag before opening files.
Supplying an optional draft field selects it for this call only. No opt-in
carries over or accepts model terms.

Write one UTF-8 JSON object to stdout, diagnostics to stderr. Options can
appear in any order after the command. Names and JSON keys are case-sensitive.
Reject duplicate keys, repeated flags, empty arguments, unknown inputs,
non-finite numbers and type coercion. Use local files.
Never download a model, change device, drop an option or retry with other values.

## Discover before choosing

Call `describe` without a model, device, driver or opt-in. Compare the
[Vulkan](../examples/describe/flash-vulkan.json) and
[MLX](../examples/describe/flash-mlx.json) **example** responses.
One response describes one engine build, model and platform.

| Required member | Meaning |
| --- | --- |
| `engine`, `backend`, `target` | Nonempty strings identifying the engine, compute backend and OS-architecture pair |
| `model` | Object with nonempty string `id` and `revision` (string or `null` if unpinned). A directory selects local files for this model. |
| `default_device` | Device name used when a probe or generation needs a device and none was selected |
| `checks` | Map of supported checks (`device`, `model`, `request`) to `"draft"` |
| `operations` | Map of operation names to their declarations |

For `operations.generate_audio`, require `status: "draft"`, `opt_in: true`,
`opt_in_flag: "--draft"`, a `modes` map containing `text`, an `options` map and
an `output` object. The `text` key selects the [shared request](generate-audio.md)
with all its defaults and limits. Its object may repeat those details for discovery.
Each separately selectable option lists its own status, values and default.

Only advertise implemented features. An absent key grants no support.
For a combined check, require every requested scope. For instance, checking
a request with a model requires `request`, `model` and `device`.
Clients may ignore unfamiliar response metadata. Never infer a successful
probe from a declaration, a compiled backend or an advertised device name.

## Check without generating

`--request` reads the exact [generate_audio text file](../examples/piano.json).
Validate syntax, limits and selected capabilities first. Without `--model`,
skip all model and tokenizer access. Without either `--model` or `--device`,
this form also skips device access. Other forms run a small compute probe.
With `--model`, verify the required local files, format and revision, then
check model-dependent limits if a request was supplied. No check runs
inference, opens an output, or guarantees memory for generation.

Every successful report has these four members. See the [complete examples](../examples/checks.json).

| Invocation | `available` | `device` | `model_verified` | `request_check` |
| --- | --- | --- | --- | --- |
| `check` | `true` | probed name | `false` | `"unchecked"` |
| `check --model DIR` | `true` | probed name | `true` | `"unchecked"` |
| `check --request FILE` | `null` | `null` | `false` | `"static"` |
| `check --request FILE --device NAME` | `true` | probed name | `false` | `"static"` |
| `check --request FILE --model DIR` | `true` | probed name | `true` | `"verified"` |

Only `"verified"` confirms this request passed all three checks together.
`available` describes the probed scope. A device alone says nothing about
the model. Recheck if the device, files or request change. Generation applies
the same validation even if no earlier check ran.

## Failures

Return `{"available":false,"error":{"code":"…","field":"…","message":"…","hint":"…"}}`.
Use the input key or flag as `field`, or `null` for a general failure.
Use `--request` when the file is missing, unreadable, too large or does
not contain exactly one UTF-8 JSON object with unique keys. Once the object
is valid JSON, identify a missing, unknown or invalid member by its key.
Give a specific reason and a concrete recovery step. Branch on `code`, never
the wording. [Examples](../examples/errors.json) pair each call with its stdout.

Report the first failure in the following order. Skip stages that the call
does not request. If several fields fail at one stage, name any one of them.

1. Recognize the command and parse the flags and their values.
2. Check the generation opt-in, then the remaining required arguments.
3. Read the request and resolve its mode. A known but unsupported mode
   such as `replay` fails before validation of mode-specific fields.
4. Validate all request fields and values before testing option support.
5. Check the output destination for generation, then the model files,
   model-dependent input limits and finally the device.

For example, `check --device Vulkan99 --model missing` reports the missing
model before attempting a device probe.

| Exit | Code | When and how to recover |
| --- | --- | --- |
| 2 | `draft_required` | Missing generation opt-in. Pass `--draft` explicitly. |
| 2 | `invalid_request` | Fix the request file, malformed JSON, duplicate keys, unknown fields, missing arguments, types or bounds. |
| 2 | `unsupported_operation` | Choose an engine declaring this operation. |
| 2 | `unsupported_option` | A known check, mode, option, value or combination is unavailable. Select a matching declaration or change the request explicitly. |
| 3 | `device_unavailable` | Check the device name, driver and compute support. |
| 4 | `model_missing` | The model directory or a required model file is absent. Supply a complete local checkpoint. |
| 4 | `model_invalid` | Check permissions, file integrity, format and revision. |
| 5 | `output_failed` | Choose a fresh writable destination or check audio data. |
| 6 | `inference_failed` | Check diagnostics and device resources. |

A failed command makes no partial success claim. In a failure report,
`available: false` applies to the call as a whole. Only `device_unavailable`
indicates that the device failed its check. Treat missing or malformed
stdout, or a mismatch between exit status and report, as a process failure.
