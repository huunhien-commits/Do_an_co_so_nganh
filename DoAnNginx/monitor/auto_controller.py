import time

# Import cac ham giam sat, tinh diem tai va dieu khien Nginx
from monitor import get_all_server_info, get_nginx_connections
from load_algorithm import calculate_load_score, choose_weights
from nginx_controller import update_nginx_weights, create_config, UPSTREAM_FILE

# Thoi gian giua cac lan giam sat (giay)
CHECK_INTERVAL = 5

# So lan lien tiep xac nhan cung mot ket qua
REQUIRED_SAMPLES = 2

# Thoi gian cho sau moi lan cap nhat Nginx (giay)
COOLDOWN = 10


# Ham doc cau hinh Nginx hien tai
def get_current_config():
    try:
        with open(UPSTREAM_FILE, "r", encoding="utf-8") as file:
            return file.read()

    except Exception as error:
        print("Loi doc cau hinh:", error)
        return None


# Ham dieu khien can bang tai tu dong
def main():

    # Doc cau hinh dang duoc luu tren may
    current_config = get_current_config()

    # Kiem tra cau hinh hien tai
    if current_config is None:
        print("Khong doc duoc cau hinh hien tai!")
        return

    # Khoi tao cac bien theo doi
    pending_weights = None
    stable_count = 0
    last_update = 0

    print("========== AUTO LOAD BALANCER ==========")
    print("Bat dau giam sat va dieu khien Nginx...")

    # Vong lap giam sat va dieu khien lien tuc
    while True:

        # Lay thong tin thuc te cua hai Web Server
        servers = get_all_server_info()

        web1 = servers["web1"]
        web2 = servers["web2"]

        # Tinh diem tai cho tung Web Server
        web1_score = calculate_load_score(
            web1["status"], web1["cpu"], web1["ram"]
        )

        web2_score = calculate_load_score(
            web2["status"], web2["cpu"], web2["ram"]
        )

        # Hien thi thong tin tai cua cac Web Server
        print("\n========== SERVER LOAD ==========")

        for info in [web1, web2]:
            print(f"\n{info['name']}:")
            print(f"Status: {info['status']}")
            print(f"CPU: {info['cpu']}%")
            print(f"RAM: {info['ram']} MB")

        print(f"\nWeb1 Score: {web1_score}")
        print(f"Web2 Score: {web2_score}")

        # Lay thong tin ket noi cua Nginx
        nginx_info = get_nginx_connections()

        print("\nNginx Status:", nginx_info["status"])
        print("Active Connections:", nginx_info["active"])

        # Neu du lieu giam sat bi loi thi khong cap nhat
        if web1["status"] == "ERROR" or web2["status"] == "ERROR":
            print("Du lieu giam sat co loi. Tam thoi khong doi trong so.")

            pending_weights = None
            stable_count = 0

            time.sleep(CHECK_INTERVAL)
            continue

        # Neu ca hai Web Server deu OFFLINE
        if web1["status"] != "ONLINE" and web2["status"] != "ONLINE":
            print("Ca hai Web Server OFFLINE. Khong the phan phoi yeu cau.")

            pending_weights = None
            stable_count = 0

            time.sleep(CHECK_INTERVAL)
            continue

        # Lua chon trong so dua tren diem tai
        desired_weights = choose_weights(
            web1["status"], web1_score,
            web2["status"], web2_score
        )

        print("\nTrong so de xuat:", desired_weights)

        # Tao cau hinh Nginx tuong ung voi ket qua tinh toan
        desired_config = create_config(
            desired_weights[0],
            desired_weights[1],
            web1["status"],
            web2["status"]
        )

        # So sanh cau hinh moi voi cau hinh hien tai
        if desired_config == current_config:
            print("Cau hinh hien tai van phu hop.")

            pending_weights = None
            stable_count = 0

        else:
            # Dem so lan lien tiep xuat hien cung ket qua
            if desired_weights == pending_weights:
                stable_count += 1
            else:
                pending_weights = desired_weights
                stable_count = 1

            print("So lan xac nhan:", stable_count)

            # Chi cap nhat khi du so lan xac nhan
            if stable_count >= REQUIRED_SAMPLES:

                # Kiem tra thoi gian cho giua hai lan cap nhat
                if time.time() - last_update >= COOLDOWN:

                    # Gui trong so moi den Nginx Controller
                    success = update_nginx_weights(
                        desired_weights[0],
                        desired_weights[1],
                        web1["status"],
                        web2["status"]
                    )

                    # Cap nhat trang thai neu thao tac thanh cong
                    if success:
                        current_config = desired_config
                        last_update = time.time()

                    pending_weights = None
                    stable_count = 0

                else:
                    print("Dang trong thoi gian cho cap nhat.")

        # Hien thi cau hinh trong so de xuat
        print("\nTrong so de xuat:", desired_weights)
        print("====================================")

        # Cho den chu ky giam sat tiep theo
        time.sleep(CHECK_INTERVAL)

# Chi chay dieu khien tu dong khi mo truc tiep file nay
if __name__ == "__main__":
    main()