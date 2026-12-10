# Release flow

The working branch is `development`; stable releases come from `main`.
The package version in `pyproject.toml`, Git tag and GitHub release tag must match.
Releases use setuptools; the pipeline does not change the package version.

## Prepare a release

1. Update `pyproject.toml`, the compatibility table in `README.md` and `docs/changelog.md` on the release branch.
2. Open the release PR into `main`. Normal releases come from `development`; patch releases may branch from `main` to keep unrelated work out.
3. Wait for CI to pass and obtain maintainer approval before merging.
4. Merge the approved PR into `main`.

## Tag and publish

From an up-to-date, clean `main` checkout, create an annotated tag matching the package version. For example:

```bash
git switch main
git pull --ff-only origin main
git tag -a 1.0.6 -m "Release 1.0.6"
git push origin 1.0.6
```

Tags use `X.Y.Z` without a `v` prefix. CI also accepts `X.Y.ZaN`, `X.Y.ZbN` and `X.Y.ZrcN` prerelease tags.

1. Wait for CI on the tagged commit to pass.
2. Create and publish a GitHub release for that existing tag, using the changelog as release notes. Tagging alone does not publish a package.
3. The release workflow checks that the tagged commit is on `main`, its package version matches the release tag, and CI passed for that commit.
4. It builds and stores the wheel and source distribution, then publishes stable releases to PyPI using Trusted Publishing. Prereleases are built but are not published to PyPI.
5. Verify the version and installation on PyPI and the GitHub release.
6. After a patch release, open a PR from `main` into `development` to keep the branches in sync.

A mismatched tag, a commit outside `main`, missing successful CI, or an already-published PyPI version fails the release. Correct the problem before retrying; do not overwrite existing release tags.
