"""
Waveshare Modbus RTU IO 8CH - Control Digital Outputs
Requires: pip install pymodbus
"""

from pymodbus.client import ModbusSerialClient


def connect(port="COM3", baudrate=9600, slave_id=1):
    client = ModbusSerialClient(
        port=port,
        baudrate=baudrate,
        bytesize=8,
        parity="N",
        stopbits=1,
        timeout=1,
    )
    client.connect()
    return client


def set_output(client, channel: int, state: bool, slave_id=1):
    """
    channel: 1-8
    state: True = ON, False = OFF
    """
    if not 1 <= channel <= 8:
        raise ValueError("Channel must be between 1 and 8")
    result = client.write_coil(address=channel - 1, value=state, slave=slave_id)
    if result.isError():
        print(f"Error setting DO{channel}")
    else:
        status = "ON" if state else "OFF"
        print(f"DO{channel} -> {status}")


def read_inputs(client, slave_id=1):
    """Read all 8 digital inputs (DI1-DI8)"""
    result = client.read_discrete_inputs(address=0, count=8, slave=slave_id)
    if result.isError():
        print("Error reading inputs")
        return None
    for i, bit in enumerate(result.bits[:8]):
        print(f"DI{i+1}: {'ON' if bit else 'OFF'}")
    return result.bits[:8]


def read_outputs(client, slave_id=1):
    """Read current state of all 8 digital outputs (DO1-DO8)"""
    result = client.read_coils(address=0, count=8, slave=slave_id)
    if result.isError():
        print("Error reading outputs")
        return None
    for i, bit in enumerate(result.bits[:8]):
        print(f"DO{i+1}: {'ON' if bit else 'OFF'}")
    return result.bits[:8]


if __name__ == "__main__":
    # --- Configuration ---
    PORT = "COM3"       # Change to your COM port
    BAUDRATE = 9600
    SLAVE_ID = 1

    client = connect(port=PORT, baudrate=BAUDRATE, slave_id=SLAVE_ID)

    # Turn ON DO1
    set_output(client, channel=1, state=True, slave_id=SLAVE_ID)

    # Turn OFF DO1
    # set_output(client, channel=1, state=False, slave_id=SLAVE_ID)

    # Read all inputs
    print("\n--- Digital Inputs ---")
    read_inputs(client, slave_id=SLAVE_ID)

    # Read all outputs
    print("\n--- Digital Outputs ---")
    read_outputs(client, slave_id=SLAVE_ID)

    client.close()
