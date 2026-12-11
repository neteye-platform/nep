# Network Checkpoint Firewall

The `nep-network-checkpoint-firewall` adds to NetEye the monitoring of Check
Point firewalls via SNMP, using the Centreon plugin
`Network::Firewalls::Checkpoint::Snmp` provided by
`nep-centreon-plugins-base`. It delivers Commands, Service Templates and two
Service Sets that check CPU, disk, memory, uptime, connections and hardware
health, and it registers `checkpoint` as a hardware vendor.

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

The Centreon plugin package `centreon-plugin-Network-Firewalls-Checkpoint-Snmp`
is installed automatically by the pre-install script from the
`centreon-*-stable*` repositories, so the NetEye nodes (and the satellites)
must be able to reach them.

## Installation

### Before Installation

There is no need to perform any action before installing this NEP

### NEP Installation

To setup Package `nep-network-checkpoint-firewall`, just use the Setup Utility:

```bash
nep-setup install nep-network-checkpoint-firewall
```

After the installation is complete, you can use objects and configure the NEP.

The pre-install scripts perform the following actions:

| Script | Action |
| --- | --- |
| `setup_scripts/pre/add_vendor_to_list.sh` | Adds the vendor `checkpoint` (display name `CheckPoint`) to `/neteye/shared/icingaweb2/data/modules/fileshipper/nx-file-data/nx-vendor-list.csv`, if not already present. On a cluster it runs only on the node that currently mounts the `icingaweb2` DRBD resource. |
| `setup_scripts/pre/install_plugin_centreon.sh` | Installs `centreon-plugin-Network-Firewalls-Checkpoint-Snmp` with `dnf` on single nodes, cluster nodes and satellites. |

### Finalizing Installation

There is no need to perform any action to complete the installation of this NEP

## Packet Contents

The package contains the Director objects needed to monitor Check Point
firewalls through SNMP, and the setup scripts that register the vendor and
install the Centreon plugin.

### Director/Icinga Objects

The Package contains the following Director Objects.

| Object Type | Object Name | Editable | Containing File |
| --- | --- | --- | --- |
| Director Command Template | nx-ct-centreon-checkpoint | No | baskets/import/nep-network-checkpoint-firewall-02-command.json |
| Director Command | nx-c-centreon-checkpoint-connections | No | baskets/import/nep-network-checkpoint-firewall-02-command.json |
| Director Command | nx-c-centreon-checkpoint-cpu | No | baskets/import/nep-network-checkpoint-firewall-02-command.json |
| Director Command | nx-c-centreon-checkpoint-disk | No | baskets/import/nep-network-checkpoint-firewall-02-command.json |
| Director Command | nx-c-centreon-checkpoint-hardware | No | baskets/import/nep-network-checkpoint-firewall-02-command.json |
| Director Command | nx-c-centreon-checkpoint-HAstate | No | baskets/import/nep-network-checkpoint-firewall-02-command.json |
| Director Command | nx-c-centreon-checkpoint-interfaces | No | baskets/import/nep-network-checkpoint-firewall-02-command.json |
| Director Command | nx-c-centreon-checkpoint-memory | No | baskets/import/nep-network-checkpoint-firewall-02-command.json |
| Director Command | nx-c-centreon-checkpoint-uptime | No | baskets/import/nep-network-checkpoint-firewall-02-command.json |
| Director Command | nx-c-centreon-checkpoint-vpn-status | No | baskets/import/nep-network-checkpoint-firewall-02-command.json |
| Director Command | nx-c-centreon-checkpoint-vsx | No | baskets/import/nep-network-checkpoint-firewall-02-command.json |
| Director Service Template | nx-st-agentless-snmp-centreon-checkpoint | No | baskets/import/nep-network-checkpoint-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-checkpoint-connections | No | baskets/import/nep-network-checkpoint-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-checkpoint-cpu | No | baskets/import/nep-network-checkpoint-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-checkpoint-disk | No | baskets/import/nep-network-checkpoint-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-checkpoint-HAstate | No | baskets/import/nep-network-checkpoint-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-checkpoint-hardware | No | baskets/import/nep-network-checkpoint-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-checkpoint-interfaces | No | baskets/import/nep-network-checkpoint-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-checkpoint-memory | No | baskets/import/nep-network-checkpoint-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-checkpoint-uptime | No | baskets/import/nep-network-checkpoint-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-checkpoint-vpnstatus | No | baskets/import/nep-network-checkpoint-firewall-04-service.json |
| Director Service Template | nx-st-agentless-snmp-centreon-checkpoint-vsx | No | baskets/import/nep-network-checkpoint-firewall-04-service.json |
| Director Service Set | nx-ss-network-firewall-checkpoint | No | baskets/import/nep-network-checkpoint-firewall-05-serviceset.json |
| Director Service Set | nx-ss-network-firewall-checkpoint-extra | No | baskets/import/nep-network-checkpoint-firewall-05-serviceset.json |

The Service Templates come with 22 Director Data Fields (category
`[NX] Centreon Checkpoint`), one for each threshold or filter described in
[Custom variables](#custom-variables).

The basket `01-datalist` is present in the package but empty.

#### Host Templates

This NEP doesn't provide any Host Template definition. The Service Sets are
assigned to hosts that import the host template `nx-ht-network-firewall-snmp`,
provided by `nep-network-base`.

#### Service Templates

The base Service Template `nx-st-agentless-snmp-centreon-checkpoint` imports
`nx-st-agentless-snmp-centreon`, provided by `nep-centreon-plugins-base`. All
the check Service Templates import the base template. The templates
`interfaces` and `vsx` also import `nx-st-active-centreon-plugin-retention`,
which enables the plugin retention (cache) needed by those modes.

| Service Template | Command | Used by a Service Set |
| --- | --- | --- |
| `nx-st-agentless-snmp-centreon-checkpoint-cpu` | `nx-c-centreon-checkpoint-cpu` | Yes |
| `nx-st-agentless-snmp-centreon-checkpoint-disk` | `nx-c-centreon-checkpoint-disk` | Yes |
| `nx-st-agentless-snmp-centreon-checkpoint-memory` | `nx-c-centreon-checkpoint-memory` | Yes |
| `nx-st-agentless-snmp-centreon-checkpoint-uptime` | `nx-c-centreon-checkpoint-uptime` | Yes |
| `nx-st-agentless-snmp-centreon-checkpoint-connections` | `nx-c-centreon-checkpoint-connections` | Yes |
| `nx-st-agentless-snmp-centreon-checkpoint-hardware` | `nx-c-centreon-checkpoint-hardware` | Yes |
| `nx-st-agentless-snmp-centreon-checkpoint-HAstate` | `nx-c-centreon-checkpoint-HAstate` | Yes |
| `nx-st-agentless-snmp-centreon-checkpoint-interfaces` | `nx-c-centreon-checkpoint-interfaces` | No |
| `nx-st-agentless-snmp-centreon-checkpoint-vpnstatus` | `nx-c-centreon-checkpoint-vpn-status` | No |
| `nx-st-agentless-snmp-centreon-checkpoint-vsx` | `nx-c-centreon-checkpoint-vsx` | Yes |

The templates `interfaces` and `vpnstatus` are not used by any Service Set and
can be applied manually to a host or added to a custom Service Set.

#### Services Sets

Both Service Sets are assigned automatically to every host that matches all of
the following conditions:

- `nx_enable_nep_ss` is `true`
- the Service Set is not listed in the variable `nx_nep_ss_to_exclude`
- the host imports the host template `nx-ht-network-firewall-snmp`
- `nx_hardware_vendor` is `checkpoint`

The Service Set `nx-ss-network-firewall-checkpoint-extra` requires in addition
that the host variable `nx_roles_list` contains `firewall`.

- `nx-ss-network-firewall-checkpoint` — common base to monitor a Checkpoint
  firewall
  - `CPU Load` (`nx-st-agentless-snmp-centreon-checkpoint-cpu`)
  - `Disk` (`nx-st-agentless-snmp-centreon-checkpoint-disk`)
  - `Firewall Uptime` (`nx-st-agentless-snmp-centreon-checkpoint-uptime`)
  - `Memory Usage` (`nx-st-agentless-snmp-centreon-checkpoint-memory`)
- `nx-ss-network-firewall-checkpoint-extra` — additional checks for hosts with
  the `firewall` role
  - `Connections` (`nx-st-agentless-snmp-centreon-checkpoint-connections`)
  - `HA State` (`nx-st-agentless-snmp-centreon-checkpoint-HAstate`)
  - `Hardware Health` (`nx-st-agentless-snmp-centreon-checkpoint-hardware`)
  - `VSX status` (`nx-st-agentless-snmp-centreon-checkpoint-vsx`)

#### Commands

All Commands import the Command Template `nx-ct-centreon-checkpoint`, which
runs `/usr/lib/centreon/plugins/centreon_checkpoint.pl`. The commands
`interfaces`, `memory` and `vsx` also import `nx-ct-centreon-plugin-retention`.

| Icinga Command | Plugin mode | Main arguments |
| --- | --- | --- |
| `nx-c-centreon-checkpoint-connections` | `connections` | `--warning`, `--critical`, `--units` |
| `nx-c-centreon-checkpoint-cpu` | `cpu` | `--warning-core`, `--critical-core` |
| `nx-c-centreon-checkpoint-disk` | `disk` | `--warning-usage-prct`, `--critical-usage-prct`, `--filter-name` |
| `nx-c-centreon-checkpoint-hardware` | `hardware` | `--component`, `--filter` |
| `nx-c-centreon-checkpoint-HAstate` | `hastate` | `--warning-status`, `--critical-status`, `--no-ha-status` |
| `nx-c-centreon-checkpoint-interfaces` | `interfaces` | `--interface`, `--name`, `--filter-status`, `--add-status`, `--add-traffic` |
| `nx-c-centreon-checkpoint-memory` | `memory` | `--warning-memory`, `--critical-memory` |
| `nx-c-centreon-checkpoint-uptime` | `uptime` | `--warning-uptime`, `--critical-uptime`, `--add-sysdesc` |
| `nx-c-centreon-checkpoint-vpn-status` | `vpn-status` | `--warning-status`, `--critical-status`, `--filter-name` |
| `nx-c-centreon-checkpoint-vsx` | `vsx` | none |

#### Custom variables

The following Data Fields can be set on the services to override thresholds
and filters.

| Service Template | Custom variables |
| --- | --- |
| connections | `nx_centreon_checkpoint_connections_warning`, `nx_centreon_checkpoint_connections_critical`, `nx_centreon_checkpoint_connections_units` |
| cpu | `nx_centreon_checkpoint_cpu_warning_core`, `nx_centreon_checkpoint_cpu_critical_core` |
| disk | `nx_centreon_checkpoint_disk_warning_pct`, `nx_centreon_checkpoint_disk_critical_pct`, `nx_centreon_checkpoint_disk_filter_name` |
| HAstate | `nx_centreon_checkpoint_ha_warning_status`, `nx_centreon_checkpoint_ha_critical_status`, `nx_centreon_checkpoint_ha_nostatus` |
| hardware | `nx_centreon_checkpoint_hardware_component`, `nx_centreon_checkpoint_hardware_filter` |
| interfaces | `nx_centreon_checkpoint_interfaces`, `nx_centreon_checkpoint_interfaces_filter_status` |
| memory | `nx_centreon_checkpoint_memory_warning`, `nx_centreon_checkpoint_memory_critical` |
| uptime | `nx_centreon_checkpoint_uptime_warning`, `nx_centreon_checkpoint_uptime_critical` |
| vpnstatus | `nx_centreon_checkpoint_vpn_warning_status`, `nx_centreon_checkpoint_vpn_critical_status`, `nx_centreon_checkpoint_vpn_filter_name` |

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
generated by the Centreon plugin modes `cpu`, `disk`, `memory`, `connections`,
`hardware`, `hastate`, `interfaces`, `uptime`, `vpn-status` and `vsx`.

## Usage

To monitor a Check Point firewall:

1. Create the host in Director importing the host template
   `nx-ht-network-firewall-snmp` and configure its SNMP credentials.
2. Set the custom variable `nx_hardware_vendor` to `checkpoint`. The value is
   available in the vendor list after the installation of this NEP.
3. Make sure that `nx_enable_nep_ss` is `true` on the host.
4. To also get the `Connections`, `HA State`, `Hardware Health` and
   `VSX status` services, add `firewall` to the variable `nx_roles_list`.
5. Deploy the configuration.

The services of the Service Sets are then created automatically.

To skip a Service Set on a specific host, add its name to the variable
`nx_nep_ss_to_exclude` of that host.

To monitor interfaces or VPN, add a service to the host using the corresponding
Service Template (see [Service Templates](#service-templates)) and, if needed,
set the custom variables listed above.

The `interfaces` check always identifies the interfaces by their name (the
command is run with `--name`) and not by their OID index. The value of
`nx_centreon_checkpoint_interfaces` is therefore matched against the interface
name.
