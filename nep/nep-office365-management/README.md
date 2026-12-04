# Office 365 Management

The `nep-office365-management` adds to NetEye the monitoring of the status and
of the subscriptions of the Office 365 tenants of your customers, using the
Centreon plugin for the Office 365 Management API.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Packet Contents](#packet-contents)
4. [Usage](#usage)

## Prerequisites

This package can be installed on systems running the software described below.
Systems with equivalent components are also suitable for installation.

| Software Version | Version |
| --- | ----------- |
| NetEye | 4.50+ |
| nep-common | 1.1.0+ |
| nep-centreon-plugins-base | 0.2.5+ |

### Required NetEye Modules

| NetEye Module |
| --- |
| Core |

### External dependencies

- The Centreon plugin package
  `centreon-plugin-Cloud-Microsoft-Office365-Management-Api`, installed
  automatically by the pre-install script from the `centreon-*-stable*`
  repositories.
- An Azure application registered in each customer tenant, with its tenant ID,
  client ID and client secret.

## Installation

### Before Installation

There is no need to perform any action before installing this NEP

### NEP Installation

To setup Package `nep-office365-management`, just use the Setup Utility:

```bash
nep-setup install nep-office365-management
```

After the installation is complete, you can use objects and configure the NEP.

The pre-install script `setup_scripts/pre/00_install_plugin_centreon.sh`
installs the Centreon plugin package with `dnf` on single nodes, cluster nodes
and satellites.

### Finalizing Installation

There is no need to perform any action to complete the installation of this NEP

## Packet Contents

The package contains the Director objects needed to monitor the status and the
subscriptions of an Office 365 tenant, and the setup script that installs the
Centreon plugin.

### Director/Icinga Objects

The Package contains the following Director Objects.

| Object Type | Object Name | Editable | Containing File |
| --- | --- | --- | --- |
| Director Command Template | nx-ct-centreon-plugin-office365 | No | baskets/import/nep-office365-management-02-command.json |
| Director Command | nx-c-centreon-office365-service-status | No | baskets/import/nep-office365-management-02-command.json |
| Director Command | nx-c-centreon-office365-subscriptions | No | baskets/import/nep-office365-management-02-command.json |
| Director Host Template | nx-ht-office365-tenant | No | baskets/import/nep-office365-management-03-host.json |
| Director Service Template | nx-st-agentless-centreon-office365-tenant | No | baskets/import/nep-office365-management-04-service.json |
| Director Service Template | nx-st-agentless-centreon-office365-tenant-status | No | baskets/import/nep-office365-management-04-service.json |
| Director Service Template | nx-st-agentless-centreon-office365-tenant-subscriptions | No | baskets/import/nep-office365-management-04-service.json |
| Director Service Set | nx-ss-office365-tenant | No | baskets/import/nep-office365-management-05-serviceset.json |

The package defines 13 Director Data Fields (category
`[NX] Centreon plugin Office365 Management API`), described in
[Custom variables](#custom-variables). The three connection fields are defined
in both the host and the service baskets.

#### Host Templates

- `nx-ht-office365-tenant` — virtual host that represents a customer tenant.
  It imports `nx-ht-virtual` and requires the variables `tenantID`, `clientID`
  and `clientSecret` (see [Custom variables](#custom-variables)).

#### Service Templates

The base Service Template `nx-st-agentless-centreon-office365-tenant` imports
`nx-st-agentless`, provided by `nep-common`, and carries the connection
variables. The two check templates import it.

| Service Template | Command |
| --- | --- |
| `nx-st-agentless-centreon-office365-tenant-status` | `nx-c-centreon-office365-service-status` |
| `nx-st-agentless-centreon-office365-tenant-subscriptions` | `nx-c-centreon-office365-subscriptions` |

#### Services Sets

- `nx-ss-office365-tenant` — monitors the status and the subscriptions of an
  Office 365 tenant
  - `Office365 Tenant Status`
    (`nx-st-agentless-centreon-office365-tenant-status`)
  - `Office365 Tenant Subscriptions`
    (`nx-st-agentless-centreon-office365-tenant-subscriptions`)

The Service Set is assigned automatically to every host that matches all of the
following conditions:

- `nx_enable_nep_ss` is `true`
- `nx-ss-office365-tenant` is not listed in the variable
  `nx_nep_ss_to_exclude`
- the host imports the host template `nx-ht-office365-tenant`

#### Commands

All Commands import the Command Template `nx-ct-centreon-plugin-office365`,
which imports `nx-ct-centreon-plugin-base` and runs
`/usr/lib/centreon/plugins/centreon_office365_management_api.pl`.

| Icinga Command | Plugin mode | Main arguments |
| --- | --- | --- |
| `nx-c-centreon-office365-service-status` | `service-status` | `--warning-status`, `--critical-status`, `--exclude-resolved`, `--include-service-name`, `--exclude-service-name`, `--include-classification`, `--exclude-classification` |
| `nx-c-centreon-office365-subscriptions` | `subscriptions` | `--warning-status`, `--critical-status`, `--filter-sku-part-number` |

The Command Template always passes `--tenant`, `--client-id` and
`--client-secret`.

#### Custom variables

The following Data Fields can be set on the host or on the services.

| Variable | Used by | Description |
| --- | --- | --- |
| `nx_centreon_office365_tenantID` | all | Tenant ID of the customer |
| `nx_centreon_office365_clientID` | all | Client ID of the Azure application |
| `nx_centreon_office365_clientSecret` | all | Client secret of the Azure application |
| `nx_centreon_office365_status_WarningStatus` | status | Condition for the WARNING state |
| `nx_centreon_office365_status_CriticalStatus` | status | Condition for the CRITICAL state |
| `nx_centreon_office365_status_ExcludeResolved` | status | Exclude resolved issues |
| `nx_centreon_office365_status_IncludeServiceName` | status | Include services by name (regexp) |
| `nx_centreon_office365_status_ExcludeServiceName` | status | Exclude services by name (regexp) |
| `nx_centreon_office365_status_IncludeClassification` | status | Include by classification (regexp) |
| `nx_centreon_office365_status_ExcludeClassification` | status | Exclude by classification (regexp) |
| `nx_centreon_office365_subscriptions_WarningStatus` | subscriptions | Condition for the WARNING state |
| `nx_centreon_office365_subscriptions_CriticalStatus` | subscriptions | Condition for the CRITICAL state |
| `nx_centreon_office365_subscriptions_filter_sku` | subscriptions | Filter on the SKU part number (regexp) |

#### Notifications

This NEP doesn't provide any Notification definition

### Automation

This NEP doesn't provide any Automation

### Tornado Rules

This NEP doesn't provide any Tornado rules

### Dashboard ITOA

This NEP doesn't provide any ITOA Dashboards

### Metrics

This NEP doesn't define any metrics itself. The Performance Data are the ones
generated by the plugin modes `service-status` and `subscriptions`.

## Usage

To monitor an Office 365 tenant:

1. Create a host in Director importing the host template
   `nx-ht-office365-tenant`.
2. Fill in the required variables `nx_centreon_office365_tenantID`,
   `nx_centreon_office365_clientID` and `nx_centreon_office365_clientSecret`
   with the data of the Azure application of the tenant.
3. Make sure that `nx_enable_nep_ss` is `true` on the host.
4. Deploy the configuration.

The services `Office365 Tenant Status` and `Office365 Tenant Subscriptions` are
then created automatically from the Service Set `nx-ss-office365-tenant`.

To skip the Service Set on a specific host, add `nx-ss-office365-tenant` to the
variable `nx_nep_ss_to_exclude` of that host.
