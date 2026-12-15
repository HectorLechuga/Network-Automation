import os 
from netmiko import ConnectHandler

def connect_devices(device):
    username = os.getenv("network_username")
    password = os.getenv("network_password")
    secret = os.getenv("network_secret")

    if not username:
        raise ValueError("Network credentials are not configured")
    
    connection_params = {
        "device_type": device["device_type"],
        "host": device["host"],
        "username": username,
        "password": password,
        "secret": secret
    }

    connection = ConnectHandler(**connection_params)
    connection.enable()

    return connection