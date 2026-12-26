# Nguong RAM tham chieu (MB)
RAM_REFERENCE_MB = 512

# Trong so CPU va RAM
CPU_WEIGHT = 0.5
RAM_WEIGHT = 0.5

# Nguong chenh lech diem tai
LOAD_THRESHOLD = 10


# Ham tinh diem tai cua Web Server
def calculate_load_score(status, cpu, ram_mb):

    # Neu Web Server khong hoat dong
    if status != "ONLINE":
        return None

    # Chuan hoa muc su dung CPU
    cpu_load = min(max(cpu, 0), 100)

    # Chuan hoa muc su dung RAM
    ram_load = min(
        max((ram_mb / RAM_REFERENCE_MB) * 100, 0),
        100
    )

    # Tinh diem tai dua tren CPU va RAM
    score = (
        cpu_load * CPU_WEIGHT
        + ram_load * RAM_WEIGHT
    )

    return round(score, 2)


# Ham lua chon trong so dua tren trang thai va diem tai
def choose_weights(web1_status, web1_score,
                   web2_status, web2_score):

    # Ca hai Web Server OFFLINE
    if web1_status != "ONLINE" and web2_status != "ONLINE":
        return 0, 0

    # Chi Web1 hoat dong
    if web1_status == "ONLINE" and web2_status != "ONLINE":
        return 1, 0

    # Chi Web2 hoat dong
    if web1_status != "ONLINE" and web2_status == "ONLINE":
        return 0, 1

    # Hai Web Server cung hoat dong
    difference = web1_score - web2_score

    # Neu chenh lech diem tai khong dang ke
    if abs(difference) <= LOAD_THRESHOLD:
        return 1, 1

    # Neu Web1 co diem tai cao hon
    if difference > 0:
        return 1, 3

    # Neu Web2 co diem tai cao hon
    return 3, 1