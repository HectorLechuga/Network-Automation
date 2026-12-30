import argparse
from automation.inventory import load_inventory, filter_devices
from automation.connection import connect_devices
from automation.discovery import collect_device_information
from netmiko.exceptions import (NetmikoTimeoutException, NetmikoAuthenticationException)
from automation.baseline import get_device_policies
from automation.compliance import evaluate_compliance
from automation.configuration import (
    collect_device_configuration,
    collect_running_config,
)
from automation.parsers import parse_device_configuration
from automation.reporting import build_device_report, save_report
from automation.backup import save_configuration_backup


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Network Automation Framework"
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

    backup_parser = subparsers.add_parser(
        "backup",
        help="Save a running configuration backup for selected devices"
    )

    for command_parser in (discovery_parser, audit_parser, backup_parser):
        command_parser.add_argument(
            "--device",
            help="Select a specific device by hostname"
        )
        command_parser.add_argument(
            "--role",
            help="Select devices by network role, such as 'router' or 'switch'"
        )

    return parser.parse_args()

def run_discovery(devices):

    for device in devices:
        hostname = device["hostname"]

        print(f"\n{'=' * 60}")
        print(f"Device: {hostname}")
        print(f"Role: {device["role"]}")
        print(f"IP Address: {device['host']}")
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
        
        report = build_device_report(device, results)
        summary = report["summary"]

        print("\nCompliance Summary")
        print("-" * 40)
        print(f"Total Checks: {summary["total"]}")
        print(f"Passed: {summary["PASS"]}")
        print(f"Failed: {summary["FAIL"]}")
        print(f"Unknown: {summary["UNKNOWN"]}")

        overall_status = report["overall_status"]
        print(f"Overall status: {overall_status}")

        # Saves report failures without interrupting remaining device audits
        try:
            report_path = save_report(report)
            print(f"Report saved: {report_path.name}") 

        except OSError as error:
            print(f"Failed to save report: {error}")

def run_backup(devices):
    for device in devices:
        hostname = device["hostname"]
        print(f"\nConfiguration backup for {hostname}")

        try:
            with connect_devices(device) as connection:
                running_config = collect_running_config(connection)

            backup_path = save_configuration_backup(device, running_config)
            print(f"{hostname}: Backup saved: {backup_path.name}")

        except NetmikoTimeoutException:
            print(f"{hostname}: Connection timed out")

        except NetmikoAuthenticationException:
            print(f"{hostname}: Authentication failed")

        except Exception as error:
            print(f"{hostname}: Backup could not complete: {error}")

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
    elif args.action == "backup":
        run_backup(devices)

if __name__ == "__main__":
    main()