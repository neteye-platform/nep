# Contributing

## Before opening a pull request

1. Keep the change focused on one NEP directory or on the installer under
   `nep/setup`.
2. Update the relevant README and prerequisites when delivered behavior
   changes.
3. Add regression coverage for installer behavior changes.
4. Run the equivalent validation commands from `nep/setup`:

   ```sh
   cargo fmt --check
   cargo test
   cargo clippy --all-targets --all-features -- -D warnings
   ```

5. Review the diff for unrelated files, secrets, and generated artifacts.

Pull requests are checked by the reusable workflow in
[`.github/workflows/common-pull-request-checks.yaml`](./.github/workflows/common-pull-request-checks.yaml)
and by the NEP scope validation workflow.

## Commit and pull request content

Use a concise imperative commit subject and describe the reason for behavior
changes in the body when it is not obvious. A pull request should state:

- what changed and why;
- which NEP or installer area is affected;
- how the change was validated;
- any checks that could not run because they require NetEye infrastructure.

## Testing expectations

Tests should verify observable behavior. For installer changes, cover success,
invalid input, dependency/version boundaries, and error propagation where
relevant. Do not weaken or delete existing checks to make a change pass.

## Security

Do not disclose vulnerabilities in a public issue. Follow
[`SECURITY.md`](./SECURITY.md) for responsible reporting.
