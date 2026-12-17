"""
Nhận dạng ĐƯỜNG THẲNG và HÌNH TRÒN trong ảnh.

Quy trình:
  1. Tách nét vẽ (nhị phân hoá, tự nhận nền sáng/tối).
  2. Tìm HÌNH TRÒN: HoughCircles chỉ để *đề xuất* ứng viên, sau đó KIỂM TRA lại
     bằng cách đi dọc đường tròn xem có thật sự có nét vẽ không (>= 85%),
     tinh chỉnh bằng least-squares rồi loại bản trùng.
  3. Tìm ĐƯỜNG THẲNG: làm mảnh nét về 1 px (skeleton) rồi bóc dần từng đường
     bằng Hough. Mỗi đường được tinh chỉnh bằng fitLine, các đoạn thẳng hàng
     cách nhau <= MAX_GAP được gộp lại (nên đường nét đứt = 1 đường).
     Điểm nằm trên vòng tròn đã nhận dạng không được dùng để bỏ phiếu,
     đường cong (sóng sin...) không đủ dài thẳng nên không bị tính là đường thẳng.
"""
import cv2
import numpy as np

# ------------------------- THAM SỐ (tính cho ảnh ~800 px) -------------------------
MIN_LINE_LEN = 45      # độ dài tối thiểu của một đường thẳng (px)
MAX_GAP = 45           # khoảng hở tối đa để gộp 2 đoạn thẳng hàng (nét đứt) (px)
MIN_FILL = 0.35        # tỉ lệ nét thật / độ dài đoạn (nét đứt vẫn đạt)
HOUGH_VOTES = 48       # số điểm tối thiểu để một đường được đề xuất
CIRCLE_COVER = 0.85    # tỉ lệ chu vi phải có nét vẽ mới là hình tròn
MIN_RADIUS = 8         # bán kính nhỏ nhất (px)
RING_BAND = 3          # độ rộng dải quanh đường tròn bị loại khỏi bỏ phiếu đường thẳng


# ------------------------------- TIỀN XỬ LÝ -------------------------------
def tach_net_ve(anh):
    """Trả về mask nhị phân (255 = nét vẽ), tự nhận nền sáng hoặc tối."""
    xam = cv2.cvtColor(anh, cv2.COLOR_BGR2GRAY)
    xam = cv2.GaussianBlur(xam, (3, 3), 0)
    nen_sang = np.median(xam) > 127
    kieu = cv2.THRESH_BINARY_INV if nen_sang else cv2.THRESH_BINARY
    _, mask = cv2.threshold(xam, 0, 255, kieu | cv2.THRESH_OTSU)

    # bỏ các đốm nhiễu quá nhỏ
    so_nhan, nhan, thong_ke, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    for i in range(1, so_nhan):
        if thong_ke[i, cv2.CC_STAT_AREA] < 12:
            mask[nhan == i] = 0
    return mask


def _zhang_suen(nhi_phan):
    """Làm mảnh Zhang-Suen bằng numpy (dùng khi OpenCV không có ximgproc)."""
    a = np.pad((nhi_phan > 0).astype(np.int16), 1)
    doi = True
    while doi:
        doi = False
        for buoc in (0, 1):
            p2, p3, p4, p5 = a[:-2, 1:-1], a[:-2, 2:], a[1:-1, 2:], a[2:, 2:]
            p6, p7, p8, p9 = a[2:, 1:-1], a[2:, :-2], a[1:-1, :-2], a[:-2, :-2]
            c = a[1:-1, 1:-1]
            b = p2 + p3 + p4 + p5 + p6 + p7 + p8 + p9
            chuoi = [p2, p3, p4, p5, p6, p7, p8, p9, p2]
            t = sum(((chuoi[i] == 0) & (chuoi[i + 1] == 1)).astype(np.int16) for i in range(8))
            if buoc == 0:
                d = ((p2 * p4 * p6) == 0) & ((p4 * p6 * p8) == 0)
            else:
                d = ((p2 * p4 * p8) == 0) & ((p2 * p6 * p8) == 0)
            xoa = (c == 1) & (b >= 2) & (b <= 6) & (t == 1) & d
            if xoa.any():
                a[1:-1, 1:-1][xoa] = 0
                doi = True
    return a[1:-1, 1:-1].astype(np.uint8)


def lam_manh(mask):
    """Skeleton 1 px của nét vẽ (mảng uint8 0/1)."""
    if hasattr(cv2, "ximgproc"):
        return (cv2.ximgproc.thinning(mask, thinningType=cv2.ximgproc.THINNING_ZHANGSUEN) > 0).astype(np.uint8)
    return _zhang_suen(mask)


# ------------------------------- HÌNH TRÒN -------------------------------
def _fit_tron(x, y):
    """Least-squares (Kåsa): trả về (cx, cy, r)."""
    A = np.c_[2 * x, 2 * y, np.ones_like(x)]
    b = x ** 2 + y ** 2
    c = np.linalg.lstsq(A, b, rcond=None)[0]
    cx, cy = c[0], c[1]
    return cx, cy, float(np.sqrt(max(c[2] + cx ** 2 + cy ** 2, 0)))


def _do_phu(khoang_cach, cx, cy, r, dung_sai):
    """Tỉ lệ chu vi có nét vẽ (đi dọc đường tròn, mỗi px một mẫu)."""
    h, w = khoang_cach.shape
    n = max(24, int(2 * np.pi * r))
    goc = np.linspace(0, 2 * np.pi, n, endpoint=False)
    xi = np.round(cx + r * np.cos(goc)).astype(int)
    yi = np.round(cy + r * np.sin(goc)).astype(int)
    trong = (xi >= 0) & (xi < w) & (yi >= 0) & (yi < h)
    co_net = np.zeros(n, bool)
    co_net[trong] = khoang_cach[yi[trong], xi[trong]] <= dung_sai
    return co_net.mean()


def tim_hinh_tron(mask, skel, dung_sai):
    h, w = mask.shape
    # khoảng cách từ mỗi điểm tới nét vẽ gần nhất
    kc = cv2.distanceTransform(255 - mask, cv2.DIST_L2, 3)
    ys, xs = np.nonzero(skel)
    xs = xs.astype(np.float64)
    ys = ys.astype(np.float64)

    mo = cv2.GaussianBlur(mask, (9, 9), 2)
    ung_vien = cv2.HoughCircles(mo, cv2.HOUGH_GRADIENT, dp=1, minDist=8,
                                param1=100, param2=22,
                                minRadius=MIN_RADIUS, maxRadius=min(h, w) // 2)
    if ung_vien is None:
        return []

    tot = []
    for cx, cy, r in ung_vien[0][:300]:
        # tinh chỉnh bằng các điểm skeleton nằm gần vòng tròn ứng viên
        for _ in range(3):
            khoang = np.abs(np.hypot(xs - cx, ys - cy) - r)
            gan = khoang <= max(4.0, dung_sai + 2)
            if gan.sum() < 12:
                break
            cx, cy, r = _fit_tron(xs[gan], ys[gan])
        if r < MIN_RADIUS or r > max(h, w):
            continue
        phu = _do_phu(kc, cx, cy, r, dung_sai)
        if phu >= CIRCLE_COVER:
            tot.append((phu, cx, cy, r))

    # loại bản trùng (nét dày cho 2 vòng đồng tâm), giữ vòng phủ tốt nhất
    tot.sort(key=lambda t: -t[0])
    giu = []
    for phu, cx, cy, r in tot:
        trung = any(np.hypot(cx - c2, cy - d2) <= max(5, 0.15 * r) and abs(r - r2) <= max(6, 0.15 * r)
                    for _, c2, d2, r2 in giu)
        if not trung:
            giu.append((phu, cx, cy, r))
    return [(cx, cy, r) for _, cx, cy, r in giu]


# ------------------------------ ĐƯỜNG THẲNG ------------------------------
def _inlier(x, y, tam, huong, tol):
    """Các điểm cách đường thẳng (tam, huong) <= tol, sắp theo vị trí t dọc đường."""
    kc = np.abs((x - tam[0]) * huong[1] - (y - tam[1]) * huong[0])
    idx = np.nonzero(kc <= tol)[0]
    t = (x[idx] - tam[0]) * huong[0] + (y[idx] - tam[1]) * huong[1]
    o = np.argsort(t)
    return idx[o], t[o]


def _chia_doan(t, max_gap, min_dao):
    """
    Chia các điểm (t đã sắp xếp) thành các ĐOẠN.
    - 'đảo' = cụm nét liền; đảo quá nhỏ (vài điểm lẻ của nét khác cắt ngang) bị bỏ.
    - các đảo cách nhau <= max_gap được gộp thành một đoạn (nét đứt).
    """
    if len(t) == 0:
        return []
    dao = np.split(np.arange(len(t)), np.nonzero(np.diff(t) > 6)[0] + 1)
    doan = []
    for d in dao:
        if len(d) < min_dao:
            continue
        if doan and t[d[0]] - t[doan[-1][-1][-1]] <= max_gap:
            doan[-1].append(d)
        else:
            doan.append([d])
    return doan


def _tinh_chinh(x, y, rho, theta, tol, max_gap, min_dao):
    """Từ đường Hough thô -> đường tốt nhất bằng fitLine (lặp lại chọn inlier)."""
    tam = np.array([rho * np.cos(theta), rho * np.sin(theta)])
    huong = np.array([-np.sin(theta), np.cos(theta)])
    for lan in range(4):
        idx, t = _inlier(x, y, tam, huong, max(tol, 2.5) if lan == 0 else tol)
        doan = _chia_doan(t, max_gap, min_dao)
        if not doan:
            return None
        chinh = max(doan, key=lambda d: sum(len(i) for i in d))
        chon = idx[np.concatenate(chinh)]
        vx, vy, x0, y0 = cv2.fitLine(np.c_[x[chon], y[chon]].astype(np.float32),
                                     cv2.DIST_HUBER, 0, 0.01, 0.01).ravel()
        huong, tam = np.array([vx, vy], np.float64), np.array([x0, y0], np.float64)
    idx, t = _inlier(x, y, tam, huong, tol)
    return tam, huong, idx, t


def _di_tiep(x, y, diem, u):
    """
    Sau đầu mút `diem` (hướng ra ngoài u) nét có tiếp tục đi gần cùng hướng (lệch < 38°) không?
    Đường thẳng thật kết thúc (đầu tự do, góc vuông, chữ T...) còn đường cong thì đi tiếp mượt.
    """
    dx, dy = x - diem[0], y - diem[1]
    r = np.hypot(dx, dy)
    trong_non = (dx * u[0] + dy * u[1]) >= np.cos(np.radians(38)) * np.maximum(r, 1e-9)
    gan = (trong_non & (r >= 5) & (r <= 11)).sum() >= 3
    xa = (trong_non & (r >= 13) & (r <= 24)).sum() >= 3
    return gan and xa


def tim_duong_thang(skel, hinh_tron, dung_sai, he_so):
    h, w = skel.shape
    min_len, max_gap = MIN_LINE_LEN * he_so, MAX_GAP * he_so
    min_dao = max(6, int(12 * he_so))
    so_phieu = max(20, int(HOUGH_VOTES * he_so))

    # dải quanh các đường tròn đã nhận dạng: KHÔNG dùng để bỏ phiếu
    vong = np.zeros((h, w), np.uint8)
    for cx, cy, r in hinh_tron:
        cv2.circle(vong, (int(round(cx)), int(round(cy))), int(round(r)), 1, 2 * RING_BAND + 1)

    ys, xs = np.nonzero(skel)
    x, y = xs.astype(np.float64), ys.astype(np.float64)
    ngoai = vong[ys, xs] == 0
    xn, yn = x[ngoai], y[ngoai]            # điểm ngoài vòng tròn (để kiểm tra đường cong)
    usado = np.zeros_like(skel)            # điểm đã thuộc một đường -> không bỏ phiếu nữa
    duong = []

    for _ in range(300):                   # bóc từng đường một, mạnh nhất trước
        phieu = (skel & (1 - usado) & (1 - vong)) * 255
        ds = cv2.HoughLines(phieu, 1, np.pi / 360, so_phieu)
        if ds is None:
            break
        rho, theta = ds[0][0]

        # đánh dấu điểm của đường Hough này đã xét (đảm bảo vòng lặp luôn tiến triển)
        tam0 = np.array([rho * np.cos(theta), rho * np.sin(theta)])
        huong0 = np.array([-np.sin(theta), np.cos(theta)])
        i0, _ = _inlier(x, y, tam0, huong0, 2.5)
        usado[ys[i0], xs[i0]] = 1

        kq = _tinh_chinh(x, y, rho, theta, dung_sai, max_gap, min_dao)
        if kq is None:
            continue
        tam, huong, idx, t = kq
        usado[ys[idx], xs[idx]] = 1

        for doan in _chia_doan(t, max_gap, min_dao):
            dai = t[doan[-1][-1]] - t[doan[0][0]]                   # độ dài đoạn (kể cả khoảng hở)
            that = sum(t[d[-1]] - t[d[0]] for d in doan)            # độ dài nét vẽ thật
            if dai >= min_len and that >= min_len and that / dai >= MIN_FILL:
                p1 = tam + huong * t[doan[0][0]]
                p2 = tam + huong * t[doan[-1][-1]]
                # nằm giữa một đường cong (elip, sóng...) -> không phải đường thẳng
                if _di_tiep(xn, yn, p1, -huong) and _di_tiep(xn, yn, p2, huong):
                    continue
                duong.append((tuple(p1), tuple(p2)))
    return duong


# --------------------------------- CHÍNH ---------------------------------
def nhan_dang_anh(duong_dan_vao, duong_dan_ra):
    anh = cv2.imread(duong_dan_vao)
    if anh is None:
        raise ValueError("Không đọc được ảnh. Hãy chọn file ảnh JPG/PNG hợp lệ.")

    h, w = anh.shape[:2]
    he_so = max(h, w) / 800.0                                # tham số chiều dài tính theo ảnh 800 px

    mask = tach_net_ve(anh)
    skel = lam_manh(mask)
    if skel.sum() == 0:
        raise ValueError("Không tìm thấy nét vẽ nào trong ảnh.")

    # độ dày nét -> dung sai
    kc_trong = cv2.distanceTransform(mask, cv2.DIST_L2, 3)
    do_day = max(1.0, float(np.median(kc_trong[skel > 0])) * 2 - 1)
    dung_sai = max(1.5, 0.5 * do_day + 0.5)

    hinh_tron = tim_hinh_tron(mask, skel, dung_sai)
    duong = tim_duong_thang(skel, hinh_tron, dung_sai, he_so)

    # ----- vẽ kết quả lên ảnh gốc -----
    kq = anh.copy()
    for (x1, y1), (x2, y2) in duong:
        cv2.line(kq, (int(round(x1)), int(round(y1))), (int(round(x2)), int(round(y2))), (0, 255, 0), 2, cv2.LINE_AA)
    for cx, cy, r in hinh_tron:
        cv2.circle(kq, (int(round(cx)), int(round(cy))), int(round(r)), (0, 0, 255), 2, cv2.LINE_AA)
        cv2.circle(kq, (int(round(cx)), int(round(cy))), 3, (255, 0, 0), -1)
    cv2.putText(kq, f"Duong thang: {len(duong)}", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
    cv2.putText(kq, f"Hinh tron: {len(hinh_tron)}", (20, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)
    cv2.imwrite(duong_dan_ra, kq)

    return {"duong_thang": len(duong), "hinh_tron": len(hinh_tron)}
