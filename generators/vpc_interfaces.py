import logging

from infrahub_sdk.generator import InfrahubGenerator

#   In this Generator: We want to automatically assign physical interfaces to VPC interfaces
#   based on the devices in the VPC domain and available interfaces


class VPCInterfacesGenerator(InfrahubGenerator):
    async def generate(self, data: dict) -> None:
        log = logging.getLogger("infrahub.tasks")
        # Extract the VPC interfaces from the query data
        vpc_interfaces = data["AciVpcInterface"]["edges"]

        for vpc_interface in vpc_interfaces:
            node = vpc_interface["node"]
            vpc_id = node["id"]
            vpc_typename = node["__typename"]
            vpc_name = node["computed_name"]["value"]
            vpc_domain = node["vpc_domain"]["node"]
            domain_devices = vpc_domain["devices"]["edges"]

            # TODO - check status of vpc interface
            # more ?
            # Skip if VPC interface already has members/interface assigned
            has_members = (vpc_typename == "AciVpcInterfacePair" and
                          node.get("members", {}).get("edges", []))
            has_interface = (vpc_typename == "AciVpcInterfaceSingle" and
                            node.get("interface", {}).get("node"))

            if has_members or has_interface:
                log.info(f"VPC {vpc_name} already has interfaces assigned, skipping")
                continue

            # Find available interfaces from devices in the VPC domain
            available_interfaces = []
            for device in domain_devices:
                device_node = device["node"]
                device_name = device_node["name"]["value"]

                for interface in device_node["interfaces"]["edges"]:
                    interface_node = interface["node"]
                    # Check if interface is not already assigned to a VPC interface
                    if not interface_node.get("vpc_interface", {}).get("node"):
                        # Check if interface is available (not maintenance/disabled)
                        interface_status = interface_node.get("status", {}).get("value", "active")
                        if interface_status in ["active", "free"]:
                            available_interfaces.append({
                                "id": interface_node["id"],
                                "name": interface_node["name"]["value"],
                                "hfid": interface_node["hfid"],
                                "device": device_name
                            })

            # Only proceed if we have available interfaces
            if not available_interfaces:
                log.warning(f"No available interfaces found for VPC {vpc_name}")
                continue

            # Assign interfaces based on VPC type
            if vpc_typename == "AciVpcInterfacePair":
                # For pair, we need at least 2 interfaces, preferably from different devices
                if len(available_interfaces) >= 2:
                    # Try to get interfaces from different devices
                    devices_with_interfaces = {}
                    for iface in available_interfaces:
                        device = iface["device"]
                        if device not in devices_with_interfaces:
                            devices_with_interfaces[device] = []
                        devices_with_interfaces[device].append(iface)

                    selected_interfaces = []
                    # Pick one interface from each of the first two devices
                    device_list = list(devices_with_interfaces.keys())
                    if len(device_list) >= 2:
                        selected_interfaces.extend([
                            devices_with_interfaces[device_list[0]][0],
                            devices_with_interfaces[device_list[1]][0]
                        ])
                    else:
                        # Fallback: just take first two available interfaces
                        selected_interfaces = available_interfaces[:2]

                    # Update the VPC interface with the members
                    members_data = [iface["id"] for iface in selected_interfaces]
                    # Update the VPC interface
                    obj = await self.client.get(kind="AciVpcInterfacePair", id=vpc_id)
                    await obj.add_relationships(
                        relation_to_update="members", related_nodes=members_data
                    )

                    log.info(f"Assigned interfaces {[iface['hfid'] for iface in selected_interfaces]} to VPC Pair {vpc_name}")

            elif vpc_typename == "AciVpcInterfaceSingle":
                # For single, we just need one interface
                selected_interface = available_interfaces[0]
                # Update the VPC interface
                obj = await self.client.get(kind="AciVpcInterfaceSingle", id=vpc_id)
                obj.interface = selected_interface["id"]
                await obj.save()

                log.info(f"Assigned interface {selected_interface['hfid']} to VPC Single {vpc_name}")
