# Go, npm and Rust package workflows

These reusable workflows publish one public root Go module, npm package, or Rust crate. They are for ordinary single-package repositories, not monorepos or workspaces. Maven has its own contract in the [repository README](../README.md).

All callers should pin the shared workflow to a reviewed full commit SHA. Do not use a mutable branch or tag for a workflow that can publish packages. Replace `<shared-workflow-commit>` below with the commit you reviewed.

## Caller workflows

Each caller repository has one read-only pull-request build workflow and one release workflow. The release caller receives pushes for all branches; the reusable workflow itself checks the caller repository's current default branch. This works if the default branch is called `main`, `master`, `prime`, or is renamed later.

`.github/workflows/build.yml` for Go:

```yaml
name: build

on:
  pull_request:

permissions:
  contents: read

concurrency:
  group: build-${{ github.event.pull_request.number }}
  cancel-in-progress: true

jobs:
  build:
    uses: BonfireTrunk/.github/.github/workflows/go-build.yml@<shared-workflow-commit>
```

For npm, call `npm-build.yml`; it accepts the optional `node-version` input, which defaults to `24`. For Rust, call `rust-build.yml`; it accepts the optional `toolchain` input, which defaults to `stable`. The Rust build and release accept the same toolchains: `stable`, `beta`, `nightly`, a dated channel, or a numeric toolchain with a complete `X.Y.Z` version. The Rust build also runs `cargo package`, so packaging problems show up in the pull request instead of at release time.

`.github/workflows/release.yml` for Go:

```yaml
name: release

on:
  push:
    branches: ['**']
  workflow_dispatch:

permissions: {}

jobs:
  release:
    permissions:
      contents: write
    uses: BonfireTrunk/.github/.github/workflows/go-release.yml@<shared-workflow-commit>
    with:
      release-environment: release # default; replace only with another existing environment
```

For npm, use `npm-release.yml` and add `packages: write` and `id-token: write`:

```yaml
    permissions:
      contents: write
      packages: write
      id-token: write
    uses: BonfireTrunk/.github/.github/workflows/npm-release.yml@<shared-workflow-commit>
    with:
      release-environment: release # default; replace only with another existing environment
```

For Rust, use `rust-release.yml` and add `id-token: write`:

```yaml
    permissions:
      contents: write
      id-token: write
    uses: BonfireTrunk/.github/.github/workflows/rust-release.yml@<shared-workflow-commit>
    with:
      release-environment: release # default; replace only with another existing environment
```

Do not add a caller-level `concurrency` group. The shared workflow queues release runs per repository, in order, and keeps every other push out of that queue. A caller group shared by all pushes would make ordinary branch pushes wait behind a release that is waiting for approval, and by default GitHub cancels all but one waiting run in a group.

Do not add `secrets: inherit`. These workflows are designed to use GitHub's short-lived workflow token and OIDC, not registry write tokens stored in caller repositories.

## Release contract

Merge a release pull request into the repository's default branch with a squash-merge title of one of these forms:

| Title | Effective version and tag |
| :-- | :-- |
| `Release 1.2` | `1.2.0`, `v1.2.0` |
| `Release 1.2.3` | `1.2.3`, `v1.2.3` |
| `Release 1.2.3-rc.1` | `1.2.3-rc.1`, `v1.2.3-rc.1` |

Only the title has the `X.Y` shortcut. The checked-in package manifest and changelog must use the complete effective version. Every release needs one nonempty changelog section exactly like:

```markdown
## [1.2.0] - 2026-11-05

- Explain the user-visible change.
```

The workflow rejects build metadata, slash-separated labels, four-component versions, leading-zero numeric parts, and invalid prerelease identifiers. A suffix such as `-hotfix.1` is valid SemVer but is a prerelease and sorts before `1.2.3`; a stable hotfix after `1.2.3` is normally `1.2.4`. Prereleases create GitHub prereleases and npm's `next` channel. Stable npm releases use `latest`; the workflow refuses to move `latest` backwards.

A manual run is allowed from the current default branch or an existing `v<full-version>` tag. The checked-out commit must still have the matching `Release ...` title and be in the current default branch's history. This is the retry path after an interrupted registry publication. It cannot create a release from an arbitrary feature branch or change the meaning of an existing tag.

## Layout and identity checks

The workflows refuse layouts they cannot publish safely:

| Ecosystem | Required layout and identity |
| :-- | :-- |
| Go | One root `go.mod`, no `go.work`. Its module must be `github.com/<owner>/<repository>` for v0/v1, or the same path ending `/vN` for v2 and later, with the owner and repository spelled in the same case as on GitHub (for example `github.com/BonfireTrunk/example`). |
| npm | One root public `package.json`, no `workspaces`, and a committed `package-lock.json`. The package is scoped as `@<lowercase-github-owner>/<name>`, and both root version fields in the lockfile equal the manifest version. Its `repository` is exactly `https://github.com/<owner>/<repository>`, optionally with `.git` or `git+https://...git`; `publishConfig` is absent or exactly `{ "access": "public" }`. |
| Rust | One root `Cargo.toml` with `[package]`, no workspace, and a committed `Cargo.lock`. The manifest permits `crates-io` publishing. Packaged dependencies must resolve from crates.io. Cargo artifact dependencies are unsupported. |

The caller repository must be public. Protect its default branch and release tags so only reviewed changes can reach this workflow. The workflow creates the `v*` tag itself with the workflow token, so a tag ruleset should block updating and deleting `v*` tags but not creating them, unless the ruleset lets the workflow bypass it. Enabling GitHub's immutable releases also locks each release tag once the workflow publishes the release. The release job always names a GitHub environment: `release` by default, or the nonempty `release-environment` input. Create and configure that matching environment in every caller repository before publishing. GitHub can automatically create a missing environment without protection, so naming it alone is not an approval gate. Required reviewers and branch/tag restrictions are configured by the repository owner.

## Go release assets

`go-release.yml` can attach files the repository builds, such as binaries and a checksum file, to the GitHub release. Set the optional `assets-command` input to a shell command:

```yaml
    uses: BonfireTrunk/.github/.github/workflows/go-release.yml@<shared-workflow-commit>
    with:
      assets-command: ./scripts/release-assets.sh
```

The command runs in the build job after `go test` and `go vet`, from the repository root at the release commit, with these variables:

| Variable | Value |
| :-- | :-- |
| `RELEASE_VERSION` | The validated full version, for example `1.2.0` for a `Release 1.2` title |
| `RELEASE_TAG` | `v` followed by the version, for example `v1.2.0` |
| `RELEASE_ASSETS_DIR` | An empty directory; every file the command leaves in it becomes a release asset |

When the command needs [Bun](https://bun.com), for example to build a web app the Go binaries embed, set the optional `bun-version-file` input to a file in the repository that names the Bun version:

```yaml
    with:
      assets-command: ./scripts/release-assets.sh
      bun-version-file: web/package.json
```

The build job installs Bun right before the command; without `assets-command` the input has no effect. It reads the version from the file:

| File | Version it reads |
| :-- | :-- |
| `package.json` | `packageManager`, for example `"bun@1.2.3"`; a `+sha512.…` suffix is ignored |
| `.bun-version` | The whole file, for example `1.2.3`, or `latest` |

If the file is missing or names no version, the job logs a warning and installs the latest stable Bun: the latest GitHub release of `oven-sh/bun`, which is never a draft or a prerelease. A range such as `1.2.x`, a prerelease, or another file name stops the release. Pin an exact version so the release builds with the Bun the project was tested with.

| Check | What the job does |
| :-- | :-- |
| Download | `bun-linux-x64.zip` from that Bun release, or `bun-linux-x64-baseline.zip` on a CPU without AVX2, as Bun's own installer does |
| Checksum | Compares the zip's SHA-256 with the release's `SHASUMS256.txt` and stops the release on a mismatch. Both files come from the same release, so this catches a corrupted or altered download, not files replaced in the release itself. |
| Version | Runs the binary and stops the release unless it reports the expected version |
| Install | Puts `bun` and `bunx` on the PATH for the command |

Run `bun install --frozen-lockfile` in the command so the lockfile decides every package.

The publish job creates the tag after the build, so on a first attempt the tag does not exist yet while the command runs; a retry after an interrupted run may find it already pointing at the release commit. Tools that read the version from a Git tag should take it from these variables instead.

```mermaid
flowchart LR
  A[Validate release] --> B[go test, go vet] --> C[assets-command] --> D[Seal digests]
  D --> E[Tag and draft release] --> F[Attach bundle and assets] --> G[Publish release] --> H[Verify Go proxy]
```

| Rule | Detail |
| :-- | :-- |
| Environment | The build job's read-only token, no secrets, no OIDC, `ubuntu-24.04`, the Go version from `go.mod`, Bun from `bun-version-file` when it is set, and the job's 30-minute limit. Install tools from the command at pinned versions, for example with `go run <module>@<version>`, which Go verifies against the public checksum database. |
| Names | Regular files directly in `RELEASE_ASSETS_DIR`, named with letters, digits, `.`, `_` and `-`, starting and ending with a letter or digit, not differing only in letter case, and not `release-go.zip`. Names are kept as given, so a name without a version keeps working through `releases/latest/download/<name>`. |
| Failure | A failing command, or one that leaves no files, stops the release before anything is tagged or published. |
| Integrity | The release bundle records each file's SHA-256. The publish job checks every file against it, attaches the files to the draft release next to `release-go.zip`, and only then publishes the release. The bundle holds digests, not the files, so the release stores each file once. |
| Retries | Rerunning the failed publish job uses the same files. A run that finds the release already published skips the command and checks the release's files against the recorded digests; it never replaces them. A run that finds an unpublished draft replaces files that changed and removes every other file except `release-go.zip`, including files added to the draft by hand, so the release is published with exactly the recorded files. A run without `assets-command` leaves a draft's files alone. |
| Scope | Only GitHub release assets. Push container images or other packages from a separate caller job that runs after the release. |

## Untrusted pull requests

Use the documented `pull_request` build trigger. Fork PR jobs receive a read-only GitHub token and no repository publishing secrets under GitHub's normal fork policy. These build workflows request neither write permissions nor OIDC credentials. Release jobs reject PR events and run package scripts separately from the job holding publishing credentials. Embedded Python helpers use isolated mode so checkout files and `PYTHONPATH` cannot replace their standard-library imports.

Keep fork workflows restricted to read-only tokens without secrets. Do not execute PR head code from a privileged `pull_request_target` or `workflow_run` job, and do not pass inherited secrets to builds. Approving a fork's test run is not approval to merge or publish its code.

Require review for changes to caller workflows, dependency locks, and build/package scripts. Configure the release environment's reviewers and permitted branches/tags before publishing; merely naming the environment adds no protection. Collaborators with write access and actions running in a publishing job remain trusted. SHA pins prevent silent action updates, but do not prove that the pinned code or a reviewed package is harmless. These workflow files do not audit or enforce the caller repository's GitHub settings.

## Registry setup

### npm

Configure the npm package as a public package and configure a GitHub Actions trusted publisher in npmjs.com. npm's current documentation requires a GitHub-hosted runner, `id-token: write`, Node at least 22.14.0, and npm at least 11.5.1. The release workflow uses Node 24 and npm 12.2.2.

npm adds trusted publishers from an existing package's settings page, so the first version of a new package needs a one-time manual publish. Create the npm organization for the scope first; for `BonfireTrunk` that is `bonfiretrunk`. Let the release workflow run: it publishes to GitHub Packages and creates the GitHub release, then fails at npmjs.com. Download `release-npm.zip` from that GitHub release, unzip it, and run `npm publish package.tgz --access public` with your own npm login, adding `--tag next` for a prerelease. Then configure the trusted publisher and rerun the release workflow; it confirms that npmjs.com holds the same bytes and finishes. Publishing anything other than that exact `package.tgz` under the release version makes the workflow refuse the version.

Configure the trusted publisher with the caller repository owner and repository, caller workflow filename `release.yml`, and the exact environment name selected above. npm documents that when `workflow_call` invokes a workflow containing `npm publish`, validation checks the calling workflow's name. Configure `release.yml`, not `npm-release.yml`, before the first automated release. Enable direct `npm publish`; the workflow does not use `npm dist-tag` after publishing.

The release build runs `npm ci`, its configured build script, and tests, then runs `npm pack --ignore-scripts`. The build script must place every distributable generated file in the package before that command. The same tarball is first published to GitHub Packages, then the tag and GitHub release are created, then it is published to npmjs.com with OIDC. The workflow verifies the bytes of an already-published version rather than overwriting it. GitHub Packages needs `packages: write`; npmjs.com needs no stored write token.

### Rust

Publish the initial crate manually with an API token, then configure its trusted publisher in crates.io for the caller GitHub repository, workflow filename `release.yml`, and the same environment name selected above. crates.io's official setup requires the crate to already exist and its GitHub action exchanges an OIDC token for a temporary publishing token. The workflow uses that temporary token, so callers supply `id-token: write` and no `CARGO_REGISTRY_TOKEN` secret. Give the manual publish a version the workflow will never release, or release that whole first version by hand and let the workflow start with the next one: a crate built on another machine almost never has identical bytes, and the workflow refuses an existing version whose bytes differ. Delete the API token once the first automated release succeeds.

The release build validates and packages the crate once. The workflow saves that verified `.crate` file in the GitHub release bundle, creates the tag and GitHub release, then uploads those exact bytes with Cargo's documented registry wire format. It checks the registry index checksum before treating a version as complete.

### Go

Go modules have no GitHub Packages publishing step. A semantic Git tag and public repository are the publication mechanism. After creating the tag and GitHub release, the workflow repeatedly asks `proxy.golang.org` for the module using only that proxy and the public checksum database. It reports success only when the proxy returns the expected tag, checksums, and an `Origin.Hash` equal to the release commit. Before tagging, the workflow reads only the proxy's version list and never requests the untagged version itself, because the Go proxy documents that requesting a version before its tag exists can delay that version by up to 30 minutes. The Go proxy can still take time to observe a new tag; retry the release workflow rather than moving the tag.

## Retries and immutable artifacts

Before a release changes a registry, it verifies the release title or retry tag, the commit, manifest, changelog, version, and any existing tag. The build job creates one release bundle containing the notes and, where applicable, the package archive. It passes that one immutable GitHub Actions artifact, with any Go release assets beside the bundle, to the publish job by artifact ID. The GitHub release stores the same bundle with its SHA-256 digest.

The GitHub release is created as a draft, the bundle is attached, and only then is the release published. This works with GitHub's immutable releases, which reject assets once a release is published. A rebuilt bundle may replace the asset of a draft left by an interrupted run; a published release's bundle is never replaced.

Rerunning only the failed publish job uses its original artifact ID. A new dispatch or a rerun of all jobs that begins before a GitHub release bundle exists builds again; if that conflicts with a registry record, it fails rather than replacing the record. Once the GitHub release asset exists, retries restore that exact bundle instead of rebuilding. Every path verifies embedded checksums and fails if an existing registry version or GitHub release asset has different bytes. This preserves the ordering below while allowing safe recovery from transient failures:

| Ecosystem | Publication sequence |
| :-- | :-- |
| npm | Build one tarball, GitHub Packages, Git tag and release with bundle, npmjs.com |
| Rust | Test/package one crate, Git tag and release with bundle, crates.io |
| Go | Test/vet and any release assets, Git tag and release with bundle and assets, verified `proxy.golang.org` availability |

Release runs for one repository run one at a time, in order; up to 100 can wait. A queued release is not cancelled by a later one.

If a registry reports a partial or conflicting version, stop and investigate the registry record. Never delete or retag a published version merely to make a retry pass.

## Maintaining these workflows

Release workflow YAML and `rust-build.yml` are generated from `.github/release-tools/`; do not hand-edit the generated files. The organization allows only GitHub-owned and BonfireTrunk actions, and GitHub rejects a whole workflow at startup when any `uses:` breaks that rule, even in a step that would be skipped. `test_release.py` checks that `go-release.yml`, `npm-release.yml` and `rust-build.yml` use only `actions/*`. `rust-release.yml` also uses `rust-lang/crates-io-auth-action`, which that policy does not allow. Install [actionlint](https://github.com/rhysd/actionlint) on your PATH (validated here with 1.7.12). actionlint 1.7.12 does not yet know GitHub's documented `concurrency.queue` key ([rhysd/actionlint#657](https://github.com/rhysd/actionlint/issues/657)), so the command ignores exactly that message. After changing a helper or renderer, run:

```bash
python3 .github/release-tools/render.py
python3 .github/release-tools/render.py --check
python3 .github/release-tools/test_release.py
actionlint -shellcheck='' -ignore 'unexpected key "queue" for "concurrency" section' \
  .github/workflows/go-build.yml .github/workflows/go-release.yml \
  .github/workflows/npm-build.yml .github/workflows/npm-release.yml \
  .github/workflows/rust-build.yml .github/workflows/rust-release.yml
```

These local checks validate rendering, focused helper behavior, and GitHub Actions syntax. They do not publish a package or prove registry-side trusted-publisher configuration. Verify OIDC configuration in a disposable or planned first release before removing any legacy manual publishing access.

## References

- [npm trusted publishing](https://docs.npmjs.com/trusted-publishers/)
- [crates.io trusted publishing](https://crates.io/docs/trusted-publishing)
- [Cargo publishing](https://doc.rust-lang.org/cargo/reference/publishing.html)
- [Cargo registry publish wire format](https://doc.rust-lang.org/cargo/reference/registry-web-api.html)
- [Go module release versions](https://go.dev/doc/modules/version-numbers)
- [GitHub OIDC claims in reusable workflows](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-with-reusable-workflows)
