"""Khối ký hiệu dùng chung. Kích thước tính bằng mm trên giấy, chèn với tỷ lệ của bản vẽ.

Mỗi mục: tên khối -> (hệ, diễn giải, đơn vị, hàm vẽ). Mọi agent dùng đúng bảng này;
cần ký hiệu mới thì thêm vào đây, không vẽ tay trên một tờ.
"""
from ezdxf.enums import TextEntityAlignment as A

F = "PCCC"


def _tron(b, r, dac=False):
    b.add_circle((0, 0), r)
    if dac:
        _dac(b, circle=r)


def _dac(b, pts=None, circle=None):
    h = b.add_hatch(color=256)
    if circle:
        h.paths.add_edge_path().add_arc((0, 0), circle, 0, 360)
    else:
        h.paths.add_polyline_path(pts, is_closed=True)


def _hop(b, w, h, dac=False):
    p = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    b.add_lwpolyline(p, close=True)
    if dac:
        _dac(b, p)


def _net(b, *p):
    b.add_lwpolyline(p)


def _kin(b, *p, dac=False):
    b.add_lwpolyline(p, close=True)
    if dac:
        _dac(b, p)


def _chu(b, s, h=1.8, y=0):
    b.add_text(s, height=h, dxfattribs={"style": F}).set_placement((0, y), align=A.MIDDLE_CENTER)


def _tron_chu(s, r=2.2, h=1.7):
    return lambda b: (_tron(b, r), _chu(b, s, h))


def _hop_chu(s, w=5, h=4, c=1.7):
    return lambda b: (_hop(b, w, h), _chu(b, s, c))


def _van(b):
    _kin(b, (-2, 1.2), (-2, -1.2), (2, 1.2), (2, -1.2))


def _khoi(b):
    _hop(b, 4, 4)
    _net(b, (-1.3, -0.8), (-0.4, 0.8), (0.4, -0.8), (1.3, 0.8))


def _nhiet(b):
    _hop(b, 4, 4)
    b.add_line((0, -1.2), (0, 0.4))
    b.add_circle((0, 0.9), 0.5)


def _chuong(b):
    b.add_arc((0, -0.8), 2, 0, 180)
    b.add_line((-2, -0.8), (2, -0.8))
    b.add_line((0, -0.8), (0, -1.8))


def _coi_den(b):
    _kin(b, (-2, -1.4), (2, -1.4), (1, 1.4), (-1, 1.4))
    _chu(b, "C", 1.5)


def _den_chop(b):
    _tron(b, 1.8)
    b.add_line((-1.27, -1.27), (1.27, 1.27))
    b.add_line((-1.27, 1.27), (1.27, -1.27))


def _eol(b):
    _hop(b, 3.6, 1.6)
    _net(b, (-1.8, 0), (-2.8, 0))


def _spk_xuong(b):
    _tron(b, 1.1)
    _dac(b, circle=0.45)


def _spk_len(b):
    _tron(b, 1.1)
    b.add_line((-1.1, 0), (1.1, 0))
    b.add_line((0, -1.1), (0, 1.1))


def _spk_tuong(b):
    _kin(b, (-1.2, 0), (1.2, 0), (0, 1.8), dac=True)


def _hong(b):
    p = [(-3, -1.5), (3, -1.5), (3, 1.5), (-3, 1.5)]
    _hop(b, 6, 3)
    _dac(b, [p[0], p[1], p[2]])


def _tru(b):
    _tron(b, 2)
    _dac(b, [(-2, 0), (2, 0), (1.41, -1.41), (0, -2), (-1.41, -1.41)])


def _tiep_nuoc(b):
    _hop(b, 4, 2.6)
    b.add_circle((-1, 0), 0.7)
    b.add_circle((1, 0), 0.7)


def _van_chan(b):
    _van(b)
    b.add_line((0, 0), (0, 1.8))
    b.add_line((-0.9, 1.8), (0.9, 1.8))


def _van_1c(b):
    _van(b)
    _dac(b, [(-2, 1.2), (-2, -1.2), (0, 0)])


def _van_bd(b):
    _van(b)
    b.add_circle((0, 2), 0.9)
    b.add_line((0, 0), (0, 1.1))


def _van_giam(b):
    _van(b)
    b.add_circle((0, 0), 2.4)


def _dong_ho(b):
    b.add_line((0, 0), (0, 1.4))
    b.add_circle((0, 2.6), 1.2)
    b.add_line((-0.5, 2.1), (0.5, 3.1))


def _xa_khi(b):
    b.add_line((0, 0), (0, 1.2))
    _kin(b, (-0.9, 1.2), (0.9, 1.2), (0, 2.8))


def _bom(b):
    _tron(b, 3)
    _kin(b, (-1.6, -2.54), (-1.6, 2.54), (3, 0))


def _be(b):
    _hop(b, 16, 10)
    _net(b, (-8, 3), (-6, 3.6), (-4, 3), (-2, 3.6), (0, 3), (2, 3.6), (4, 3), (6, 3.6), (8, 3))


def _ong_dung(b):
    _tron(b, 1.5)
    _dac(b, circle=0.8)


def _phun_khi(b):
    _tron(b, 1.4)
    _kin(b, (-0.8, -0.6), (0.8, -0.6), (0, 0.9), dac=True)


def _binh_khi(b):
    _hop(b, 2.6, 6)
    b.add_arc((0, 3), 1.3, 0, 180)


def _exit(b):
    _hop(b, 8, 3.4)
    _chu(b, "EXIT", 1.9)


def _exit_mt(d):
    def ve(b):
        _hop(b, 11, 3.4)
        b.add_text("EXIT", height=1.9, dxfattribs={"style": F}).set_placement((-1.5 * d, 0), align=A.MIDDLE_CENTER)
        x = 2.6 * d
        b.add_line((x, 0), (x + 1.3 * d, 0))
        _kin(b, (x + 1.3 * d, 0.7), (x + 1.3 * d, -0.7), (x + 2.4 * d, 0), dac=True)
    return ve


def _su_co(b):
    _hop(b, 5, 2.4)
    b.add_circle((-1.2, 0), 0.8)
    b.add_circle((1.2, 0), 0.8)


def _binh(s):
    def ve(b):
        _kin(b, (-2.2, -1.6), (2.2, -1.6), (0, 2.4))
        _chu(b, s, 1.2, -0.7)
    return ve


def _mieng_hut(b):
    _hop(b, 5, 5)
    b.add_line((-2.5, -2.5), (2.5, 2.5))
    b.add_line((-2.5, 2.5), (2.5, -2.5))


def _mieng_cap(b):
    _hop(b, 5, 5)
    b.add_line((-2.5, -2.5), (2.5, 2.5))


def _quat(s):
    def ve(b):
        _tron(b, 3.4)
        _chu(b, s, 1.9)
    return ve


def _van_nc(s):
    def ve(b):
        _hop(b, 2.4, 5)
        b.add_line((-1.2, -2.5), (1.2, 2.5))
        _chu(b, s, 1.6, 4)
    return ve


KY_HIEU = {
    # Báo cháy
    "BC_DAU_KHOI": ("BC", "Đầu báo cháy khói quang điện, địa chỉ", "cái", _khoi),
    "BC_DAU_NHIET": ("BC", "Đầu báo cháy nhiệt, địa chỉ", "cái", _nhiet),
    "BC_DAU_BEAM": ("BC", "Đầu báo khói tia chiếu", "bộ", _hop_chu("B", 4, 4)),
    "BC_DAU_LUA": ("BC", "Đầu báo lửa", "cái", _hop_chu("UV/IR", 6.5, 4, 1.5)),
    "BC_DAU_KHI": ("BC", "Đầu dò khí cháy", "cái", _hop_chu("G", 4, 4)),
    "BC_NUT_AN": ("BC", "Hộp nút ấn báo cháy, địa chỉ", "cái", lambda b: (_hop(b, 4, 4), b.add_circle((0, 0), 1.1))),
    "BC_CHUONG": ("BC", "Chuông báo cháy", "cái", _chuong),
    "BC_COI_DEN": ("BC", "Còi đèn báo cháy kết hợp", "cái", _coi_den),
    "BC_DEN_CHOP": ("BC", "Đèn báo cháy", "cái", _den_chop),
    "BC_LOA": ("BC", "Loa truyền thanh hướng dẫn thoát nạn", "cái", lambda b: (_kin(b, (-2, -0.8), (-0.6, -0.8), (1.6, -2), (1.6, 2), (-0.6, 0.8), (-2, 0.8)))),
    "BC_TRUNG_TAM": ("BC", "Tủ trung tâm báo cháy", "tủ", _hop_chu("TTBC", 9, 6, 2)),
    "BC_TU_DAU_DAY": ("BC", "Hộp kỹ thuật đấu dây tầng", "hộp", _hop_chu("ĐD", 5, 4)),
    "BC_MD_GIAM_SAT": ("BC", "Mô đun giám sát đầu vào", "cái", _hop_chu("MI", 4.4, 3.4)),
    "BC_MD_DIEU_KHIEN": ("BC", "Mô đun điều khiển đầu ra", "cái", _hop_chu("MO", 4.4, 3.4)),
    "BC_MD_CACH_LY": ("BC", "Mô đun cách ly ngắn mạch", "cái", _hop_chu("CL", 4.4, 3.4)),
    "BC_CUOI_DUONG": ("BC", "Điện trở cuối đường dây", "cái", _eol),
    # Chữa cháy bằng nước, bọt, khí
    "CC_SPK_XUONG": ("CC", "Đầu phun sprinkler hướng xuống", "cái", _spk_xuong),
    "CC_SPK_LEN": ("CC", "Đầu phun sprinkler hướng lên", "cái", _spk_len),
    "CC_SPK_TUONG": ("CC", "Đầu phun sprinkler gắn tường", "cái", _spk_tuong),
    "CC_HONG_NUOC": ("CC", "Tủ họng nước chữa cháy trong nhà", "tủ", _hong),
    "CC_TRU_NGOAI": ("CC", "Trụ nước chữa cháy ngoài nhà", "trụ", _tru),
    "CC_TIEP_NUOC": ("CC", "Họng tiếp nước cho xe chữa cháy", "bộ", _tiep_nuoc),
    "CC_VAN_CHAN": ("CC", "Van chặn có giám sát trạng thái", "cái", _van_chan),
    "CC_VAN_1C": ("CC", "Van một chiều", "cái", _van_1c),
    "CC_VAN_BAO_DONG": ("CC", "Cụm van báo động (alarm valve)", "cụm", _van_bd),
    "CC_VAN_GIAM_AP": ("CC", "Van giảm áp", "cái", _van_giam),
    "CC_CT_DONG_CHAY": ("CC", "Công tắc dòng chảy", "cái", _tron_chu("FS", 1.9, 1.4)),
    "CC_CT_AP_SUAT": ("CC", "Công tắc áp suất", "cái", _tron_chu("PS", 1.9, 1.4)),
    "CC_DONG_HO": ("CC", "Đồng hồ áp suất và van bi", "bộ", _dong_ho),
    "CC_XA_KHI": ("CC", "Van xả khí tự động", "cái", _xa_khi),
    "CC_VAN_XA": ("CC", "Van xả, thử hệ thống", "cái", lambda b: (_van(b), _chu(b, "X", 1.3, 2.2))),
    "CC_BOM": ("CC", "Máy bơm chữa cháy", "cái", _bom),
    "CC_BE_NUOC": ("CC", "Bể nước chữa cháy", "bể", _be),
    "CC_ONG_DUNG": ("CC", "Trục ống đứng", "trục", _ong_dung),
    "CC_DAU_PHUN_KHI": ("CC", "Đầu phun khí chữa cháy", "cái", _phun_khi),
    "CC_BINH_KHI": ("CC", "Bình chứa khí chữa cháy", "bình", _binh_khi),
    "CC_DAU_PHUN_BOT": ("CC", "Đầu phun bọt chữa cháy", "cái", _tron_chu("B", 1.9, 1.5)),
    "CC_NUT_XA_KHI": ("CC", "Nút ấn xả khí / tạm dừng", "bộ", _hop_chu("XK", 4.4, 4)),
    # Thoát nạn, chiếu sáng sự cố, phương tiện ban đầu
    "TN_EXIT": ("TN", "Đèn chỉ dẫn lối ra thoát nạn", "cái", _exit),
    "TN_EXIT_TRAI": ("TN", "Đèn chỉ hướng, mũi tên theo hướng đi trên mặt bằng", "cái", _exit_mt(-1)),
    "TN_EXIT_PHAI": ("TN", "Đèn chỉ hướng, mũi tên theo hướng đi trên mặt bằng", "cái", _exit_mt(1)),
    "TN_SU_CO": ("TN", "Đèn chiếu sáng sự cố", "cái", _su_co),
    "BD_BINH_BOT": ("TN", "Bình bột chữa cháy ABC xách tay", "bình", _binh("ABC")),
    "BD_BINH_CO2": ("TN", "Bình khí CO2 chữa cháy xách tay", "bình", _binh("CO2")),
    "BD_BINH_XE": ("TN", "Bình chữa cháy có bánh xe", "bình", _binh("XE")),
    "BD_TIEU_LENH": ("TN", "Nội quy, tiêu lệnh chữa cháy", "bộ", _hop_chu("NQ", 4.4, 3.4)),
    "BD_PHA_DO": ("TN", "Tủ dụng cụ phá dỡ thô sơ", "tủ", _hop_chu("PD", 4.4, 3.4)),
    "BD_MAT_NA": ("TN", "Tủ mặt nạ lọc độc", "tủ", _hop_chu("MN", 4.4, 3.4)),
    # Hút khói, tăng áp
    "HK_QUAT_HUT": ("HK", "Quạt hút khói", "cái", _quat("QH")),
    "HK_QUAT_TANG_AP": ("HK", "Quạt tăng áp", "cái", _quat("TA")),
    "HK_QUAT_CAP_BU": ("HK", "Quạt cấp khí bù", "cái", _quat("CB")),
    "HK_MIENG_HUT": ("HK", "Miệng hút khói", "cái", _mieng_hut),
    "HK_MIENG_CAP": ("HK", "Miệng cấp khí", "cái", _mieng_cap),
    "HK_VAN_NGAN_CHAY": ("HK", "Van ngăn cháy", "cái", _van_nc("FD")),
    "HK_VAN_KHOI": ("HK", "Van khói điều khiển điện", "cái", _van_nc("SD")),
    "HK_VAN_XA_AP": ("HK", "Van xả áp", "cái", _van_nc("PRD")),
}

LOP_THIET_BI = {"BC": "BC_THIET_BI", "CC": "CC_THIET_BI", "TN": "TN_THIET_BI", "HK": "HK_THIET_BI"}


def tao_khoi(doc, ten):
    if ten not in KY_HIEU:
        raise KeyError(f"Không có ký hiệu '{ten}'. Xem pccc_ve/ky_hieu.py")
    if ten not in doc.blocks:
        KY_HIEU[ten][3](doc.blocks.new(ten))
