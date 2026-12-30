import os
import requests

def create_restconf_session():
    username = os.getenv("network_username")
    password = os.getenv("network_password")

    if not username or not password:
        raise ValueError("Network credentials are not configured")
    
    verify_ssl = False

    session = requests.Session()
    session.auth = (username, password)
    session.headers.update({"Accept": "application/yang-data+json"})
    session.verify = verify_ssl

    return session

def restconf_get(session, host, resource, timeout=15):
    url = f"https://{host}/restconf/data/{resource}"
    response = session.get(url, timeout=timeout)
    response.raise_for_status()

    return response.json()

def collect_interface_data(session, device):
    host = device["host"]

    config_data = restconf_get(session, host, "ietf-interfaces:interfaces")
    state_data = restconf_get(session, host, "ietf-interfaces:interfaces-state")

    config_interfaces = config_data.get("ietf-interfaces:interfaces", {}).get("interface", [])
    state_interfaces = state_data.get("ietf-interfaces:interfaces-state", {}).get("interface", [])

    state_by_name = {
        interface["name"]: interface
        for interface in state_interfaces
        if "name" in interface
    }

    combined = []

    for interface in config_interfaces:
        name = interface.get("name")
        if not name:
            continue

        ipv4_addresses = interface.get("ietf-ip:ipv4", {}).get("address", [])
        ip_address = ipv4_addresses[0].get("ip", "Unassigned") if ipv4_addresses else "Unassigned"

        state = state_by_name.get(name, {})

        combined.append({
            "name": name,
            "description": interface.get("description", "Not Configured"),
            "enabled": interface.get("enabled"),
            "ip_address": ip_address,
            "admin_status": state.get("admin-status", "unknown"),
            "oper_status": state.get("oper-status", "unknown"),
        })

    return combined