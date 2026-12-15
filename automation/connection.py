import os 
from netmiko import ConnectHandler

def connect_devices(device):
    username = os.getenv("network_username")
    password = os.getenv("network_password")

    if not username:
        raise ValueError("Network credentials are not configured")
    
    connection_params = {
        "device_type": device["device_type"],
        "host": device["host"],
        "username": username,
        "password": password
    }

    return ConnectHandler(**connection_params)