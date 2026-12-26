import docker
import os

# Ket noi Docker Desktop
client = docker.from_env()

# Xac dinh duong dan thu muc project
PROJECT_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

# Duong dan file cau hinh upstream cua Nginx
UPSTREAM_FILE = os.path.join(
    PROJECT_DIR, "nginx", "upstream.conf"
)

# Ham tao noi dung cau hinh Nginx theo trong so
def create_config(web1_weight, web2_weight,
                  web1_status, web2_status):

    lines = ["upstream backend {"]

    # Chi them Web1 neu dang hoat dong
    if web1_status == "ONLINE":
        lines.append(
            f"    server web1:80 weight={web1_weight};"
        )

    # Chi them Web2 neu dang hoat dong
    if web2_status == "ONLINE":
        lines.append(
            f"    server web2:80 weight={web2_weight};"
        )

    lines.append("}")

    return "\n".join(lines) + "\n"

# Ham cap nhat trong so va dieu khien Nginx
def update_nginx_weights(web1_weight, web2_weight,
                         web1_status, web2_status):

    # Khong cap nhat neu ca hai Web Server deu OFFLINE
    if web1_status != "ONLINE" and web2_status != "ONLINE":
        print("Ca hai Web Server deu OFFLINE. Khong cap nhat!")
        return False

    # Kiem tra trang thai Nginx
    try:
        container = client.containers.get("nginx-lb")
        container.reload()

        if container.status != "running":
            print("Nginx Load Balancer dang OFFLINE!")
            return False

    except Exception as error:
        print("Khong the ket noi Nginx:", error)
        return False

    # Doc va luu cau hinh cu truoc khi thay doi
    try:
        with open(UPSTREAM_FILE, "r", encoding="utf-8") as file:
            old_config = file.read()

    except Exception as error:
        print("Khong doc duoc cau hinh cu:", error)
        return False

    try:
        # Tao noi dung cau hinh moi
        new_config = create_config(
            web1_weight,
            web2_weight,
            web1_status,
            web2_status
        )

        # Ghi cau hinh moi vao file
        with open(UPSTREAM_FILE, "w", encoding="utf-8") as file:
            file.write(new_config)

        print("\nDa cap nhat noi dung upstream.conf")

        # Kiem tra cau hinh Nginx
        test_result = container.exec_run("nginx -t")

        print(test_result.output.decode("utf-8"))

        if test_result.exit_code != 0:
            raise Exception("Cau hinh Nginx khong hop le!")

        # Reload Nginx de ap dung cau hinh moi
        reload_result = container.exec_run("nginx -s reload")

        print(reload_result.output.decode("utf-8"))

        if reload_result.exit_code != 0:
            raise Exception("Reload Nginx that bai!")

        print("Cap nhat trong so va reload Nginx thanh cong!")
        return True

    except Exception as error:
        print("\nLoi:", error)
        print("Dang khoi phuc cau hinh cu...")

        try:
            # Khoi phuc noi dung cau hinh cu
            with open(UPSTREAM_FILE, "w", encoding="utf-8") as file:
                file.write(old_config)

            # Kiem tra lai cau hinh cu
            restore_test = container.exec_run("nginx -t")

            print(restore_test.output.decode("utf-8"))

            if restore_test.exit_code == 0:

                # Reload lai Nginx voi cau hinh cu
                restore_reload = container.exec_run(
                    "nginx -s reload"
                )

                if restore_reload.exit_code == 0:
                    print("Da khoi phuc cau hinh cu!")
                else:
                    print("Khong the reload cau hinh cu!")

            else:
                print("Cau hinh cu khong hop le!")

        except Exception as restore_error:
            print("Loi khoi phuc:", restore_error)

        return False

# Chay thu nghiem khi mo truc tiep file nay
if __name__ == "__main__":
    update_nginx_weights(1, 1, "ONLINE", "ONLINE")