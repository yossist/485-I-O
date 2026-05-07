from flask import Flask, jsonify, request, render_template
from pymodbus.client import ModbusSerialClient
from pymodbus.exceptions import ModbusException

app = Flask(__name__)

client = None
connected = False
config = {"port": "COM3", "baudrate": 9600, "slave_id": 1}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/connect", methods=["POST"])
def connect():
    global client, connected, config
    data = request.json or {}
    config["port"] = data.get("port", config["port"])
    config["baudrate"] = int(data.get("baudrate", config["baudrate"]))
    config["slave_id"] = int(data.get("slave_id", config["slave_id"]))

    try:
        if client:
            client.close()

        client = ModbusSerialClient(
            port=config["port"],
            baudrate=config["baudrate"],
            bytesize=8,
            parity="N",
            stopbits=1,
            timeout=1,
        )
        ok = client.connect()
        connected = ok
        return jsonify({"connected": ok, "config": config})
    except Exception as e:
        connected = False
        return jsonify({"connected": False, "error": str(e)}), 200


@app.route("/api/disconnect", methods=["POST"])
def disconnect():
    global client, connected
    try:
        if client:
            client.close()
    except Exception:
        pass
    client = None
    connected = False
    return jsonify({"connected": False})


@app.route("/api/status")
def status():
    return jsonify({"connected": connected})


@app.route("/api/do", methods=["GET"])
def read_outputs():
    if not client or not connected:
        return jsonify({"error": "Not connected"}), 400
    try:
        result = client.read_coils(address=0, count=8, slave=config["slave_id"])
        if result.isError():
            return jsonify({"error": "Read failed"}), 500
        return jsonify({"outputs": [bool(b) for b in result.bits[:8]]})
    except ModbusException as e:
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/do/<int:channel>", methods=["POST"])
def set_output(channel):
    if not client or not connected:
        return jsonify({"error": "Not connected"}), 400
    if not 1 <= channel <= 8:
        return jsonify({"error": "Channel must be 1-8"}), 400
    try:
        state = request.json.get("state", False)
        result = client.write_coil(address=channel - 1, value=state, slave=config["slave_id"])
        if result.isError():
            return jsonify({"error": "Write failed"}), 500
        return jsonify({"channel": channel, "state": state})
    except ModbusException as e:
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/di", methods=["GET"])
def read_inputs():
    if not client or not connected:
        return jsonify({"error": "Not connected"}), 400
    try:
        result = client.read_discrete_inputs(address=0, count=8, slave=config["slave_id"])
        if result.isError():
            return jsonify({"error": "Read failed"}), 500
        return jsonify({"inputs": [bool(b) for b in result.bits[:8]]})
    except ModbusException as e:
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
