COMMON_CONFIG_COMMANDS = [
    "show running-config",
    "show running-config all",
    "show ip ssh",
    "show ip int br",
    "show int description"
]

ROLE_CONFIG_COMMANDS = {
    "router": [
        "show ip route"
    ],
    "switch": [
        "show spanning-tree summ",
        "show int switchport"
    ]
}

def collect_device_configuration(connection, device):
    role = device["role"]

    commands = (COMMON_CONFIG_COMMANDS + ROLE_CONFIG_COMMANDS.get(role, []))

    configuration = {}

    for command in commands:
        output = connection.send_command(command)

        error_messages = (
            "% Invalid input",
            "% Incomplete command",
            "% Ambiguous command",
        )
        
        for line in output.splitlines():
            if line.strip().startswith(error_messages):
                raise ValueError(f"Device rejected command: {command}")

        configuration[command] = output

    return configuration