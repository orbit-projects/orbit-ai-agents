# Changelog

All notable changes to `orbit-ai-agents` are documented here.

## [0.1.0a1] - Unreleased

### Changed

- Align the tool result model's maximum serialized length with the dispatcher's supported output
  limit so valid larger configured results can be returned.
- Remove workspace-specific sibling checkout commands and registry status wording from the README
  and development guides.
- Point package metadata source, issue, and documentation links to the Orbit Projects repository.

### Added

- Added a local authorized tool-dispatch example without implying a bundled agent loop.
- Established the initial repository boundary and development policy.
- Added bounded agent context/result contracts and application-owned memory protocols.
- Added strict typed tool registration and size-bounded, authorization-first async dispatch.
- Corrected the unpublished package installation instructions and added development/release gates
  for tool-dispatch security contracts.
