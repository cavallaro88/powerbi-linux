# Releases

[Download the 0.1.0-22 beta](https://github.com/cavallaro88/powerbi-linux/releases/tag/v0.1.0-22) for Fedora 44/45, Arch Linux, Omarchy, Debian 13 or Ubuntu 24.04/26.04. The launcher downloads Desktop 2.160.1233.0 and Wine runtime 0.1.8-beta.1 by default. If you use revision 21 or earlier, back up your reports and follow the [clean reinstall instructions](releases/v0.1.0-22.md).

## Launcher releases

| Revision | Version notes | Downloads |
|---|---|---|
| 0.1.0-22 | [Changelog](releases/v0.1.0-22.md) | [Downloads](https://github.com/cavallaro88/powerbi-linux/releases/tag/v0.1.0-22) |
| 0.1.0-21 | [Changelog](releases/v0.1.0-21.md) | [Downloads](https://github.com/cavallaro88/powerbi-linux/releases/tag/v0.1.0-21) |
| 0.1.0-20 | [Changelog](releases/v0.1.0-20.md) | [Downloads](https://github.com/cavallaro88/powerbi-linux/releases/tag/v0.1.0-20) |
| 0.1.0-19 | [Changelog](releases/v0.1.0-19.md) | [Downloads](https://github.com/cavallaro88/powerbi-linux/releases/tag/v0.1.0-19) |
| 0.1.0-18 | [Changelog](releases/v0.1.0-18.md) | [Downloads](https://github.com/cavallaro88/powerbi-linux/releases/tag/v0.1.0-18) |
| 0.1.0-13 | [Changelog](releases/v0.1.0-13.md) | [Downloads](https://github.com/cavallaro88/powerbi-linux/releases/tag/v0.1.0-13) |
| 0.1.0-12 | [Changelog](releases/v0.1.0-12.md) | [Downloads](https://github.com/cavallaro88/powerbi-linux/releases/tag/v0.1.0-12) |
| 0.1.0-11 | [Changelog](releases/v0.1.0-11.md) | Withdrawn alpha |
| 0.1.0-10 | [Changelog](releases/v0.1.0-10.md) | Withdrawn alpha |
| 0.1.0-9 | [Changelog](releases/v0.1.0-9.md) | Withdrawn alpha |
| 0.1.0-8 | [Changelog](releases/v0.1.0-8.md) | Withdrawn alpha |
| 0.1.0-7 | [Changelog](releases/v0.1.0-7.md) | Withdrawn alpha |
| 0.1.0-6 | [Changelog](releases/v0.1.0-6.md) | Withdrawn alpha |
| 0.1.0-5 | [Changelog](releases/v0.1.0-5.md) | Withdrawn alpha |
| 0.1.0-4 | [Changelog](releases/v0.1.0-4.md) | Withdrawn alpha |
| 0.1.0-3 | [Changelog](releases/v0.1.0-3.md) | Withdrawn alpha |
| 0.1.0-2 | [Changelog](releases/v0.1.0-2.md) | Withdrawn alpha |
| 0.1.0-1 | [Changelog](releases/v0.1.0-1.md) | Withdrawn alpha |

## Wine/DXVK runtime

The launcher downloads the matching runtime during installation.

| Version | Version notes | Downloads |
|---|---|---|
| 0.1.8-beta.1 | [Changelog](releases/runtime-v0.1.8-beta.1.md) | [Binary, source and evidence](https://github.com/cavallaro88/powerbi-linux/releases/tag/runtime-v0.1.8-beta.1) |
| 0.1.7-pr-integration.1 | [Changelog](releases/runtime-v0.1.7-pr-integration.1.md) | [Binary, source and evidence](https://github.com/cavallaro88/powerbi-linux/releases/tag/runtime-v0.1.7-pr-integration.1) |
| 0.1.6-beta.1 | [Changelog](releases/runtime-v0.1.6-beta.1.md) | [Binary, source and evidence](https://github.com/cavallaro88/powerbi-linux/releases/tag/runtime-v0.1.6-beta.1) |
| 0.1.5 | [Changelog](releases/runtime-v0.1.5.md) | [Binary, source and evidence](https://github.com/cavallaro88/powerbi-linux/releases/tag/runtime-v0.1.5) |
| 0.1.4 | [Changelog](releases/runtime-v0.1.4.md) | [Source](https://github.com/cavallaro88/powerbi-linux/releases/tag/runtime-v0.1.4) |
| 0.1.3 | [Changelog](releases/runtime-v0.1.3.md) | Withdrawn recipe |
| 0.1.2 | [Changelog](releases/runtime-v0.1.2.md) | Withdrawn recipe |
| 0.1.1 | [Changelog](releases/runtime-v0.1.1.md) | Withdrawn recipe |
| 0.1.0 | [Changelog](releases/runtime-v0.1.0.md) | Withdrawn recipe |

## Source and checksums

Each release lists its downloads and corresponding source. The [release catalogue](../packaging/releases.json) records the source commit and checksums. Notes for unpublished revisions [14](releases/v0.1.0-14.md), [15](releases/v0.1.0-15.md), [16](releases/v0.1.0-16.md) and [17](releases/v0.1.0-17.md) are available in the archive.

## Subsequent releases

Build packages from the merged commit after its checks pass. Stage the release as a draft, attach the packages, corresponding sources and checksums, and verify the uploaded digests. Publish under a new tag before updating the recommended version in the catalogue. For a new runtime binary, follow the [runtime release checklist](development/build.md#release-validation).
