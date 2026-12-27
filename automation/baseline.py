from pathlib import Path
from copy import deepcopy
import yaml
import ipaddress

# Locate the baselines directory relative to this file so it doesn't rely on a absolute path
BASELINE_DIR = Path(__file__).resolve().parent.parent / "baselines"

def load_baseline(filename):
    # Loads and validates the basic structure of the YAML baseline file

    baseline_path = BASELINE_DIR / filename

    if not baseline_path.is_file():
        raise FileNotFoundError(f"Baseline not found: {filename}")
    
    with baseline_path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    if not isinstance(data, dict):
        raise ValueError(f"Invalid or empty baseline: {filename}")
    
    if "policies" not in data:
        raise ValueError(f"Missing polciies section: {filename}")
    
    if not isinstance(data["policies"], dict) or not data["policies"]:
        raise ValueError(f"Policies must be a non-empty dictonary: {filename}")
    
    return data

def validate_global_policies(policies):
    # Validates the individual policy requirements

    required_sections = ["ssh", "remote_access", "logging"]

    for section in required_sections:
        if section not in policies:
            raise ValueError(f"Missing required polciy section: {section}")
        
        # Checks each section to ensure its a dictionary
        if not isinstance(policies[section], dict):
            raise ValueError(f"Policy section must be a dictonary")
        
    ssh = policies["ssh"]

    if not isinstance(ssh.get("enabled"), bool):
        raise ValueError(f"SSH enabled must be a boolean")
    
    if type(ssh.get("version")) is not int or ssh["version"] != 2:
        raise ValueError("SSH version must be 2")
    
    remote_access = policies["remote_access"]
    
    protocols = remote_access.get("allowed_protocols")

    if not isinstance(protocols, list) or not protocols:
        raise ValueError("Allowed protocols must be a non-empty list")
    
    for protocol in protocols:
        if protocol not in ["ssh", "telnet"]:
            raise ValueError(f"Unsupported remote access protocol: {protocol}")
        

    minutes = remote_access.get("timeout_minutes")
    seconds = remote_access.get("timeout_seconds")

    if type(minutes) is not int or not 0 <= minutes <= 35791:
        raise ValueError(f"Timeout minutes must be an integer between 0 and 35791")
    
    if type(seconds) is not int or not 0 <= seconds <= 59:
        raise ValueError("Timeout seconds must be an integer between 0 and 59")
    
    logging = policies["logging"]

    timestamps = logging.get("timestamps")

    if not isinstance(timestamps, dict):
        raise ValueError("Logging timestmaps must be a dictionary")
    
    if not isinstance(timestamps.get("enabled"), bool):
        raise ValueError("Logging timestamps 'enabled' must be a boolean")
    
    if timestamps.get("format") not in ["datetime", "uptime"]:
        raise ValueError("Timestamp format must be datetime or uptime")

def load_global_baseline():
    baseline = load_baseline("global.yaml")

    validate_global_policies(baseline["policies"])

    return baseline

def validate_interface_policies(interfaces):
    if not isinstance(interfaces, dict):
        raise ValueError("Interface policies must be a dictonary")
    
    required_fields = ["require_descriptions", "shutdown_unused"]

    for field in required_fields:
        if not isinstance(interfaces.get(field), bool):
            raise ValueError(f"Interface policy {field} must be a boolean")
        
def validate_router_policies(policies):

    routing = policies.get("routing")

    if not isinstance(routing, dict):
        raise ValueError("Routing policies must be a dictonary")
    
    if not isinstance(routing.get("ip_routing_enabled"), bool):
        raise ValueError("IP routing 'enabled' must be a boolean")

    validate_interface_policies(policies.get("interfaces"))

def validate_switch_policies(policies):

    spanning_tree = policies.get("spanning_tree")

    if not isinstance(spanning_tree, dict):
        raise ValueError("Spanning tree policies must be a dictonary")
    
    supported_modes = ["pvst", "rapid-pvst", "mst"]

    if spanning_tree.get("mode") not in supported_modes:
        raise ValueError("Unsupported spanning tree mode")
    
    trunking = policies.get("trunking")

    if not isinstance(trunking, dict):
        raise ValueError("Trunking policies must be a dictonary")
    
    if not isinstance(trunking.get("allow_dynamic_negotiation"),bool):
        raise ValueError("Allow dynamic negotiation must be a boolean")
    
    validate_interface_policies(policies.get("interfaces"))

def load_role_baseline(role):

    role_baselines = {
        "router":{
            "filename": "routers.yaml",
            "validator": validate_router_policies
        },
        "switch": {
            "filename": "switches.yaml",
            "validator": validate_switch_policies
        }
    }

    if role not in role_baselines:
        raise ValueError(f"Unsupported device role: {role}")
    
    role_config = role_baselines[role]

    baseline = load_baseline(role_config["filename"])

    # Prevent role specific baselines from overriding global policies
    allowed_sections = {
        "router": ["routing", "interfaces"],
        "switch": ["spanning_tree", "interfaces", "trunking"]
    }

    for section in baseline["policies"]:
        if section not in allowed_sections[role]:
            raise ValueError(f"Unsupported policy section for {role}: {section}")

    role_config["validator"](baseline["policies"])

    return baseline

def merge_policies(base, override):
    merged = deepcopy(base)

    for key, value in override.items():
        if (
            key in merged
            and isinstance(merged[key], dict)
            and isinstance(value, dict)
        ):
            merged[key] = merge_policies(merged[key], value)
        else:
            merged[key] = deepcopy(value)
    
    return merged

def get_device_policies(device):
    global_baseline = load_global_baseline()
    role_baseline = load_role_baseline(device["role"])

    policies = merge_policies(global_baseline["policies"], role_baseline["policies"])
    
    device_baseline = load_device_baseline(device["hostname"])

    if device_baseline is not None:
        policies = merge_policies(policies, device_baseline["policies"])

    validate_merged_policies(policies, device["role"])
    
    return policies

def validate_device_interface_policies(interfaces):
    if not isinstance(interfaces, dict):
        raise ValueError("Interface policies must be a dictionary")
    
    allowed_fields = ["required_descriptions", "unused_interfaces"]

    for field in interfaces:
        if field not in allowed_fields:
            raise ValueError(f"Unsupported device specific interface policy: {field}")

    descriptions = interfaces.get("required_descriptions",{})

    if not isinstance(descriptions, dict):
        raise ValueError("Required descriptions must be a dictionary")
    
    for interface, description in descriptions.items():
        if not isinstance(interface, str) or not interface.strip():
            raise ValueError("Interface name must be a non empty string")
        
        if not isinstance(description, str) or not description.strip():
            raise ValueError(f"Invalid description for interface: {interface}")
        
    unused = interfaces.get("unused_interfaces", [])

    if not isinstance(unused, list):
        raise ValueError("Unused interfaces must be a list")
    
    for interface in unused:
        if not isinstance(interface, str) or not interface.strip():
            raise ValueError("Interface name must be a non-empty string")
        
        if interface in descriptions:
            raise ValueError(f"Interface cannot be both active and unused: {interface}")
        
def validate_device_routing_policies(routing):
    if not isinstance(routing, dict):
        raise ValueError("Routing policies must be a dictionary")
    
    # Prevent overrides of role specific interface policies
    allowed_fields = ["static_routes"]

    for field in routing:
        if field not in allowed_fields:
            raise ValueError(f"Unsupported device specific interface policy: {field}")
    
    static_routes = routing.get("static_routes", [])

    if not isinstance(static_routes, list):
        raise ValueError("Static routes must be a list")
    
    for route in static_routes:
        if not isinstance(route, dict):
            raise ValueError("Each static route must be a dictionary")
        
        network = route.get("network")
        next_hop = route.get("next_hop")

        if not isinstance(next_hop, str):
           raise ValueError("Netxt hop must be a string")

        if not isinstance(network, str) or "/" not in network:
            raise ValueError("Network must be a CIDR string")
        
        try: 
            ipaddress.IPv4Network(network, strict=True)
            ipaddress.IPv4Address(next_hop)
        
        except ValueError as error:
            raise ValueError(f"Invalid static route: {route}") from error
        
def load_device_baseline(hostname):
    filename = f"devices/{hostname}.yaml"
    baseline_path = BASELINE_DIR / filename

    if not baseline_path.exists():
        return None
    
    baseline = load_baseline(filename)
    policies = baseline["policies"]

    allowed_sections = ["interfaces", "routing"]

    for section in policies:
        if section not in allowed_sections:
            raise ValueError(f"Unsupported device specific policy section: {section}")

    if "interfaces" in policies:
        validate_device_interface_policies(policies["interfaces"])

    if "routing" in policies:
        validate_device_routing_policies(policies["routing"])

    return baseline

def validate_merged_policies(policies, role):
    validate_global_policies(policies)

    if role == "router":
        validate_router_policies(policies)

    elif role == "switch":
        validate_switch_policies(policies)

        if "routing" in policies:
            raise ValueError("Routing policies are not supported for the switch role")
        
    else:
        raise ValueError(f"Unsupported device role: {role}")