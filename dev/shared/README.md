<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Nexus shared

What [Nexus Release Tool](../nrt) and [Nexus Dashboard](../dash) share beside core. It is a package and no app: their run
scripts put `dev/shared` on the path after `core`.

Core is in every app of the suite, so a change to core asks for a release of each app. What only the development apps need
goes in `nexus_shared` instead, which no release holds.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE).
