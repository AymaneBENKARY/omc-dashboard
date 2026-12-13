import streamlit as st
import pandas as pd
import requests
import json
from requests.auth import HTTPBasicAuth
from datetime import datetime
from pyats.async_ import pcall
from deepdiff import DeepDiff

def get_interfaces(host, username, password):

    headers = {
        'Content-Type': 'application/yang-data+json',
        'Accept': 'application/yang-data+json'
    }

    url = f"https://{host}:443/restconf/data/ietf-interfaces:interfaces"
    try:
        response = requests.get(url, headers=headers, auth=HTTPBasicAuth(username, password), verify=False)
        json_data = response.json()["ietf-interfaces:interfaces"]["interface"]
        result = {}
        for interface in json_data:
            if interface["enabled"] == True:
                result[interface["name"]] = "Up"
            else:
                result[interface["name"]] = "Down"
        return result

    except requests.exceptions.ConnectionError:
        return "N/A"
    except requests.exceptions.JSONDecodeError:
        return "No Interfaces Data"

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
    except requests.exceptions.JSONDecodeError:
        return "No Interfaces Data"

def get_host_from_name(name, testbed):
    for device in testbed["devices"]:
        if name == device["name"]:
            return device["host"]

def get_username_from_name(name, testbed):
    for device in testbed["devices"]:
        if name == device["name"]:
            return device["username"]

def get_password_from_name(name, testbed):
    for device in testbed["devices"]:
        if name == device["name"]:
            return device["password"]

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
        return "N/A"
    except requests.exceptions.JSONDecodeError:
        return "No OSPF Data"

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
        return "N/A"

def check_reachability(host, username, password):

    headers = {
        'Content-Type': 'application/yang-data+json',
        'Accept': 'application/yang-data+json'
    }

    url = f"https://{host}:443/restconf/data/Cisco-IOS-XE-device-hardware-oper:device-hardware-data"
    try:
        response = requests.get(url, headers=headers, auth=HTTPBasicAuth(username, password), timeout=(1.5, 3), verify=False)
        if response.status_code == 200:
            return True
        else:
            return False
    except requests.exceptions.RequestException:
        return False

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

@st.fragment
def show_ospf_details(ospf_raw):
    try:
        ospf_tab.caption(f"Area ID: {ospf_raw['area-id']}")
        for ospf_int in ospf_raw['ospf-interface']:

            if "ospf-neighbor" in ospf_int:
                neighbor_id = ospf_int['ospf-neighbor'][0]['neighbor-id']
                neighbor_address = ospf_int['ospf-neighbor'][0]['address']
                neighbor_state = ospf_int['ospf-neighbor'][0]['state']
            else:
                neighbor_id = "No OSPF Neighbors"
                neighbor_address = "No OSPF Neighbors"
                neighbor_state = "No OSPF Neighbors"

            ospf_tab.markdown(f"""
            - Interface {ospf_int['name']}:
                - Status:  {'Up' if ospf_int['enable'] == True else 'Down'}
                - Is Passive:  {'Yes' if ospf_int['passive'] else 'No'}
                - Cost:  {ospf_int['cost']}
                - Hello Interval:  {ospf_int['hello-interval']}
                - Dead Interval: {ospf_int['dead-interval']}
                - Neighbor ID:  {neighbor_id}
                - Neighbor Address:  {neighbor_address}
                - Neighbor State:  {neighbor_state}


            """)
    except TypeError:
        ospf_tab.caption("No OSPF Data Available")

@st.fragment
def show_bgp_details(bgp_raw):
    if "address-families" in bgp_raw and "address-family" in bgp_raw["address-families"] and "bgp-route-vrfs" in bgp_raw:
        router_id = bgp_raw["address-families"]["address-family"][0]["router-id"]
        a_s = bgp_raw["address-families"]["address-family"][0]["local-as"]
        active_vrfs = [vrf["vrf"] for vrf in bgp_raw["bgp-route-vrfs"]["bgp-route-vrf"]]

        bgp_tab.markdown(f"""
                            - Router ID:  {router_id}
                            - AS:  {a_s}
                            - Active VRFs:  {',  '.join(active_vrfs) if isinstance(active_vrfs, list) else active_vrfs}
                        """)
    else:
        bgp_tab.caption("No BGP Data found")

    if "neighbors" in bgp_raw:
        for bgp_neighbor in bgp_raw["neighbors"]["neighbor"]:
            neighbor_id = bgp_neighbor["neighbor-id"]
            neighbor_state = bgp_neighbor["connection"]["state"]
            neighbor_as = bgp_neighbor["as"]
            bgp_tab.markdown(f"""
        - BGP Neighbor {neighbor_id}:
            - State:  {neighbor_state}
            - AS:  {neighbor_as}
        """)
    else:
        bgp_tab.markdown("No BGP neighbor data")

@st.fragment
def show_interfaces_details(interfaces_raw):
    for interface in interfaces_raw:
        if "ietf-ip:ipv4" in interface and "address" in interface["ietf-ip:ipv4"]:
            for address in interface["ietf-ip:ipv4"]["address"]:
                add = address['ip']
                mask = address['netmask']
        else:
            add = "No IPv4 address"
            mask = "No IPv4 netmask"

        if "description" in interface:
            desc = interface['description']
        else:
            desc = "No description"

        if "ietf-ip:ipv6" in interface and "address" in interface["ietf-ip:ipv6"]:
                    for address in interface["ietf-ip:ipv6"]["address"]:
                        add6 = address['ip']
                        mask6 = address['prefix-length']
        else:
            add6 = "No IPv6 address"
            mask6 = "No IPv6 netmask"
        
        with interfaces_tab:
            with st.expander(f"Interface {interface['name']}", expanded=False):
                st.markdown(f"""
            - Status:  {'Up' if interface['enabled'] else 'Down'}
            - IPv4 Address:  {add}
            - IPv4 Netmask:  {mask}
            - IPv6 Address:  {add6}
            - IPv6 Netmask:  {mask6}
            - Description:  {desc}
                """)

@st.fragment
def show_devices_summury(selected_devices, testbed, reachability_map):
    for device in selected_devices:
        host = get_host_from_name(device, testbed)
        username = get_username_from_name(device, testbed)
        password = get_password_from_name(device, testbed)
        if reachability_map[device]:
            interfaces = get_interfaces(host, username, password)
            ospf = get_ospf(host, username, password)
            print(ospf)
            data.append({
                "Name": device,
                "Status": "REACHABLE",
                "Interfaces Status": ",  ".join(f"{intf} is {state}" for intf, state in interfaces.items()),
                "OSPF Neighbors per Interface": ",  ".join(f"{intf}:  {state}" for intf, state in ospf.items()) if ospf != "No OSPF Data" else "No OSPF Data",
                "Uptime": get_uptime(host, username, password)
            }) 
        else:
            data.append({
                "Name": device,
                "Status": "UNREACHABLE",
                "Interfaces Status": "N/A",
                "OSPF Neighbors per Interface": "N/A",
                "Uptime": "N/A"
            })           
    df = pd.DataFrame(data)
    st.dataframe(df)

@st.fragment
def save_snapshot(host, username, password, device_name, type):
    headers = {
        'Content-Type': 'application/yang-data+json',
        'Accept': 'application/yang-data+json'
    }
    url = f"https://{host}:443/restconf/data/Cisco-IOS-XE-native:native"
    try:
        response = requests.get(url, headers=headers, auth=HTTPBasicAuth(username, password), verify=False)
        config_data = response.json()
        if type =="pre":
            st.session_state[f"{device_name}-pre"] = config_data
        if type =="post":
            st.session_state[f"{device_name}-post"] = config_data
    except requests.exceptions.ConnectionError:
        return "N/A"
    except requests.exceptions.JSONDecodeError:
        return "No Config Data"

@st.fragment
def save_baseline(selected_devices, testbed):
    for device in selected_devices:
        host = get_host_from_name(device, testbed)
        username = get_username_from_name(device, testbed)
        password = get_password_from_name(device, testbed)
        if f"{device}-pre" not in st.session_state:
            st.session_state[f"{device}-pre"] = {}
        if reachability_map[device]:
            save_snapshot(host=host, username=username, password=password, device_name=device, type="pre")
            st.toast(f"Saved Baseline for {device}", icon="✅")
        else:
            st.toast(f"{device} Unreachable", icon="⚠️")

@st.fragment
def save_current_config(selected_devices, testbed):
    for device in selected_devices:
        host = get_host_from_name(device, testbed)
        username = get_username_from_name(device, testbed)
        password = get_password_from_name(device, testbed)
        if f"{device}-podt" not in st.session_state:
            st.session_state[f"{device}-podt"] = {}
        if reachability_map[device]:
            save_snapshot(host=host, username=username, password=password, device_name=device, type="post")
            st.toast(f"Saved config for {device}", icon="✅")
        else:
            st.toast(f"{device} Unreachable", icon="⚠️")

@st.fragment
def display_diff(selected_devices):
    for device in selected_devices:
        if f"{device}-pre" not in st.session_state:
            st.session_state[f"{device}-pre"] = {}
        if f"{device}-post" not in st.session_state:
            st.session_state[f"{device}-post"] = {}
        diff = DeepDiff(st.session_state[f"{device}-pre"], st.session_state[f"{device}-post"])
        if diff == {}:
            st.caption(f"- No  configuration differences found for {device}")
        else:
            st.caption(f"- Differences found for {device}:")
            st.write(diff)

@st.fragment
def summury_device_selector(devices_names, key):
    selected_devices = st.multiselect("Select device(s)", 
                                      options=devices_names, 
                                      default=devices_names, 
                                      key=key
                                      )
    return selected_devices

@st.fragment
def diff_device_selector(devices_names, key):
    selected_devices = st.multiselect("Select device(s)", 
                                      options=devices_names, 
                                      default=devices_names, 
                                      key=key
                                      )
    return selected_devices

@st.fragment
def flatten_config(obj) -> dict[str, str]:
    result: dict[str, str] = {}
    stack: list[tuple[str, object]] = [("", obj)]

    while stack:
        prefix, current = stack.pop()

        if isinstance(current, dict):
            for k, v in reversed(list(current.items())):
                path = f"{prefix}.{k}" if prefix else str(k)
                stack.append((path, v))
        elif isinstance(current, list):
            for i in range(len(current) - 1, -1, -1):
                stack.append((f"{prefix}[{i}]", current[i]))
        else:
            result[prefix] = str(current)

    return result

@st.fragment
def diff_native_configs(baseline_native: dict, current_native: dict) -> list[dict]:
    base_flat = flatten_config(baseline_native)
    curr_flat = flatten_config(current_native)

    rows = []
    for path in sorted(set(base_flat) | set(curr_flat)):
        b_val = base_flat.get(path)
        c_val = curr_flat.get(path)

        if b_val is None:
            rows.append({"change": "ADDED", "path": path, "before": "", "after": c_val})
        elif c_val is None:
            rows.append({"change": "REMOVED", "path": path, "before": b_val, "after": ""})
        elif b_val != c_val:
            rows.append({"change": "CHANGED", "path": path, "before": b_val, "after": c_val})

    return rows

@st.fragment
def render_config_diff(baseline_native: dict, current_native: dict, device_name):
    diffs = diff_native_configs(baseline_native, current_native)

    if not diffs:
        st.success("No configuration changes detected between baseline and current snapshot.")
        return

    df = pd.DataFrame(diffs)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Changes", len(df))
    c2.metric("Added", int((df["change"] == "ADDED").sum()))
    c3.metric("Changed", int((df["change"] == "CHANGED").sum()))
    c4.metric("Removed", int((df["change"] == "REMOVED").sum()))

    filter_types = st.multiselect(
        "Filter change type",
        options=["ADDED", "CHANGED", "REMOVED"],
        default=["ADDED", "CHANGED", "REMOVED"],
        key=f"diff_change_type_filter_{device_name}",
    )
    search_term = st.text_input("Filter path or value", value="", key=f"diff_search_input_{device_name}").strip().lower()

    filtered = df[df["change"].isin(filter_types)]
    if search_term:
        mask = (
            filtered["path"].str.lower().str.contains(search_term, na=False)
            | filtered["before"].str.lower().str.contains(search_term, na=False)
            | filtered["after"].str.lower().str.contains(search_term, na=False)
        )
        filtered = filtered[mask]

    st.dataframe(filtered, use_container_width=True, hide_index=True)

    with st.expander("Inspect Raw Baseline vs. Current JSON"):
        col_left, col_right = st.columns(2)
        with col_left:
            st.caption("Baseline (`Cisco-IOS-XE-native:native`)")
            st.json(baseline_native, expanded=False)
        with col_right:
            st.caption("Current (`Cisco-IOS-XE-native:native`)")
            st.json(current_native, expanded=False)

st.title("OMC/NOC Dashboard")
############################################## Selection of Testbed File ##############################################
with st.container(border=True):
    st.header("Upload Testbed File")
    uploaded_file = st.file_uploader("Upload a testbed file that contains divces names and credentials", type=["json"])
if uploaded_file is not None:
    testbed = json.load(uploaded_file)
    devices_list = [{"name": device["name"], "host": device["host"], "user": device["username"], "pass": device["password"]} for device in testbed["devices"]]
    devices_names = [device["name"] for device in testbed["devices"]]
    reachability_results = pcall(check_reachability,iargs=[(d["host"], d["user"], d["pass"]) for d in devices_list])
    reachability_map = {d["name"]: is_up for d, is_up in zip(devices_list, reachability_results)}

    if st.session_state.get("last_uploaded_id") != uploaded_file.file_id:
        st.toast(f"Found {len(testbed["devices"])} devices in testbed", icon="✅")
        st.session_state.last_uploaded_id = uploaded_file.file_id
################################################### Fleet Overview #################################################
    with st.container(border=True):
        st.header("Fleet Overview")
        data = []
        selected_devices = summury_device_selector(devices_names, "summury_multiselect")
        if st.button("Get/Refresh Data"):
            show_devices_summury(selected_devices, testbed, reachability_map)
################################################ Device Inspector ##############################################  
    with st.container(border=True):
        st.header("Device Inspector")
        selected_device = st.selectbox("Select a device to view details", options=selected_devices)
        if selected_device:
            host = get_host_from_name(selected_device, testbed)
            username = get_username_from_name(selected_device, testbed)
            password = get_password_from_name(selected_device, testbed)
            interfaces_tab, ospf_tab, bgp_tab = st.tabs(["Interfaces", "OSPF", "BGP"])
            if reachability_map[selected_device]:
############################################### Interfaces Tab ##############################################
                interfaces_raw = get_interfaces_raw(host=host, username=username, password=password)
                show_interfaces_details(interfaces_raw)
################################################ OSPF Tab ##############################################
                ospf_raw = get_ospf_raw(host=host, username=username, password=password)
                show_ospf_details(ospf_raw)
################################################ BGP Tab ##############################################
                try:
                    bgp_raw = get_bgp_raw(host=host, username=username, password=password)
                    show_bgp_details(bgp_raw)
                except KeyError:
                    bgp_tab.caption("No BGP neighbors found")
#########################################################################################################
            else:
                interfaces_tab.caption("Device is unreachable")
                ospf_tab.caption("Device is unreachable")
                bgp_tab.caption("Device is unreachable")
################################################ Configuration & State Diff ##############################################
    with st.container(border=True):
        st.header("Configuration & State Diff")
        selected_devices = diff_device_selector(devices_names, "diff_multiselect")
        
        with st.container(horizontal=True):
            btn1 = st.button("Save Baseline", key=f"get baseline")
            btn2 = st.button("Save Current", key=f"get current config")
            btn3 = st.button("Compare Configuration", key="get diff")
        
        if btn1:
            save_baseline(selected_devices, testbed)

        if btn2:
            save_current_config(selected_devices, testbed)

        if btn3:
            
            devices_tabs = st.tabs(selected_devices)
            for device, tab in zip(selected_devices, devices_tabs):
                with tab:
                    st.subheader(f"{device}:")
                    if f"{device}-pre" not in st.session_state:
                        st.session_state[f"{device}-pre"] = {}
                    if f"{device}-post" not in st.session_state:
                        st.session_state[f"{device}-post"] = {}
                    render_config_diff(st.session_state[f"{device}-pre"], st.session_state[f"{device}-post"], device)
                



else:
    st.session_state.last_uploaded_id = None