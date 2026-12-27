# Synthetic Research

This reference plugin records a synthetic index every minute in its own SQLite database. It places a full page in Physical Markets and an embedded page in Shipping & chokepoints. The latter and Market Pulse also have summary panels. The chart uses the host renderer, controls and active theme. A new sample changes the navigation update revision.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=000000)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)

## Install and develop

In Administration → Plugins, enter `https://github.com/savytskyi/research-plugin-example.git` and `v1.0.0`, review the pinned source, then install and enable it. SSH URLs use the host Git setup and a read-only deploy key or agent. HTTPS works through configured Git credentials. Enter `v1.1.0` to test a compatible upgrade. The Amplitude setting changes future samples. Disable and enable to stop and resume the job. Uninstall retains observations. Reinstall under the same plugin ID to recover them.

For local development, set `SR_PLUGIN_DEV_ROOT` to a parent of your checkout, start the host dev server, and install with the checkout's absolute path and an exact commit SHA. Commit changes before updating. This repository needs Python 3 and a browser. It has no core source dependencies or build dependencies. Run the protocol and migration test with `python3 -m unittest`.

To create another plugin, assign your own reverse-domain ID. Copy the manifest, change the navigation IDs and implement only the messages and frontend contributions you need. See `docs/plugins.md` in the core for the protocol. Distribute one browser ES module and the backend runtime files in the release tree, review the complete tree and publish an immutable tag on your own repository. Keep proprietary logic in the backend. Do not commit credentials, source maps or plugin data.
