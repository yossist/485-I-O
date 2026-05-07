from flask import Flask, jsonify, request, render_template
from pymodbus.client import ModbusSerialClient

app = Flask(__name__)

client = None
config = {"port": "COM3", "baudrate": 9600, "slave_id": 1}


def get_client():
    return client


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/connect", methods=["POST"])
def connect():
    global client, config
    data = request.json or {}
    config["port"] = data.get("port", config["port"])
    config["baudrate"] = int(data.get("baudrate", config["baudrate"]))
    config["slave_id"] = int(data.get("slave_id", config["slave_id"]))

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
    return jsonify({"connected": ok, "config": config})


@app.route("/api/disconnect", methods=["POST"])
def disconnect():
    global client
    if client:
        client.close()
        client = None
    return jsonify({"connected": False})


@app.route("/api/status")
def status():
    return jsonify({"connected": client is not None and client.is_socket_open()})


@app.route("/api/do", methods=["GET"])
def read_outputs():
    if not client:
        return jsonify({"error": "Not connected"}), 400
    result = client.read_coils(address=0, count=8, slave=config["slave_id"])
    if result.isError():
        return jsonify({"error": "Read failed"}), 500
    return jsonify({"outputs": [bool(b) for b in result.bits[:8]]})


@app.route("/api/do/<int:channel>", methods=["POST"])
def set_output(channel):
    if not client:
        return jsonify({"error": "Not connected"}), 400
    if not 1 <= channel <= 8:
        return jsonify({"error": "Channel must be 1-8"}), 400
    state = request.json.get("state", False)
    result = client.write_coil(address=channel - 1, value=state, slave=config["slave_id"])
    if result.isError():
        return jsonify({"error": "Write failed"}), 500
    return jsonify({"channel": channel, "state": state})


@app.route("/api/di", methods=["GET"])
def read_inputs():
    if not client:
        return jsonify({"error": "Not connected"}), 400
    result = client.read_discrete_inputs(address=0, count=8, slave=config["slave_id"])
    if result.isError():
        return jsonify({"error": "Read failed"}), 500
    return jsonify({"inputs": [bool(b) for b in result.bits[:8]]})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
