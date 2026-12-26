from flask import Flask, jsonify, render_template
from flask_socketio import SocketIO
import os
import re
import threading
import time

# Import cac ham giam sat he thong
from monitor import get_all_server_info, get_nginx_connections

# Import ham tinh diem tai
from load_algorithm import calculate_load_score


# Khoi tao ung dung Flask
app = Flask(__name__)

# Khoi tao SocketIO
socketio = SocketIO(app, cors_allowed_origins="*")


# Xac dinh duong dan thu muc project
PROJECT_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

# Xac dinh duong dan file cau hinh Nginx
UPSTREAM_FILE = os.path.join(
    PROJECT_DIR, "nginx", "upstream.conf"
)


# Ham doc trong so hien tai cua hai Web Server
def get_current_weights():

    try:
        with open(UPSTREAM_FILE, "r", encoding="utf-8") as file:
            config = file.read()

        web1 = re.search(r"server web1:80 weight=(\d+)", config)
        web2 = re.search(r"server web2:80 weight=(\d+)", config)

        weight1 = int(web1.group(1)) if web1 else 0
        weight2 = int(web2.group(1)) if web2 else 0

        return weight1, weight2

    except Exception as error:
        print("Loi doc trong so:", error)
        return 0, 0


# Ham thu thap toan bo du lieu he thong
def collect_system_data():

    servers = get_all_server_info()

    web1 = servers["web1"]
    web2 = servers["web2"]

    score1 = calculate_load_score(
        web1["status"], web1["cpu"], web1["ram"]
    )

    score2 = calculate_load_score(
        web2["status"], web2["cpu"], web2["ram"]
    )

    weights = get_current_weights()

    nginx = get_nginx_connections()

    return {
        "servers": {
            "web1": {
                "status": web1["status"],
                "cpu": web1["cpu"],
                "ram": web1["ram"],
                "score": score1,
                "weight": weights[0]
            },
            "web2": {
                "status": web2["status"],
                "cpu": web2["cpu"],
                "ram": web2["ram"],
                "score": score2,
                "weight": weights[1]
            }
        },
        "nginx": nginx
    }


# Ham gui du lieu tu Python den Dashboard
def broadcast_system_data():

    while True:

        try:
            data = collect_system_data()

            # Gui du lieu den tat ca trinh duyet dang ket noi
            socketio.emit("system_update", data)

        except Exception as error:
            print("Loi cap nhat Dashboard:", error)

        # Cap nhat moi 2 giay
        socketio.sleep(2)


# Trang Dashboard
@app.route("/")
def index():
    return render_template("index.html")


# API cu duoc giu lai de kiem tra
@app.route("/api/status")
def api_status():

    try:
        return jsonify(collect_system_data())

    except Exception as error:
        return jsonify({"error": str(error)}), 500


# Khoi tao tien trinh gui du lieu nen
background_task_started = False
background_task_lock = threading.Lock()


@socketio.on("connect")
def handle_connect():

    global background_task_started

    with background_task_lock:

        if not background_task_started:
            socketio.start_background_task(broadcast_system_data)
            background_task_started = True

    print("Dashboard da ket noi Socket.IO")


@socketio.on("disconnect")
def handle_disconnect():
    print("Dashboard da ngat ket noi Socket.IO")


# Khoi dong may chu
if __name__ == "__main__":

    socketio.run(
        app,
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )