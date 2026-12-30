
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
|------------|-------------| 
| Inventory Management | Centralized YAML inventory, input validation, and dynamic device filtering | 
| Connection Management | Reusable Netmiko SSH connections with environment-based credentials | 
| Device Discovery | Automated collection of device information using common and role-specific CLI commands | 
| Configuration Baselines | YAML-based configuration policies defined at global, role, and device levels | 
| Policy Validation | Validation and recursive merging of configuration baselines | 
| Configuration Collection | Automated retrieval of Cisco IOS XE configuration and operational data | 
| Configuration Parsing | Extraction of structured configuration data from CLI output | 
| Compliance Auditing | Read-only evaluation of device configurations against intended policies | 
| Command-Line Interface | Unified CLI supporting device discovery, compliance auditing, and device filtering | 
| Error Handling | Handling of connection failures, authentication errors, and rejected CLI commands |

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

```
# Displays available automation operations
python main.py --help

# Display discovery options 
python main.py discover --help

# Discover all inventory devices 
python main.py discover

# Discover a specific device 
python main.py discover --device R1

# Discover devices by network role 
python main.py discover --role router

# Display configuration audit options
python main.py audit --help

# Audit all inventory devices
python main.py audit

# Audit a specific device
python main.py audit --device R1

# Audit devices by network role
python main.py audit --role router
python main.py audit --role switch
```

## Repository Structure

```
Network-Automation/
├── main.py           # CLI and workflow orchestration
├── baselines/        # Configuration compliance policies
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
- [x] Configuration compliance auditing
- [ ] Configuration drift detection
- [ ] Configuration backup and management
- [ ] Automated remediation and rollback
- [ ] Post-change network validation
- [ ] Model-driven programmability
- [ ] Automated testing and CI/CD

## Project Status

Under active developement. The core automation framework, device discovery, YAML baselines, configuration parsing and compliance auditing have been implemented.

Need to test compliance workflow using the live CML sandbox.

Future developement will focus on compliance reporting, configuration drift detection, and automated remediation.