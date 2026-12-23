#!/usr/bin/env bash
# this_file: publish.sh
# Release the committed state: gitnextver tags HEAD with the next vX.Y.Z and pushes;
# the package is then built from that tag and goes to GitHub Releases and PyPI.
# If HEAD already has a release tag, that release is resumed, so the script can be
# run again after a failed upload.
# Requires an authenticated `gh` and UV_PUBLISH_TOKEN (or another uv credential).
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

release_tag() {
  git tag --points-at HEAD --sort=-v:refname | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' | head -n 1 || true
}

if [[ -n "$(git status --porcelain)" ]]; then
  echo "Commit or stash your changes first." >&2
  exit 1
fi
if [[ "$(git branch --show-current)" != main ]]; then
  echo "Releases are made from the main branch." >&2
  exit 1
fi

git fetch --quiet origin main
if ! git merge-base --is-ancestor origin/main HEAD; then
  echo "origin/main has commits that you do not have. Pull them first." >&2
  exit 1
fi

./build.sh test
[[ -n "$(release_tag)" ]] || uvx gitnextver --commit=False --pull=False
tag="$(release_tag)"
if [[ -z "$tag" ]]; then
  echo "HEAD has no vX.Y.Z tag; gitnextver did not create one." >&2
  exit 1
fi

# Push again in case an earlier run tagged HEAD but could not push. Harmless otherwise.
git push --atomic origin HEAD:main "refs/tags/$tag"

./build.sh package
if gh release view "$tag" >/dev/null 2>&1; then
  # Complete a release that an earlier run may have left as a draft.
  gh release upload "$tag" dist/* --clobber
  gh release edit "$tag" --draft=false
else
  gh release create "$tag" dist/* --verify-tag --title "$tag" --generate-notes
fi
uv publish --check-url https://pypi.org/simple/ dist/*
