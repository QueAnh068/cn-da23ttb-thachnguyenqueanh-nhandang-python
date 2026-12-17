"""
Nhận dạng NÉT VẼ TAY từ camera: danh sách điểm -> "Đường thẳng" / "Hình tròn" / "Không xác định".

Điểm có thể là [{"x": 10, "y": 20}, ...] hoặc [[10, 20], ...].
"""
import numpy as np

TEN_DUONG_THANG = "Đường thẳng"
TEN_HINH_TRON = "Hình tròn"
KHONG_XAC_DINH = "Không xác định"
QUA_NGAN = "Nét vẽ quá ngắn"

MIN_DO_DAI = 40            # nét ngắn hơn (px) thì bỏ qua
SO_MAU = 80                # số điểm sau khi lấy mẫu lại đều theo chiều dài


def _doc_diem(points):
    """Chuyển dữ liệu từ web thành mảng (n, 2), bỏ điểm lỗi / trùng liên tiếp."""
    ds = []
    for p in points:
        try:
            x, y = (p["x"], p["y"]) if isinstance(p, dict) else (p[0], p[1])
            x, y = float(x), float(y)
        except (KeyError, IndexError, TypeError, ValueError):
            continue
        if np.isfinite(x) and np.isfinite(y) and (not ds or (x, y) != ds[-1]):
            ds.append((x, y))
    return np.array(ds, dtype=np.float64).reshape(-1, 2)


def _lay_mau_lai(pts, n=SO_MAU):
    """Lấy mẫu lại n điểm cách đều theo chiều dài nét (bỏ ảnh hưởng của tốc độ tay)."""
    buoc = np.hypot(*np.diff(pts, axis=0).T)
    s = np.r_[0, np.cumsum(buoc)]
    t = np.linspace(0, s[-1], n)
    return np.c_[np.interp(t, s, pts[:, 0]), np.interp(t, s, pts[:, 1])], s[-1]


def _lam_tron(p, k=2):
    """Trung bình trượt nhẹ để giảm run tay, giữ nguyên hai đầu."""
    q = p.copy()
    for i in range(1, len(p) - 1):
        a, b = max(0, i - k), min(len(p), i + k + 1)
        q[i] = p[a:b].mean(axis=0)
    return q


def _la_duong_thang(p, do_dai):
    tam = p.mean(axis=0)
    _, _, vt = np.linalg.svd(p - tam)
    huong, phap = vt[0], vt[1]
    doc = (p - tam) @ huong
    lech = np.abs((p - tam) @ phap)
    dai = doc.max() - doc.min()
    # hai đầu phải xa nhau gần bằng độ trải dài của nét (không vòng lại, không gập khúc)
    di_thang = np.hypot(*(p[-1] - p[0])) >= 0.9 * dai
    return dai > 0 and di_thang and lech.max() <= 0.08 * dai and np.sqrt((lech ** 2).mean()) <= 0.04 * dai


def _la_hinh_tron(p, do_dai):
    x, y = p[:, 0], p[:, 1]
    A = np.c_[2 * x, 2 * y, np.ones_like(x)]
    c = np.linalg.lstsq(A, x ** 2 + y ** 2, rcond=None)[0]
    cx, cy = c[0], c[1]
    r2 = c[2] + cx ** 2 + cy ** 2
    if r2 <= 0:
        return False
    r = np.sqrt(r2)
    if r < 12:
        return False
    sai_so = np.abs(np.hypot(x - cx, y - cy) - r) / r
    goc = np.unwrap(np.arctan2(y - cy, x - cx))
    quet = abs(goc[-1] - goc[0])                                  # tổng góc quét theo một chiều
    return (sai_so.mean() <= 0.09 and sai_so.max() <= 0.22
            and np.radians(300) <= quet <= np.radians(800)         # gần kín, không quấn quá nhiều vòng
            and 0.8 <= do_dai / (2 * np.pi * r) <= 1.8)


def nhan_dang_net_ve(points):
    """Trả về tên hình: 'Đường thẳng', 'Hình tròn', 'Không xác định' hoặc 'Nét vẽ quá ngắn'."""
    pts = _doc_diem([] if points is None else points)
    if len(pts) < 5:
        return QUA_NGAN
    if np.hypot(*np.diff(pts, axis=0).T).sum() < MIN_DO_DAI:
        return QUA_NGAN

    p, do_dai = _lay_mau_lai(pts)
    p = _lam_tron(p)

    if _la_duong_thang(p, do_dai):
        return TEN_DUONG_THANG
    if _la_hinh_tron(p, do_dai):
        return TEN_HINH_TRON
    return KHONG_XAC_DINH
