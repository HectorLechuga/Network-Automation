from pathlib import Path
import yaml

inventory_path = (
    Path(__file__).resolve().parent.parent / "inventory" / "devices.yaml"
)

def load_inventory():
    if not inventory_path.exists():
        raise FileNotFoundError("Inventory file not found")
    
    with inventory_path.open("r") as file:
        data = yaml.safe_load(file)

    if not isinstance(data, dict):
        raise ValueError("Inventory file is empty or invalid")
    
    if "devices" not in data:
        raise ValueError("Inventory is missing the devices key")
    
    if not isinstance(data["devices"], list):
        raise ValueError("Devices must be stored as a list")
    
    if not data["devices"]:
        raise ValueError("No devices found in inventory")

    return data["devices"]

def filter_devices(devices, hostname=None, role=None):
    filtered_devices = []

    for device in devices:

        if hostname and device["hostname"].lower() != hostname.lower():
            continue

        if role and device["role"] != role:
            continue

        filtered_devices.append(device)
    return filtered_devices

if __name__ == "__main__":
    devices = load_inventory()

    for device in devices:
        print(device["hostname"], device["host"], device["role"])