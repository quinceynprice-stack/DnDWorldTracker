# DnDWorldTracker — Luminar v0.7.0

A persistent, offline-capable strategic D&D world simulator for Dungeon Masters. This version keeps the optional military layer and adds the v0.6 update: distinct warcamp vs staging-post icons, a deeper demo warcamp layout, and a 5eTools-style repository connector for the reference library. All numerical demo values are provisional, not campaign canon.

**v0.7 refinement:** [Operating guide](docs/v0.7-Guide.md) · [Validation and decision register](docs/v0.7-Validation.md). The new compendium cache is separate from world backups. Export both before clearing browser storage.

## Use the application now

Open `Luminar.html` in Chrome/Edge. The new military demo loads on first use. Choose **Military operations** to edit the military systems. In **References**, you can now connect a GitHub repo or GitHub Pages URL which exposes the standard 5eTools `data/` structure and import creature, spell or item reference files into the local catalogue. **New balanced demo** uses the strategic fixture without the new military layer; **Original demo** uses the legacy economy. Both include the expanded synthetic map. Each reset replaces the current workspace after confirmation. Export previous saves before updating. Imported v0.4 worlds are unchanged until you explicitly enable the military layer (and configure its policies). The save schema remains 1 with optional new fields; do not import a v0.5 save into older code and continue it there.

Read [the v0.6.1 validation notes](docs/v0.6.1-Validation.md), [the v0.6 guide](docs/v0.6-Guide.md), [the illustrated v0.6 report](docs/v0.6-Report.html), and [the earlier military decisions/canon register](docs/v0.5-Canon-Register.md). The reference catalogue can still import local JSON, and now also supports a live 5eTools-style repo / Pages connector. No copyrighted stat blocks are bundled into this package.

## Publish to GitHub Pages

For an existing development branch, switch to it before copying these files. Push the release branch, open a pull request, and merge only after testing. The workflow tests release branches but deploys only main. The built distribution is static. No backend, paid hosting or secrets required. Public repository and Pages contents can be inspected by anyone; campaign saves and private lore are deliberately excluded. The original skeleton and map are available in a separate private-import package. Do not commit saves, private maps or third-party compendium data.

1. Create your public repository on GitHub if not already done. In repository **Settings → Pages**, select **GitHub Actions** as the source.
2. Extract this ZIP. Open PowerShell in the extracted `DnDWorldTracker` folder (the folder containing `.github`, `src`, `data` and `README.md`). Git must be installed. If you have not configured Git author identity, do so before committing.
3. For an empty repository only:

```powershell
git init -b main
git add .
git commit -m "Luminar v0.5 military foundation and Pages deployment"
git remote add origin https://github.com/quinceynprice-stack/DnDWorldTracker.git
git push -u origin main
```

If GitHub already contains commits, clone it first and copy the release source into that clone instead; do not force-push. Authentication is handled by Git Credential Manager / GitHub. If a deployment fails because Pages was not enabled, enable it and rerun the workflow from Actions.

4. Check **Actions → Test and deploy Pages**. On a successful main-branch run, the expected URL is `https://quinceynprice-stack.github.io/DnDWorldTracker/`. This package has not been pushed to GitHub and that URL has not been verified. The workflow tests the engine, builds the site, tests the hosted browser path, then publishes `dist/` only. `develop`, `Release/**` and `release/**` run tests but do not deploy. GitHub public visibility does not grant write access to strangers.
5. Export the existing workspace in the previous local app; import it into the new site. Browser storage is tied to origin. IndexedDB is the preferred local store; localStorage is read for migration/fallback when IndexedDB is unavailable. Use **Export save** as a backup. Data is not synced between devices or browser profiles. Avoid editing the same workspace in two tabs simultaneously (last completed save wins).
6. In Edge/Chrome use the browser's install-app option when available. After the site has successfully cached, it should work offline. Close other application tabs before reopening for an updated service worker. Offline/PWA and persistence are included but not verified on a real hosted origin in the build environment; the CI browser test explicitly checks them before deployment.

## Build and test locally

Python 3 and Node.js 22 are sufficient to build and run the pure engine tests. The browser test additionally needs Playwright and Chromium.

```powershell
node --test tests/*.test.js
python build.py
python -m http.server 8000 --directory dist
```

Open `http://localhost:8000/`. For browser tests:

```powershell
python -m pip install playwright
python -m playwright install chromium
python tests/v05_ui.py
python tests/v07_ui.py
```

The `REQUIRE_HOSTED=1` environment variable makes hosted origin tests mandatory (CI). Without it, a managed browser that refuses localhost can test the standalone HTML in an isolated document; the offline and persistent reload checks are explicitly skipped in that case.

## Repository structure

- `src/engine.js`: existing deterministic simulation and world validation; delegates optional military logic to `military.js`.
- `src/military.js`: force factors, composition, objective scoring, finite recruitment, reinforcement transfer.
- `src/military-ui.js`: structured forms using the existing DM edit/preview/checkpoint workflow.
- `src/reference-provider.js`: local reference normalisation boundary; future external data provider.
- `src/storage.js`: IndexedDB adapter, queued writes and legacy fallback.
- `src/ui.js`, `src/usability.js`, `src/index.html`: existing user interface and template.
- `data/`: synthetic fixtures and empty generic configuration skeleton.
- `assets/`: install manifest, service worker, local icons.
- `tests/`: engine regression tests and browser workflows.
- `docs/`: illustrated report, proposed canon register, test logs.
- `build.py`: bundles local assets and sources into standalone HTML and `dist/`.
- `.github/workflows/pages.yml`: test/build/deploy pipeline.

The original Luminar setting is not replaced: use **Import save** with your original campaign skeleton or workspace, then **Replace background** for your working map. The public application's `Campaign skeleton` is generic; no real starting values have been filled in.

## Source references

D&D creature and item names refer to the 2024-compatible [System Reference Document 5.2.1](https://www.dndbeyond.com/srd), Wizards of the Coast LLC, available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The power, training, equipment and manoeuvre coefficients are original development assumptions; they are not SRD mechanics. GitHub deployment follows [GitHub Pages documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site). No open-source licence has been granted to the simulator itself.
