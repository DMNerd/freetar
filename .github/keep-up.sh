#!/bin/sh
# Takes in the newest release of the original Freetar, keeps our changes on top and tests both together.
# On success the merge and its tag are ready to be pushed, and the tag is printed on the last line.
# With nothing new it prints nothing. Used by workflows/keep-up.yml.
set -eu
upstream=${UPSTREAM:-https://github.com/kmille/freetar.git}
version_in() { git show "$1:pyproject.toml" | sed -n 's/^version = "\([0-9][0-9.]*\)"$/\1/p' | head -n 1; }

git fetch --quiet --no-tags "$upstream" main
# The commit that raised the version, so that unfinished work after it stays out
release=$(git log -1 --format=%H -G'^version = ' FETCH_HEAD -- pyproject.toml)
version=$(version_in "$release")
[ -n "$version" ] || { echo "The original has no version that can be read." >&2; exit 1; }
if git merge-base --is-ancestor "$release" HEAD; then
    echo "Up to date with Freetar $version." >&2
    exit 0
fi

echo "Taking in Freetar $version." >&2
if ! git merge --no-edit -m "Take in Freetar $version" "$release" >&2; then
    echo "Our changes and Freetar $version touch the same lines. Merge $release by hand." >&2
    exit 1
fi

env=$(mktemp -d)
trap 'rm -rf "$env"' EXIT
python3 -m venv "$env"
"$env/bin/pip" install --quiet . >&2
"$env/bin/python" -m unittest discover -s tests -t . >&2

build=1
while git ls-remote --exit-code --tags origin "refs/tags/gs-$version-$build" >/dev/null; do
    build=$((build + 1))
done
git tag "gs-$version-$build"
echo "gs-$version-$build"
