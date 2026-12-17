
# Enterprise Network Automation & Configuration Management Framework

## Overview

A modular Python-based network automation framework designed
to automate network operations, configuration compliance,
and configuration management across enterprise network devices.

The project emphasizes reusable automation components,
centralized infrastructure data, secure device connectivity,
and scalable software architecture.

Development and validation are performed within a simulated
enterprise network using Cisco Modeling Labs (CML).

## Current Capabilities

| Capability | Description |
|------------|---------|
| Inventory Management | Centralized YAML inventory, input validation, and dynamic device filtering by hostname and role  |
| Connection Management | Reusbale Netmiko SSH connections |
| Device Discovery | Automated collection of device information using common and role specific commands |
| Command-Line Interface | Unified application |

## Network Topology

![Network Topology](/docs/screenshots/network-topology.png)

For additional infrastructure details, see the
[Network Architecture](docs/network-architecture.md) documentation.

## Technologies

| Technology | Purpose |
|------------|---------|
| Python | Core automation and application logic |
| Netmiko | Programmatic network device connectivity |
| YAML | Structured infrastructure data |
| PyYAML | YAML parsing and processing |
| Cisco Modeling Labs | Network simulation and validation |
| Cisco IOS XE | Network operating system |
| SSH | Secure remote device access |
| Git / GitHub | Version control |

## Custom CLI Commands

# Displays available automation operations
`python main.py --help`

# Display discovery options 
`python main.py discover --help`

# Discover all inventory devices 
`python main.py discover`

# Discover a specific device 
`python main.py discover --device R1` 

# Discover devices by network role 
`python main.py discover --role router`

## Repository Structure

```
Network-Automation/
├── automation/       # Reusable automation modules
├── inventory/        # Centralized device inventory
├── scripts/          # Standalone automation prototypes
├── backups/          # Configuration backups
├── reports/          # Generated automation reports
├── docs/             # Project documentation
├── requirements.txt  # Python dependencies
└── README.md
```

## Documentation

- [Network Architecture](docs/network-architecture.md)
- [Framework Implementation](docs/implementation.md)
- [Development History](docs/development-history/)

## Development Roadmap

- [x] Core automation framework
- [x] Device discovery
- [x] Custom CLI and dynamic device filtering
- [ ] Configuration compliance auditing
- [ ] Configuration drift detection
- [ ] Configuration backup and management
- [ ] Automated remediation and rollback
- [ ] Post-change network validation
- [ ] Model-driven programmability
- [ ] Automated testing and CI/CD

## Project Status

Under active developement. The core automation framework, device discovery, and CLI have been implemented. Next up is developing configuration compliance auditing and declarative network configuration baselines. 