# WorkChord Enterprise

This directory is reserved for enterprise modules distributed under [separate commercial terms](LICENSE). It currently contains this README and the license notice.

Enterprise modules can build on the [MIT-licensed WorkChord core](../LICENSE). Keep their source, assets, dependencies, migrations, and packaging under `ee/`. Put shared interfaces in the core so the core can build and run with `ee/` absent. Enterprise builds use a separate build context. The standard WorkChord Docker builds exclude `ee/`.
