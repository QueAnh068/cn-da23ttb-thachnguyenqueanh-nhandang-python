const thongSo = [
    // Đường thẳng
    { id: "threshold", label: "giaTriThreshold", macDinh: 35 },
    { id: "minLineLength", label: "giaTriMinLine", macDinh: 70 },
    { id: "maxLineGap", label: "giaTriMaxGap", macDinh: 5 },

    // Đường tròn
    { id: "minDist", label: "giaTriMinDist", macDinh: 40 },
    { id: "param1", label: "giaTriParam1", macDinh: 100 },
    { id: "param2", label: "giaTriParam2", macDinh: 30 },
    { id: "minRadius", label: "giaTriMinRadius", macDinh: 10 },
    { id: "maxRadius", label: "giaTriMaxRadius", macDinh: 200 }
];

// Hiển thị giá trị khi kéo thanh trượt
thongSo.forEach(item => {
    const input = document.getElementById(item.id);
    const label = document.getElementById(item.label);

    if (input && label) {
        input.addEventListener("input", function () {
            label.textContent = this.value;
        });
    }
});

// Đặt lại thông số mặc định
document.getElementById("nutMacDinh").addEventListener("click", function () {
    thongSo.forEach(item => {
        const input = document.getElementById(item.id);
        const label = document.getElementById(item.label);

        if (input && label) {
            input.value = item.macDinh;
            label.textContent = item.macDinh;
        }
    });
});


// ==================== NHẬN DẠNG ẢNH ====================

const imageInput = document.getElementById("imageInput");
const imagePreview = document.getElementById("imagePreview");
const emptyImage = document.getElementById("emptyImage");
const recognizeBtn = document.getElementById("recognizeBtn");
const resultContent = document.getElementById("resultContent");
const statusText = document.getElementById("status");

// Hiển thị ảnh xem trước
imageInput.addEventListener("change", function () {
    const file = this.files[0];

    if (!file) return;

    imagePreview.src = URL.createObjectURL(file);
    imagePreview.style.display = "block";
    emptyImage.style.display = "none";
    recognizeBtn.disabled = false;
});

// Gửi ảnh và thông số lên Flask
recognizeBtn.addEventListener("click", async function () {
    const file = imageInput.files[0];

    if (!file) return;

    const formData = new FormData();

    // Gửi ảnh
    formData.append("image", file);

    // Gửi thông số nhận dạng đường thẳng và đường tròn
    thongSo.forEach(item => {
        const input = document.getElementById(item.id);

        if (input) {
            formData.append(item.id, input.value);
        }
    });

    recognizeBtn.disabled = true;
    statusText.textContent = "Đang xử lý...";

    try {
        const response = await fetch("/recognize", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok || data.error) {
            throw new Error(data.error || "Nhận dạng thất bại");
        }

        // Hiển thị ảnh kết quả và số lượng hình nhận dạng
        resultContent.innerHTML = `
            <div style="width:100%;text-align:center;padding:15px">
                <img src="${data.result_image}" alt="Kết quả"
                     style="max-width:100%;max-height:500px">

                <div style="margin-top:15px;padding:15px;background:#edf6ff;border-radius:10px">
                    <p style="margin:5px">
                        Đường thẳng: <b>${data.duong_thang ?? 0}</b>
                    </p>
                    <p style="margin:5px">
                        Đường tròn: <b>${data.hinh_tron ?? 0}</b>
                    </p>
                </div>
            </div>
        `;

        statusText.textContent = "Đã nhận dạng";

    } catch (error) {
        console.error(error);
        alert(error.message || "Không thể kết nối Flask!");
        statusText.textContent = "Lỗi";

    } finally {
        recognizeBtn.disabled = false;
    }
});


// ==================== CAMERA ====================

const cameraBtn = document.getElementById("cameraBtn");
const cameraVideo = document.getElementById("cameraVideo");
const cameraMessage = document.getElementById("cameraMessage");
const drawCanvas = document.getElementById("drawCanvas");
const cameraStatus = document.getElementById("cameraStatus");
const detectBtn = document.getElementById("detectBtn");
const ctx = drawCanvas.getContext("2d");

let stream = null, cameraRunning = false, hands = null;
let points = [], lastPoint = null, drawing = false;
let lastAction = 0, wasFist = false, recognizing = false;
let processId = null, fistFrames = 0;


// ==================== CẤU HÌNH CỬ CHỈ ====================

const MIRROR_CAMERA = true;
const HOLD_MS = { fist: 250, two: 700, three: 1500 };

let gestureName = null;
let gestureSince = 0;
let twoActionDone = false;
let threeActionDone = false;


// ==================== MỞ CAMERA ====================

cameraBtn.addEventListener("click", async function () {
    if (cameraRunning) return;

    try {
        stream = await navigator.mediaDevices.getUserMedia({
            video: { width: 640, height: 480 },
            audio: false
        });

        cameraVideo.srcObject = stream;
        cameraVideo.style.display = "block";
        cameraVideo.style.transform =
            MIRROR_CAMERA ? "scaleX(-1)" : "none";

        cameraMessage.style.display = "none";

        await cameraVideo.play();

        cameraRunning = true;
        detectBtn.disabled = false;
        cameraBtn.textContent = "✓ Camera đang hoạt động";

        cameraStatus.textContent =
            "1 ngón: Vẽ | Nắm đấm: Nhận dạng | 2 ngón: Xóa | 3 ngón: Đóng";

        resizeCanvas();
        startMediaPipe();

    } catch (error) {
        console.error(error);
        alert("Không mở được camera. Hãy kiểm tra quyền truy cập camera.");
    }
});


// ==================== CANVAS ====================

function resizeCanvas() {
    const box = document.querySelector(".camera-box");
    if (!box) return;

    drawCanvas.width = box.clientWidth;
    drawCanvas.height = box.clientHeight;

    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.strokeStyle = "#00ff00";
    ctx.lineWidth = 5;

    redraw();
}


// ==================== MEDIAPIPE ====================

function startMediaPipe() {
    hands = new Hands({
        locateFile: file =>
            "https://cdn.jsdelivr.net/npm/@mediapipe/hands/" + file
    });

    hands.setOptions({
        maxNumHands: 1,
        modelComplexity: 1,
        minDetectionConfidence: 0.65,
        minTrackingConfidence: 0.65
    });

    hands.onResults(onHandResults);

    async function processCamera() {
        if (!cameraRunning) return;

        try {
            if (cameraVideo.readyState >= 2 && hands) {
                await hands.send({ image: cameraVideo });
            }
        } catch (error) {
            console.error(error);
        }

        if (cameraRunning) {
            processId = requestAnimationFrame(processCamera);
        }
    }

    processCamera();
}


// ==================== ĐO KHOẢNG CÁCH ====================

function handDist(a, b) {
    const aspect =
        (cameraVideo.videoWidth / cameraVideo.videoHeight) || (4 / 3);

    return Math.hypot(
        (a.x - b.x) * aspect,
        a.y - b.y
    );
}

function fingerRatio(hand, tip, pip) {
    const wrist = hand[0];
    const tipDistance = handDist(hand[tip], wrist);
    const jointDistance = handDist(hand[pip], wrist);

    if (jointDistance < 0.001) return 0;

    return tipDistance / jointDistance;
}


// ==================== PHÂN LOẠI CỬ CHỈ ====================

function classifyGesture(hand) {
    const ratios = [
        fingerRatio(hand, 8, 6),
        fingerRatio(hand, 12, 10),
        fingerRatio(hand, 16, 14),
        fingerRatio(hand, 20, 18)
    ];

    // Vùng giữa 1.0 và 1.15 là chưa rõ: không kích hoạt cử chỉ
    const extended = ratios.map(value => value > 1.15);
    const folded = ratios.map(value => value < 1.0);
    const count = extended.filter(Boolean).length;

    if (folded.every(Boolean)) return "fist";

    if (ratios.some(value => value >= 1.0 && value <= 1.15)) {
        return "other";
    }

    if (extended[0] && count === 1) return "draw";
    if (extended[0] && extended[1] && count === 2) return "two";

    if (extended[0] && extended[1] && extended[2] && count === 3) {
        return "three";
    }

    return "other";
}


// ==================== THỜI GIAN GIỮ CỬ CHỈ ====================

function gestureHeld(name) {
    const now = Date.now();

    if (name !== gestureName) {
        gestureName = name;
        gestureSince = now;
        twoActionDone = false;
        threeActionDone = false;
    }

    return now - gestureSince;
}


// ==================== XỬ LÝ BÀN TAY ====================

function onHandResults(results) {
    if (!cameraRunning) return;

    if (
        !results.multiHandLandmarks ||
        results.multiHandLandmarks.length === 0
    ) {
        drawing = false;
        lastPoint = null;
        gestureName = null;
        twoActionDone = false;
        threeActionDone = false;
        return;
    }

    const hand = results.multiHandLandmarks[0];
    const gesture = classifyGesture(hand);
    const held = gestureHeld(gesture);
    const now = Date.now();

    // NẮM ĐẤM: giữ 0.25 giây để tự nhận dạng
    if (gesture === "fist") {
        drawing = false;
        lastPoint = null;

        cameraStatus.textContent = "✊ Đang kết thúc nét vẽ...";

        if (held >= HOLD_MS.fist && !wasFist && !recognizing) {
            wasFist = true;

            if (points.length >= 20) {
                recognizeDrawing();
            } else {
                cameraStatus.textContent =
                    "Nét vẽ quá ngắn, hãy vẽ lại";
            }
        }
        return;
    }

    // HAI NGÓN: giữ 0.7 giây để xóa một lần
    if (gesture === "two") {
        drawing = false;
        lastPoint = null;
        wasFist = false;

        cameraStatus.textContent = "✌️ Giữ 2 ngón để xóa nét vẽ...";

        if (
            held >= HOLD_MS.two &&
            now - lastAction > 800 &&
            !twoActionDone
        ) {
            clearDrawing();
            lastAction = now;
            twoActionDone = true;
        }
        return;
    }

    // BA NGÓN: giữ 1.5 giây để đóng camera
    if (gesture === "three") {
        drawing = false;
        lastPoint = null;
        wasFist = false;

        const secondsLeft = Math.max(
            0,
            Math.ceil((HOLD_MS.three - held) / 1000)
        );

        cameraStatus.textContent =
            "🤟 Giữ 3 ngón để đóng camera (" + secondsLeft + "s)...";

        if (held >= HOLD_MS.three && !threeActionDone) {
            threeActionDone = true;
            closeCamera();
        }
        return;
    }

    // MỘT NGÓN TRỎ: vẽ
    if (gesture === "draw") {
        wasFist = false;
        drawing = true;

        cameraStatus.textContent = "☝️ Đang vẽ";

        const xNormalized = MIRROR_CAMERA
            ? 1 - hand[8].x
            : hand[8].x;

        drawPoint(
            xNormalized * drawCanvas.width,
            hand[8].y * drawCanvas.height
        );
        return;
    }

    // Các tư thế không xác định
    drawing = false;
    lastPoint = null;
    wasFist = false;

    cameraStatus.textContent =
        "Duỗi ngón trỏ để vẽ, nắm đấm để nhận dạng";
}


// ==================== VẼ NÉT ====================

function drawPoint(x, y) {
    x = Math.max(0, Math.min(x, drawCanvas.width));
    y = Math.max(0, Math.min(y, drawCanvas.height));

    const point = { x, y };
    points.push(point);

    ctx.strokeStyle = "#00ff00";
    ctx.fillStyle = "#00ff00";
    ctx.lineWidth = 5;
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    if (lastPoint) {
        const midX = (lastPoint.x + x) / 2;
        const midY = (lastPoint.y + y) / 2;

        ctx.beginPath();
        ctx.moveTo(lastPoint.x, lastPoint.y);
        ctx.quadraticCurveTo(lastPoint.x, lastPoint.y, midX, midY);
        ctx.lineTo(x, y);
        ctx.stroke();
    } else {
        ctx.beginPath();
        ctx.arc(x, y, 2.5, 0, Math.PI * 2);
        ctx.fill();
    }

    lastPoint = point;
}


// ==================== VẼ LẠI ====================

function redraw() {
    ctx.clearRect(0, 0, drawCanvas.width, drawCanvas.height);

    if (points.length < 2) return;

    ctx.strokeStyle = "#00ff00";
    ctx.lineWidth = 5;
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    ctx.beginPath();
    ctx.moveTo(points[0].x, points[0].y);

    for (let i = 1; i < points.length; i++) {
        ctx.lineTo(points[i].x, points[i].y);
    }

    ctx.stroke();
}


// ==================== XÓA NÉT VẼ ====================

function clearDrawing() {
    points = [];
    lastPoint = null;
    drawing = false;
    fistFrames = 0;

    ctx.clearRect(0, 0, drawCanvas.width, drawCanvas.height);
}


// ==================== ĐÓNG CAMERA ====================

function closeCamera() {
    cameraRunning = false;
    drawing = false;
    lastPoint = null;
    gestureName = null;
    wasFist = false;
    twoActionDone = false;
    threeActionDone = false;

    if (processId) {
        cancelAnimationFrame(processId);
        processId = null;
    }

    if (stream) {
        stream.getTracks().forEach(track => track.stop());
    }

    if (hands) {
        hands.close();
        hands = null;
    }

    stream = null;
    cameraVideo.srcObject = null;
    cameraVideo.style.display = "none";
    cameraMessage.style.display = "flex";

    cameraBtn.textContent = "🎥 Mở Camera";
    cameraStatus.textContent = "Camera đã đóng";
    detectBtn.disabled = true;

    clearDrawing();
}


// ==================== TỰ ĐỘNG NHẬN DẠNG ====================

async function recognizeDrawing() {
    if (recognizing || points.length < 10) return;

    recognizing = true;

    const submittedPoints = points.map(point => [
        Math.round(point.x),
        Math.round(point.y)
    ]);

    points = [];
    lastPoint = null;
    drawing = false;

    ctx.clearRect(0, 0, drawCanvas.width, drawCanvas.height);

    const statusText = document.getElementById("status");
    const resultContent = document.getElementById("resultContent");

    if (statusText) statusText.textContent = "Đang nhận dạng...";
    cameraStatus.textContent = "Đang xử lý hình vẽ...";

    try {
        const response = await fetch("/recognize-drawing", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ points: submittedPoints })
        });

        const data = await response.json();

        if (!response.ok || data.error) {
            throw new Error(data.error || "Nhận dạng thất bại");
        }

        if (statusText) statusText.textContent = data.result;

        if (resultContent) {
            resultContent.innerHTML = `
                <div class="result-placeholder">
                    <div class="empty-icon">✓</div>
                    <h3>${data.result}</h3>
                    <p>Kết quả nhận dạng từ camera</p>
                </div>`;
        }

        cameraStatus.textContent = "Đã nhận dạng: " + data.result;

    } catch (error) {
        console.error(error);

        if (statusText) statusText.textContent = "Lỗi";
        cameraStatus.textContent = "Không nhận dạng được hình vẽ";

    } finally {
        recognizing = false;
        wasFist = true;
    }
}


// ==================== NÚT NHẬN DẠNG THỦ CÔNG ====================

detectBtn.addEventListener("click", recognizeDrawing);


// ==================== THAY ĐỔI KÍCH THƯỚC ====================

window.addEventListener("resize", function () {
    if (cameraRunning) resizeCanvas();
});


// ==================== NHẬN DẠNG SAU KHI VẼ ====================

// Nhấn phím Enter để nhận dạng hình vừa vẽ bằng chuột
window.addEventListener("keydown", function (e) {
    if (e.key === "Enter" && !cameraRunning && points.length >= 20) {
        recognizeDrawing();
    }
});
