from ipaddress import IPv4Address, IPv4Network
import re

def parse_ssh_status(output):
    ssh_status = {
        "enabled": None,
        "version": None
    }

    if re.search(r"SSH Disabled\b", output, re.IGNORECASE):
        ssh_status["enabled"] = False
        return ssh_status
    
# Regex pattern
# Expected CLI Output "SSH Enabled - version 2.0"
# \s*-\s* Matches a hyphen with optional whitespace 
# version Matches literal text 
# \s+ Matches one or more whitespace characters 
# (\d+\.\d+) Captures the SSH version number
    match = re.search(r"SSH Enabled\s*-\s*version\s+(\d+\.\d+)", output, re.IGNORECASE)

    if match:
        ssh_status["enabled"] = True
        version = match.group(1)

        if version == "2.0":
            ssh_status["version"] = 2
        
        elif version == "1.0":
            ssh_status["version"] = 1

        elif version == "1.99":
            ssh_status["version"] = 1.99

    return ssh_status
    
def parse_vty_config(output):
    vty_lines = {}
    current_line = None

    for line in output.splitlines():
        if not line.strip():
            continue

        match = re.fullmatch(r"line vty (\d+)(?:\s+(\d+))?", line.strip())
        
        if match and not line[0].isspace():
            start = match.group(1)
            end = match.group(2) or start

            current_line = f"{start}-{end}"

            vty_lines[current_line] = {
                "allowed_protocols": None,
                "timeout_minutes": None,
                "timeout_seconds": None
            }

            continue

        # An unidented line marks the end of a configuration block
        if not line[0].isspace():
            current_line = None
            continue

        if current_line is None:
            continue

        line = line.strip()

        if line.startswith("transport input "):
            protocols = line.split()[2:]
            vty_lines[current_line]["allowed_protocols"] = protocols

        elif line.startswith("exec-timeout "):
            timeout = re.fullmatch(r"exec-timeout\s+(\d+)(?:\s+(\d+))?", line)

            if timeout: 
                vty_lines[current_line]["timeout_minutes"] = int(timeout.group(1))
                vty_lines[current_line]["timeout_seconds"] = int(timeout.group(2) or 0)
        
    return vty_lines

def parse_logging_config(output):
    logging_status = {
        "timestamps":{
            "enabled": None,
            "format": None
        }
    }

    for line in output.splitlines():
        line = line.strip()

        if re.fullmatch(
            r"no service timestamps log(?:\s+(?:datetime|uptime)(?:\s+.*)?)?",
            line,
        ):
            logging_status["timestamps"]["enabled"] = False
            logging_status["timestamps"]["format"] = None

        # Capture either datetime or uptime
        else:
            match = re.fullmatch(r"service timestamps log\s+(datetime|uptime)(?:\s+.*)?", line)

            if match:
                logging_status["timestamps"]["enabled"] = True
                logging_status["timestamps"]["format"] = match.group(1)

    return logging_status

def parse_interface_config(output):
    interfaces = {}
    current_interface = None

    for line in output.splitlines():
        if not line.strip():
            continue

        if not line[0].isspace():
            header = re.fullmatch(r"interface\s+(\S+)", line.strip())
            current_interface = header.group(1) if header else None

            if current_interface is not None:
                interfaces[current_interface] = {
                    "description": None,
                    "shutdown": None,
                }
            continue
        if current_interface is None:
            continue
        
        command = line.strip()
        settings = interfaces[current_interface]

        if command.startswith("description "):
            settings["description"] = command.split(maxsplit=1)[1]
        elif command == "shutdown":
            settings["shutdown"] = True
        elif command == "no shutdown":
            settings["shutdown"] = False

    return interfaces

def parse_static_routes(output):
    if not output.strip():
        return None
    
    static_routes = []

    for line in output.splitlines():
        line = line.strip()

        # Skip VRF-scoped routes when auditing the global routing table
        if line.startswith("ip route vrf "):
            continue

        match = re.fullmatch(r"ip route\s+(\S+)\s+(\S+)\s+(\S+)", line)

        if match is None:
            if line.startswith("ip route "):
                return None
            continue

        destination, subnet_mask, next_hop = match.groups()

        try:
            network = IPv4Network(f"{destination}/{subnet_mask}")
            next_hop_address = IPv4Address(next_hop)

        except ValueError:
            # Invalid route data prevents reliable compliance evaluation
            return None

        static_routes.append({
            "network": str(network),
            "next_hop": str(next_hop_address),
        })
    
    return static_routes

def parse_ip_routing(output):
    enabled = None

    for line in output.splitlines():
        line = line.strip()

        if line == "ip routing":
            enabled = True
        elif line == "no ip routing":
            enabled = False

    return enabled

def parse_spanning_tree_mode(output):
    for line in output.splitlines():
        line = line.strip()

        match = re.fullmatch(r"spanning-tree mode\s+(\S+)", line)
        if match:
            return match.group(1)
    
    return None

def parse_trunk_negotiation(output):
    negotiation_by_port = {}
    current_port = None

    for line in output.splitlines():
        field, separator, value = line.partition(":")
        if not separator:
            continue

        field = field.strip()
        value = value.strip()

        if field == "Name":
            current_port = value or None
            if current_port is not None:
                negotiation_by_port[current_port] = None

        elif field == "Negotiation of Trunking" and current_port is not None:
            if value == "On":
                negotiation_by_port[current_port] = True
            elif value == "Off":
                negotiation_by_port[current_port] = False

    return negotiation_by_port

def parse_device_configuration(configuration, device):
    running_config = configuration.get("show running-config", "")
    running_config_all = configuration.get("show running-config all", "")

    actual = {
        "ssh": parse_ssh_status(configuration.get("show ip ssh", "")),
        "remote_access": parse_vty_config(running_config_all),
        "logging": parse_logging_config(running_config_all),
        "interfaces": parse_interface_config(running_config)
    }

    if device["role"] == "router":
        actual["routing"] = {
            "ip_routing_enabled": parse_ip_routing(running_config_all),
            "static_routes": parse_static_routes(running_config),
        }

    elif device["role"] == "switch":
        actual["spanning_tree"] = {
            "mode": parse_spanning_tree_mode(running_config_all),
        }

        actual["trunking"] = {
            "negotiation_by_port": parse_trunk_negotiation(configuration.get("show int switchport", ""))
        }
    return actual