<!-- NOTE: The following sections need manual completion: Metrics -->
# Network Palo Alto Firewall

The `nep-network-paloalto-firewall` adds to NetEye the monitoring of Palo Alto
firewalls, using the Centreon plugins
`Network::Firewalls::Paloalto::Standard::Snmp` and
`Network::Firewalls::Paloalto::Standard::Ssh`. It delivers Commands, Service
Templates and two Service Sets: one that checks CPU, memory, sessions,
interfaces, hardware, cluster status, signatures and GlobalProtect tunnels via
SNMP, and one that checks environment, HA, interfaces, IPsec tunnels, licenses
and system health via SSH. It also registers `paloalto` as a hardware vendor.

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
| nep-network-base | 0.6.0+ |
| nep-centreon-plugins-base | 0.2.5+ |

### Required NetEye Modules

| NetEye Module |
| --- |
| Core |

### External dependencies

The Centreon plugin packages
`centreon-plugin-Network-Firewalls-Paloalto-Standard-Snmp` and
`centreon-plugin-Network-Firewalls-Paloalto-Standard-Ssh` are installed
automatically by the pre-install script from the `centreon-*-stable*`
repositories, so the NetEye nodes (and the satellites) must be able to reach
them.

## Installation

### Before Installation

There is no need to perform any action before installing this NEP

### NEP Installation

To setup Package `nep-network-paloalto-firewall`, just use the Setup Utility:

```bash
nep-setup install nep-network-paloalto-firewall
```

After the installation is complete, you can use objects and configure the NEP.

The pre-install scripts perform the following actions:

| Script | Action |
| --- | --- |
| `setup_scripts/pre/add_vendor_to_list.sh` | Adds the vendor `paloalto` (display name `Palo Alto`) to `/neteye/shared/icingaweb2/data/modules/fileshipper/nx-file-data/nx-vendor-list.csv`, if not already present. On a cluster it runs only on the node that currently mounts the `icingaweb2` DRBD resource. |
| `setup_scripts/pre/install_plugin_centreon.sh` | Installs the Centreon plugin packages for Palo Alto (SNMP and SSH) with `dnf` on single nodes, cluster nodes and satellites. |

### Finalizing Installation

There is no need to perform any action to complete the installation of this NEP

## Packet Contents

The package contains the Director objects needed to monitor Palo Alto
firewalls through SNMP and SSH, and the setup scripts that register the vendor
and install the Centreon plugins.

### Director/Icinga Objects

The Package contains the following Director Objects.

| Object Type | Object Name | Editable | Containing File |
| --- | --- | --- | --- |
| Director Data List | [NX] Centreon PaloAlto Mode List | No | baskets/import/nep-network-paloalto-firewall-01-datalist.json |
| Director Host Template | nx-ht-network-firewall-ssh | No | baskets/import/nep-network-paloalto-firewall-03-host.json |
| Director Command Template | nx-ct-centreon-paloalto | No | baskets/import/nep-network-paloalto-firewall-02-command.json |
| Director Command Template | nx-ct-centreon-paloalto-ssh | No | baskets/import/nep-network-paloalto-firewall-02-command.json |
| Director Command | nx-c-centreon-paloalto-cluster-status | No | baskets/import/nep-network-paloalto-firewall-02-command.json |
| Director Command | nx-c-centreon-paloalto-cpu | No | baskets/import/nep-network-paloalto-firewall-02-command.json |
| Director Command | nx-c-centreon-paloalto-gp-usage | No | baskets/import/nep-network-paloalto-firewall-02-command.json |
| Director Command | nx-c-centreon-paloalto-hardware | No | baskets/import/nep-network-paloalto-firewall-02-command.json |
| Director Command | nx-c-centreon-paloalto-interfaces | No | baskets/import/nep-network-paloalto-firewall-02-command.json |
| Director Command | nx-c-centreon-paloalto-memory | No | baskets/import/nep-network-paloalto-firewall-02-command.json |
| Director Command | nx-c-centreon-paloalto-sessions | No | baskets/import/nep-network-paloalto-firewall-02-command.json |
| Director Command | nx-c-centreon-paloalto-signatures | No | baskets/import/nep-network-paloalto-firewall-02-command.json |
| Director Command | nx-c-centreon-paloalto-ssh | No | baskets/import/nep-network-paloalto-firewall-02-command.json |
| Director Service Template | nx-st-agentless-snmp-centreon-paloalto | No | baskets/import/nep-network-paloalto-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-paloalto-cluster-status | No | baskets/import/nep-network-paloalto-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-paloalto-cpu | No | baskets/import/nep-network-paloalto-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-paloalto-gp-usage | No | baskets/import/nep-network-paloalto-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-paloalto-hardware | No | baskets/import/nep-network-paloalto-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-paloalto-interfaces | No | baskets/import/nep-network-paloalto-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-paloalto-memory | No | baskets/import/nep-network-paloalto-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-paloalto-sessions | No | baskets/import/nep-network-paloalto-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-paloalto-signatures | No | baskets/import/nep-network-paloalto-firewall-04-service.json |
| Director Service Template | nx-st-agentless-ssh-centreon-paloalto | No | baskets/import/nep-network-paloalto-firewall-04-service.json |
| Director Service Set | nx-ss-network-firewall-paloalto | No | baskets/import/nep-network-paloalto-firewall-05-serviceset.json |
| Director Service Set | nx-ss-paloalto-firewall-by-ssh | No | baskets/import/nep-network-paloalto-firewall-05-serviceset.json |

The Service Templates come with 52 Director Data Fields: 24 in the category
`[NX] Centreon plugin PaloAlto` (SNMP thresholds and filters) and 28 in the
category `[NX] Centreon plugin PaloAlto SSH` (SSH connection and mode
settings). They are described in [Custom variables](#custom-variables).

#### Host Templates

- `nx-ht-network-firewall-ssh` imports `nx-ht-network-firewall` and
  `nx-ht-ssh`. It is the host template that triggers the SSH Service Set.

The SNMP Service Set is assigned to hosts that import the host template
`nx-ht-network-firewall-snmp`, provided by `nep-network-base`.

#### Service Templates

The base Service Template `nx-st-agentless-snmp-centreon-paloalto` imports
`nx-st-agentless-snmp-centreon`, provided by `nep-centreon-plugins-base`. All
the SNMP check Service Templates import the base template, and the `memory`
one also imports `nx-st-active-centreon-plugin-retention`.

The Service Template `nx-st-agentless-ssh-centreon-paloalto` imports
`nx-st-agentless-ssh-centreon`, provided by `nep-centreon-plugins-base`, and
defaults to the `libssh` backend with placeholder credentials
(`nx_ssh_user` = `MY_USERNAME`, `nx_ssh_password` = `MY_PASSWORD`) that must be
overridden.

| Service Template | Command |
| --- | --- |
| `nx-st-agentless-snmp-centreon-paloalto-cluster-status` | `nx-c-centreon-paloalto-cluster-status` |
| `nx-st-agentless-snmp-centreon-paloalto-cpu` | `nx-c-centreon-paloalto-cpu` |
| `nx-st-agentless-snmp-centreon-paloalto-gp-usage` | `nx-c-centreon-paloalto-gp-usage` |
| `nx-st-agentless-snmp-centreon-paloalto-hardware` | `nx-c-centreon-paloalto-hardware` |
| `nx-st-agentless-snmp-centreon-paloalto-interfaces` | `nx-c-centreon-paloalto-interfaces` |
| `nx-st-agentless-snmp-centreon-paloalto-memory` | `nx-c-centreon-paloalto-memory` |
| `nx-st-agentless-snmp-centreon-paloalto-sessions` | `nx-c-centreon-paloalto-sessions` |
| `nx-st-agentless-snmp-centreon-paloalto-signatures` | `nx-c-centreon-paloalto-signatures` |
| `nx-st-agentless-ssh-centreon-paloalto` | `nx-c-centreon-paloalto-ssh` |

#### Services Sets

Each Service Set is assigned automatically to every host that matches all of
the conditions listed for it.

`nx-ss-network-firewall-paloalto` (SNMP):

- `nx_enable_nep_ss` is `true`
- `nx-ss-network-firewall-paloalto` is not listed in the variable
  `nx_nep_ss_to_exclude`
- the host imports the host template `nx-ht-network-firewall-snmp`
- `nx_hardware_vendor` is `paloalto`

`nx-ss-paloalto-firewall-by-ssh` (SSH):

- `nx_enable_nep_ss` is `true`
- `nx-ss-paloalto-firewall-by-ssh` is not listed in the variable
  `nx_nep_ss_to_exclude`
- the host imports the host template `nx-ht-network-firewall-ssh`
- `nx_hardware_vendor` is `paloalto`

The Service Sets contain the following services:

- `nx-ss-network-firewall-paloalto`
  - `CPU` (`nx-st-agentless-snmp-centreon-paloalto-cpu`)
  - `Cluster Status`
    (`nx-st-agentless-snmp-centreon-paloalto-cluster-status`)
  - `Global Protect Tunnels`
    (`nx-st-agentless-snmp-centreon-paloalto-gp-usage`)
  - `Hardware` (`nx-st-agentless-snmp-centreon-paloalto-hardware`)
  - `Interfaces` (`nx-st-agentless-snmp-centreon-paloalto-interfaces`)
  - `Memory` (`nx-st-agentless-snmp-centreon-paloalto-memory`)
  - `Sessions` (`nx-st-agentless-snmp-centreon-paloalto-sessions`)
  - `Signatures` (`nx-st-agentless-snmp-centreon-paloalto-signatures`)
- `nx-ss-paloalto-firewall-by-ssh`, all based on
  `nx-st-agentless-ssh-centreon-paloalto`
  - `Environment Health` (mode `environment`, disabled by default)
  - `Ha Health` (mode `ha`, disabled by default)
  - `Interfaces Health` (mode `interfaces`)
  - `Ipsec Tunnels Health` (mode `ipsec`)
  - `Licenses Status` (mode `licenses`)
  - `System Health` (mode `system`)

#### Commands

The SNMP Commands import the Command Template `nx-ct-centreon-paloalto`, which
imports `nx-ct-centreon-plugin-snmp` and runs
`/usr/lib/centreon/plugins/centreon_paloalto.pl`. The commands `interfaces` and
`memory` also import `nx-ct-centreon-plugin-retention`.

| Icinga Command | Plugin mode | Main arguments |
| --- | --- | --- |
| `nx-c-centreon-paloalto-cluster-status` | `cluster-status` | `--threshold-overload` |
| `nx-c-centreon-paloalto-cpu` | `cpu` | `--warning-dataplane`, `--critical-dataplane`, `--warning-managementplane`, `--critical-managementplane` |
| `nx-c-centreon-paloalto-gp-usage` | `gp-usage` | `--warning-tunnels-usage`, `--critical-tunnels-usage` |
| `nx-c-centreon-paloalto-hardware` | `hardware` | `--component`, `--filter` |
| `nx-c-centreon-paloalto-interfaces` | `interfaces` | `--interface`, `--name`, `--filter-status`, `--oid-display`, `--oid-filter`, `--add-status`, `--add-traffic` |
| `nx-c-centreon-paloalto-memory` | `memory` | `--warning-usage`, `--critical-usage` |
| `nx-c-centreon-paloalto-sessions` | `sessions` | `--warning-active`, `--critical-active` |
| `nx-c-centreon-paloalto-signatures` | `signatures` | `--warning-av-update`, `--critical-av-update`, `--warning-threat-update`, `--critical-threat-update`, `--warning-wildfire-update`, `--critical-wildfire-update` |

The SSH Command `nx-c-centreon-paloalto-ssh` imports the Command Template
`nx-ct-centreon-paloalto-ssh`, which imports `nx-ct-centreon-plugin-ssh` and
runs `/usr/lib/centreon/plugins/centreon_paloalto_ssh.pl`. It also imports
`nx-ct-centreon-plugin-retention`. The plugin mode is selected through the
variable `paloalto_ssh_mode_list`, whose values come from the Data List
`[NX] Centreon PaloAlto Mode List` (`environment`, `ha`, `interfaces`, `ipsec`,
`licenses`, `system`).

| Icinga Command | Plugin mode | Main arguments |
| --- | --- | --- |
| `nx-c-centreon-paloalto-ssh` | `--mode` from `paloalto_ssh_mode_list` | `--filter-name`, `--filter-feature`, `--filter-counters`, `--timezone`, `--component`, `--filter`, `--absent-problem`, `--no-component`, `--threshold-overload`, `--warning`, `--critical`, `--unknown-status`, `--warning-status`, `--critical-status`, `--unknown-sync-status`, `--warning-sync-status`, `--critical-sync-status`, `--unknown-member-status`, `--warning-member-status`, `--critical-member-status`, `--unknown-link-status`, `--warning-link-status`, `--critical-link-status` |

#### Custom variables

The following Data Fields can be set on the services to override thresholds and
filters.

| Service Template | Custom variables |
| --- | --- |
| cluster-status | `nx_centreon_paloalto_cluster_threshold_overload` |
| cpu | `nx_centreon_paloalto_cpu_data_warning`, `nx_centreon_paloalto_cpu_data_critical`, `nx_centreon_paloalto_cpu_mgmt_warning`, `nx_centreon_paloalto_cpu_mgmt_critical` |
| gp-usage | `nx_centreon_paloalto_gp_usage_warning`, `nx_centreon_paloalto_gp_usage_critical` |
| hardware | `nx_centreon_paloalto_hardware_component`, `nx_centreon_paloalto_hardware_filter` |
| interfaces | `nx_centreon_paloalto_interfaces_interface`, `nx_centreon_paloalto_interfaces_name`, `nx_centreon_paloalto_filter_status`, `nx_centreon_paloalto_interfaces_oid_display`, `nx_centreon_paloalto_interfaces_oid_filter` |
| memory | `nx_centreon_paloalto_memory_warning_usage`, `nx_centreon_paloalto_memory_critical_usage` |
| sessions | `nx_centreon_paloalto_sessions_active_warning`, `nx_centreon_paloalto_sessions_active_critical` |
| signatures | `nx_centreon_paloalto_signatures_warning_av_update`, `nx_centreon_paloalto_signatures_critical_av_update`, `nx_centreon_paloalto_signatures_warning_threat_update`, `nx_centreon_paloalto_signatures_critical_threat_update`, `nx_centreon_paloalto_signatures_warning_wildfire_update`, `nx_centreon_paloalto_signatures_critical_wildfire_update` |
| ssh (connection) | `nx_ssh_backend`, `nx_ssh_user`, `nx_ssh_password`, `nx_ssh_priv_key`, `nx_ssh_port` |
| ssh (mode) | `paloalto_ssh_mode_list`, `paloalto_ssh_ipsec_tunnels_filter_name`, `paloalto_ssh_ipsec_tunnels_warning_status`, `paloalto_ssh_ipsec_tunnels_critical_status`, `paloalto_ssh_unknown_status`, `paloalto_ssh_licenses_filter_feature`, `paloalto_ssh_system_filter_counters`, `paloalto_ssh_system_timezone`, `paloalto_ssh_environment_component`, `paloalto_ssh_environment_filter`, `paloalto_ssh_environment_absent_problem`, `paloalto_ssh_environment_no_component`, `paloalto_ssh_environment_threshold_overload`, `paloalto_ssh_environment_warning`, `paloalto_ssh_environment_critical`, `paloalto_ssh_ha_{unknown,warning,critical}_{sync,member,link}_status` |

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
generated by the Centreon plugin modes `cluster-status`, `cpu`, `gp-usage`,
`hardware`, `interfaces`, `memory`, `sessions` and `signatures` (SNMP), and
`environment`, `ha`, `interfaces`, `ipsec`, `licenses` and `system` (SSH).

## Usage

### Monitoring via SNMP

1. Create the host in Director importing the host template
   `nx-ht-network-firewall-snmp` and configure its SNMP credentials.
2. Set the custom variable `nx_hardware_vendor` to `paloalto`. The value is
   available in the vendor list after the installation of this NEP.
3. Make sure that `nx_enable_nep_ss` is `true` on the host.
4. Deploy the configuration.

The services of the Service Set `nx-ss-network-firewall-paloalto` are then
created automatically.

To skip the Service Set on a specific host, add
`nx-ss-network-firewall-paloalto` to the variable `nx_nep_ss_to_exclude` of
that host.

### Monitoring via SSH

1. Create the host in Director importing the host template
   `nx-ht-network-firewall-ssh`, provided by this NEP.
2. Set the custom variable `nx_hardware_vendor` to `paloalto` and make sure
   that `nx_enable_nep_ss` is `true` on the host.
3. Set `nx_ssh_user` and `nx_ssh_password` (or `nx_ssh_priv_key`) on the host,
   replacing the placeholder values `MY_USERNAME` and `MY_PASSWORD` of the
   Service Template.
4. Deploy the configuration.

The services of the Service Set `nx-ss-paloalto-firewall-by-ssh` are then
created automatically. The services `Environment Health` and `Ha Health` are
disabled by default and must be enabled explicitly where needed.
