#!/usr/bin/env python3
"""Build all five Woo Blueprint release bundles from the tracked fixtures."""
import argparse
import hashlib
import io
import json
import re
import shutil
import stat
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from verify_release import NS, STORES, verify

ROOT = Path(__file__).resolve().parent
VERSION_PATTERN = r"v[0-9]+\.[0-9]+\.[0-9]+"
FIXED = {"blueprint.json", "content/media-map.json", "content/store-setup.json",
         "content/products.wxr", "content/site-content.wxr"}
IMAGE = re.compile(r"product-images/[0-9]+-[A-Za-z0-9._-]+\.(?:jpe?g|png|webp)", re.I)
THEME_SUFFIXES = {".php", ".css", ".json", ".html", ".jpg", ".jpeg", ".png", ".webp"}
HELPERS = ("prepare-store.php", "link-media.php")


def file_map(root):
    if not root.is_dir() or root.is_symlink():
        raise ValueError(f"Missing fixture directory: {root.name}")
    files = {}
    for path in sorted(root.rglob("*")):
        name = path.relative_to(root).as_posix()
        if path.is_symlink() or any(part.startswith(".") for part in Path(name).parts):
            raise ValueError(f"Hidden file or symbolic link in fixture: {name}")
        if path.is_file():
            files[name] = path
        elif not path.is_dir():
            raise ValueError(f"Not a regular fixture file: {name}")
    return files


def write_archive(file, data):
    with zipfile.ZipFile(file, "w") as out:
        for name, contents in sorted(data.items()):
            # Fixed order, timestamps, permissions and storage method. ZIP_STORED also
            # avoids different zlib versions changing the checksums on different machines.
            meta = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            meta.create_system = 3
            meta.external_attr = (stat.S_IFREG | 0o644) << 16
            out.writestr(meta, contents)


def wxr_entries(blob):
    root = ET.fromstring(blob)
    return root.findall("./channel/item")


def build(store, version, output):
    root = ROOT / "fixtures" / store
    files = file_map(root)
    if not FIXED <= set(files):
        raise ValueError(f"Missing fixture files for {store}")
    payload, theme = {}, {}
    for name, path in files.items():
        if name in FIXED or IMAGE.fullmatch(name):
            payload[name] = path.read_bytes()
        elif name.startswith("theme/") and path.suffix.lower() in THEME_SUFFIXES:
            theme[name.removeprefix("theme/")] = path.read_bytes()
        else:
            raise ValueError(f"Unexpected fixture file: {name}")
    if bool(theme) != (store != "apparel") or (theme and "style.css" not in theme):
        raise ValueError(f"Unexpected child theme contents for {store}")

    expected_theme = f"woo-demo-{store}" if theme else "purple"
    license_text = (ROOT / "LICENSE").read_bytes()
    if theme:
        if not re.search(rb"(?im)^\s*License\s*:", theme["style.css"]):
            raise ValueError(f"Child theme license header missing for {store}")
        theme["LICENSE"] = license_text
        buffer = io.BytesIO()
        write_archive(buffer, {f"{expected_theme}/{name}": data for name, data in theme.items()})
        payload["theme.zip"] = buffer.getvalue()

    catalog = wxr_entries(payload["content/products.wxr"])
    types = [row.findtext(NS + "post_type") for row in catalog]
    if not types or set(types) - {"product", "product_variation"}:
        raise ValueError(f"Unexpected catalog post types for {store}")
    pages = wxr_entries(payload["content/site-content.wxr"])
    if (len(pages) != 4 or any(p.findtext(NS + "post_type") != "page" for p in pages)
        or {p.findtext(NS + "post_name") for p in pages} != {"shop", "cart", "checkout", "my-account"}):
        raise ValueError(f"Unexpected storefront page set for {store}")
    media = json.loads(payload["content/media-map.json"])
    setup = json.loads(payload["content/store-setup.json"])
    expected = {"products": types.count("product"), "variations": types.count("product_variation")}
    media_files = {name for name in payload if IMAGE.fullmatch(name)}
    mapped = {f"product-images/{record['file']}" for record in media["media"].values()}
    if media["store"] != store or media["expected"] != expected or mapped != media_files:
        raise ValueError(f"Catalog and image metadata do not match the fixtures for {store}")
    payload["manifest.json"] = (json.dumps({
        "store": store, "version": version, **expected, "images": len(media_files),
        "attributes": [entry["slug"] for entry in setup["attributes"]],
        "theme": expected_theme, "blueprint_sha256": hashlib.sha256(payload["blueprint.json"]).hexdigest(),
    }, indent=2) + "\n").encode("utf-8")
    for helper in HELPERS:
        payload[f"content/{helper}"] = (ROOT / helper).read_bytes()
    payload["LICENSE"] = license_text
    payload["ASSETS.md"] = (ROOT / "ASSETS.md").read_bytes()
    write_archive(output, payload)
    return verify(output, store, version)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", help="Release tag, e.g. v0.1.8")
    parser.add_argument("--dist", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    version = args.version
    if not re.fullmatch(VERSION_PATTERN, version):
        parser.error("use a version tag such as v0.1.8")
    names = [f"{store}-{version}.zip" for store in STORES]
    checksum = f"SHA256SUMS-{version}.txt"
    if any((args.dist / name).exists() for name in [*names, checksum]):
        parser.error("output already exists; use a new tag or a different output directory")
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        lines = [f"{build(store, version, stage / name)}  {name}" for store, name in zip(STORES, names)]
        (stage / checksum).write_bytes(("\n".join(lines) + "\n").encode("ascii"))
        args.dist.mkdir(parents=True, exist_ok=True)
        for name in [*names, checksum]:
            with (stage / name).open("rb") as src, (args.dist / name).open("xb") as dest:
                shutil.copyfileobj(src, dest)
        print("\n".join(lines))


if __name__ == "__main__":
    main()
