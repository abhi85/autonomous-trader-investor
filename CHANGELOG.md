# Changelog

All notable changes to this project are documented here.

The format follows Keep a Changelog and this project applies SemVer for contract changes.

## [Unreleased]

### Added

- Added Kite market-data pass-through adapter behavior for v1 with explicit upstream failure mapping.
- Added market-data router envelope metadata: `source_type`, `upstream_timestamp`, and `received_at`.
- Added parity matrix for Phase 1 boundary semantics across pass-through and simulated domains.

### Changed

- Formalized stable parity-impacting error contracts: `PAPER_ONLY_V1`, `INSTRUMENT_OUT_OF_SCOPE_V1`, `UPSTREAM_UNAVAILABLE`, and `UPSTREAM_RATE_LIMITED`.
- Documented SemVer expectations for boundary contract evolution.
