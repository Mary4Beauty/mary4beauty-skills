"""Build and verify the single-file Mary4Beauty release bundle."""

import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import stat
from zipfile import BadZipFile, ZIP_STORED, ZipFile, ZipInfo

import yaml


ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = "mary4beauty/SKILL.md"
FILE_MODE = stat.S_IFREG | 0o644
VERSION_TAG = re.compile(r"v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)")
FRONTMATTER = re.compile(r"---\r?\n(.*?)\r?\n---[ \t]*\r?\n(.*)", re.DOTALL)


class SkillLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        mapping = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or key in mapping:
                raise ValueError("frontmatter keys must be unique strings")
            mapping[key] = self.construct_object(value_node, deep=deep)
        return mapping


def read_skill(source):
    if (source.name, source.parent.name) != ("SKILL.md", "mary4beauty"):
        raise ValueError(f"source must end in {SKILL_PATH}")
    if source.parent.is_symlink() or source.is_symlink() or not source.is_file():
        raise ValueError("source must be a regular Markdown file in a real directory")
    if set(source.parent.iterdir()) != {source} or source.stat().st_mode & 0o111:
        raise ValueError("the skill directory must contain only a non-executable SKILL.md")

    raw = source.read_bytes()
    text = raw.decode("utf-8")
    match = FRONTMATTER.fullmatch(text)
    if not match or "\x00" in text:
        raise ValueError("SKILL.md needs YAML frontmatter and UTF-8 Markdown")
    fields, body = match.groups()
    metadata = yaml.load(fields, Loader=SkillLoader)
    if not isinstance(metadata, dict) or metadata.get("name") != "mary4beauty":
        raise ValueError("frontmatter name must be mary4beauty")
    description = metadata.get("description")
    if not isinstance(description, str) or not description.strip() or len(description) > 1024:
        raise ValueError("frontmatter description must contain 1 to 1024 characters")
    if metadata.get("license") != "MIT":
        raise ValueError("frontmatter license must be MIT")

    notice = (ROOT / "LICENSE").read_text(encoding="utf-8").split("\n\n", 1)[1]
    instructions, separator, embedded_notice = body.partition("\n## License")
    if not instructions.strip() or not separator:
        raise ValueError("SKILL.md needs instructions followed by a License section")
    if embedded_notice.split() != notice.split():
        raise ValueError("the License section must contain the repository copyright and MIT terms")
    return raw


def zip_bytes(markdown):
    buffer = BytesIO()
    entry = ZipInfo(SKILL_PATH, date_time=(1980, 1, 1, 0, 0, 0))
    entry.create_system = 3
    entry.external_attr = FILE_MODE << 16
    with ZipFile(buffer, "w", compression=ZIP_STORED) as archive:
        archive.writestr(entry, markdown)
    return buffer.getvalue()


def checksum_manifest(zip_name, archive, markdown):
    return (
        f"{sha256(archive).hexdigest()}  {zip_name}\n"
        f"{sha256(markdown).hexdigest()}  SKILL.md\n"
    ).encode("ascii")


def verify(output, zip_name, markdown):
    zipped = (output / zip_name).read_bytes()
    with ZipFile(BytesIO(zipped)) as archive:
        if archive.namelist() != [SKILL_PATH]:
            raise ValueError(f"ZIP must contain exactly {SKILL_PATH}")
        if archive.read(SKILL_PATH) != markdown:
            raise ValueError("archived Markdown differs from the original")
    if zipped != zip_bytes(markdown):
        raise ValueError("ZIP bytes differ from the deterministic build")
    if (output / "SKILL.md").read_bytes() != markdown:
        raise ValueError("standalone Markdown differs from the original")
    if (output / "SHA256SUMS").read_bytes() != checksum_manifest(zip_name, zipped, markdown):
        raise ValueError("SHA256SUMS differs from the computed checksums")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("build", "verify"))
    parser.add_argument("--version", required=True, help="release tag, for example v1.2.3")
    parser.add_argument("--source", type=Path, default=ROOT / "skills" / SKILL_PATH)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not VERSION_TAG.fullmatch(args.version):
        parser.error("--version must be a vX.Y.Z tag")
    zip_name = f"mary4beauty-{args.version[1:]}.zip"

    try:
        markdown = read_skill(args.source)
        if args.command == "build":
            zipped = zip_bytes(markdown)
            args.output.mkdir()
            (args.output / zip_name).write_bytes(zipped)
            (args.output / "SKILL.md").write_bytes(markdown)
            (args.output / "SHA256SUMS").write_bytes(checksum_manifest(zip_name, zipped, markdown))
        else:
            verify(args.output, zip_name, markdown)
    except (OSError, ValueError, BadZipFile, yaml.YAMLError) as exc:
        parser.exit(1, f"package_skill: {exc}\n")
    print(f"{args.command}: {zip_name}")


if __name__ == "__main__":
    main()
