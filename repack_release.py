#!/usr/bin/env python3
"""Repackage previously reviewed Woo demo ZIPs without reading live sites."""
import argparse
import io
import json
import re
import shutil
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

from build import sanitize_wxr_identity
from verify_release import LIMIT, REQUIRED, STORES, members, verify

ROOT = Path(__file__).resolve().parent

def repack(source, target, store, version):
    license_text = (ROOT / "LICENSE").read_bytes()
    with zipfile.ZipFile(source) as original, zipfile.ZipFile(
        target, "w", zipfile.ZIP_DEFLATED, compresslevel=6
    ) as output:
        if source.stat().st_size > LIMIT:
            raise ValueError("source exceeds size limit")
        names = members(original)
        allowed = REQUIRED | {"theme.zip", "LICENSE", "ASSETS.md"}
        patterns = r"product-images/[0-9]+-[A-Za-z0-9._-]+\.(?:jpe?g|png|webp)"
        if not REQUIRED <= names or any(n not in allowed and not re.fullmatch(patterns, n, re.I) for n in names):
            raise ValueError("unexpected input file set")
        for name in sorted(names - {"LICENSE", "ASSETS.md"}):
            data = original.read(name)
            if name in {"content/prepare-store.php", "content/link-media.php"}:
                data = (ROOT / PurePosixPath(name).name).read_bytes()
            elif name.endswith(".wxr"):
                data = sanitize_wxr_identity(data.decode("utf-8")).encode("utf-8")
            elif name == "manifest.json":
                manifest = json.loads(data)
                if manifest.get("store") != store:
                    raise ValueError("unexpected store manifest")
                manifest["version"] = version
                data = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")
            elif name == "theme.zip":
                data = theme_archive(data, store, license_text)
            output.writestr(name, data)
        output.writestr("LICENSE", license_text)
        output.writestr("ASSETS.md", (ROOT / "ASSETS.md").read_bytes())

def theme_archive(data, store, license_text):
    buffer = io.BytesIO()
    prefix = f"woo-demo-{store}/"
    valid_suffixes = {".php", ".jpg", ".jpeg", ".png", ".webp", ".json", ".css", ".html"}
    with zipfile.ZipFile(io.BytesIO(data)) as source, zipfile.ZipFile(
        buffer, "w", zipfile.ZIP_DEFLATED, compresslevel=6
    ) as output:
        names = members(source)
        if prefix + "style.css" not in names:
            raise ValueError("missing child theme stylesheet")
        for name in sorted(names - {prefix + "LICENSE"}):
            relative = PurePosixPath(name)
            if not name.startswith(prefix) or relative.suffix.lower() not in valid_suffixes:
                raise ValueError("unexpected child theme member")
            content = source.read(name)
            if name == prefix + "style.css" and not re.search(rb"(?im)^\s*License\s*:", content):
                match = re.search(rb"\*/", content)
                if not match:
                    raise ValueError("missing child theme header")
                info = b"License: GNU General Public License v2 or later\nLicense URI: https://www.gnu.org/licenses/old-licenses/gpl-2.0.html\n"
                content = content[:match.start()] + info + content[match.start():]
            output.writestr(name, content)
        output.writestr(prefix + "LICENSE", license_text)
    return buffer.getvalue()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dist", type=Path)
    parser.add_argument("source_version")
    parser.add_argument("version")
    parser.add_argument("--dist", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    if not all(re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", v) for v in (args.version, args.source_version)):
        parser.error("expected tags such as v0.1.7")
    if args.version == args.source_version:
        parser.error("choose a new output tag")
    assets = [f"{s}-{args.version}.zip" for s in STORES]
    checksum_name = f"SHA256SUMS-{args.version}.txt"
    if any((args.dist / p).exists() for p in [*assets, checksum_name]):
        parser.error("output exists; use a new tag or output directory")
    with tempfile.TemporaryDirectory() as temp:
        stage = Path(temp)
        sums = []
        for store, name in zip(STORES, assets):
            source = args.source_dist / f"{store}-{args.source_version}.zip"
            repack(source, stage / name, store, args.version)
            sums.append(f"{verify(stage / name, store, args.version)}  {name}")
        (stage / checksum_name).write_text("\n".join(sums) + "\n", encoding="utf-8")
        args.dist.mkdir(parents=True, exist_ok=True)
        for name in [*assets, checksum_name]:
            with (stage / name).open("rb") as src, (args.dist / name).open("xb") as dest:
                shutil.copyfileobj(src, dest)
        print("\n".join(sums))

if __name__ == "__main__":
    main()
