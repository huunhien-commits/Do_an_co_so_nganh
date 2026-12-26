import docker
import time
import urllib.request

# Ket noi Docker Desktop
client = docker.from_env()

# Ten hai Web Server can giam sat
SERVER_NAMES = ["web1", "web2"]

# Dia chi truy cap trang thai Nginx
NGINX_STATUS_URL = "http://127.0.0.1:8081/nginx_status"


# Ham lay thong tin CPU, RAM va trang thai Web Server
def get_server_info(server_name):
    try:
        container = client.containers.get(server_name)
        container.reload()

        # Kiem tra trang thai container
        if container.status != "running":
            return {
                "name": server_name,
                "status": "OFFLINE",
                "cpu": 0,
                "ram": 0
            }

        # Lay thong so tai nguyen cua container
        stats_stream = container.stats(stream=True, decode=True)

        try:
            first_stats = next(stats_stream)
            second_stats = next(stats_stream)
        finally:
            stats_stream.close()

        # Lay du lieu CPU hien tai va truoc do
        cpu_stats = second_stats["cpu_stats"]
        precpu_stats = first_stats["cpu_stats"]

        # Tinh muc thay doi CPU
        cpu_delta = (
            cpu_stats["cpu_usage"]["total_usage"]
            - precpu_stats["cpu_usage"]["total_usage"]
        )

        system_delta = (
            cpu_stats["system_cpu_usage"]
            - precpu_stats["system_cpu_usage"]
        )

        # Xac dinh so CPU cua container
        online_cpus = cpu_stats.get("online_cpus")

        if online_cpus is None:
            online_cpus = len(
                cpu_stats["cpu_usage"].get("percpu_usage", [])
            )

        # Tinh phan tram su dung CPU
        if system_delta > 0 and cpu_delta >= 0:
            cpu_percent = (
                cpu_delta / system_delta
            ) * online_cpus * 100
        else:
            cpu_percent = 0

        # Lay dung luong RAM dang su dung
        memory_stats = second_stats["memory_stats"]
        ram_mb = memory_stats["usage"] / (1024 * 1024)

        return {
            "name": server_name,
            "status": "ONLINE",
            "cpu": round(cpu_percent, 2),
            "ram": round(ram_mb, 2)
        }

    # Xu ly truong hop khong tim thay container
    except docker.errors.NotFound:
        return {
            "name": server_name,
            "status": "OFFLINE",
            "cpu": 0,
            "ram": 0
        }

    # Xu ly cac loi khac trong qua trinh giam sat
    except Exception as error:
        print(f"Loi giam sat {server_name}: {error}")

        return {
            "name": server_name,
            "status": "ERROR",
            "cpu": 0,
            "ram": 0
        }


# Ham lay thong tin ket noi cua Nginx
def get_nginx_connections():
    try:
        with urllib.request.urlopen(
            NGINX_STATUS_URL,
            timeout=3
        ) as response:
            data = response.read().decode("utf-8")

        # Tach du lieu thanh cac dong
        lines = data.strip().splitlines()

        # Lay so ket noi dang hoat dong
        active = int(lines[0].split(":")[1].strip())

        # Lay thong tin Accepts, Handled va Requests
        connection_values = lines[2].split()

        # Lay thong tin Reading, Writing va Waiting
        connection_status = lines[3].split()

        return {
            "status": "CONNECTED",
            "active": active,
            "accepts": int(connection_values[0]),
            "handled": int(connection_values[1]),
            "requests": int(connection_values[2]),
            "reading": int(connection_status[1]),
            "writing": int(connection_status[3]),
            "waiting": int(connection_status[5])
        }

    # Xu ly loi khi khong doc duoc trang thai Nginx
    except Exception as error:
        print("Loi doc Nginx:", error)

        return {
            "status": "ERROR",
            "active": 0,
            "accepts": 0,
            "handled": 0,
            "requests": 0,
            "reading": 0,
            "writing": 0,
            "waiting": 0
        }


# Ham lay thong tin cua tat ca Web Server
def get_all_server_info():
    return {
        name: get_server_info(name)
        for name in SERVER_NAMES
    }


# Ham chay chuong trinh giam sat lien tuc
def main():
    while True:
        print("\n========== SERVER MONITOR ==========")

        # Lay va hien thi thong tin hai Web Server
        servers = get_all_server_info()

        for name, info in servers.items():
            print(f"\nServer: {name}")
            print(f"Trang thai: {info['status']}")
            print(f"CPU: {info['cpu']}%")
            print(f"RAM: {info['ram']} MB")

        # Lay va hien thi thong tin Nginx
        nginx_info = get_nginx_connections()

        print("\n========== NGINX MONITOR ==========")
        print(f"Trang thai: {nginx_info['status']}")
        print(f"Active connections: {nginx_info['active']}")
        print(f"Accepts: {nginx_info['accepts']}")
        print(f"Handled: {nginx_info['handled']}")
        print(f"Requests: {nginx_info['requests']}")
        print(f"Reading: {nginx_info['reading']}")
        print(f"Writing: {nginx_info['writing']}")
        print(f"Waiting: {nginx_info['waiting']}")

        print("\n====================================")

        # Cho 2 giay truoc khi thuc hien lan giam sat tiep theo
        time.sleep(2)

# Chi chay vong lap khi mo truc tiep file monitor.py
if __name__ == "__main__":
    main()