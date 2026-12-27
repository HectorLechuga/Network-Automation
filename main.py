import argparse
from automation.inventory import load_inventory, filter_devices
from automation.connection import connect_devices
from automation.discovery import collect_device_information
from netmiko.exceptions import (NetmikoTimeoutException, NetmikoAuthenticationException)
from automation.baseline import get_device_policies
from automation.compliance import evaluate_compliance
from automation.configuration import collect_device_configuration
from automation.parsers import parse_device_configuration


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

    audit_parser = subparsers.add_parser(
        "audit",
        help="Check device configuration against its baseline"
    )

    for command_parser in (discovery_parser, audit_parser):
        command_parser.add_argument(
            "--device",
            help="Select a specific device by hostname"
        )
        command_parser.add_argument(
            "--role",
            help="Select devices by network role, such as 'router or 'switch"
        )

    return parser.parse_args()

def run_discovery(devices):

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

def run_audit(devices):
    for device in devices:
        hostname = device["hostname"]
        print(f"\nConfiguration audit for {hostname}")

        try:
            intended = get_device_policies(device)

            with connect_devices(device) as connection:
                configuration = collect_device_configuration(connection, device)
            
            actual = parse_device_configuration(configuration, device)
            results = evaluate_compliance(intended, actual)

        except NetmikoTimeoutException:
            print(f"{hostname}: Connection timed out")
            continue
        except NetmikoAuthenticationException:
            print(f"{hostname}: Authentication failed")
            continue
        except Exception as error:
            print(f"{hostname}: Audit could not complete: {error}")
            continue

        for result in results:
            value = result["actual"]
            observed = "unknown" if value is None else repr(value)
            print(
                f"[{result["status"]}] {result["check"]} "
                f"(expected {result["expected"]!r}, observed {observed})"
            )


def main():
    args = parse_arguments()
    devices = load_inventory()

    devices = filter_devices(devices, hostname=args.device, role=args.role)

    if not devices:
        print("No devices match the specified criteria")
        raise SystemExit(1)
    
    print(f"Selected {len(devices)} device(s)")

    if args.action == "discover":
        run_discovery(devices)
    elif args.action == "audit":
        run_audit(devices)

if __name__ == "__main__":
    main()