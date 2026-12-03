#!/usr/bin/env python3
"""Check the five release ZIPs without executing a Blueprint or extracting files."""
import argparse
import hashlib
import io
import json
import re
import stat
import sys
import zipfile
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET

STORES = ("apparel", "beauty-wellness", "digital-goods", "food-drink", "home-living")
REQUIRED = {
    "blueprint.json", "manifest.json", "content/products.wxr",
    "content/site-content.wxr", "content/store-setup.json", "content/media-map.json",
    "content/prepare-store.php", "content/link-media.php",
}
NS = "{http://wordpress.org/export/1.2/}"
LOCAL = re.compile(rb"(?i)(?:https?://[^/\s<>\x22]*(?:\.local|\.test|localhost|127\.0\.0\.1)(?=[:/\s<>]|$)|/Users/[^/\s]+/)")
LIMIT = 128 * 1024 * 1024

def members(archive):
    seen = set()
    for item in archive.infolist():
        raw = item.filename.rstrip("/")
        path = PurePosixPath(raw)
        if (not raw or path.is_absolute() or "\\" in raw or ":" in raw
                or any(p in {"", ".", ".."} for p in raw.split("/"))
                or raw.casefold() in seen or stat.S_ISLNK(item.external_attr >> 16)
                or item.flag_bits & 1):
            raise ValueError("unsafe, duplicated, encrypted, or symlink archive member")
        seen.add(raw.casefold())
    if sum(i.file_size for i in archive.infolist()) > LIMIT:
        raise ValueError("archive exceeds decompression limit")
    if archive.testzip():
        raise ValueError("archive failed integrity check")
    return {i.filename for i in archive.infolist() if not i.is_dir()}

def find_resources(value):
    if isinstance(value, dict):
        if value.get("resource") == "bundled":
            yield value["path"].lstrip("/")
        for sub in value.values():
            yield from find_resources(sub)
    if isinstance(value, list):
        for sub in value:
            yield from find_resources(sub)

def verify(path, store, version):
    if path.stat().st_size > LIMIT:
        raise ValueError("bundle exceeds size limit")
    with zipfile.ZipFile(path) as z:
        names = members(z)
        if not REQUIRED <= names or ("theme.zip" in names) != (store != "apparel"):
            raise ValueError("unexpected bundle layout")
        manifest = json.loads(z.read("manifest.json"))
        raw = z.read("blueprint.json")
        if (manifest["version"], manifest["store"], manifest["blueprint_sha256"]) != (
            version, store, hashlib.sha256(raw).hexdigest()
        ):
            raise ValueError("manifest does not match store, tag, or Blueprint digest")
        bp = json.loads(raw)
        if not set(find_resources(bp)) <= names:
            raise ValueError("missing bundled Blueprint resources")
        issues = []
        for name in sorted(names):
            if name in {"content/prepare-store.php", "content/link-media.php"}:
                if z.read(name) != Path(__file__).with_name(PurePosixPath(name).name).read_bytes():
                    issues.append("shared PHP does not match reviewed source")
            if name.endswith(".wxr"):
                data = z.read(name)
                channel = ET.fromstring(data).find("channel")
                if channel is None:
                    raise ValueError("invalid WXR export")
                if LOCAL.search(data):
                    issues.append(f"{name} references a local URL or path")
                for author in channel.findall(NS + "author"):
                    if (author.findtext(NS + "author_login") != "woo-demo"
                            or author.findtext(NS + "author_email") != "demo@example.invalid"):
                        issues.append(f"{name} does not use the synthetic author")
                        break
        if "theme.zip" in names:
            with zipfile.ZipFile(io.BytesIO(z.read("theme.zip"))) as nested:
                theme_names = members(nested)
                if not theme_names or any(not n.startswith(f"woo-demo-{store}/") for n in theme_names):
                    issues.append("nested child theme has an unexpected directory")
        if issues:
            raise ValueError("; ".join(dict.fromkeys(issues)))
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    parser.add_argument("--dist", type=Path, default=Path("dist"))
    args = parser.parse_args()
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", args.version):
        parser.error("use a version tag such as v0.1.7")
    results = []
    ok = True
    for store in STORES:
        path = args.dist / f"{store}-{args.version}.zip"
        try:
            digest = verify(path, store, args.version)
            results.append(f"{digest}  {path.name}")
        except (OSError, ValueError, KeyError, TypeError, ET.ParseError, zipfile.BadZipFile) as exc:
            print(f"{path.name}: {exc}", file=sys.stderr)
            ok = False
    if not ok:
        return 1
    print("\n".join(results))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
