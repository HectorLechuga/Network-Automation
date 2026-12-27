# Network Architecture 

## Overview 

I've built an automation framework that utilizes Cisco Modeling Labs (CML) to simulate an enterprise network environment consisting of routers, switches, Linux servers, and end user workstations.

This specific environment will be testing for network automation, configuration compliance, drift detection, and network validation.

## Network Topology 

![CML Network Topology](./screenshots/network-topology.png)

| Device | Platform | Management IP | Role |
|--------|----------|---------------|------|
| R1 | Cisco IOL XE | 10.10.20.171 | Router |
| R2 | Cisco IOL XE | 10.10.20.172 | Router |
| SW1 | Cisco IOL L2 XE | 10.10.20.173 | Switch |
| SW2 | Cisco IOL L2 XE | 10.10.20.174 | Switch |
| Server1 | Linux | 10.10.20.175 | Server |
| Server2 | Linux | 10.10.20.176 | Server |
| PC1 | Alpine Linux | 10.10.20.177 | Workstation |
| PC2 | Alpine Linux | 10.10.20.178 | Workstation |

## Management Architecture 

The topology utilizes a dedicated management network of `10.10.20.0/24` to provide remote access.

R1 utilizes a dedicated management VRF (Mgmt-intf) to separate management traffic from its global routing table.

SSH version 2 was enabled across all four cisco routers and switches using 2048-bit RSA keys, establishing secure connectivity for python based automation through Netmiko.

## Automation Scope

The current automation inventory includes four Cisco IOS XE network devices:

- Routers: R1 and R2
- L2 Switches: SW1 and SW2

Linux servers and workstations support the sandbox network but are outside the current configuration compliance scope.

Confiruation requirements are applied using global, role based, and device specific YAML baselines.

The framework currently supports read only device discovery and configuration compliance auditing through SSH.

## Design Considerations

- Separate management and data plane connectivity
- Centralized network device inventory
- SSH-based programmtic device access
- Controlled environment for config auditing and testing