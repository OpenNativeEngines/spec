# Open Native Engines Specification

**Draft** · No API features are stable yet.

[Open Native Engines (ONE)](https://github.com/OpenNativeEngines) aims to let applications switch between local AI engines and models without rewriting a request. When two implementations support the same operation and options, the request should mean the same thing on every supported platform.

Independent developers should be able to implement ONE from this public specification alone.

## First call

Start with the engine's own executable. Read the [CLI contract and errors](docs/cli.md)
and [text-to-audio fields](docs/generate-audio.md) alongside the
[request schema](generate_audio.schema.json) and [JSON examples](examples).

```sh
"$engine" describe &&
"$engine" check --request examples/piano.json &&
"$engine" check --request examples/piano.json --model "$model" &&
"$engine" generate_audio --draft --model "$model" --request examples/piano.json --output piano.wav
```

Check the declaration before calling a command. Stop on failure. The first
request check only validates the file. The second also checks the local model,
token limits and device. Only the last call writes audio.

The [compatibility matrix](COMPATIBILITY.md) separates pinned implementations
from hypothetical examples. Read the [differences from existing CLIs](docs/existing-clis.md)
before trying these calls with an older engine.

## Verify locally

Run from the repository root with Python 3.9 or later. No third-party packages,
network, models, GPU or running engines are needed.

```sh
python3 -B -m unittest discover -s tests
```

This checks positive and negative request examples, declarations, simulated
reports and the exact generated matrix. It provides no hardware evidence.
[CI](.github/workflows/spec.yml) runs the same tests on Linux with Python 3.9
and 3.15 for pull requests targeting `main` and pushes to `main`.

After editing [source records](references) or [example descriptions](examples/describe),
regenerate the matrix with `python3 -B tests/matrix.py` and rerun the tests.

## Guiding principle

> Consume with AI and Understand as Human, equally First

A person reading an API call and an AI model writing one should be able to tell what it does, which inputs it accepts, what it returns, and how to recover from errors.

Choose names that reveal intent. Make types, units, and defaults explicit. Follow the current conventions of each language. Use the same terms in code, documentation, and examples.

## How features evolve

Every new feature starts as a **Draft**. Anyone can implement it, try it, and give feedback right away. Engines label draft features explicitly so callers can opt in. Drafts may change or be withdrawn.

Each feature moves to **Stable** independently through an explicit decision. New drafts can ship at any time alongside stable features without changing the behavior of existing stable calls.
