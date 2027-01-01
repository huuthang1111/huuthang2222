import datetime, math

# ================================================================ CT-2: vòm kính nhìn từ trên
h = b.hinh("CT-2")
m = h.mm
vom, R0 = k.mai["vom"], k.mai["vom"]["r"]
CX = -900                                   # tâm vòm lệch trái, chừa cột chữ bên phải
NAN, B_NAN, B_DAI, GO, NHO = 16, 60, 50, 150, 50   # giả định: số nan, bề rộng nan, vòng đai, gờ, tôn nhô
R_GO, R_TON = R0 + GO, R0 + GO + NHO
CAO_GO = 300                                # giả định, khớp MC-1; vòm cao tính từ mặt mái, gồm cả gờ
C_KINH = vom["cao"] - CAO_GO
R_CAU = (R0 ** 2 + C_KINH ** 2) / (2 * C_KINH)               # bán kính chỏm cầu
R_DINH = 400
g0, g1 = math.asin(R_DINH / R_CAU), math.asin(R0 / R_CAU)
VONG = [R_DINH] + [round(R_CAU * math.sin(g0 + (g1 - g0) * i / 4), -1) for i in (1, 2, 3)] + [R0]
BUOC = 360 / NAN
BOC0, BOC1 = -68, -30                       # cung bóc tôn úp để thấy gờ và chống thấm


def P(r, a, t=0):
    """Điểm bán kính r, góc a (độ), lệch ngang t so với tia."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (CX + r * c - t * s, r * s + t * c)


def quat(r0, r1, a0, a1, n=16):
    A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    return [P(r1, a) for a in A] + [P(r0, a) for a in reversed(A)]


def mep(r, t):
    """Góc lệch của mép cách tia một đoạn t, tại bán kính r."""
    return math.degrees(math.asin(t / r))


O = (CX, 0)
# trục
truc = next(t for t, x in k.truc_x if x == vom["tam"][0])
h.net("A-AXIS", (CX, 4350 - m(4)), (CX, -R_TON - 150))
h.tron("A-AXIS", (CX, 4350), m(4))
h.chu("A-TEXT", (CX, 4350), truc, 3)
h.net("A-AXIS", (CX - R_TON - 100, 0), (CX + R_TON + 100, 0))

# gờ bê tông, tôn úp, chỗ bóc lớp
h.tron("A-DETL", O, R0)
h.to("A-HATC", quat(R0, R_GO, BOC0, BOC1), "AR-CONC")
h.cung("A-DETL", O, R_GO, BOC0, BOC1)
h.cung("A-DETL", O, R_TON, BOC1, BOC0 + 360)
R_CT = R_GO + 350
h.to("A-HATC", quat(R_GO, R_CT, BOC0, BOC1), "ANSI37")
h.cung("A-DETL", O, R_CT, BOC0, BOC1)
for a in (BOC0, BOC1):                      # nét ngắt
    rm = (R0 + R_CT) / 2
    h.net("A-DETL", P(R0, a), P(rm - 50, a), P(rm - 20, a, 50), P(rm + 20, a, -50), P(rm + 50, a), P(R_CT, a))

# vành đế, nan hướng tâm, vòng đai giữa các nan
h.tron("A-DETL", O, R0 - B_DAI)
for i in range(NAN):
    for t in (-B_NAN / 2, B_NAN / 2):
        h.net("A-DETL", P(R_DINH + B_DAI / 2, i * BUOC, t), P(R0 - B_DAI, i * BUOC, t))
for r in VONG[-2:0:-1]:
    for i in range(NAN):
        for q in (r + B_DAI / 2, r - B_DAI / 2):
            e = mep(q, B_NAN / 2)
            h.cung("A-DETL", O, q, i * BUOC + e, (i + 1) * BUOC - e)
for q in (R_DINH + B_DAI / 2, R_DINH - B_DAI / 2):
    h.tron("A-DETL", O, q)

# tấm kính: mép nẹp từng ô, vệt bóng kính
HO = 22
for r0, r1 in list(zip(VONG, VONG[1:]))[::-1]:
    r0, r1 = r0 + B_DAI / 2 + HO, r1 - (B_DAI if r1 == R0 else B_DAI / 2) - HO
    e0, e1 = mep(r0, B_NAN / 2 + HO), mep(r1, B_NAN / 2 + HO)
    for i in range(NAN):
        a, c = i * BUOC, (i + 1) * BUOC
        h.net("A-GLAZ", [P(r1, a + e1 + (c - a - 2 * e1) * j / 6) for j in range(7)]
              + [P(r0, c - e0 - (c - a - 2 * e0) * j / 6) for j in range(7)], kin=True)
for i in range(1, NAN, 2):                  # vệt bóng so le
    for r, d in ((3080, 95), (1750, 90)):
        x, y = P(r, (i + .5) * BUOC)
        for t in (-45, 45):
            h.net("A-GLAZ", (x - d + t, y - d - t), (x + d + t, y + d - t))
h.tron("A-GLAZ", O, R_DINH - B_DAI / 2 - HO)

# dốc mái, cao độ mái
for a in (157, 203):
    h.net("A-TEXT", P(R_TON + 60, a), P(R_TON + 520, a))
    h.net("A-TEXT", P(R_TON + 430, a, 40), P(R_TON + 520, a), P(R_TON + 430, a, -40))
    x, y = P(R_TON + 330, a)
    h.chu("A-TEXT", (x, y + (170 if a < 180 else -170)), "i=2%", 2)
h.cao_do((-4700, -3300), k.cao_mai())

# ký hiệu mặt cắt 1-1 qua tâm vòm
for x, s in ((CX - R_TON - 130, -1), (CX + R_TON + 130, 1)):
    h.net("A-TEXT", (x, 0), (x + s * 220, 0))
    h.to("A-TEXT", [(x + s * 170, 0), (x + s * 220, 0), (x + s * 195, m(2))], "SOLID")
    h.chu("A-TEXT", (x + s * 120, -m(2.4)), "1", 2.5)

# kích thước
h.kt_ngang([CX - r for r in VONG] + [CX, CX + R0], -4100, -R_TON - 80)
h.kt_ngang([CX - R_GO, CX + R_GO], -4500, -4180)      # mép ngoài gờ
h.kt_ngang([CX - R_TON, CX + R_TON], -4900, -4580)    # mép tôn úp
h.cung("A-DIMS", O, 3900, 112.5, 135)
for a in (112.5, 135):
    h.net("A-DIMS", P(R_TON + 60, a), P(3960, a))
    x, y = P(3900, a)
    h.net("A-DIMS", (x - 35, y - 35), (x + 35, y + 35))
h.chu("A-DIMS", P(4040, 123.75), f"{BUOC:g}°", 2, goc=33.75)

# chữ dẫn: một cột bên phải, trên xuống dưới
XC = 3330
dan = [
    (P(R_GO, 54), ["Tôn úp viền phủ gờ, nhô 50,", "mép bẻ xuống làm ngắt nước"]),
    (P(3000, 36), ["Kính dán an toàn 2 lớp,", "đệm EPDM, bơm keo kín nước"]),
    (P(VONG[2], 38), [f"Vòng đai thép hộp {B_DAI}x100,", "3 vòng"]),
    (P(1750, BUOC), [f"Nan hướng tâm thép hộp {B_NAN}x120,", f"{NAN} nan cách đều"]),
    (P(R_DINH, 25), [f"Vòng đỉnh thép d{2 * R_DINH}"]),
    (P(170, -40), [f"Kính đỉnh, đỉnh vòm {(k.cao_mai() + vom['cao']) / 1000:+.3f},", f"cao {vom['cao']} trên mặt mái"]),
    (P(R0 - B_DAI / 2, -17), ["Vành đế thép, bu lông", "neo vào gờ bê tông"]),
    (P(R0 + GO / 2, -37), [f"Gờ BTCT dày {GO}, cao {CAO_GO}", "trên mặt mái hoàn thiện"]),
    (P(R_GO + 200, -46), ["Màng chống thấm mái,", "vén hết chiều cao gờ"]),
    (P(R_CT + 120, -60), [f"Mái: sàn BTCT dày {k.mai['day']}, vữa dốc,", "chống thấm, cách nhiệt, lớp lát"]),
]
for i, (q, dong) in enumerate(dan):
    y = 3150 - 710 * i
    h.net("A-TEXT", q, (XC - 230, y), (XC - 50, y))
    h.to("A-TEXT", [(q[0] + m(.6) * math.cos(j * math.pi / 4), q[1] + m(.6) * math.sin(j * math.pi / 4)) for j in range(8)], "SOLID")
    for j, t in enumerate(dong):
        h.chu("A-TEXT", (XC, y - j * m(3.8)), t, 2.2, "trai")
h.ten_hinh((CX, -5500))

# ================================================================ BANG-CUA
h = b.hinh("BANG-CUA")
m = h.mm
from shapely.geometry import Point, Polygon
TANG, gom = list(k.tang), {}
for t in TANG:
    phong = [(p["ma"], Polygon(p["bien"])) for p in k.tang[t]["phong"]]
    for c in k.cua(t):
        cd = (c["loai"], c["rong"], c["cao"], c["be"], c["canh"])
        g = gom.setdefault(c["ma"], {"cd": cd, "sl": dict.fromkeys(TANG, 0), "o": set()})
        if g["cd"] != cd:
            raise ValueError(f"cửa {c['ma']} tầng {t} khác kích thước: {cd} và {g['cd']}")
        g["sl"][t] += 1
        x, y = (c["a"][0] + c["b"][0]) / 2, (c["a"][1] + c["b"][1]) / 2
        g["o"] |= {ma for ma, pl in phong for s in (-1, 1) if pl.contains(Point(x + s * 300 * c["n"][0], y + s * 300 * c["n"][1]))}
TEN = {"so": "Cửa sổ kính", "vach": "Vách kính cố định", "trong": "Ô chờ, không cánh"}
GHI = {"D1": "Cửa sảnh chính, tự đóng, có gioăng", "D2": "Cửa buồng thang bộ, EI 60, tự đóng", "D3": "Cửa buồng thang ra ngoài nhà, tự đóng",
       "D4": "Cửa khu vệ sinh", "D5": "Cửa phòng thảo luận", "S1": "Cửa sổ khu đọc và tra cứu, trượt", "S4": "Cửa sổ phòng thảo luận, mở quay", "S2": "Cửa sổ buồng thang",
       "S3": "Cửa sổ khu vệ sinh, bệ cao", "VK1": "Vách kính trên trục A", "VK2": "Vách kính cạnh cửa D1",
       "LT": "Lối vào sảnh thang máy", "TM": "Ô cửa tầng thang máy, cửa E 30"}


def hang(ma):
    loai, rong, cao, be, canh = gom[ma]["cd"]
    sl = [gom[ma]["sl"][t] for t in TANG]
    return [ma, f"Cửa đi {canh} cánh" if loai == "di" else TEN[loai], f"{rong} x {cao}", str(be),
            *[str(q) if q else "-" for q in sl], str(sum(sl)), ", ".join(sorted(gom[ma]["o"])), GHI.get(ma, "")]


xep = sorted(gom, key=lambda a: (["di", "so", "vach", "trong"].index(gom[a]["cd"][0]), a))
lap = [a for a in xep if gom[a]["cd"][0] != "trong"]
cong = [sum(gom[a]["sl"][t] for a in lap) for t in TANG]
bang = [["MÃ", "LOẠI", "RỘNG x CAO", "BỆ", *TANG, "TỔNG", "PHÒNG", "GHI CHÚ"]] + [hang(a) for a in lap]
bang += [["", "Cộng cửa và vách", "", "", *map(str, cong), str(sum(cong)), "", "Không tính ô chờ"]]
bang += [hang(a) for a in xep if a not in lap]
COT = [18, 48, 36, 18, 16, 16, 16, 20, 64, 78]
W = m(sum(COT))
h.chu("A-TEXT", (W / 2, 2100), h.v["ten"], 4)
for d in (3.6, 4.4):
    h.net("A-TEXT", (W / 2 - m(33), 2100 - m(d)), (W / 2 + m(33), 2100 - m(d)))
h.chu("A-TEXT", (W, 500), "Kích thước ô cửa, đơn vị mm", 2.2, "phai")
h.bang("A-TABL", (0, 0), COT, bang, cao=10.5, cao_chu=2.8)

# ================================================================ KHUNG-TEN
h = b.hinh("KHUNG-TEN")
m = h.mm
x0, y0, x1, y1 = h.v["khung_nhin"]
h.hcn("A-SHET", x0, y0, x1, y1)
tx, dy, px, ty = x0 + m(25), y0 + m(10), x1 - m(10), y1 - m(10)
h.hcn("A-SHET", tx, dy, px, ty)
N = {q: k.nhin(q) for q in k.hinh if q != "KHUNG-TEN"}
giua = lambda a, i, c, j: (N[a][i] + N[c][j]) / 2
V1, V2 = giua("MB-T1", 2, "MD-NAM", 0), giua("MD-NAM", 2, "3D-TACH", 0)
H1, H2 = giua("MB-T1", 1, "CT-2", 3), giua("MC-1", 1, "BANG-CUA", 3)
H3, H4 = giua("MD-NAM", 1, "MC-1", 3), giua("3D", 1, "3D-TACH", 3)
V3, V4, V5 = giua("CT-1", 2, "CT-2", 0), N["BANG-CUA"][2] + m(8), N["3D-TACH"][2] + m(8)
for p, q in [((V1, ty), (V1, dy)), ((V2, ty), (V2, dy)), ((tx, H1), (V1, H1)), ((V3, H1), (V3, dy)), ((V1, H3), (V2, H3)),
             ((V1, H2), (V2, H2)), ((V4, H2), (V4, dy)), ((V2, H4), (px, H4)), ((V5, H4), (V5, dy))]:
    for ten, (a, c, e, f) in N.items():
        if min(p[0], q[0]) < e and max(p[0], q[0]) > a and min(p[1], q[1]) < f and max(p[1], q[1]) > c:
            raise ValueError(f"vạch ngăn {p}-{q} cắt hình {ten}")
    h.net("A-SHET", p, q)

# ghi chú chung, lấy từ khung
GC = ["Kích thước ghi bằng mm, cao độ ghi bằng m."] + k.d.get("ghi_chu", []) + [
    "Tiết diện thép, số nan và kính của vòm là giả định, phải tính kết cấu trước khi dùng."]
x, y = V4 + m(12), H2 - m(16)
h.chu("A-TEXT", (x, y), "GHI CHÚ CHUNG", 5, "trai")
y -= m(15)
for i, t in enumerate(GC, 1):
    dong = [""]
    for tu in t.split():
        if len(dong[-1]) + len(tu) > 72:
            dong.append("")
        dong[-1] = (dong[-1] + " " + tu).strip()
    h.chu("A-TEXT", (x, y), f"{i}.", 3.2, "trai")
    for d in dong:
        h.chu("A-TEXT", (x + m(8), y), d, 3.2, "trai")
        y -= m(7)
    y -= m(4)

# danh mục hình
RONG = (px - V5) / m(1)
TL = lambda v: "-" if v["loai"] == "bang" else "Không tỷ lệ" if v["loai"] == "3d" else f"1:{k.ty_le / v.get('phong_to', 1):g}"
dm = [["SỐ", "TÊN HÌNH", "TỶ LỆ"]] + [[str(i), k.hinh[q]["ten"], TL(k.hinh[q])] for i, q in enumerate(N, 1)]
h.chu("A-TEXT", ((V5 + px) / 2, H4 - m(12)), "DANH MỤC HÌNH VẼ", 5)
h.bang("A-SHET", (V5 + m(12), H4 - m(23)), [20, RONG - 24 - 80, 60], dm, cao=11, cao_chu=3.5)

# ô tên góc dưới phải
YT = dy + m(150)
hang_ten = [(YT, YT - m(38)), (YT - m(38), YT - m(80)), (YT - m(80), YT - m(105)), (YT - m(105), dy)]
for tren, _ in hang_ten:
    h.net("A-SHET", (V5, tren), (px, tren))


def o_ten(xa, xb, tren, duoi, nhan, nd="", cao=4, du=0):
    h.chu("A-TEXT", (xa + m(4), tren - m(5)), nhan, 2.5, "trai")
    if nd:
        h.chu("A-TEXT", ((xa + xb) / 2, (tren + duoi) / 2 - m(2) + m(du)), nd, cao)


o_ten(V5, px, *hang_ten[0], "CÔNG TRÌNH", k.d["du_an"].upper(), 9)
o_ten(V5, px, *hang_ten[1], "TÊN BẢN VẼ", "BẢN VẼ KIẾN TRÚC TỔNG HỢP", 8, 5)
h.chu("A-TEXT", ((V5 + px) / 2, hang_ten[1][1] + m(9)), "Mặt bằng tầng 1, mặt đứng, mặt cắt, chi tiết, bảng cửa, phối cảnh", 3.5)
for j, hh in ((2, [("KÝ HIỆU", k.d["ky_hieu"], 7), ("TỶ LỆ", f"1:{k.ty_le} và ghi dưới hình", 3.5),
                   ("NGÀY", datetime.date.today().strftime("%d/%m/%Y"), 5)]),
              (3, [("THIẾT KẾ", "", 4), ("CHỦ TRÌ", "", 4), ("CHỮ KÝ", "", 4)])):
    r = (px - V5) / len(hh)
    for i, (nhan, nd, cao) in enumerate(hh):
        if i:
            h.net("A-SHET", (V5 + i * r, hang_ten[j][0]), (V5 + i * r, hang_ten[j][1]))
        o_ten(V5 + i * r, V5 + (i + 1) * r, *hang_ten[j], nhan, nd, cao)
