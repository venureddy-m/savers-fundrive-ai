# Changelog

All notable changes to this project are documented here. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow [SemVer](https://semver.org/).

## [Unreleased]

### Added

- Repository foundation: layered Python backend (Powertools) with `/v1/health`, RFC 9457 errors and correlation IDs.
- Dev-only local API server that mirrors API Gateway HTTP API events.
- React + TypeScript web shell consuming types generated from the OpenAPI contract.
- Quality gates: Ruff, mypy (strict), pytest, contract tests, ESLint, Vitest, Spectral, gitleaks, dependency audits; GitHub Actions CI.
- Claude Code configuration, engineering standards, ADR-0000 to ADR-0008, requirements and local development guide.
