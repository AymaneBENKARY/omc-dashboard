from genie.testbed import load
from pyats.async_ import pcall
import streamlit as st
import pandas as pd

# def parse_device_command(hostname, command):
    
#     testbed = load(path.join(path.dirname(__file__), "testbed.yaml"))
#     device = testbed.devices[hostname]
#     device.connect(log_stdout=False)
#     parsed = device.parse(command)
#     return parsed

# def parse_command(device):
#     device.connect(log_stdout=False)
#     return device.name, device.parse("show version")

# def get_version(device):
#     device.connect(log_stdout=False)
#     parsed = device.parse("show version")
#     return parsed["version"]["version_short"]

def get_device_version(testbed, device_names, data):

    for device_name in device_names:
        device = testbed.devices[device_name]
        device.connect(log_stdout=False)
        versions = device.parse("show version")
        data.append({
            "Device": device_name,
            "Version": versions["version"]["version_short"]
        })




st.title("OMC/NOC Dashboard")
st.caption("For Telemetry & Triage")

st.divider()

st.caption("Select a file")
uploaded_file = st.file_uploader("Upload a testbed file", type=["yml", "yaml"])
if uploaded_file is not None:
    st.caption("File uploaded")
    testbed = load(uploaded_file)
    devices = list(testbed.devices.values())
    devices_names = [device.name for device in devices]

    if st.session_state.get("last_uploaded_id") != uploaded_file.file_id:
        st.toast(f"Found {len(devices)} devices in testbed", icon="✅")
        st.session_state.last_uploaded_id = uploaded_file.file_id

    st.divider()

    selected_devices = st.multiselect("Select devices to parse", options=devices_names, default=devices_names)
    data = []
    if st.button("Refresh/Get Data"):
        get_device_version(testbed, selected_devices, data)
        df = pd.DataFrame(data)
        st.dataframe(df)

else:
    st.session_state.last_uploaded_id = None



    










# tab_select, tab_main = st.tabs(["Select File", "Main"])
# with tab_select:
#     st.caption("Select a file")
#     uploaded_file = st.file_uploader("Upload a testbed file", type=["yml", "yaml"])
#     if uploaded_file is not None:
#         st.caption("file uploaded")
#         devices = list(load(uploaded_file).devices.values())
#         st.write(f"Found {len(devices)} devices in the testbed:")
#         for device in devices:
#             st.write(f"- {device.name} (mgnt IP: {device.connections.cli.ip})")
        
    
# with tab_main:
#     st.caption("This is main")
#     # devices = list(load(uploaded_file).devices.values())
#     selected_devices = st.multiselect("Select devices to parse", options=devices, default=devices)
#     if st.button("Refresh/Get Data"):
#         data = []
#         for device in selected_devices:
#             try:
#                 name, parsed = parse_command(device)
#                 data.append({"Device": name, "Parsed Output": parsed["version"]["version_short"]})
#             except Exception as e:
#                 st.error(f"Error parsing command for device {device.name}: {e}")
#         df = pd.DataFrame(data)
#         st.dataframe(df)





# if __name__ == "__main__":

#     devices = list(load("testbed.yaml").devices.values())

#     command = "show version"
#     print(dict(pcall(parse_command, device=devices)))








    
