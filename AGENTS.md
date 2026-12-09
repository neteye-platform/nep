# AI agent and contributor guidance

## Scope

This repository contains NetEye Extension Packs and the Rust `nep-setup`
installer. Make the smallest coherent change that solves the requested
problem. Do not modify unrelated NEPs, generated artifacts, lockfiles, or
release configuration without a specific reason.

The normal pull request scope is one directory under `nep/nep-*`. Changes to
`nep/setup` may be made separately when they affect the installer itself.

## Repository conventions

- Each NEP has a `prerequisites.ini` and package README where applicable.
- Director objects are stored in `baskets/import` or `baskets/import_once`.
- Executable monitoring plugins belong in `plugins`.
- Installation hooks belong in `setup_scripts/pre` or `setup_scripts/post`.
- NetEye files deployed by a package belong under `custom_files`.
- ITOA dashboards belong under `itoa`.
- Keep filenames and basket ordering consistent with neighboring NEPs.
- Update the affected NEP README when prerequisites or delivered contents change.

Before adding a new pattern, search neighboring NEPs and reuse an established
implementation.

## Installer changes

The installer is the Rust crate in [`nep/setup`](./nep/setup). Preserve its
error handling and type safety. Avoid broad error suppression, silent
fallbacks, `unwrap`/`expect` in new production paths, and unrelated
refactoring. Changes to installation ordering, cluster execution, package
discovery, or prerequisite handling require regression coverage.

## Required validation

The repository no longer ships the root-level validation wrapper. Run the
required checks directly from the installer workspace:

```sh
cd nep/setup
cargo fmt --check
cargo test
cargo clippy --all-targets --all-features -- -D warnings
```

The RPM build requires the NetEye build environment and is not a prerequisite
for every source-only change. Report any check that cannot run and include the
exact command and reason.

## Documentation and review

Document user-visible behavior, prerequisites, operational risks, and
environment limitations. Do not commit credentials, private keys, tokens,
temporary files, or machine-specific paths. Review the final diff for
unrelated changes and generated files before submitting it.
