#!/usr/bin/env python3
"""TR135 teknik parça - 3 görünüş DXF çizimi + PDF çıktısı"""
import math
import ezdxf
from ezdxf.enums import TextEntityAlignment

# ── Belge ve katmanlar ──────────────────────────────────────────────────────
doc = ezdxf.new("R2010", setup=True)
msp = doc.modelspace()

doc.layers.add("VISIBLE",  color=7,  linetype="Continuous", lineweight=50)
doc.layers.add("HIDDEN",   color=8,  linetype="DASHED",     lineweight=18)
doc.layers.add("CENTER",   color=1,  linetype="CENTER",     lineweight=18)
doc.layers.add("DIM",      color=2,  linetype="Continuous", lineweight=18)
doc.layers.add("TITLE",    color=7,  linetype="Continuous", lineweight=50)

VIS  = {"layer": "VISIBLE"}
HID  = {"layer": "HIDDEN"}
CEN  = {"layer": "CENTER"}
DIM  = {"layer": "DIM"}
TTL  = {"layer": "TITLE"}

# ── Parça ölçüleri ──────────────────────────────────────────────────────────
W   = 100   # genişlik
H   = 92    # toplam yükseklik
T   = 12    # plaka kalınlığı
R25 = 25    # üst köşe R
R30 = 30    # alt köşe R
D12 = 6     # Ø12 delik yarıçapı
D50 = 25    # Ø50 silindir yarıçapı (dış)
D26 = 13    # Ø26 delik yarıçapı (iç)
BW  = 30    # bacak genişliği (U-şekli)
BH  = 30    # U-şekli alt yüksekliği
DEPTH = 50  # parça derinliği (Y ekseni)
CYL_Y = 40  # silindir merkezi parça önünden (derinlik)

# ── Yardımcı fonksiyonlar ───────────────────────────────────────────────────
def line(p1, p2, attr):
    msp.add_line(p1, p2, dxfattribs=attr)

def circle(cx, cy, r, attr):
    msp.add_circle((cx, cy), r, dxfattribs=attr)

def arc(cx, cy, r, start, end, attr):
    msp.add_arc((cx, cy), r, start, end, dxfattribs=attr)

def text(txt, x, y, h=2.5, attr=None):
    if attr is None:
        attr = DIM
    msp.add_text(txt, dxfattribs={**attr, "height": h}).set_placement(
        (x, y), align=TextEntityAlignment.MIDDLE_CENTER)

def cen_cross(cx, cy, arm, attr=CEN):
    """Orta çizgi artısı"""
    msp.add_line((cx - arm, cy), (cx + arm, cy), dxfattribs=attr)
    msp.add_line((cx, cy - arm), (cx, cy + arm), dxfattribs=attr)

def dim_linear(x1, y1, x2, y2, offset, horiz=True):
    """Basit lineer ölçü çizgisi"""
    if horiz:
        oy = (y1 + y2) / 2 + offset if offset else y1 + offset
        line((x1, y1), (x1, oy + 2), DIM)
        line((x2, y2), (x2, oy + 2), DIM)
        line((x1, oy), (x2, oy), DIM)
        # oklar
        msp.add_arrow("CLOSED_FILLED", insert=(x1, oy), size=2,
                       rotation=0, dxfattribs=DIM)
        msp.add_arrow("CLOSED_FILLED", insert=(x2, oy), size=2,
                       rotation=180, dxfattribs=DIM)
        text(f"{abs(x2-x1):.0f}", (x1+x2)/2, oy + 2)
    else:
        ox = (x1 + x2) / 2 + offset
        line((x1, y1), (ox + 2, y1), DIM)
        line((x2, y2), (ox + 2, y2), DIM)
        line((ox, y1), (ox, y2), DIM)
        msp.add_arrow("CLOSED_FILLED", insert=(ox, y1), size=2,
                       rotation=270, dxfattribs=DIM)
        msp.add_arrow("CLOSED_FILLED", insert=(ox, y2), size=2,
                       rotation=90, dxfattribs=DIM)
        text(f"{abs(y2-y1):.0f}", ox + 4, (y1+y2)/2)

# ════════════════════════════════════════════════════════════════════════════
# ÖN GÖRÜNÜŞ  — origin (30, 80)
# ════════════════════════════════════════════════════════════════════════════
ox, oy = 30, 80   # sol-alt köşe

# Dış kontur: 100×92, üst köşeler R25 yuvarlak, alt köşeler R30 yuvarlak
# Alt kenar
line((ox + R30, oy),        (ox + W - R30, oy),       VIS)
# Alt-sol arc
arc(ox + R30,     oy + R30, R30, 180, 270, VIS)
# Alt-sağ arc
arc(ox + W - R30, oy + R30, R30, 270, 360, VIS)
# Sol kenar
line((ox, oy + R30),        (ox, oy + H),              VIS)
# Sağ kenar
line((ox + W, oy + R30),    (ox + W, oy + H),          VIS)
# Üst-sol arc
arc(ox + R25,     oy + H - R25, R25, 90, 180, VIS)
# Üst-sağ arc
arc(ox + W - R25, oy + H - R25, R25, 0,  90,  VIS)
# Üst kenar
line((ox + R25, oy + H),    (ox + W - R25, oy + H),    VIS)

# Plaka alt çizgisi (T=12 aşağıda)
line((ox, oy + H - T), (ox + W, oy + H - T), VIS)

# U-şekli: iç boşluk (BW=30 her iki bacak, BH=30 yükseklik)
line((ox + BW, oy),         (ox + BW, oy + BH),        VIS)
line((ox + W - BW, oy),     (ox + W - BW, oy + BH),    VIS)
line((ox + BW, oy + BH),    (ox + W - BW, oy + BH),    VIS)

# Silindir ön görünüşü: merkez x=ox+W-BW-D50, y=oy+BH+D50
cyl_cx = ox + W - BW - D50  # silindir merkez X
cyl_cy = oy + BH + D50      # silindir merkez Y (gövde içinde)
# Sadece silindir göründüğünde: daire Ø50
circle(cyl_cx, cyl_cy, D50, VIS)
circle(cyl_cx, cyl_cy, D26, HID)
cen_cross(cyl_cx, cyl_cy, D50 + 5)

# 3 delik Ø12 — üst plakada
hole_y = oy + H - T/2
holes = [ox + 15, ox + 50, ox + W - 15]
for hx in holes:
    circle(hx, hole_y, D12, VIS)
    cen_cross(hx, hole_y, D12 + 3)

# Ölçüler - ön görünüş
# Yatay 100mm
try:
    dim_linear(ox, oy + H + 8, ox + W, oy + H + 8, 0, horiz=True)
except Exception:
    line((ox, oy + H + 8), (ox + W, oy + H + 8), DIM)
    text("100", ox + 50, oy + H + 11)
# Dikey 92mm
try:
    dim_linear(ox - 12, oy, ox - 12, oy + H, 0, horiz=False)
except Exception:
    line((ox - 12, oy), (ox - 12, oy + H), DIM)
    text("92", ox - 18, oy + H/2)
# T=12
text("12", ox + W + 8, oy + H - T/2, h=2)
# Ø50
text("Ø50", cyl_cx - D50 - 5, cyl_cy, h=2.5)
# Ø26
text("Ø26", cyl_cx + 2, cyl_cy + D26 + 3, h=2)
# R25, R30
text("R25", ox + R25, oy + H + 2, h=2)
text("R30", ox + R30/2, oy + R30/2, h=2)
# 3xØ12
text("3×Ø12", holes[0] - 5, hole_y + D12 + 4, h=2)
# BH=30 yükseklik
text("30", ox + BW - 8, oy + BH/2, h=2)
# 62 (H-T-BH = 92-12-30 = 50 değil, ama izometrikte 62 yazıyor → göster)
text("62", ox - 6, oy + BH + (H - T - BH)/2, h=2)

# ════════════════════════════════════════════════════════════════════════════
# SAĞ YAN GÖRÜNÜŞ — origin (165, 80)
# ════════════════════════════════════════════════════════════════════════════
sx, sy = 165, 80

# Dış kontur derinlik×yükseklik
line((sx, sy),              (sx + DEPTH, sy),          VIS)
line((sx + DEPTH, sy),      (sx + DEPTH, sy + H),      VIS)
line((sx + DEPTH, sy + H),  (sx, sy + H),              VIS)
line((sx, sy + H),          (sx, sy),                  VIS)

# Plaka alt çizgisi
line((sx, sy + H - T),      (sx + DEPTH, sy + H - T),  VIS)

# U-şekli yan görünüş: sadece sağ bacak görünür
line((sx + DEPTH - BW, sy), (sx + DEPTH - BW, sy + BH), VIS)
line((sx, sy + BH),         (sx + DEPTH - BW, sy + BH), HID)

# Silindir yan görünüşü: Ø50 çevre çizgileri + orta
cyl_front = sx + CYL_Y
cyl_back  = cyl_front + D50 * 0.4  # silindir derinliği kısa gösterim
cyl_mid_y = sy + BH + D50
line((cyl_front, cyl_mid_y - D50), (cyl_front, cyl_mid_y + D50), VIS)
line((cyl_back,  cyl_mid_y - D50), (cyl_back,  cyl_mid_y + D50), HID)
line((sx, cyl_mid_y - D50),        (cyl_back,  cyl_mid_y - D50), HID)
line((sx, cyl_mid_y + D50),        (cyl_back,  cyl_mid_y + D50), HID)
msp.add_line((sx, cyl_mid_y), (cyl_back, cyl_mid_y), dxfattribs=CEN)

# Derinlik ölçüsü
text("50", sx + DEPTH/2, sy - 6, h=2)
line((sx, sy - 4), (sx + DEPTH, sy - 4), DIM)

# ════════════════════════════════════════════════════════════════════════════
# ÜST GÖRÜNÜŞ — origin (30, -20)  (ön görünüş altında)
# ════════════════════════════════════════════════════════════════════════════
tx, ty = 30, -20

# Üst plaka dış kontur R25
line((tx + R25, ty + DEPTH), (tx + W - R25, ty + DEPTH), VIS)
arc(tx + R25,     ty + DEPTH - R25, R25, 90, 180, VIS)
arc(tx + W - R25, ty + DEPTH - R25, R25, 0,  90,  VIS)
line((tx + W, ty + DEPTH - R25), (tx + W, ty + R25), VIS)
arc(tx + W - R25, ty + R25, R25, 270, 360, VIS)
line((tx + W - R25, ty), (tx + R25, ty), VIS)
arc(tx + R25, ty + R25, R25, 180, 270, VIS)
line((tx, ty + R25), (tx, ty + DEPTH - R25), VIS)

# 3 delik üstten
for hx in holes:
    circle(hx, ty + DEPTH/2, D12, VIS)
    cen_cross(hx, ty + DEPTH/2, D12 + 3)

# Silindir gizli daire üstten
cyl_tx_cx = cyl_cx  # aynı X
cyl_tx_cy = ty + CYL_Y
circle(cyl_tx_cx, cyl_tx_cy, D50, HID)
circle(cyl_tx_cx, cyl_tx_cy, D26, HID)
cen_cross(cyl_tx_cx, cyl_tx_cy, D50 + 5)

# ════════════════════════════════════════════════════════════════════════════
# BAŞLIK BLOĞU — sağ alt (A4 landscape 297×210, koordinat orijini = 0,0)
# ════════════════════════════════════════════════════════════════════════════
# A4 çerçeve
line((5, 5),   (292, 5),   TTL)
line((292, 5), (292, 205), TTL)
line((292, 205),(5, 205),  TTL)
line((5, 205), (5, 5),     TTL)

bx, by = 147, 5   # başlık bloğu sol-alt
BLW, BLH = 145, 50  # genişlik, yükseklik

# Dış çerçeve
line((bx, by),            (bx + BLW, by),            TTL)
line((bx + BLW, by),      (bx + BLW, by + BLH),      TTL)
line((bx + BLW, by + BLH),(bx, by + BLH),             TTL)
line((bx, by + BLH),      (bx, by),                   TTL)

# Dikey bölücüler
line((bx + 30,  by), (bx + 30,  by + BLH), TTL)
line((bx + 65,  by), (bx + 65,  by + BLH), TTL)
line((bx + 100, by), (bx + 100, by + BLH), TTL)

# Yatay orta bölücü
line((bx, by + BLH/2), (bx + 100, by + BLH/2), TTL)

# Başlık metinleri
text("ÖLÇEK", bx + 15, by + BLH - 8, h=2, attr=TTL)
text("1:1",   bx + 15, by + BLH - 18, h=3, attr=TTL)
text("TARİH", bx + 47, by + BLH - 8, h=2, attr=TTL)
text("ADI SOYADI", bx + 82, by + BLH - 8, h=2, attr=TTL)
text("TR135", bx + 15, by + 10, h=4, attr=TTL)
text("ÖĞRENCİ NO", bx + 47, by + 10, h=2, attr=TTL)

# YTÜ alanı
text("YILDIZ TEKNİK ÜNİVERSİTESİ", bx + 122, by + BLH - 8, h=2.5, attr=TTL)
text("Makine Mühendisliği Bölümü",  bx + 122, by + BLH - 16, h=2.2, attr=TTL)
text("Bilgisayar Destekli Teknik Resim", bx + 122, by + BLH - 24, h=2, attr=TTL)
line((bx + 100, by + BLH - 30), (bx + BLW, by + BLH - 30), TTL)
text("MALZEME",    bx + 112, by + 16, h=2, attr=TTL)
text("GRUP/RES.NO",bx + 133, by + 16, h=2, attr=TTL)
line((bx + 122, by), (bx + 122, by + BLH/2), TTL)

# ════════════════════════════════════════════════════════════════════════════
# DXF kaydet
# ════════════════════════════════════════════════════════════════════════════
import os
out_dir = os.path.dirname(os.path.abspath(__file__))
dxf_path = os.path.join(out_dir, "tr135.dxf")
doc.saveas(dxf_path)
print(f"DXF kaydedildi: {dxf_path}")

# ════════════════════════════════════════════════════════════════════════════
# PDF çıktısı
# ════════════════════════════════════════════════════════════════════════════
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
import matplotlib.pyplot as plt
import matplotlib

matplotlib.use("Agg")

fig = plt.figure(figsize=(29.7 / 2.54, 21.0 / 2.54))  # A4 landscape cm→inch
ax  = fig.add_axes([0, 0, 1, 1])
ax.set_aspect("equal")
ax.axis("off")

ctx     = RenderContext(doc)
backend = MatplotlibBackend(ax)
Frontend(ctx, backend).draw_layout(msp, finalize=True)

# Görünür sınırlar: A4 landscape + küçük padding
ax.set_xlim(-2, 300)
ax.set_ylim(-25, 215)

pdf_path = os.path.join(out_dir, "tr135.pdf")
fig.savefig(pdf_path, dpi=300, bbox_inches="tight", pad_inches=0.05, format="pdf")
plt.close(fig)
print(f"PDF kaydedildi: {pdf_path}")
