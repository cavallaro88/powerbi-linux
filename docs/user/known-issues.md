# Known issues and support limits

Keep a backup outside the managed installation. For PBIP projects, copy the whole folder, including `.pbi/cache.abf` if present. A Git checkout alone may omit this file and the imported data it contains. [Model cache recovery](../reference/model-cache.md)

| If you use… | What to watch for |
| --- | --- |
| Another Desktop version | Run `pbi-linux versions` to see the versions your launcher accepts. The default downloads automatically. Supply the original Microsoft installer for any other listed version. |
| Microsoft sign-in | Use your system browser. The embedded Windows authentication broker can fail. [Sign-in](sign-in.md) |
| Get Data or OneLake | If the general chooser asks you to sign in when opening a local CSV, use **Home → Get data → Text/CSV**. |
| MySQL | Use **Database** credentials for a MySQL username and password. Explicit Windows credentials can fail with `Invalid handle`. [Connectors](connectors.md) |
| Redshift and generic ODBC | These configurations are experimental. The launcher has a managed installer for MySQL only. [Connector details](connectors.md#redshift-and-odbc) |
| Large reports or refresh cancellation | Refresh from the Desktop toolbar. Check the data and visuals before saving over your original. External refreshes can leave visuals stale, and large models may exhaust memory. |
| Multiple monitors, tiled windows or modal dialogs | If the screen is blank or a dialog stops responding, check `pbi-linux doctor` and your installed runtime. [Troubleshooting](troubleshooting.md) |
| Publishing to Power BI Service | Confirm the report opens in the intended workspace. Your account, workspace permissions and tenant policies apply. [Publishing](publishing.md) |

## Before reporting a problem

Run `pbi-linux doctor` and consult [troubleshooting](troubleshooting.md). Include the Desktop and launcher versions, the exact message and steps that reproduce the problem with a sample report. Remove personal details, credentials and customer data before opening an [issue](https://github.com/cavallaro88/powerbi-linux/issues/new/choose).
