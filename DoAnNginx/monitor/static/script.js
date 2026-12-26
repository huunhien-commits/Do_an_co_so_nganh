// Tao ket noi Socket.IO den Flask
const socket = io();

// Lay cac phan tu thong bao
const lastUpdateElement = document.getElementById("last-update");
const errorElement = document.getElementById("error-message");

// Xu ly khi ket noi thanh cong
socket.on("connect", function () {

    console.log("Da ket noi Socket.IO");

    if (lastUpdateElement) {
        lastUpdateElement.textContent = "Da ket noi Dashboard";
    }

    if (errorElement) {
        errorElement.textContent = "";
    }
});

// Nhan du lieu giam sat tu Python
socket.on("system_update", function (data) {

    console.log("Nhan du lieu moi:", data);

    // Kiem tra du lieu nhan duoc
    if (!data || !data.servers || !data.nginx) {
        return;
    }

    // Cap nhat hai Web Server
    updateServer("web1", data.servers.web1);
    updateServer("web2", data.servers.web2);

    // Cap nhat Nginx
    updateNginx(data.nginx);

    // Cap nhat thoi gian
    if (lastUpdateElement) {
        lastUpdateElement.textContent =
            "Cap nhat lan cuoi: " + new Date().toLocaleTimeString();
    }

    if (errorElement) {
        errorElement.textContent = "";
    }
});

// Xu ly khi mat ket noi
socket.on("disconnect", function () {

    console.log("Da ngat ket noi Socket.IO");

    if (lastUpdateElement) {
        lastUpdateElement.textContent = "Mat ket noi Dashboard";
    }
});

// Xu ly loi ket noi
socket.on("connect_error", function (error) {

    console.error("Loi ket noi Socket.IO:", error);

    if (errorElement) {
        errorElement.textContent = "Khong the ket noi may chu!";
    }
});

// Ham cap nhat thong tin Web Server
function updateServer(name, server) {

    const statusElement = document.getElementById(name + "-status");
    const cpuElement = document.getElementById(name + "-cpu");
    const ramElement = document.getElementById(name + "-ram");
    const scoreElement = document.getElementById(name + "-score");
    const weightElement = document.getElementById(name + "-weight");

    // Cap nhat trang thai va mau sac
    if (statusElement) {

        statusElement.textContent = server.status;

        // Xoa class mau cu
        statusElement.classList.remove("online", "offline", "error");

        // Gan mau theo trang thai
        if (server.status === "ONLINE") {
            statusElement.classList.add("online");
        }
        else if (server.status === "OFFLINE") {
            statusElement.classList.add("offline");
        }
        else {
            statusElement.classList.add("error");
        }
    }

    // Cap nhat CPU
    if (cpuElement) {
        cpuElement.textContent = server.cpu;
    }

    // Cap nhat RAM
    if (ramElement) {
        ramElement.textContent = server.ram;
    }

    // Cap nhat diem tai
    if (scoreElement) {
        scoreElement.textContent =
            server.score !== null ? server.score : "--";
    }

    // Cap nhat trong so
    if (weightElement) {
        weightElement.textContent = server.weight;
    }
}

// Ham cap nhat thong tin Nginx
function updateNginx(nginx) {

    const statusElement = document.getElementById("nginx-status");
    const activeElement = document.getElementById("nginx-active");
    const requestsElement = document.getElementById("nginx-requests");
    const readingElement = document.getElementById("nginx-reading");
    const writingElement = document.getElementById("nginx-writing");
    const waitingElement = document.getElementById("nginx-waiting");

    // Cap nhat trang thai va mau sac Nginx
    if (statusElement) {

        statusElement.textContent = nginx.status;

        statusElement.classList.remove("online", "offline", "error");

        if (nginx.status === "CONNECTED") {
            statusElement.classList.add("online");
        }
        else {
            statusElement.classList.add("error");
        }
    }

    // Cap nhat ket noi dang hoat dong
    if (activeElement) {
        activeElement.textContent = nginx.active ?? "--";
    }

    // Cap nhat tong so yeu cau
    if (requestsElement) {
        requestsElement.textContent = nginx.requests ?? "--";
    }

    // Cap nhat Reading
    if (readingElement) {
        readingElement.textContent = nginx.reading ?? "--";
    }

    // Cap nhat Writing
    if (writingElement) {
        writingElement.textContent = nginx.writing ?? "--";
    }

    // Cap nhat Waiting
    if (waitingElement) {
        waitingElement.textContent = nginx.waiting ?? "--";
    }
}