import requests
from requests.auth import HTTPBasicAuth
from pprint import pprint
import json
import os
from datetime import datetime
from rich.console import Console
from pathlib import Path
from rich.markdown import Markdown

def get_interfaces_raw(host, username, password):

    headers = {
        'Content-Type': 'application/yang-data+json',
        'Accept': 'application/yang-data+json'
    }

    url = f"https://{host}:443/restconf/data/ietf-interfaces:interfaces"
    try:
        response = requests.get(url, headers=headers, auth=HTTPBasicAuth(username, password), verify=False)
        json_data = response.json()["ietf-interfaces:interfaces"]["interface"]

        return json_data

    except requests.exceptions.ConnectionError:
        return "N/A"

def create_interface(host, username, password, int_name, int_add):
    headers = {
            'Content-Type': 'application/yang-data+json',
            'Accept': 'application/yang-data+json'
        }
    url = f"https://{host}:443/restconf/data/ietf-interfaces:interfaces"
    payload = json.dumps({
        "ietf-interfaces:interface": {
            "name": f"{int_name}",
            "description": "Loopback added with RESTCONF",
            "type": "iana-if-type:softwareLoopback",
            "enabled": True,
            "ietf-ip:ipv4": {
                "address": [
                    {
                    "ip": f"{int_add}",
                    "netmask": "255.255.255.255"
                    }
                ]
            }
        }
    })

    response = requests.post(url=url, headers=headers, data=payload, auth=HTTPBasicAuth(username, password), verify=False)

    return response.status_code

def get_ospf(host, username, password):

    headers = {
        'Content-Type': 'application/yang-data+json',
        'Accept': 'application/yang-data+json'
    }

    url = f"https://{host}:443/restconf/data/Cisco-IOS-XE-ospf-oper:ospf-oper-data/ospf-state/ospf-instance"
    try:
        response = requests.get(url, headers=headers, auth=HTTPBasicAuth(username, password), verify=False)
        ospf_data = response.json()['Cisco-IOS-XE-ospf-oper:ospf-instance'][0]['ospf-area'][0]['ospf-interface']
        result = {}
        for int in ospf_data:
            if "ospf-neighbor" in int:
                result[int["name"]] = len(int["ospf-neighbor"])
            else:
                result[int["name"]] = 0
        return result
    except requests.exceptions.ConnectionError:
        return {"error": "Host Unreachable"}
    except requests.exceptions.JSONDecodeError:
        return "No OSPF Data"

def get_bgp_raw(host, username, password):

    headers = {
        'Content-Type': 'application/yang-data+json',
        'Accept': 'application/yang-data+json'
    }

    url = f"https://{host}:443/restconf/data/Cisco-IOS-XE-bgp-oper:bgp-state-data"
    try:
        response = requests.get(url, headers=headers, auth=HTTPBasicAuth(username, password), verify=False)
        return response.json()['Cisco-IOS-XE-bgp-oper:bgp-state-data']
    except requests.exceptions.ConnectionError:
        return {"error": "Host Unreachable"}

def get_uptime(host, username, password):

    headers = {
        'Content-Type': 'application/yang-data+json',
        'Accept': 'application/yang-data+json'
    }

    url = f"https://{host}:443/restconf/data/Cisco-IOS-XE-device-hardware-oper:device-hardware-data/device-hardware/device-system-data"
    try:
        boot_time = requests.get(url + "/boot-time", headers=headers, auth=HTTPBasicAuth(username, password), verify=False).json()['Cisco-IOS-XE-device-hardware-oper:boot-time']
        current_time = requests.get(url + "/current-time", headers=headers, auth=HTTPBasicAuth(username, password), verify=False).json()['Cisco-IOS-XE-device-hardware-oper:current-time']
        boot = datetime.fromisoformat(boot_time)
        current = datetime.fromisoformat(current_time)
        uptime = current - boot
        total_seconds = int(uptime.total_seconds())
        days, rem = divmod(total_seconds, 86400)
        hours, rem = divmod(rem, 3600)
        minutes, seconds = divmod(rem, 60)
        return f"{days}d {hours}h {minutes}m {seconds}s"

    except requests.exceptions.ConnectionError:
        return {"error": "Host Unreachable"}

def get_capabilities(host, username, password):

    headers = {
        'Content-Type': 'application/yang-data+json',
        'Accept': 'application/yang-data+json'
    }

    url = f"https://{host}:443/restconf/data/ietf-restconf-monitoring:restconf-state"
    try:
        response = requests.get(url, headers=headers, auth=HTTPBasicAuth(username, password), verify=False)
        json_data = response.json()
        pretty_json = json.dumps(json_data, indent=4)
        return pretty_json
    except requests.exceptions.ConnectionError:
        return {"error": "Host Unreachable"}

def check_reachebility(host, username, password):

    headers = {
        'Content-Type': 'application/yang-data+json',
        'Accept': 'application/yang-data+json'
    }

    url = f"https://{host}:443/restconf/data/Cisco-IOS-XE-device-hardware-oper:device-hardware-data"
    try:
        response = requests.get(url, headers=headers, auth=HTTPBasicAuth(username, password), verify=False)
        if response.status_code == 200:
            return "HEALTHY"
        else:
            return "UNREACHABLE"
    except requests.exceptions.ConnectionError:
        return "UNREACHABLE"

def get_ospf_raw(host, username, password):

    headers = {
        'Content-Type': 'application/yang-data+json',
        'Accept': 'application/yang-data+json'
    }

    url = f"https://{host}:443/restconf/data/Cisco-IOS-XE-ospf-oper:ospf-oper-data/ospf-state/ospf-instance"
    try:
        response = requests.get(url, headers=headers, auth=HTTPBasicAuth(username, password), verify=False)
        ospf_data = response.json()['Cisco-IOS-XE-ospf-oper:ospf-instance'][0]['ospf-area'][0]
        return ospf_data
    except requests.exceptions.ConnectionError:
        return "N/A"
    except requests.exceptions.JSONDecodeError:
        return "No OSPF Data"

def save_config_snapshot(host, username, password, snapshot_name):
    headers = {
        'Content-Type': 'application/yang-data+json',
        'Accept': 'application/yang-data+json'
    }

    url = f"https://{host}:443/restconf/data/Cisco-IOS-XE-native:native"
    try:
        response = requests.get(url, headers=headers, auth=HTTPBasicAuth(username, password), verify=False)
        config_data = response.json()
        file_path = Path(__file__).resolve().parent / (snapshot_name + ".json")
        with open(file_path, "w") as f:
            json.dump(config_data, f, indent=4)
        return f"Snapshot {snapshot_name} saved successfully."
    except requests.exceptions.ConnectionError:
        return "N/A"
    except requests.exceptions.JSONDecodeError:
        return "No Config Data"

if __name__ == "__main__":

    host = "clab-lab-csr1"
    username = "admin"
    password = "admin"


    save_config_snapshot(host=host, username=username, password=password, snapshot_name="snapshot1")

    # ospf_raw = get_ospf_raw(host=host, username=username, password=password)


    # print(f"Area ID: {ospf_raw['area-id']}")


    # for ospf_int in ospf_raw['ospf-interface']:

    #     if "ospf-neighbor" in ospf_int:
    #         neighbor_id = ospf_int['ospf-neighbor'][0]['neighbor-id']
    #         neighbor_address = ospf_int['ospf-neighbor'][0]['address']
    #         neighbor_state = ospf_int['ospf-neighbor'][0]['state']
    #     else:
    #         neighbor_id = "No OSPF Neighbors"
    #         neighbor_address = "No OSPF Neighbors"
    #         neighbor_state = "No OSPF Neighbors"

        

    #     console = Console()
    #     md_text = f"""
    #     - Interface {ospf_int['name']}:
    #         - Status: {'Up' if ospf_int['enable'] == True else 'Down'}
    #         - Is Passive: {'Yes' if ospf_int['passive'] else 'No'}
    #         - Cost: {ospf_int['cost']}
    #         - Hello Interval: {ospf_int['hello-interval']}
    #         - Dead Interval: {ospf_int['dead-interval']}
    #         - Neighbor ID: {neighbor_id}
    #         - Neighbor Address: {neighbor_address}
    #         - Neighbor State: {neighbor_state}


    #     """
    #     console.print(Markdown(md_text))

    # bgp = get_bgp_raw(host=host, username=username, password=password)

    # if "address-families" in bgp and "address-family" in bgp["address-families"] and "bgp-route-vrfs" in bgp:
    #     router_id = bgp["address-families"]["address-family"][0]["router-id"]
    #     a_s = bgp["address-families"]["address-family"][0]["local-as"]
    #     active_vrfs = [vrf["vrf"] for vrf in bgp["bgp-route-vrfs"]["bgp-route-vrf"]]
    # else:
    #     router_id = "No Router ID"
    #     a_s = "No AS"
    #     active_vrfs = "No Active VRFs"

    # console = Console()
    # md_text = f"""
    # - BGP Summury:
    #     - Router ID: {router_id}
    #     - AS: {a_s}
    #     - Active VRFs: {', '.join(active_vrfs) if isinstance(active_vrfs, list) else active_vrfs}
    # """
    # console.print(Markdown(md_text))

    # for bgp_neighbor in bgp["neighbors"]["neighbor"]:
    #     neighbor_id = bgp_neighbor["neighbor-id"]
    #     neighbor_state = bgp_neighbor["session-state"]
    #     neighbor_as = bgp_neighbor["as"]
    #     console = Console()
    #     md_text = f"""
    # - BGP Neighbor {neighbor_id}:
    #     - State: {neighbor_state}
    #     - AS: {neighbor_as}
    #     """
    #     console.print(Markdown(md_text))




    # ospf_raw = get_ospf_raw(host=host, username=username, password=password)


    # print(f"Area ID: {ospf_raw['area-id']}")


    # for ospf_int in ospf_raw['ospf-interface']:

    #     if "ospf-neighbor" in ospf_int:
    #         neighbor_id = ospf_int['ospf-neighbor'][0]['neighbor-id']
    #         neighbor_address = ospf_int['ospf-neighbor'][0]['address']
    #         neighbor_state = ospf_int['ospf-neighbor'][0]['state']
    #     else:
    #         neighbor_id = "No OSPF Neighbors"
    #         neighbor_address = "No OSPF Neighbors"
    #         neighbor_state = "No OSPF Neighbors"

        

    #     console = Console()
    #     md_text = f"""
    #     - Interface {ospf_int['name']}:
    #         - Status: {'Up' if ospf_int['enable'] == True else 'Down'}
    #         - Is Passive: {'Yes' if ospf_int['passive'] else 'No'}
    #         - Cost: {ospf_int['cost']}
    #         - Hello Interval: {ospf_int['hello-interval']}
    #         - Dead Interval: {ospf_int['dead-interval']}
    #         - Neighbor ID: {neighbor_id}
    #         - Neighbor Address: {neighbor_address}
    #         - Neighbor State: {neighbor_state}


    #     """
    #     console.print(Markdown(md_text))

        




    # interfeces = get_interfaces_raw(host=host, username=username, password=password)
    # for interface in interfeces:
    #     if "ietf-ip:ipv4" in interface and "address" in interface["ietf-ip:ipv4"]:
    #         for address in interface["ietf-ip:ipv4"]["address"]:
    #             add = address['ip']
    #             mask = address['netmask']
    #     else:
    #         add = "No IPv4 address"
    #         mask = "No IPv4 netmask"

    #     if "description" in interface:
    #         desc = interface['description']
    #     else:
    #         desc = "No description"

    #     if "ietf-ip:ipv6" in interface and "address" in interface["ietf-ip:ipv6"]:
    #                 for address in interface["ietf-ip:ipv6"]["address"]:
    #                     add6 = address['ip']
    #                     mask6 = address['prefix-length']
    #     else:
    #         add6 = "No IPv6 address"
    #         mask6 = "No IPv6 netmask"
        
    #     console = Console()
    #     md_text = f"""

    #     - {interface['name']}:
        
    #         - Status: {'Up' if interface['enabled'] else 'Down'}
    #         - IPv4 Address: {add}
    #         - IPv4 Netmask: {mask}
    #         - IPv6 Address: {add6}
    #         - IPv6 Netmask: {mask6}
    #         - Description: {desc}

    #     """
    #     console.print(Markdown(md_text))



    # interfeces = get_interfaces_raw(host=host, username=username, password=password)
    # for interface in interfeces:
    #     print(f"Interface {interface['name']} is {'Up' if interface['enabled'] else 'Down'}")
    #     print(f"Interface {interface['name']} has the following IP addresses:")
    #     if "ietf-ip:ipv4" in interface and "address" in interface["ietf-ip:ipv4"]:
    #         for address in interface["ietf-ip:ipv4"]["address"]:
    #             print(f"- {address['ip']}/{address['netmask']}")

    



    # host = os.getenv('HOST')
    # username = os.getenv('USERNAME')
    # password = os.getenv('PASSWORD')

    # create_interface(host=host, username=username, password=password, int_name="Loopback99", int_add="99.99.99.99")

    # interfaces = get_interfaces(host=host, username=username, password=password)

    # pprint(interfaces)

    # print("The interfaces are:")
    # print("--------------------")
    # for interface in interfaces['ietf-interfaces:interfaces']['interface']:
    #     print(f"- Name: {interface['name']} | Status: {interface['enabled']}")


    # ospf_data = get_ospf(host=host, username=username, password=password)['Cisco-IOS-XE-ospf-oper:ospf-instance'][0]['ospf-area'][0]['ospf-interface']
    # pretty_capabilities = json.dumps(capabilities, indent=4)
    # print(pretty_capabilities)
    

    # for int in ospf_data:
    #     neighbors_count = 0
    #     if "ospf-neighbor" in int:
    #         print(f"Interface {int["name"]} has {len(int["ospf-neighbor"])} OSPF neighbors")
    #         neighbors_count += 1
    #     else:
    #         print(f"Interface {int["name"]} has 0 OSPF neighbors")

    # print(f"Total interfaces with OSPF neighbors: {neighbors_count}")

    # print(get_ospf(host=host, username=username, password=password))
    