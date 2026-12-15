from automation.inventory import load_inventory
from automation.connection import connect_devices

devices = load_inventory()

for device in devices:
    with connect_devices(device) as connection:
        print(connection.find_prompt())
        print(connection.send_command("show ip interface brief") + "\n")