
# Framework Implementation

## Overview

The Enterprise Network Automation Framework is designed as a modular Python application for automating network operations and configuration management.

The framework separates device inventory, connection management,
and automation logic into reusable components to improve
maintainability, scalability, and extensibility.

## Technologies Used

- Python
- Netmiko
- YAML / PyYAML
- Cisco Modeling Labs (CML)
- SSH
- Git / GitHub

## Software Architecture

| Component | Purpose |
|-----------|---------|
| [../main.py](../main.py) | Provides CLI arugments and sets up automation workflows |
| [inventory.py](../automation/inventory.py) | Loads, validates, and filters device inventory |
| [connection.py](../automation/connection.py) | Establishes reusable SSH connections |
| [discovery.py](../automation/discovery.py) | Collects device and operational information |
| [baseline.py](../automation/baseline.py) | Loads, validates, and merges configuration policies |
| [configuration.py](../automation/configuration.py) | Collects configuration and operational data |
| [parsers.py](../automation/parsers.py) | Extracts CLI output into structured Python data |
| [compliance.py](../automation/compliance.py) | Evaluates actual device settings against intended policies |
| [devices.yaml](../inventory/devices.yaml) | Stores and maintains centralized device information |
| [baselines/](../baselines/) | Stores global, role based, and device specific configuration policies |

## Centralized Device Inventory

Network device information is maintained in a centralized
YAML file, separating infrastructure data from application logic.

Each device entry contains:

- Hostname
- Management IP address
- Netmiko device type
- Network role

Role-based classification provides the foundation for applying
device-specific automation and configuration compliance policies.

## Inventory Management

The inventory module uses PyYAML to parse device information
and pathlib to resolve the inventory file path independently
of the current working directory.

Input validation is implemented to detect:

- Missing inventory files
- Empty or invalid inventory structures
- Missing devices key
- Incorrect device list data types
- Empty device lists

These validation checks help prevent inventory-related failures
before network operations begin.

## Connection Management

The connection module provides a reusable interface for
establishing SSH connections through Netmiko.

Connection parameters are dynamically constructed using
device information retrieved from the centralized inventory.

Authentication credentials are retrieved through environment
variables rather than hardcoded into the application.

This design eliminates duplicated connection logic and
allows future automation components to share a common
device connectivity mechanism.

## Device Discovery

The discovery module collects network device information using common and role specific CLI commands.

Devices are classified by their network role, allowing the framework to execute different commands based on their role. (ex. router or switch)

Command outputs are stored in dictionaries for organized processing and presentation.

## Declarative Configuration Baselines

Configuration requirements are defined using YAML files, separating intended network settings from Python application logic.

The framework implements three levels of configuration policies:

| Baseline | Purpose |
|----------|---------|
| global.yaml | Shared requirements for all network devices | 
| routers.yaml | Router specific configuration requirements | 
| switches.yaml | Switch specific configuration requirements | 
| devices/*.yaml | Individual device requirements |

The baseline module validates policy structures, data types, supported settings, and IP addressing info before performing compliance checks.

Policies are recursively merged to create a combined set of configuration requirements for each device.

## Configuration Collection

The configuration collection module retrieves running configuration and operational information through Netmiko.

Common commands are executed across all devices, while role specific devices commands retrieve additional router or switch data.

Command outputs are stored in dictionaries using executed commands as keys.

The module detects common IOS XE command rejections messages to prevent invalid CLI output from being evaluated as valid configuration data. 

All configuration collection operations are read only.

## Configuration Parsing 

Cisco IOS XE output is converted into structured Python data using regular expressions, string processing, dictionaries, and Python's ipaddress module.

The parser module extracts the following configuration settings:

- SSH status and protocol version
- VTY access protocols and session timeouts
- Logging timestamps
- Interface descriptions and shutdown states
- IPv4 static routes
- IP routing status
- Spanning-tree mode
- Trunk negotiation status

Unavailable or unsupported configuration values are represented as `None` or empty collections, depending on the parser and the available data.

## Configuration Compliance Auditing 

The compliance module compares intended configuration policies against structured configuration data collected from network devices.

Each compliance result contains:

- Check name
- Expected configuration value
- Observed configuration value
- Compliance status

| Status | Description |
|--------|-------------|
| PASS | The observed setting matches the intended configuration |
| FAIL | The observed setting does not match the intended configuration |
| UNKNOWN | Insufficient or unsupported configuration data |

The current implementation only performs read only audting without modifying network device configurations

## Automation Workflow

The framework provides two CLI operations: `discover` and `audit`

The configuration audit workflow performs the following steps:

1. Loads the centralized device inventory
2. Filters devices by hostname or network role
3. Loads and merges applicable configuration baselines
4. Establishes an SSH conection
5. Collects device configuration and operational info
6. Parses CLI output into structured Python data
7. Evaluates configuration compliance
8. Displays individual compliance results

Connection and execution errors are handled independently for each device, allowing the audit to continue across the remaining device inventory.


## Design Principles

- Separation of concerns
- Modular software architecture
- Centralized infrastructure data
- Reusable automation components
- Secure credential management
- Input validation
- Maintainability and extensibility