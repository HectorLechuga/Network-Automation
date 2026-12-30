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

def execute_show_command(connection, command):
    output = connection.send_command(command)

    error_messages = (
        "% Invalid input",
        "% Incomplete command",
        "% Ambiguous command"
    )

    for line in output.splitlines():
        if line.strip().startswith(error_messages):
            raise ValueError(f"Device rejected command: {command}")
    
    return output

def collect_device_configuration(connection, device):
    role = device["role"]

    commands = (COMMON_CONFIG_COMMANDS + ROLE_CONFIG_COMMANDS.get(role, []))

    configuration = {}

    for command in commands:
        configuration[command] = execute_show_command(connection, command)
    
    return configuration

def collect_running_config(connection):
    return execute_show_command(connection, "show running-config")