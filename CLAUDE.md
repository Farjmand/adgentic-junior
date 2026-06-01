# Project Overview

- We are going to build a text-only agent system that will research and propose
advertising campaigns for a given prompt.

## General

- Stack: Python, Django
- Follow clean code principals
- Use `uv` as package manager

## Elegant Code Principles

- **Brevity**: Keep code short; eliminate duplication (DRY). When two implementations are equally valid, prefer the shorter one.
- **Simplicity**: Achieve functionality with minimal complexity. Continuously ask if a more streamlined approach exists; remove redundant constructs.
- **Readability**: Use descriptive names for variables and functions. Write code as if it will be read by someone else in six months.
- **Modularity**: Break code into focused, reusable functions and classes, each with a single clear responsibility.
- **One-directional dependencies**: Write units that only depend in one direction; avoid circular dependencies.
- **Limited vocabulary**: Use a small, consistent set of names and abstractions throughout the codebase.
- **Robustness**: Anticipate and handle errors and edge cases explicitly; validate inputs at system boundaries.
- **Efficiency**: Leverage built-in language features and standard library functions rather than writing manual implementations.

## Elegant String Handling (Python)

- Prefer f-strings (`f"..."`) for all string interpolation; they are the most readable and performant option.
- Keep expressions inside f-strings simple; compute complex expressions on a separate line first, then reference the variable.
- Use `.format()` only when reusing a template string or supporting Python < 3.6.
- Avoid the `%` operator except in legacy code.
- Do not rely on significant trailing whitespace in string literals.
