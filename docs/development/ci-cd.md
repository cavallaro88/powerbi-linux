# Checks and package builds

[Product checks](../../.github/workflows/checks.yml) runs on pushes, pull requests, scheduled runs and manual requests. To run the source checks locally, use `python3 tools/check-product.py`.

After checks pass for a push to this repository’s `main` branch, [Packages after merge](../../.github/workflows/packages.yml) checks out that exact commit and builds the following packages.

| Target | Build |
| --- | --- |
| Fedora 44 and 45 | Binary RPM and source RPM for each release |
| Arch Linux and Omarchy | x86_64 pacman package |
| Ubuntu 24.04, Ubuntu 26.04, Debian 13 | Experimental amd64 DEB |

Each job installs and removes its package in a disposable container. Actions retains the artifacts and checksums for 14 days. The DEB jobs also export the matching source tree.

Review changes on a branch before merge. The packaging workflow has read-only permissions. To publish a release, use the artifacts from a successful main build and follow the [release steps](../releases.md#subsequent-releases). See [Build](build.md) to reproduce a package locally.
