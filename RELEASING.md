# Releasing a Blueprint version

1. Obtain approval for public redistribution of the source and the assets, and finish the privacy review. Use a new version when bundle bytes change; do not replace a published version.
2. Build the five bundles and verify the exact files. Use a new disposable site for each import. Check the active theme, storefront, product and variation counts, stock, images, and cleanup. Validate a ZIP import, not just its unpacked JSON.
3. Set `version=v0.1.7` (or your chosen version). From the intended source commit run:
   ```sh
   python3 verify_release.py "$version" > "dist/SHA256SUMS-$version.txt" &&
   git tag -a "$version" -m "Woo demo Blueprints $version"
   ```
4. Push the reviewed source and the individual tag to the approved repository. Create a **draft** GitHub Release for that tag, with the five `dist/*-$version.zip` files and `dist/SHA256SUMS-$version.txt`. Keep the ZIPs out of Git. Do not use the auto-generated source ZIP as a Blueprint package.
5. Publish the release after review, then fetch each asset signed out and compare its SHA-256. Smoke-test the public download path before adding or switching Developer Blog redirects.
6. Have the Developer Blog temporarily redirect `/blueprints/<store>.zip` to the exact release asset for that store. Keep the previous release intact so the redirect can be rolled back. No redirect is configured by this repo.
