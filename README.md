# Open Native Engines Specification

**Draft** · No API features are stable yet.

[Open Native Engines (ONE)](https://github.com/OpenNativeEngines) aims to let applications switch between local AI engines and models without rewriting a request. When two implementations support the same operation and options, the request should mean the same thing on every supported platform.

Independent developers should be able to implement ONE from this public specification alone.

## Guiding principle

> Consume with AI and Understand as Human, equally First

A person reading an API call and an AI model writing one should be able to tell what it does, which inputs it accepts, what it returns, and how to recover from errors.

Choose names that reveal intent. Make types, units, and defaults explicit. Follow the current conventions of each language. Use the same terms in code, documentation, and examples.

## How features evolve

Every new feature starts as a **Draft**. Anyone can implement it, try it, and give feedback right away. Engines label draft features explicitly so callers can opt in. Drafts may change or be withdrawn.

Each feature moves to **Stable** independently through an explicit decision. New drafts can ship at any time alongside stable features without changing the behavior of existing stable calls.
