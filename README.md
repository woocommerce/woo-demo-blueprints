# Woo demo Blueprints

Local demo catalogs for WooCommerce and Purple: Apparel, Beauty & Wellness, Digital Goods, Food & Drink, and Home & Living.

**Use only on a new, disposable WordPress site.** These bundles reset sample data, replace store pages, and execute setup PHP. They download WooCommerce and Purple from WordPress.org.

## Basic Woo shop

For a fresh WooCommerce site with Purple and no demo content or extra setup, run this from an empty directory:

```sh
studio create --blueprint 'https://raw.githubusercontent.com/woocommerce/woo-demo-blueprints/trunk/blueprints/woo-shop.json'
```

This is a plain JSON Blueprint and does not depend on the Studio library listing. The sample-store ZIPs are separate.

## Maintain and build demo stores

The catalog data, images, and child themes in [fixtures](fixtures/README.md) are the source of truth. Anyone can rebuild the ZIPs from a clean clone with Python 3.9+:

```sh
python3 build_release.py v0.1.8
python3 verify_release.py v0.1.8
```

The build requires no Studio sites, credentials, extra packages, or network access. It creates five ZIPs and a SHA-256 manifest in ignored `dist/`. The first command refuses to overwrite an existing version. Studio is needed only to smoke-test the installs. See [RELEASING.md](RELEASING.md) for the team release checklist.

`build.py` is the legacy exporter for regenerating candidate data from local fictional Studio sites, not a prerequisite or publishing tool. Do not run it against real store data or replace fixtures with unreviewed exports.

## License

The exporter, setup code, and demo child theme code are [GPL-2.0-or-later](LICENSE). See [asset provenance](ASSETS.md) for bundled artwork.
