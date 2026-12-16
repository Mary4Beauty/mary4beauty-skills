# Mary4Beauty Agent Skill

[Mary4Beauty](https://mary4.beauty/) maintains the official `mary4beauty` skill.
The release archive contains one file at `mary4beauty/SKILL.md`.

## Build from a tag

Use Python 3.11, Git and GNU Coreutils. Set `repo` to an authorized clone URL or a
local repository path and `tag` to the release tag.

```sh
set -eu
repo=https://github.com/Mary4Beauty/mary4beauty-skills.git
tag=v1.2.3
work=$(mktemp -d)
git clone --branch "$tag" --depth 1 "$repo" "$work/source"
cd "$work/source"
test "$(git rev-parse HEAD)" = "$(git rev-parse "refs/tags/$tag^{commit}")"
python3 -m pip install --target "$work/deps" -r tools/requirements.txt
export PYTHONPATH="$work/deps"
python3 tools/package_skill.py build --version "$tag" --output "$work/release"
python3 tools/package_skill.py verify --version "$tag" --output "$work/release"
(cd "$work/release" && sha256sum --strict --check SHA256SUMS)
```

The build produces `mary4beauty-X.Y.Z.zip`, the standalone `SKILL.md` and
`SHA256SUMS`. It copies the tracked Markdown byte for byte and fixes the ZIP
timestamp, file mode and storage method. To reproduce a checksum, use the same
tag and compare the two `SHA256SUMS` files. Use the resulting ZIP for release
distribution.

## License

The repository uses [MIT](LICENSE). The same copyright and license terms go in
the Markdown so that the archive can contain one file.
