common_commands = [
    "show version",
    "show ip int br"
]

role_commands = {
    "router": [
        "show ip route",
        "show ip protocols"
    ],
    "switch": [
        "show vlan brief",
        "show interfaces trunk",
        "show spanning-tree"
    ]
}

def collect_device_information(connection, device):
    role = device["role"]

    commands = common_commands + role_commands.get(role, [])

    results = {}

    for command in commands:
        results[command] = connection.send_command(command)
        
        return results