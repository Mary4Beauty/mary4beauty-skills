# Mary4Beauty Agent Skill

Find current information about [Mary4Beauty](https://mary4.beauty/) treatments,
prices, first visits, directions and skincare. The skill answers in your
language and links you to the studio's website to make a booking.

## Try asking

- **DE** „Was ist der Unterschied zwischen Aquafacial Basic und Aquafacial Premium?“
- **EN** “What happens at my first visit, and where can I book it?”
- **RU** «Как добраться из Штутгарта после 17:00 и где записаться на первый визит?»

The skill checks public sources for current facts. It hands booking over to you
in the studio's calendar. For unconfirmed details it links to the relevant page
or studio contact.

## Install

Choose one source and run the command from your project directory. Examples
use Codex, Node.js 22.20 or newer and Vercel Skills CLI 1.11.0.

**From Mary4Beauty or GitHub** (once the corresponding release is available)

```sh
npx --yes skills@1.11.0 add https://mary4.beauty --skill mary4beauty --agent codex --yes
npx --yes skills@1.11.0 add Mary4Beauty/mary4beauty-skills@v1.0.0 --skill mary4beauty --agent codex --yes
```

Use the [published SKILL.md](https://mary4.beauty/skills/mary4beauty/SKILL.md)
for checksum verification.

**From a downloaded ZIP**

Save the release ZIP, standalone `SKILL.md` and `SHA256SUMS` to an empty
directory. Obtain `SHA256SUMS` from the official release. Set `download_dir`
to that directory's absolute path. Verification uses GNU Coreutils and UnZip.

```sh
(
  set -eu
  cd "$download_dir"
  checksums=$(sha256sum -- mary4beauty-1.0.0.zip SKILL.md)
  printf '%s\n' "$checksums" | cmp - SHA256SUMS
  entries=$(unzip -Z -1 mary4beauty-1.0.0.zip)
  test "$entries" = mary4beauty/SKILL.md
  unzip -p mary4beauty-1.0.0.zip mary4beauty/SKILL.md | cmp - SKILL.md
)
```

After verification passes, extract to a fresh directory and install from the
project where you want to use the skill.

```sh
set -eu
unpacked=$(mktemp -d)
unzip -q "$download_dir/mary4beauty-1.0.0.zip" -d "$unpacked"
npx --yes skills@1.11.0 add "$unpacked/mary4beauty" --skill mary4beauty --agent codex --yes
npx --yes skills@1.11.0 list --agent codex
```

## Update, remove or restore

For a domain installation, refresh the project copy with
`npx --yes skills@1.11.0 update --project --yes mary4beauty`. For a pinned GitHub
tag, install the desired newer tag explicitly. For a ZIP installation, verify
and extract the new release, then repeat the install command with the new path.
Start a new Codex session after changing the skill.

To remove the skill from the project, run
`npx --yes skills@1.11.0 remove mary4beauty --agent codex --yes`. To restore a
previous version, remove the current copy and reinstall the previous verified
tag or ZIP. For the first release, removal restores the clean profile. Prices
and other live facts are fetched separately from the skill version.

## Build from a tag

Use Python 3.11, Git and GNU Coreutils. Set `repo` to an authorized clone URL or
a local repository path and `tag` to the release tag.

```sh
set -eu
repo=https://github.com/Mary4Beauty/mary4beauty-skills.git
tag=v1.0.0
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
timestamp, file mode and storage method. To reproduce the release, use the same
tag and compare the two `SHA256SUMS` files.

## Release metadata and license

[Release metadata](release.json) supplies the homepage, version, tag and asset
names for the current [release notes](RELEASE_NOTES.md). For a future channel,
derive its metadata and any alternate archive layout from the same tagged
original. Preserve the Markdown bytes and MIT notice, then regenerate and
verify the checksums for that channel's artifacts.

[MIT](LICENSE), copyright © 2026 Mary4Beauty. The copyright and license terms
also travel inside the Markdown in the one-file archive.
