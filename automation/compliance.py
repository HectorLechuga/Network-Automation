from ipaddress import IPv4Network

def compare_setting(check, expected, actual):
    if actual is None:
        status = "UNKNOWN"
    elif actual == expected:
        status = "PASS"
    else:
        status = "FAIL"

    return {
        "check": check,
        "expected": expected,
        "actual": actual,
        "status": status,
    }

def evaluate_compliance(intended, actual):
    expected_ssh = intended["ssh"]
    actual_ssh = actual["ssh"]

    results = [compare_setting("SSH enabled", expected_ssh["enabled"], actual_ssh["enabled"])]

    if expected_ssh["enabled"]:
        results.append(compare_setting("SSH version", expected_ssh["version"], actual_ssh["version"]))

    expected_logging = intended["logging"]["timestamps"]
    actual_logging = actual["logging"]["timestamps"]

    results.append(
        compare_setting(
            "Logging timestamps enabled",
            expected_logging["enabled"],
            actual_logging["enabled"],
        )
    )

    if expected_logging["enabled"]:
        results.append(
            compare_setting(
                "Logging timestamp format",
                expected_logging["format"],
                actual_logging["format"],
            )
        )    
    
    expected_interfaces = intended["interfaces"]   
    actual_interfaces = actual["interfaces"]

    if expected_interfaces["require_descriptions"]:
        for interface, description in expected_interfaces.get("required_descriptions", {}).items():
            settings = actual_interfaces.get(interface)
            actual_description = None

            if settings is not None:
                actual_description = settings["description"] or ""
            
            results.append(compare_setting(f"{interface} description", description, actual_description))
    
    if expected_interfaces["shutdown_unused"]:
        for interface in expected_interfaces.get("unused_interfaces", []):
            settings = actual_interfaces.get(interface, {})

            results.append(compare_setting(f"{interface} shutdown", True, settings.get("shutdown")))

    if "routing" in intended:
        expected_routing = intended["routing"]
        actual_routing = actual.get("routing", {})

        results.append(
            compare_setting(
                "IP routing enabled",
                expected_routing["ip_routing_enabled"],
                actual_routing.get("ip_routing_enabled"),
            )
        )

        parsed_routes = actual_routing.get("static_routes")
        configured_routes = None

        # Only create a set when reliable static route data is available
        if parsed_routes is not None:
            configured_routes = {
                (route["network"], route["next_hop"]) 
                for route in parsed_routes}
        
        for route in expected_routing.get("static_routes", []):
            network = str(IPv4Network(route["network"]))
            next_hop = route["next_hop"]
            route_found = None

            # An empty set means no routes were found, not that data is unavailable
            if configured_routes is not None:
                route_found = (network, next_hop) in configured_routes

            results.append(
                compare_setting(
                    f"Static route {network} via {next_hop}",
                    True,
                    route_found,
                )
            )

    if "spanning_tree" in intended:
        expected_mode = intended["spanning_tree"]["mode"]
        actual_mode = actual.get("spanning_tree", {}).get("mode")

        results.append(
            compare_setting("Spanning-tree mode", expected_mode, actual_mode)
        )

    if "trunking" in intended:
        allow_negotiation = intended["trunking"]["allow_dynamic_negotiation"]
        negotiation_by_port = actual.get("trunking", {}).get(
            "negotiation_by_port", {}
        )

        if not allow_negotiation:
            if not negotiation_by_port:
                results.append(
                    compare_setting("Trunk negotiation", False, None)
                )

            for port, negotiation_enabled in negotiation_by_port.items():
                results.append(
                    compare_setting(
                        f"{port} trunk negotiation",
                        False,
                        negotiation_enabled,
                    )
                )

    expected_access = intended["remote_access"]
    vty_ranges = actual["remote_access"]

    if not vty_ranges:
        results.append(compare_setting("VTY configuration", "At least one parsed range", None))
        return results
    
    expected_protocols = sorted(set(expected_access["allowed_protocols"]))
    expected_timeout = (
        expected_access["timeout_minutes"],
        expected_access["timeout_seconds"],
    )

    for line_range, settings in vty_ranges.items():
        protocols = settings["allowed_protocols"]
        if protocols is not None:
            protocols = sorted(set(protocols))
        
        timeout = None
        if settings["timeout_minutes"] is not None and settings["timeout_seconds"] is not None:
            timeout = (settings["timeout_minutes"], settings["timeout_seconds"])

        results.append(compare_setting(f"VTY {line_range} protocols", expected_protocols, protocols))
        results.append(compare_setting(f"VTY {line_range} timeout", expected_timeout, timeout))

    return results