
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

## Network Topology

![Network Topology](docs/screenshots/network-topology/cml-network-topology.png)

For additional infrastructure details, see the
[Network Architecture](docs/network-architecture.md) documentation.

## Current Capabilities

- Centralized YAML-based device inventory
- Automated inventory loading and input validation
- Reusable Netmiko connection module
- Environment variable-based authentication
- Role-based device classification
- Modular Python architecture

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

- [x] Centralized device inventory
- [x] Inventory validation
- [x] Modular connection management
- [ ] Multi-device connectivity validation
- [ ] Device information collection
- [ ] Centralized command-line interface
- [ ] Configuration compliance auditing
- [ ] Configuration drift detection
- [ ] Automated configuration backups
- [ ] Configuration deployment and remediation
- [ ] Configuration rollback
- [ ] Post-change network validation
- [ ] Model-driven programmability
- [ ] Automated testing and CI/CD

## Project Status

Work in progress!