# Database connectors

Power BI Desktop uses Windows drivers inside its managed installation. Installing a database client with DNF, pacman or APT does not register that driver in Desktop.

## MySQL

The launcher can install Oracle Connector/NET **8.0.33** for the active Desktop. Read the [upstream package and license information](../../connectors/mysql.lock.json), then close Desktop.

```bash
pbi-linux connector status mysql
pbi-linux connector install mysql --accept-license
pbi-linux doctor
```

Reopen Desktop and select **Get data → MySQL database**. Choose **Database** credentials for a MySQL username and password. A runtime update or repair keeps the managed provider. Install it again after a clean reinstall.

## Windows credential override: `Invalid handle`

Explicit Windows credentials can cause `WindowsIdentity.Impersonate` to fail under Wine. For MySQL credentials, open **Data source settings**, select the affected source and choose **Edit Permissions → Credentials → Edit → Database**. If the source already uses **Database**, check the server address, network, TLS settings and database permissions before changing saved credentials.

## Redshift and ODBC

The launcher does not offer a Redshift installer. Built-in Amazon Redshift and generic ODBC connections use different drivers and configuration. Windows vendor installers, DSNs, authentication modes and TLS behavior vary. Check the [Redshift guide](../reference/redshift.md) and [Windows driver notes](../reference/vendor-installers.md) for the applicable configuration.

When reporting an issue, include the connector, credential mode, failing operation and error message. Remove passwords, tokens, connection strings and customer data. [Connector reference](../reference/connector-support.md)
