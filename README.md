# Woo demo Blueprints

Local demo catalogs for WooCommerce and Purple: Apparel, Beauty & Wellness, Digital Goods, Food & Drink, and Home & Living.

**Use only on a new, disposable WordPress site.** These bundles reset sample data, replace store pages, and execute setup PHP. They download WooCommerce and Purple from WordPress.org.

## Basic Woo shop

For a fresh WooCommerce site with Purple and no demo content or extra setup, run this from an empty directory:

```sh
studio create --blueprint 'https://raw.githubusercontent.com/woocommerce/woo-demo-blueprints/trunk/blueprints/woo-shop.json'
```

This is a plain JSON Blueprint and does not depend on the Studio library listing. The sample-store ZIPs are separate.

## Maintainer workflow

- The exporter needs Python 3.9+, Studio CLI, and the five designated demo sites (by default under `~/Studio`; override with `WOO_DEMO_STUDIO_ROOT`). Do not point it at a production or customer database. The source fixture sites are not in this checkout.
- Set `WOO_DEMO_BLUEPRINT_VERSION` to a new version and run `python3 build.py`. Generated bundles and archives are ignored by Git.
- Before release, review data, nested child themes, images and embedded PHP, confirm the code license and redistribution rights, and use a fresh Studio installation to smoke-test all five stores. Run `python3 verify_release.py <tag>` against the exact candidate ZIPs. This verifier is a structural check, not proof that a ZIP is free of private data or cleared for redistribution.
- With those checks complete, follow [RELEASING.md](RELEASING.md).

This checkout is a release preparation snapshot. No bundles from it have been published.

## License

The exporter, setup code, and demo child theme code are [GPL-2.0-or-later](LICENSE). See [asset provenance](ASSETS.md) for bundled artwork.
