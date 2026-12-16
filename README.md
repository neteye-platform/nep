# NetEye Extension Packs (NEP)

NetEye Extension Packs (NEPs) deliver modular features and configuration for
NetEye. Each NEP can contain prerequisites, Director baskets, plugins,
installation scripts, custom files, and ITOA dashboards.

The repository contains the NEP packages and the Rust-based `nep-setup`
installer. Product documentation is available in the
[NetEye Guide](https://neteye.guide/current/nep/doc/nep-introduction.html).

## Repository layout

| Path | Purpose |
| --- | --- |
| [`nep/nep-*`](./nep) | Individual extension packs |
| [`nep/setup`](./nep/setup) | Rust `nep-setup` installer |
| [`continuous-integration`](./continuous-integration) | RPM and source-package build helpers |
| [`.github/workflows`](./.github/workflows) | Pull request and scheduled checks |
| [`.tekton`](./.tekton) | NetEye build and release pipeline definitions |
| [`src/update_upgrade`](./src/update_upgrade) | Update and upgrade configuration |

See [`AGENTS.md`](./AGENTS.md) for the repository conventions used by
contributors and AI coding agents.

## Prerequisites

- Rust and Cargo for building `nep-setup`
- The musl target when producing the static release binary:

  ```sh
  rustup target add x86_64-unknown-linux-musl
  ```

- A Linux/RPM build environment for package builds
- Bash for repository automation scripts and local build helpers

## Build the setup executable

From [`nep/setup`](./nep/setup), build the static release binary with:

```sh
cargo build --release --target=x86_64-unknown-linux-musl
```

The binary is written to
`nep/setup/target/x86_64-unknown-linux-musl/release/nep-setup`.

For a faster local development build, use:

```sh
cargo build
```

## Validate changes

Run the equivalent repository checks directly from `nep/setup`:

```sh
cd nep/setup
cargo fmt --check
cargo test
cargo clippy --all-targets --all-features -- -D warnings
```

The full RPM build requires a compatible NetEye/RPM build environment and is
not part of the local validation commands.

## Modify an existing NEP TEST

1. Read the NEP's `README.md` and `prerequisites.ini`.
2. Inspect the baskets, plugins, setup scripts, custom files, and dashboards
   affected by the change.
3. Keep a pull request focused on one `nep/nep-*` directory where possible.
4. Update the NEP README when its contents or prerequisites change.
5. Run the equivalent `cargo fmt --check`, `cargo test`, and `cargo clippy`
   checks from `nep/setup`.
6. Include behavioral tests for changes to the `nep-setup` installer.

## Add a new NEP

Start from [`nep/doc-template`](./nep/doc-template), follow the conventions in
[`AGENTS.md`](./AGENTS.md), and provide at least:

- `prerequisites.ini`
- a package `README.md`
- the required basket, plugin, setup-script, custom-file, or ITOA directories
- documentation for installation, prerequisites, and user-visible behavior

## Continuous integration and releases

Pull requests use the reusable checks in
[`common-pull-request-checks.yaml`](./.github/workflows/common-pull-request-checks.yaml)
and validate that changes do not span multiple NEP directories. The repository
also has scheduled checks and Tekton build/release pipelines. The Tekton
pipeline definitions delegate execution to shared infrastructure, so
environment-dependent build and integration checks may not be reproducible on a
developer workstation.

## Further documentation

- [NetEye NEP introduction](https://neteye.guide/current/nep/doc/nep-introduction.html)
- [NEP package documentation](./nep)
- [Change history](./CHANGELOG.md)
- [Security policy](./SECURITY.md)
