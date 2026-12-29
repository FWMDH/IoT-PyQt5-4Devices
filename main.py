import sys
import os
import math
import random
from datetime import datetime

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLabel, QPushButton, QFrame, QLCDNumber, QCheckBox
)
from PyQt5.QtCore import Qt, QTimer, QRectF, QPointF
from PyQt5.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont, QPixmap, QPainterPath
)


class ToggleSwitch(QCheckBox):
    """Nút gạt ON/OFF giống giao diện mẫu."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(56, 28)
        self.setCursor(Qt.PointingHandCursor)

    def hitButton(self, pos):
        return self.contentsRect().contains(pos)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        bg = QColor("#22C55E") if self.isChecked() else QColor("#CBD5E1")
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(bg))
        p.drawRoundedRect(QRectF(0, 0, self.width(), self.height()), 14.0, 14.0)

        knob_x = self.width() - 25.0 if self.isChecked() else 3.0
        p.setBrush(QBrush(QColor("#FFFFFF")))
        p.drawEllipse(QRectF(knob_x, 3.0, 22.0, 22.0))
        p.end()


class DeviceIconWidget(QWidget):
    """Tự vẽ icon động cho 4 thiết bị (không lo lỗi thiếu file ảnh)."""
    def __init__(self, device_type="bulb", parent=None):
        super().__init__(parent)
        self.device_type = device_type
        self.is_on = False
        self.fan_angle = 0.0
        self.setFixedSize(76, 76)

    def set_state(self, state: bool):
        self.is_on = state
        self.update()

    def step_animation(self):
        if self.device_type == "fan" and self.is_on:
            self.fan_angle = (self.fan_angle + 22.0) % 360.0
            self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        if self.device_type == "bulb":
            self._draw_bulb(p)
        elif self.device_type == "fan":
            self._draw_fan(p)
        elif self.device_type == "ac":
            self._draw_ac(p)
        p.end()

    def _draw_bulb(self, p: QPainter):
        cx, cy = 38.0, 34.0
        if self.is_on:
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(QColor(254, 240, 138, 140)))
            p.drawEllipse(QRectF(cx - 26, cy - 26, 52, 52))

            p.setPen(QPen(QColor("#F59E0B"), 2.2, Qt.SolidLine, Qt.RoundCap))
            for deg in (-150, -120, -90, -60, -30, 0, 180):
                rad = math.radians(deg)
                p.drawLine(
                    QPointF(cx + 22 * math.cos(rad), cy + 22 * math.sin(rad)),
                    QPointF(cx + 30 * math.cos(rad), cy + 30 * math.sin(rad))
                )

        bulb_fill = QColor("#FDE047") if self.is_on else QColor("#E2E8F0")
        bulb_edge = QColor("#CA8A04") if self.is_on else QColor("#64748B")
        p.setPen(QPen(bulb_edge, 2.0))
        p.setBrush(QBrush(bulb_fill))
        p.drawEllipse(QRectF(cx - 17, cy - 17, 34, 34))

        # Phần đuôi đèn
        p.setBrush(QBrush(QColor("#94A3B8")))
        p.setPen(QPen(QColor("#475569"), 1.6))
        p.drawRoundedRect(QRectF(cx - 9, cy + 14, 18, 8), 2.0, 2.0)
        p.drawRoundedRect(QRectF(cx - 7, cy + 22, 14, 6), 2.5, 2.5)

    def _draw_fan(self, p: QPainter):
        cx, cy = 38.0, 33.0
        ring_color = QColor("#0284C7") if self.is_on else QColor("#94A3B8")
        blade_fill = QColor("#38BDF8") if self.is_on else QColor("#CBD5E1")
        blade_edge = QColor("#0369A1") if self.is_on else QColor("#64748B")

        # Lồng quạt
        p.setPen(QPen(ring_color, 2.0))
        p.setBrush(QBrush(QColor("#F0F9FF") if self.is_on else QColor("#F8FAFC")))
        p.drawEllipse(QRectF(cx - 24, cy - 24, 48, 48))

        # 3 cánh quạt xoay
        for i in range(3):
            p.save()
            p.translate(QPointF(cx, cy))
            p.rotate(self.fan_angle + i * 120.0)
            p.setPen(QPen(blade_edge, 1.5))
            p.setBrush(QBrush(blade_fill))
            p.drawEllipse(QRectF(-5.5, -21.0, 11.0, 20.0))
            p.restore()

        # Trục tâm và chân đế
        p.setPen(QPen(blade_edge, 1.5))
        p.setBrush(QBrush(QColor("#0F172A") if self.is_on else QColor("#64748B")))
        p.drawEllipse(QRectF(cx - 4.5, cy - 4.5, 9.0, 9.0))
        p.drawRect(QRectF(cx - 3, cy + 24, 6, 8))
        p.drawRoundedRect(QRectF(cx - 15, cy + 31, 30, 5), 2.0, 2.0)

    def _draw_ac(self, p: QPainter):
        body_fill = QColor("#E0F2FE") if self.is_on else QColor("#F1F5F9")
        body_edge = QColor("#0284C7") if self.is_on else QColor("#64748B")

        # Thân máy lạnh
        p.setPen(QPen(body_edge, 2.0))
        p.setBrush(QBrush(body_fill))
        p.drawRoundedRect(QRectF(6, 12, 64, 30), 6.0, 6.0)

        # Khe thổi gió
        p.setPen(QPen(body_edge, 1.5))
        p.setBrush(QBrush(QColor("#FFFFFF")))
        p.drawRoundedRect(QRectF(12, 33, 52, 5), 2.0, 2.0)

        # Đèn nguồn trên thân máy
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(QColor("#22C55E") if self.is_on else QColor("#94A3B8")))
        p.drawEllipse(QRectF(59, 18, 6, 6))

        # Luồng gió mát khi bật
        if self.is_on:
            p.setPen(QPen(QColor("#0EA5E9"), 2.2, Qt.SolidLine, Qt.RoundCap))
            for x in (20.0, 38.0, 56.0):
                p.drawLine(QPointF(x, 45), QPointF(x - 4, 54))
                p.drawLine(QPointF(x - 4, 54), QPointF(x, 63))


class DeviceCard(QFrame):
    """Thẻ điều khiển 1 thiết bị gồm tên, icon, trạng thái và công tắc gạt."""
    def __init__(self, title: str, device_type: str, on_toggle_cb, parent=None):
        super().__init__(parent)
        self.title = title
        self.on_toggle_cb = on_toggle_cb
        self.setObjectName("deviceCard")
        self.setFixedWidth(155)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)
        layout.setAlignment(Qt.AlignCenter)

        self.lbl_title = QLabel(title)
        self.lbl_title.setAlignment(Qt.AlignCenter)
        self.lbl_title.setWordWrap(True)
        self.lbl_title.setFont(QFont("Segoe UI", 8, QFont.Bold))

        self.icon_widget = DeviceIconWidget(device_type)

        self.lbl_status = QLabel("TẮT (OFF)")
        self.lbl_status.setAlignment(Qt.AlignCenter)
        self.lbl_status.setFont(QFont("Segoe UI", 8, QFont.Bold))

        self.switch = ToggleSwitch()
        self.switch.toggled.connect(self._on_switch_toggled)

        layout.addWidget(self.lbl_title)
        layout.addWidget(self.icon_widget, alignment=Qt.AlignCenter)
        layout.addWidget(self.lbl_status)
        layout.addWidget(self.switch, alignment=Qt.AlignCenter)

        self._update_style(False)

    def _on_switch_toggled(self, checked: bool):
        self.icon_widget.set_state(checked)
        self._update_style(checked)
        self.on_toggle_cb(self.title, checked)

    def _update_style(self, is_on: bool):
        if is_on:
            self.lbl_status.setText("BẬT (ON)")
            self.lbl_status.setStyleSheet(
                "color: #15803D; background: #DCFCE7; border-radius: 6px; padding: 2px 8px; border: none;"
            )
            self.setStyleSheet(
                "#deviceCard { background: #FFFFFF; border: 2px solid #22C55E; border-radius: 12px; }"
            )
        else:
            self.lbl_status.setText("TẮT (OFF)")
            self.lbl_status.setStyleSheet(
                "color: #64748B; background: #F1F5F9; border-radius: 6px; padding: 2px 8px; border: none;"
            )
            self.setStyleSheet(
                "#deviceCard { background: #FFFFFF; border: 1.5px solid #CBD5E1; border-radius: 12px; }"
            )


class TempChartWidget(QWidget):
    """Biểu đồ nhiệt độ thời gian thực của 2 phòng (20°C - 50°C)."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(280, 270)
        self.values_living = [29.4, 29.8, 29.5, 30.1, 29.9, 30.4, 30.2, 29.7, 30.0, 30.5, 30.1, 29.8]
        self.values_bed    = [27.2, 27.5, 27.1, 27.8, 27.6, 28.0, 27.9, 27.4, 27.7, 28.1, 27.6, 27.3]

    def add_point(self, t_living: float, t_bed: float):
        self.values_living.append(t_living)
        self.values_bed.append(t_bed)
        if len(self.values_living) > 18:
            self.values_living.pop(0)
            self.values_bed.pop(0)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        w, h = float(self.width()), float(self.height())
        p.fillRect(QRectF(0, 0, w, h), QColor("#FFFFFF"))

        left, right, top, bottom = 44.0, 18.0, 28.0, 26.0
        cw = w - left - right
        ch = h - top - bottom
        y_min, y_max = 20.0, 50.0

        # Chú thích màu (Legend)
        p.setFont(QFont("Segoe UI", 8, QFont.Bold))
        p.setPen(QPen(QColor("#EF4444"), 2.5))
        p.drawLine(QPointF(left + 4, 12), QPointF(left + 20, 12))
        p.setPen(QPen(QColor("#1E293B"), 1.0))
        p.drawText(QRectF(left + 24, 4, 85, 16), Qt.AlignVCenter, "Phòng khách")

        p.setPen(QPen(QColor("#0284C7"), 2.5))
        p.drawLine(QPointF(left + 115, 12), QPointF(left + 131, 12))
        p.setPen(QPen(QColor("#1E293B"), 1.0))
        p.drawText(QRectF(left + 135, 4, 85, 16), Qt.AlignVCenter, "Phòng ngủ")

        # Lưới ngang và nhãn trục Y
        p.setFont(QFont("Segoe UI", 8))
        for temp in range(20, 55, 5):
            ratio = (temp - y_min) / (y_max - y_min)
            y = top + ch * (1.0 - ratio)
            p.setPen(QPen(QColor("#E2E8F0"), 1.0, Qt.DashLine))
            p.drawLine(QPointF(left, y), QPointF(w - right, y))

            p.setPen(QPen(QColor("#475569"), 1.0))
            p.drawText(QRectF(2, y - 8, left - 6, 16), Qt.AlignRight | Qt.AlignVCenter, f"{temp}°C")

        # Trục tọa độ và nhãn trục X
        p.setPen(QPen(QColor("#334155"), 1.6))
        p.drawLine(QPointF(left, top), QPointF(left, top + ch))
        p.drawLine(QPointF(left, top + ch), QPointF(w - right, top + ch))

        p.setFont(QFont("Segoe UI", 7))
        p.setPen(QPen(QColor("#64748B"), 1.0))
        p.drawText(QRectF(left, top + ch + 4, cw, 16), Qt.AlignCenter, "Thời gian (cập nhật mỗi 1,5 giây)")

        def draw_series(vals, line_color, fill_alpha, label_offset_y):
            if len(vals) < 2:
                return
            step_x = cw / (len(vals) - 1)
            pts = []
            for idx, v in enumerate(vals):
                clamped = max(y_min, min(y_max, v))
                px = left + idx * step_x
                py = top + ch * (1.0 - (clamped - y_min) / (y_max - y_min))
                pts.append(QPointF(px, py))

            area = QPainterPath()
            area.moveTo(pts[0].x(), top + ch)
            for pt in pts:
                area.lineTo(pt)
            area.lineTo(pts[-1].x(), top + ch)
            area.closeSubpath()
            c_fill = QColor(line_color)
            c_fill.setAlpha(fill_alpha)
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(c_fill))
            p.drawPath(area)

            path = QPainterPath()
            path.moveTo(pts[0])
            for pt in pts[1:]:
                path.lineTo(pt)
            p.setPen(QPen(QColor(line_color), 2.2))
            p.setBrush(Qt.NoBrush)
            p.drawPath(path)

            last_pt = pts[-1]
            p.setBrush(QBrush(QColor(line_color)))
            p.drawEllipse(QRectF(last_pt.x() - 3.5, last_pt.y() - 3.5, 7.0, 7.0))
            p.setFont(QFont("Segoe UI", 8, QFont.Bold))
            p.drawText(
                QRectF(last_pt.x() - 44, last_pt.y() + label_offset_y, 46, 15),
                Qt.AlignRight, f"{vals[-1]:.1f}°C"
            )

        draw_series(self.values_living, "#EF4444", 30, -19)
        draw_series(self.values_bed, "#0284C7", 20, 6)
        p.end()

class SmartHomeApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Hệ Thống Điều Khiển 4 Thiết Bị IoT - PyQt5")
        self.setFixedSize(920, 610)
        self.setStyleSheet("QMainWindow { background-color: #F1F5F9; }")

        self.cards = []
        self._build_ui()

        # Timer xoay cánh quạt mượt (60 ms)
        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self._tick_animation)
        self.anim_timer.start(60)

        # Timer cập nhật nhiệt độ, độ ẩm và biểu đồ mỗi 1.5 giây
        self.sensor_timer = QTimer(self)
        self.sensor_timer.timeout.connect(self._update_sensors)
        self.sensor_timer.start(1500)
        self._update_sensors()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(16, 12, 16, 12)
        main_layout.setSpacing(12)

        # ================= HEADER TRƯỜNG / MÔN / SINH VIÊN =================
        header = QFrame()
        header.setStyleSheet(
            "QFrame { background: #FFFFFF; border: 1.5px solid #CBD5E1; border-radius: 12px; }"
        )
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(14, 10, 16, 10)

        # Logo HCMUTE (tự đọc file logo_ute.png nếu có, không thì hiện khung chữ UTE)
        lbl_logo = QLabel()
        lbl_logo.setFixedSize(72, 72)
        lbl_logo.setAlignment(Qt.AlignCenter)
        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo_ute.png")
        if os.path.exists(logo_path):
            pix = QPixmap(logo_path).scaled(68, 68, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            lbl_logo.setPixmap(pix)
            lbl_logo.setStyleSheet("border: none;")
        else:
            lbl_logo.setText("HCMUTE")
            lbl_logo.setFont(QFont("Segoe UI", 10, QFont.Bold))
            lbl_logo.setStyleSheet(
                "background: #1E3A8A; color: #FFFFFF; border-radius: 36px; border: 2px solid #3B82F6;"
            )

        # Thông tin trường & môn học ở giữa
        mid_box = QVBoxLayout()
        mid_box.setSpacing(2)
        for text, size, color in [
            ("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ KỸ THUẬT TP.HCM", 12, "#1E3A8A"),
            ("KHOA ĐIỆN - ĐIỆN TỬ", 10, "#334155"),
            ("CƠ SỞ VÀ ỨNG DỤNG IOT (ITFA436064)", 10, "#0284C7"),
        ]:
            lbl = QLabel(text)
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setFont(QFont("Segoe UI", size, QFont.Bold))
            lbl.setStyleSheet(f"color: {color}; border: none;")
            mid_box.addWidget(lbl)

        # Thông tin sinh viên bên phải
        right_box = QVBoxLayout()
        right_box.setSpacing(3)
        lbl_sv = QLabel("MAI ĐĂNG HUY")
        lbl_sv.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lbl_sv.setFont(QFont("Segoe UI", 10, QFont.Bold))
        lbl_sv.setStyleSheet("color: #0F172A; border: none;")

        lbl_mssv = QLabel("MSSV: 24119136")
        lbl_mssv.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lbl_mssv.setFont(QFont("Segoe UI", 10, QFont.Bold))
        lbl_mssv.setStyleSheet("color: #334155; border: none;")
        right_box.addWidget(lbl_sv)
        right_box.addWidget(lbl_mssv)

        h_layout.addWidget(lbl_logo)
        h_layout.addStretch(1)
        h_layout.addLayout(mid_box)
        h_layout.addStretch(1)
        h_layout.addLayout(right_box)
        main_layout.addWidget(header)

        # ================= NỘI DUNG CHÍNH: TRÁI (4 THIẾT BỊ) + PHẢI (BIỂU ĐỒ) =================
        body_layout = QHBoxLayout()
        body_layout.setSpacing(14)

        left_col = QVBoxLayout()
        left_col.setSpacing(10)

        # Phòng khách: Thiết bị 1 & 2 + Nhiệt độ / Độ ẩm
        room1, self.lcd_t1, self.lcd_h1 = self._create_room_box(
            "PHÒNG KHÁCH",
            [("ĐÈN PHÒNG KHÁCH", "bulb"), ("QUẠT PHÒNG KHÁCH", "fan")]
        )
        # Phòng ngủ: Thiết bị 3 & 4 + Nhiệt độ / Độ ẩm
        room2, self.lcd_t2, self.lcd_h2 = self._create_room_box(
            "PHÒNG NGỦ",
            [("ĐÈN PHÒNG NGỦ", "bulb"), ("MÁY LẠNH", "ac")]
        )
        left_col.addWidget(room1)
        left_col.addWidget(room2)

        # Cột phải: Biểu đồ thời tiết + Điều khiển nhanh
        right_panel = QFrame()
        right_panel.setStyleSheet(
            "QFrame { background: #FFFFFF; border: 1.5px solid #CBD5E1; border-radius: 12px; }"
        )
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(12, 10, 12, 12)
        right_layout.setSpacing(8)

        lbl_chart = QLabel("BIỂU ĐỒ NHIỆT ĐỘ THỜI GIAN THỰC")
        lbl_chart.setFont(QFont("Segoe UI", 9, QFont.Bold))
        lbl_chart.setStyleSheet("color: #1E3A8A; border: none;")
        right_layout.addWidget(lbl_chart)

        self.chart = TempChartWidget()
        right_layout.addWidget(self.chart)

        # Khung nút Bật tất cả / Tắt tất cả
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        btn_all_on = QPushButton("BẬT TẤT CẢ (ALL ON)")
        btn_all_on.setCursor(Qt.PointingHandCursor)
        btn_all_on.setFixedHeight(36)
        btn_all_on.setFont(QFont("Segoe UI", 9, QFont.Bold))
        btn_all_on.setStyleSheet(
            "QPushButton { background: #16A34A; color: white; border: none; border-radius: 8px; }"
            "QPushButton:hover { background: #15803D; }"
        )
        btn_all_on.clicked.connect(lambda: self._set_all_devices(True))

        btn_all_off = QPushButton("TẮT TẤT CẢ (ALL OFF)")
        btn_all_off.setCursor(Qt.PointingHandCursor)
        btn_all_off.setFixedHeight(36)
        btn_all_off.setFont(QFont("Segoe UI", 9, QFont.Bold))
        btn_all_off.setStyleSheet(
            "QPushButton { background: #DC2626; color: white; border: none; border-radius: 8px; }"
            "QPushButton:hover { background: #B91C1C; }"
        )
        btn_all_off.clicked.connect(lambda: self._set_all_devices(False))

        btn_row.addWidget(btn_all_on)
        btn_row.addWidget(btn_all_off)
        right_layout.addLayout(btn_row)

        # Thanh tóm tắt trạng thái
        self.lbl_summary = QLabel("Trạng thái: Đang bật 0 / 4 thiết bị")
        self.lbl_summary.setAlignment(Qt.AlignCenter)
        self.lbl_summary.setFont(QFont("Segoe UI", 9, QFont.Bold))
        self.lbl_summary.setStyleSheet(
            "background: #EFF6FF; color: #1E40AF; border: 1px solid #BFDBFE; "
            "border-radius: 8px; padding: 8px;"
        )
        right_layout.addWidget(self.lbl_summary)

        body_layout.addLayout(left_col, stretch=5)
        body_layout.addWidget(right_panel, stretch=4)
        main_layout.addLayout(body_layout)

    def _create_room_box(self, room_title: str, devices):
        box = QFrame()
        box.setStyleSheet(
            "QFrame { background: #F8FAFC; border: 1.5px solid #CBD5E1; border-radius: 12px; }"
        )
        v_layout = QVBoxLayout(box)
        v_layout.setContentsMargins(12, 8, 12, 10)
        v_layout.setSpacing(6)

        lbl_room = QLabel(room_title)
        lbl_room.setFont(QFont("Segoe UI", 9, QFont.Bold))
        lbl_room.setStyleSheet("color: #0F172A; border: none;")
        v_layout.addWidget(lbl_room)

        row = QHBoxLayout()
        row.setSpacing(10)

        for name, dtype in devices:
            card = DeviceCard(name, dtype, self._on_device_changed)
            self.cards.append(card)
            row.addWidget(card)

        # Khối LCD nhiệt độ & độ ẩm kế bên 2 thiết bị
        sensor_box = QVBoxLayout()
        sensor_box.setSpacing(6)
        sensor_box.setAlignment(Qt.AlignVCenter)

        lcd_temp = self._make_sensor_lcd("NHIỆT ĐỘ (°C)", "#DC2626")
        lcd_humi = self._make_sensor_lcd("ĐỘ ẨM (%)", "#0284C7")
        sensor_box.addWidget(lcd_temp[0])
        sensor_box.addWidget(lcd_humi[0])

        row.addLayout(sensor_box)
        v_layout.addLayout(row)
        return box, lcd_temp[1], lcd_humi[1]

    def _make_sensor_lcd(self, label_text: str, color_hex: str):
        container = QFrame()
        container.setFixedWidth(138)
        container.setStyleSheet(
            "QFrame { background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 8px; }"
        )
        lay = QVBoxLayout(container)
        lay.setContentsMargins(8, 5, 8, 6)
        lay.setSpacing(3)

        lbl = QLabel(label_text)
        lbl.setFont(QFont("Segoe UI", 8, QFont.Bold))
        lbl.setStyleSheet(f"color: {color_hex}; border: none;")

        lcd = QLCDNumber()
        lcd.setDigitCount(5)
        lcd.setFixedHeight(32)
        lcd.setSegmentStyle(QLCDNumber.Flat)
        lcd.setStyleSheet(
            "QLCDNumber { background: #F8FAFC; color: #0F172A; border: 1px solid #E2E8F0; border-radius: 5px; }"
        )

        lay.addWidget(lbl)
        lay.addWidget(lcd)
        return container, lcd

    def _on_device_changed(self, name: str, state: bool):
        now = datetime.now().strftime("%H:%M:%S")
        status_str = "ON" if state else "OFF"
        print(f"[{now}] {name} -> {status_str}")
        self._refresh_summary()

    def _set_all_devices(self, state: bool):
        for card in self.cards:
            card.switch.setChecked(state)
        self._refresh_summary()

    def _refresh_summary(self):
        on_count = sum(1 for c in self.cards if c.switch.isChecked())
        now = datetime.now().strftime("%H:%M:%S")
        self.lbl_summary.setText(f"Trạng thái: Đang bật {on_count} / 4 thiết bị  |  {now}")

    def _tick_animation(self):
        for card in self.cards:
            card.icon_widget.step_animation()

    def _update_sensors(self):
        t1 = round(random.uniform(29.0, 31.2), 1)
        h1 = round(random.uniform(55.0, 64.0), 1)
        t2 = round(random.uniform(26.5, 29.0), 1)
        h2 = round(random.uniform(58.0, 66.0), 1)

        self.lcd_t1.display(f"{t1:.1f}")
        self.lcd_h1.display(f"{h1:.1f}")
        self.lcd_t2.display(f"{t2:.1f}")
        self.lcd_h2.display(f"{h2:.1f}")
        self.chart.add_point(t1, t2)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SmartHomeApp()
    window.show()
    sys.exit(app.exec_())