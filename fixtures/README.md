# Canonical demo store fixtures

These five directories were seeded from the reviewed v0.1.7 draft ZIPs. They are the editable source of truth, not generated output.

- `blueprint.json`: Studio/Playground setup. The bundled paths refer to the final ZIP layout, not to the unpacked theme directory.
- `content/products.wxr` and `content/site-content.wxr`: fictional catalog and four WooCommerce pages. Product edits that change IDs, variants, media, stock, or taxonomy must also update `content/media-map.json` as applicable. Global attributes live in `content/store-setup.json`. Keep demo identities and do not include data from real stores.
- `product-images/`: reviewed demo media. If a filename changes, update the media map and the Blueprint's bundled file steps.
- `theme/` (all but Apparel): editable Purple child theme. The release builder adds the GPL license and creates the nested theme ZIP. Apparel uses the Purple parent directly.
- Shared PHP setup scripts are kept once at the repo root and copied into each ZIP by the builder.

Use the release test checklist before publishing. The local Studio exporter is optional, not required for builds, and its outputs must be reviewed before updating these fixtures.
