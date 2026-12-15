import argparse
from automation.inventory import load_inventory
from automation.connection import connect_devices
from automation.discovery import collect_device_information
from netmiko.exceptions import (NetmikoTimeoutException, NetmikoAuthenticationException)

def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Network Automation Framkework"
    )

    subparsers = parser.add_subparsers(
        dest="action",
        required=True
    )

    discovery_parser = subparsers.add_parser(
        "discover",
        help="Collect network device information"
    )

    discovery_parser.add_argument(
        "--device",
        help="Select a specific device by hostname "
    )

    discovery_parser.add_argument(
        "--role",
        help="Select device by network role eg. router / switch"
    )
    
    return parser.parse_args()

def main():
    devices = load_inventory()

    for device in devices:
        hostname = device["hostname"]

        print(f"\n{'=' * 60}")
        print(f"Device: {hostname}")
        print(f"Role: {device["role"]}")
        print(f"IP Addrss: {device['host']}")
        print(f"{"=" * 60}")

        try:
            with connect_devices(device) as connection:
                results = collect_device_information(connection, device)
                # .items() retrieves both the key and value from a dictionary simultaneously
                for command, output in results.items():
                    print(f"\n--- {command} ---")
                    print(output)

        except NetmikoTimeoutException:
            print(f"{hostname}: Connection timed out")

        except NetmikoAuthenticationException:
            print(f"{hostname}: Authentication failed")
        
        except Exception as error:
            print(f"{hostname}: {error}")

if __name__ == "__main__":
    main()