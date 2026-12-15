# OMC / NOC Telemetry & Snapshot Diff Dashboard

An interactive dashboard (made by Streamlit) for monitoring network devices over **RESTCONF** and comparing configuration snapshots during maintenance or troubleshooting windows. Built and tested against Cisco **CSR1000v** routers running in **Containerlab** on Ubuntu Server.

## Dashboard Preview

![OMC Dashboard showing testbed upload, Fleet Overview, Device Inspector, and Configuration & State Diff](screenshots/dashboard-screenshot-1.png)

## Key Features

* **Testbed Upload:** Load a JSON testbed definition containing target devices.
* **Fleet Overview:** Filter active nodes (`csr1`, `csr2`, etc.) and inspect fleet status at a glance.
* **Device Inspector:** Select a router and switch across **Interfaces**, **OSPF**, and **BGP** views to check interface states, IP addresses, masks, descriptions, routing adjacencies, peers, and VRF/RD route data.
* **Snapshot Diff (Maintenance Window Checks):**
  * Capture a baseline snapshot per device (`Save Baseline`).
  * Capture a configuaration post-opeartion (`Save Current`), and compare current state against the baseline (`Compare Configuration`).
  * View summary counters (**Total Changes**, **Added**, **Changed**, **Removed**), filter by change type (`ADDED`, `CHANGED`, `REMOVED`) or path/value text, inspect flattened `Cisco-IOS-XE-native:native` diffs, and expand raw JSON payloads.
* **Rerun Isolation:** Uses `@st.fragment` and `st.session_state` so UI interactions and diff filtering stay responsive without full-app reloads.

## Architecture & Lab Setup

* **Control / UI:** Python + Streamlit (`streamlit_app.py`)
* **Emulation:** Containerlab on native Ubuntu Server with `cisco_csr1000v` (`vrnetlab`) nodes

> **Note on CSR1000v Management IPs in Containerlab:** Containerlab assigns a container management IP on the `clab` management network (for example, `172.20.20.2`), while `GigabitEthernet1` inside the nested CSR1000v VM may show an internal `10.0.0.15` (`TFTP`) address in `show ip interface brief`. Use the Containerlab management IP for SSH and RESTCONF polling, and keep lab/data-plane addressing on `GigabitEthernet2+` and `Loopback` interfaces.

## Quick Start

### 1. Clone and Install Dependencies

```bash
git clone https://github.com/AymaneBENKARY/omc-dashboard
cd omc-dashboard
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Deploy the Containerlab Topology (Optional / Local Lab)

```bash
sudo clab deploy -t topology/csr-lab.clab.yml
```

### 3. Run the Streamlit Dashboard

```bash
streamlit run streamlit_app.py
```
Once the app opens:

1. Upload your testbed JSON file under Upload Testbed File.
2. See devices summury at a glance in Fleet Overview and inspect per-router state under Device Inspector.
3. Click Save Baseline in Configuration & State Diff, make or simulate configuration changes, and click Compare Configuration to review diffs.

## Project Structure

* `streamlit_app.py` — Main Streamlit application, RESTCONF polling, state/diff logic, and UI fragments.
* `topology/csr-lab.clab.yml` — Sample Containerlab topology with CPU limits/pinning for CSR1000v nodes.
* `testbed/testbed.example.json` — Example testbed schema (sanitized)(replace hostand credentials with yours).
* `requirements.txt` — Python dependencies (streamlit, pandas, requests, etc.).
* `.streamlit/config.toml` — Default Streamlit theme and UI configuration.
* `screenshots/` — Dashboard screenshots.
