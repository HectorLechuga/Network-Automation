from automation.inventory import load_inventory
from automation.connection import connect_devices

devices = load_inventory()

with connect_devices(devices[0]) as connection:
    print(connection.find_prompt())
    print(connection.send_command("show ip interface brief"))