<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-17b6a7)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

# Nexus shared

What [Nexus Release Tool](../nrt), [Nexus Dashboard](../dash), [Nexus Text Check](../textcheck), [Nexus
Website](../website), [Nexus Improvements](../improvements) and [Nexus Dependencies](../deps) share beside core. It is
a package and no app: their run scripts put `dev/shared` on the path after `core`.

Core is in every app of the suite, so a change to core asks for a release of each app. What only the development apps
need goes in `nexus_shared` instead, which no release holds.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE).
