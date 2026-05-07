# Waveshare Modbus RTU IO 8CH

Control the Waveshare Modbus RTU IO 8CH module (8 Digital Inputs / 8 Digital Outputs) via RS485 using Python.

## Hardware

- Waveshare Modbus RTU IO 8CH
- Waveshare USB to RS485/422 Isolated Converter
- Connect: `485 A+` → RS485 `A`, `485 B-` → RS485 `B`, `DGND` → `GND`

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```python
from modbus_io import connect, set_output, read_inputs, read_outputs

client = connect(port="COM3", baudrate=9600, slave_id=1)

set_output(client, channel=1, state=True)   # Turn ON DO1
set_output(client, channel=1, state=False)  # Turn OFF DO1

read_inputs(client)   # Read DI1-DI8
read_outputs(client)  # Read DO1-DO8

client.close()
```

## DO / DI Address Map

| Channel | Coil Address |
|---------|-------------|
| DO1     | 0x0000      |
| DO2     | 0x0001      |
| ...     | ...         |
| DO8     | 0x0007      |

## Default Settings

| Parameter    | Value |
|-------------|-------|
| Baud Rate   | 9600  |
| Data Bits   | 8     |
| Parity      | None  |
| Stop Bits   | 1     |
| Slave ID    | 1     |
