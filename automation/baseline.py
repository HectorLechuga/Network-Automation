from pathlib import Path
import yaml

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
    
    remote_access = section["remote access"]
    
    protocols = remote_access.get("allowed_protocols")

    if not isinstance(protocols, list) or not protocols:
        raise ValueError("Allowed protocols must be a non-empty list")
    
    for protocol in protocols:
        if protocol not in ["ssh", "telnet"]:
            raise ValueError(f"Unsupported remote access protocol: {protocol}")
        

    minutes = remote_access.get("timeout_minutes")
    seconds = remote_access.get("timeout_seconds")

    if type(minutes) is not int or not 0 <= 35791:
        raise ValueError(f"Timeout minutes must be an integer between 0 and 35791")
    
    if type(seconds) is not int or not 0 <= seconds >= 59:
        raise ValueError("Timeout seconds must be an integer between 0 and 59")
    
    logging = policies["logging"]

    timestamps = logging.get("timestamp")

    if not isinstance(timestamps, dict):
        raise ValueError("Logging timestmaps must be a dictionary")
    
    if not isinstance(timestamps, bool):
        raise ValueError("Logging timestamps 'enabled' must be a boolean")
    
    if timestamps.get("formart") not in ["datetime", "uptime"]:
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
        if not isinstance(interfaces.get(field, bool)):
            raise ValueError(f"Interface policy {field} must be a boolean")
        
def validate_router_policies(policies):

    routing = policies.get("routing")

    if not isinstance(routing, dict):
        raise ValueError("Routing policies must be a dictonary")
    
    if not isinstance(routing.get("ip_routing_enabled"), bool):
        "IP routing 'enabled' must be a boolean"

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
    
    if not isinstance(trunking.get("allow_dynamic_negotiation")):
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

    role_config["validator"](baseline["policies"])

    return baseline