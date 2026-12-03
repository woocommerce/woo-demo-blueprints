#!/usr/bin/env python3
"""Build self-contained Woo demo Blueprint bundles from the five local Studio sites."""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
STUDIO = Path(os.environ.get("WOO_DEMO_STUDIO_ROOT", str(Path.home() / "Studio"))).expanduser().resolve()
VERSION = os.environ.get("WOO_DEMO_BLUEPRINT_VERSION", "v0.1.7")
if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", VERSION):
    raise SystemExit("Set WOO_DEMO_BLUEPRINT_VERSION to a tag such as v0.1.7.")
BUNDLES = ROOT / "bundles" / VERSION
DIST = ROOT / "dist"
WP_NS = "{http://wordpress.org/export/1.2/}"

STORES = {
    "apparel": {
        "source_site": "woo-apparel",
        "title": "Apparel",
        "description": "Everyday knitwear and accessories in easy color.",
        "parent_ids": [35, 40, 41, 42, 43, 44, 45],
        "child": None,
    },
    "home-living": {
        "source_site": "woo-home-living",
        "title": "Home & Living",
        "description": "Warm objects and everyday comforts for home.",
        "parent_ids": None,
        "child": "woo-demo-home-living",
    },
    "beauty-wellness": {
        "source_site": "woo-beauty-wellness",
        "title": "Beauty & Wellness",
        "description": "Face, body, and bath essentials for simple routines.",
        "parent_ids": None,
        "child": "woo-demo-beauty-wellness",
    },
    "food-drink": {
        "source_site": "woo-food-drink",
        "title": "Food & Drink",
        "description": "Coffee, tea, preserves, and pantry staples.",
        "parent_ids": None,
        "child": "woo-demo-food-drink",
    },
    "digital-goods": {
        "source_site": "woo-digital-goods",
        "title": "Digital Goods",
        "description": "Printables, templates, and graphics to preview.",
        "parent_ids": None,
        "child": "woo-demo-digital-goods",
    },
}

COLLECT_PHP = r"""
$wanted = __PARENT_IDS__;
$parents = get_posts(array('post_type'=>'product','post_status'=>'publish','numberposts'=>-1,'orderby'=>'ID','order'=>'ASC'));
if ($wanted) {
    $parents = array_values(array_filter($parents, function($post) use ($wanted) { return in_array((int)$post->ID, $wanted, true); }));
    if (count($parents) !== count($wanted)) { throw new RuntimeException('Missing selected apparel product'); }
}
$global_attributes = wc_get_attribute_taxonomies();
$taxonomies = array('product_type', 'product_cat', 'product_tag', 'product_visibility');
foreach ($global_attributes as $attribute) { $taxonomies[] = 'pa_' . $attribute->attribute_name; }
$term_map = array();
$entries = array(); $ids = array(); $image_ids = array(); $variation_count = 0;
foreach ($parents as $post) {
    $product = wc_get_product($post->ID);
    if (!$product || !$product->get_image_id()) { throw new RuntimeException('Missing product image: '.$post->ID); }
    $gallery = array_map('intval', $product->get_gallery_image_ids());
    $assigned_terms = array();
    foreach ($taxonomies as $taxonomy) {
        if (!taxonomy_exists($taxonomy)) { continue; }
        $terms = wp_get_object_terms($post->ID, $taxonomy);
        if (is_wp_error($terms)) { throw new RuntimeException('Could not read terms for '.$taxonomy); }
        foreach ($terms as $term) {
            $assigned_terms[$taxonomy][] = $term->slug;
            $chain = array_merge(array_reverse(get_ancestors($term->term_id, $taxonomy, 'taxonomy')), array($term->term_id));
            foreach ($chain as $term_id) {
                $found = get_term($term_id, $taxonomy);
                if (!$found || is_wp_error($found)) { throw new RuntimeException('Missing source term '.$term_id); }
                $parent_slug = '';
                if ($found->parent) {
                    $parent = get_term($found->parent, $taxonomy);
                    if (!$parent || is_wp_error($parent)) { throw new RuntimeException('Missing parent source term'); }
                    $parent_slug = $parent->slug;
                }
                $term_map[$taxonomy.':'.$found->slug] = array('taxonomy'=>$taxonomy,'slug'=>$found->slug,'name'=>$found->name,'parent'=>$parent_slug);
            }
        }
    }
    $entries[] = array('type'=>'product','product_type'=>$product->get_type(),'stock_status'=>$product->get_stock_status(),'terms'=>$assigned_terms,'slug'=>$post->post_name,'sku'=>$product->get_sku(),'image'=>(int)$product->get_image_id(),'gallery'=>$gallery);
    $ids[] = (int)$post->ID;
    $image_ids[] = (int)$product->get_image_id();
    $image_ids = array_merge($image_ids, $gallery);
    foreach ($product->get_children() as $child_id) {
        if (get_post_status($child_id) !== 'publish') { continue; }
        $variation = wc_get_product($child_id);
        if (!$variation || !$variation->get_image_id()) { throw new RuntimeException('Missing variation image: '.$child_id); }
        $entries[] = array('type'=>'product_variation','parent_slug'=>$post->post_name,'stock_status'=>$variation->get_stock_status(),'slug'=>get_post_field('post_name',$child_id),'sku'=>$variation->get_sku(),'image'=>(int)$variation->get_image_id(),'gallery'=>array());
        $ids[] = (int)$child_id;
        $image_ids[] = (int)$variation->get_image_id();
        $variation_count++;
    }
}
$media = array();
foreach (array_unique($image_ids) as $image_id) {
    $file = get_attached_file($image_id);
    if (!$file || !is_file($file)) { throw new RuntimeException('Missing source image file: '.$image_id); }
    $media[(string)$image_id] = array(
        'source_path'=>$file,
        'title'=>get_the_title($image_id),
        'alt'=>get_post_meta($image_id,'_wp_attachment_image_alt',true)
    );
}
$attributes = array();
foreach ($global_attributes as $attribute) {
    $attributes[] = array(
        'name'=>$attribute->attribute_label,
        'slug'=>$attribute->attribute_name,
        'type'=>$attribute->attribute_type,
        'order_by'=>$attribute->attribute_orderby,
        'has_archives'=>(bool)$attribute->attribute_public
    );
}
echo wp_json_encode(array('ids'=>$ids,'entries'=>$entries,'media'=>$media,'attributes'=>$attributes,'terms'=>array_values($term_map),'expected'=>array('products'=>count($parents),'variations'=>$variation_count)));
"""


def wp(site: str, *args: str) -> str:
    result = subprocess.run(
        ["studio", "wp", *args],
        cwd=STUDIO / site,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(f"{site}: studio wp {' '.join(args[:2])} failed:\n{result.stderr}\n{result.stdout}")
    return result.stdout


def wxr_items(xml: str) -> list[ET.Element]:
    root = ET.fromstring(xml)
    return root.findall("./channel/item")


def export_wxr(site: str, *, post_type: str, ids: list[int]) -> str:
    args = [
        "export",
        "--stdout",
        "--skip_comments",
        f"--post_type={post_type}",
        "--post_status=publish",
        "--post__in=" + ",".join(map(str, ids)),
    ]
    xml = wp(site, *args)
    if not xml.lstrip().startswith("<?xml"):
        raise RuntimeError(f"{site}: export returned non-XML output")
    xml = sanitize_wxr_identity(xml)
    if "product_variation" in post_type:
        xml = unique_variation_dates(xml)
    return xml


def sanitize_wxr_identity(xml: str) -> str:
    """Normalize fixture attribution and structural origin fields without touching product metadata."""
    identity = {
        "wp:author_login": "woo-demo", "wp:author_email": "demo@example.invalid",
        "wp:author_display_name": "Woo Demo", "wp:author_first_name": "Woo",
        "wp:author_last_name": "Demo", "dc:creator": "woo-demo",
    }
    for tag, value in identity.items():
        xml = re.sub(
            rf"(<{tag}\b[^>]*>).*?(</{tag}>)",
            lambda match: f"{match[1]}<![CDATA[{value}]]>{match[2]}",
            xml, flags=re.DOTALL,
        )
    origin = re.compile(r"https?://(?:localhost|127\.0\.0\.1)(?::[0-9]+)?(?=[/\s<\]]|$)", re.I)
    xml = re.sub(
        r"(<(?P<tag>link|guid|wp:base_site_url|wp:base_blog_url)\b[^>]*>)(?P<value>.*?)(</(?P=tag)>)",
        lambda match: match[1] + origin.sub("https://woo-demo.example.invalid", match["value"]) + match[4],
        xml, flags=re.DOTALL,
    )
    return xml

def unique_variation_dates(xml: str) -> str:
    """Avoid WXR importer's title/date duplicate check collapsing sibling variants."""
    variations = [item for item in re.findall(r"<item>.*?</item>", xml, flags=re.DOTALL)
                  if "<wp:post_type>product_variation</wp:post_type>" in item]
    if not variations:
        return xml
    dates = []
    for item in variations:
        match = re.search(r"<wp:post_date_gmt>([^<]+)</wp:post_date_gmt>", item)
        if not match:
            raise RuntimeError("Variation WXR item missing post_date_gmt")
        dates.append(datetime.datetime.strptime(match.group(1), "%Y-%m-%d %H:%M:%S"))
    base = min(dates)
    index = 0

    def replace_item(match: re.Match[str]) -> str:
        nonlocal index
        item = match.group(0)
        if "<wp:post_type>product_variation</wp:post_type>" not in item:
            return item
        index += 1
        stamp = base + datetime.timedelta(seconds=index)
        date = stamp.strftime("%Y-%m-%d %H:%M:%S")
        pub_date = stamp.strftime("%a, %d %b %Y %H:%M:%S +0000")
        for key in ("post_date", "post_date_gmt"):
            item, count = re.subn(r"<wp:" + key + r">[^<]*</wp:" + key + r">",
                                  f"<wp:{key}>{date}</wp:{key}>", item, count=1)
            if count != 1:
                raise RuntimeError(f"Variation WXR item missing {key}")
        item = re.sub(r"<pubDate>[^<]*</pubDate>", f"<pubDate>{pub_date}</pubDate>", item, count=1)
        return item

    result = re.sub(r"<item>.*?</item>", replace_item, xml, flags=re.DOTALL)
    if index != len(variations):
        raise RuntimeError("Variation WXR date rewrite missed a record")
    return result


def remap_wxr_post_ids(xml: str) -> str:
    """Give imported products IDs that cannot collide with setup-created posts."""
    items = re.findall(r"<item>.*?</item>", xml, flags=re.DOTALL)
    old_ids = []
    for item in items:
        match = re.search(r"<wp:post_id>(\d+)</wp:post_id>", item)
        if not match:
            raise RuntimeError("Product WXR item missing post_id")
        old_ids.append(int(match.group(1)))
    if len(old_ids) != len(set(old_ids)):
        raise RuntimeError("Duplicate product WXR post IDs")
    new_ids = {old_id: 10001 + index for index, old_id in enumerate(old_ids)}

    def replace_item(match: re.Match[str]) -> str:
        item = match.group(0)
        old_id = int(re.search(r"<wp:post_id>(\d+)</wp:post_id>", item).group(1))
        item = re.sub(r"<wp:post_id>\d+</wp:post_id>",
                      f"<wp:post_id>{new_ids[old_id]}</wp:post_id>", item, count=1)
        parent_match = re.search(r"<wp:post_parent>(\d+)</wp:post_parent>", item)
        if not parent_match:
            raise RuntimeError("Product WXR item missing post_parent")
        parent_id = int(parent_match.group(1))
        if parent_id:
            if parent_id not in new_ids:
                raise RuntimeError(f"Product WXR references missing parent {parent_id}")
            item = re.sub(r"<wp:post_parent>\d+</wp:post_parent>",
                          f"<wp:post_parent>{new_ids[parent_id]}</wp:post_parent>", item, count=1)
        return item

    return re.sub(r"<item>.*?</item>", replace_item, xml, flags=re.DOTALL)


def write_zip(source: Path, destination: Path, prefix: str = "") -> None:
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(source.rglob("*")):
            parts = path.relative_to(source).parts
            if path.is_symlink():
                raise RuntimeError("Refusing to package symbolic links")
            if not path.is_file() or any(part.startswith(".") for part in parts):
                continue
            rel = path.relative_to(source).as_posix()
            archive.write(path, prefix + rel)


def bundled(path: str) -> dict[str, str]:
    return {"resource": "bundled", "path": "/" + path}


def import_wxr(path: str) -> dict:
    # The base v1 importWxr shape works in both Studio and older Playground runners.
    # These exports contain no attachment posts; bundled media is linked separately.
    return {"step": "importWxr", "file": bundled(path)}


def blueprint(store: str, config: dict, media_files: list[str]) -> dict:
    child = config["child"]
    steps: list[dict] = [
        {"step": "resetData"},
        {
            "step": "setSiteOptions",
            "options": {
                "blogname": config["title"],
                "blogdescription": config["description"],
                "permalink_structure": "/%postname%/",
                "woocommerce_currency": "USD",
                "woocommerce_allow_tracking": "no",
            },
        },
        import_wxr("content/site-content.wxr"),
        {
            "step": "installPlugin",
            "pluginData": {"resource": "wordpress.org/plugins", "slug": "woocommerce"},
            "options": {"activate": True},
        },
        {"step": "writeFile", "path": "/wordpress/wp-content/woo-demo-store-setup.json", "data": bundled("content/store-setup.json")},
        {"step": "writeFile", "path": "/wordpress/wp-content/woo-demo-prepare-store.php", "data": bundled("content/prepare-store.php")},
        {"step": "runPHP", "code": "<?php require_once '/wordpress/wp-load.php'; require '/wordpress/wp-content/woo-demo-prepare-store.php';"},
        {
            "step": "installTheme",
            "themeData": {"resource": "wordpress.org/themes", "slug": "purple"},
            "options": {"activate": child is None},
        },
    ]
    if child:
        steps.append({
            "step": "installTheme",
            "themeData": bundled("theme.zip"),
            "options": {"activate": True},
        })
    steps.extend([
        import_wxr("content/products.wxr"),
        {"step": "mkdir", "path": "/wordpress/wp-content/uploads/woo-demo-import"},
    ])
    for filename in media_files:
        steps.append({
            "step": "writeFile",
            "path": "/wordpress/wp-content/uploads/woo-demo-import/" + filename,
            "data": bundled("product-images/" + filename),
        })
    steps.extend([
        {"step": "writeFile", "path": "/wordpress/wp-content/woo-demo-media-map.json", "data": bundled("content/media-map.json")},
        {"step": "writeFile", "path": "/wordpress/wp-content/woo-demo-link-media.php", "data": bundled("content/link-media.php")},
        {"step": "runPHP", "code": "<?php require_once '/wordpress/wp-load.php'; require '/wordpress/wp-content/woo-demo-link-media.php';"},
        {"step": "setSiteOptions", "options": {"woocommerce_coming_soon": "no", "woocommerce_store_pages_only": "no"}},
    ])
    return {
        "$schema": "https://playground.wordpress.net/blueprint-schema.json",
        "meta": {
            "title": config["title"],
            "description": "A local WooCommerce demo catalog with Purple. " + config["description"],
            "author": "Woo Developer Advocacy",
            "categories": ["WooCommerce", "Site"],
        },
        "landingPage": "/",
        "preferredVersions": {"php": "8.3", "wp": "latest"},
        "login": True,
        "steps": steps,
    }


def build_one(store: str, config: dict) -> dict:
    source_site = config["source_site"]
    site_root = STUDIO / source_site
    if not site_root.is_dir():
        raise RuntimeError(f"Missing Studio site: {site_root}")
    target = BUNDLES / store
    target.mkdir(parents=True)
    (target / "content").mkdir()
    (target / "product-images").mkdir()

    php = COLLECT_PHP.replace("__PARENT_IDS__", json.dumps(config["parent_ids"] or []))
    data = json.loads(wp(source_site, "eval", php))
    if not data["entries"] or not data["media"]:
        raise RuntimeError(f"{store}: empty product or media export")
    product_xml = export_wxr(site=source_site, post_type="product,product_variation", ids=data["ids"])
    item_ids = {int(item.findtext(WP_NS + "post_id")) for item in wxr_items(product_xml)}
    if item_ids != set(data["ids"]):
        raise RuntimeError(f"{store}: WXR product IDs do not match source selection")
    product_xml = remap_wxr_post_ids(product_xml)

    page_xml = export_wxr(site=source_site, post_type="page", ids=[6, 7, 8, 9])
    page_slugs = {item.findtext(WP_NS + "post_name") for item in wxr_items(page_xml)}
    if page_slugs != {"shop", "cart", "checkout", "my-account"}:
        raise RuntimeError(f"{store}: unexpected page export: {page_slugs}")

    (target / "content/products.wxr").write_text(product_xml)
    (target / "content/site-content.wxr").write_text(page_xml)
    (target / "content/store-setup.json").write_text(json.dumps({"attributes": data["attributes"]}, indent=2) + "\n")
    shutil.copy2(ROOT / "prepare-store.php", target / "content/prepare-store.php")
    shutil.copy2(ROOT / "link-media.php", target / "content/link-media.php")

    media_manifest: dict[str, dict] = {}
    filenames: list[str] = []
    for source_id, image in sorted(data["media"].items(), key=lambda row: int(row[0])):
        source = Path(image["source_path"]).resolve(strict=True)
        uploads = (site_root / "wp-content" / "uploads").resolve(strict=True)
        if not uploads.is_relative_to(site_root.resolve()) or not source.is_relative_to(uploads):
            raise RuntimeError(f"{store}: image source is outside this site's uploads")
        clean_name = re.sub(r"[^A-Za-z0-9._-]", "-", source.name)
        filename = f"{int(source_id):06d}-{clean_name}"
        destination = target / "product-images" / filename
        shutil.copy2(source, destination)
        media_manifest[source_id] = {"file": filename, "title": image["title"], "alt": image["alt"]}
        filenames.append(filename)
    media_map = {"store": store, "expected": data["expected"], "terms": data["terms"], "media": media_manifest, "entries": data["entries"]}
    (target / "content/media-map.json").write_text(json.dumps(media_map, indent=2, ensure_ascii=False) + "\n")

    if config["child"]:
        theme_dir = site_root / "wp-content/themes" / config["child"]
        if not theme_dir.is_dir():
            raise RuntimeError(f"Missing child theme: {theme_dir}")
        write_zip(theme_dir, target / "theme.zip", prefix=config["child"] + "/")

    bp = blueprint(store, config, filenames)
    (target / "blueprint.json").write_text(json.dumps(bp, indent=2, ensure_ascii=False) + "\n")
    checksum = hashlib.sha256((target / "blueprint.json").read_bytes()).hexdigest()
    metadata = {
        "store": store,
        "version": VERSION,
        "products": data["expected"]["products"],
        "variations": data["expected"]["variations"],
        "images": len(filenames),
        "attributes": [item["slug"] for item in data["attributes"]],
        "theme": config["child"] or "purple",
        "blueprint_sha256": checksum,
    }
    (target / "manifest.json").write_text(json.dumps(metadata, indent=2) + "\n")
    destination = DIST / f"{store}-{VERSION}.zip"
    write_zip(target, destination)
    metadata["bundle"] = destination.relative_to(ROOT).as_posix()
    metadata["zip_bytes"] = destination.stat().st_size
    return metadata


def main() -> None:
    if BUNDLES.exists() or any((DIST / f"{store}-{VERSION}.zip").exists() for store in STORES):
        raise SystemExit(f"Output {VERSION} already exists; bump VERSION before rebuilding.")
    DIST.mkdir(exist_ok=True)
    BUNDLES.mkdir(parents=True)
    results = []
    for store, config in STORES.items():
        info = build_one(store, config)
        print(f"{store}: {info['products']} products, {info['variations']} variations, {info['images']} images, {info['zip_bytes']:,} bytes", flush=True)
        results.append(info)
    (ROOT / f"build-manifest-{VERSION}.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
