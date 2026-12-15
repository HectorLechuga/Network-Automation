import os 
import requests

router_ip = "10.10.20.48"
username = "developer"
password = os.getenv("dev_ssh")

url = f"https://{router_ip}/restconf/data/ietf-interfaces:interfaces"

headers = {
    "Accept": "application/yang-data+json"
}

response = requests.get(url, headers=headers, auth=(username, password), verify=False, timeout=15)

response.raise_for_status()

data = response.json()

interfaces = data["ietf-interfaces:interfaces"]["interface"]

# Retrieve Router interface info
for interface in interfaces:
    name = interface["name"]
    description = interface.get("description", "Not Configured")
    status = "Enabled" if interface["enabled"] else "Disabled"

    ipv4 = interface.get("ietf-ip:ipv4", {})
    addresses = ipv4.get("address", [])

    ip_address = addresses[0]["ip"] if addresses else "Unassigned"

    print(f"\nInterface: {name}")
    print(f"IPv4 Address: {ip_address}")
    print(f"Description: {description}")
    print(f"Administratively: {status}")

print(f"-" * 50)

# GET administrative operational data
state_url = f"https://{router_ip}/restconf/data/ietf-interfaces:interfaces-state"

state_response = requests.get(state_url, headers=headers, auth=(username, password), verify=False, timeout=15)

state_response.raise_for_status()
state_data = state_response.json()

interfaces_state = state_data["ietf-interfaces:interfaces-state"]["interface"]

for interface in interfaces_state:
    name = interface["name"]
    admin_status = interface["admin-status"]
    op_status = interface["oper-status"]

    print(f"\nInterface: {name}")
    print(f"Administrative Status: {admin_status}")
    print(f"Operational Status: {op_status}")
    print(f"-" * 50)