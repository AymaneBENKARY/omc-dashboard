from genie.testbed import load
from pyats.async_ import pcall


devices = list(load("testbed.yaml").devices.values())

data = []

for device in devices:
    device.connect(log_stdout=False)
    parsed = device.parse("show ip ospf neighbor detail")
    data.append(parsed)

print(data[2])

