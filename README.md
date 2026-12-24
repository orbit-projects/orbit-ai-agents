# Orbit AI Agents

Agent interfaces and tool-use infrastructure for Orbit AI applications.

## Scope

Define agent inputs and outputs, tool registration and authorization hooks, context and memory contracts, and integration points for external runtimes including GabbyAI.

## Architecture

See [the architecture guide](docs/architecture.md) for ownership, contracts, security boundaries, and planned integration points. This package follows Orbit's plugin-first design: contracts stay provider-neutral, optional implementations remain replaceable, and provider credentials are never embedded in source or examples.

## Status

This repository is in pre-alpha development. The initial implementation defines bounded agent-turn and memory protocols plus a typed tool registry and dispatcher. Tool arguments are size-bounded, authorized through `orbit-ai-security`, and validated by strict Pydantic models before an async handler runs. With no policy configured, dispatch denies every call. No model client, persistent memory backend, or autonomous loop is bundled.

## Installation

The package has not been published and targets Python 3.11 through 3.14. From an Orbit workspace
root, install the local contracts and development package with:

```bash
python -m pip install -e ./orbit-ai -e ./orbit-ai-security -e './orbit-ai-agents[dev]'
```

## Development

Read [CONTRIBUTING.md](CONTRIBUTING.md) before making changes. The [development and release
guide](docs/development.md) lists quality gates and dispatch security requirements. Use deterministic
local tests by default. Provider calls, model downloads, paid APIs, and external services must
remain opt-in.

## Security and license

Report vulnerabilities using [SECURITY.md](SECURITY.md). This project is licensed under Apache-2.0; see [LICENSE](LICENSE).
