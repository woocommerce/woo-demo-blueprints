# Releasing a Blueprint version

Any maintainer with write access can cut a release. No personal Studio site, account token in the repo, or access to the old generator's working directory is required.

1. Review fixture changes, including images, data, themes and embedded PHP. Start from the approved source commit. Pick a new tag; never overwrite an existing release.
2. From a clean clone, build the files:
   ```sh
   version=v0.1.8
   python3 build_release.py "$version"
   python3 verify_release.py "$version"
   (cd dist && shasum -a 256 -c "SHA256SUMS-$version.txt")
   ```
3. Import the exact ZIPs into five new disposable Studio sites. Confirm the storefront and active theme, expected product and variation counts, variable product choices, stock, featured images, and the Shop, Cart, Checkout and My Account pages. Structural checks and checksum matches do not replace these runtime tests.
4. Tag the reviewed commit and create a draft release:
   ```sh
   git tag -a "$version" -m "Woo demo Blueprints $version"
   git push origin "refs/tags/${version}"
   gh release create "$version" dist/*-"$version".zip "dist/SHA256SUMS-$version.txt" \
     --draft --verify-tag --title "Woo demo Blueprints $version"
   ```
   The GitHub UI works too. Attach the five built ZIPs and checksum manifest, not GitHub's automatically generated source ZIP.
5. Publish after review. Download each ZIP anonymously and verify it against the checksum manifest. Update any Developer Blog redirects to the versioned ZIP download URLs only after the release is public and verified. Keep the previous release for rollback.
