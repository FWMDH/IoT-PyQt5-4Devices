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
    """Công tắc gạt ON/OFF."""
    def __init__(self, active_color="#10B981", parent=None):
        super().__init__(parent)
        self.active_color = active_color
        self.setFixedSize(56, 26)
        self.setCursor(Qt.PointingHandCursor)

    def hitButton(self, pos):
        return self.contentsRect().contains(pos)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        bg = QColor(self.active_color) if self.isChecked() else QColor("#CBD5E1")
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(bg))
        p.drawRoundedRect(QRectF(0, 0, self.width(), self.height()), 13.0, 13.0)

        knob_x = self.width() - 23.0 if self.isChecked() else 3.0
        p.setBrush(QBrush(QColor("#FFFFFF")))
        p.drawEllipse(QRectF(knob_x, 3.0, 20.0, 20.0))
        p.end()


class GreenhouseIconWidget(QWidget):
    """Tự vẽ 4 icon thiết bị nhà kính có chuyển động khi bật."""
    def __init__(self, device_type: str, parent=None):
        super().__init__(parent)
        self.device_type = device_type
        self.is_on = False
        self.phase = 0.0
        self.setFixedSize(68, 68)

    def set_state(self, state: bool):
        self.is_on = state
        self.update()

    def step_animation(self):
        if self.is_on:
            self.phase = (self.phase + 18.0) % 360.0
            self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        if self.device_type == "pump":
            self._draw_pump(p)
        elif self.device_type == "mist":
            self._draw_mist(p)
        elif self.device_type == "grow_light":
            self._draw_grow_light(p)
        elif self.device_type == "fan":
            self._draw_fan(p)
        p.end()

    def _draw_pump(self, p: QPainter):
        body_fill = QColor("#DBEAFE") if self.is_on else QColor("#F1F5F9")
        edge = QColor("#0284C7") if self.is_on else QColor("#64748B")

        # Chân đế và thân motor bơm
        p.setPen(QPen(edge, 1.8))
        p.setBrush(QBrush(QColor("#64748B")))
        p.drawRoundedRect(QRectF(10, 50, 34, 6), 2.0, 2.0)

        p.setBrush(QBrush(body_fill))
        p.drawRoundedRect(QRectF(10, 30, 26, 20), 4.0, 4.0)
        p.drawEllipse(QRectF(28, 28, 18, 22))

        # Ống dẫn nước hướng lên và vòi phun
        p.setPen(QPen(edge, 3.2, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(37, 28), QPointF(37, 14))
        p.drawLine(QPointF(37, 14), QPointF(48, 14))

        # Các giọt nước phun ra khi bật
        if self.is_on:
            offset = (self.phase / 360.0) * 14.0
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(QColor("#0EA5E9")))
            for i in range(3):
                t = ((offset + i * 5.0) % 15.0) / 15.0
                dx = 50.0 + t * 12.0
                dy = 15.0 + (t * t) * 32.0
                p.drawEllipse(QRectF(dx - 2.6, dy - 2.6, 5.2, 5.2))
                p.drawEllipse(QRectF(dx - 6.0, dy + 4.0, 4.0, 4.0))

    def _draw_mist(self, p: QPainter):
        edge = QColor("#0891B2") if self.is_on else QColor("#64748B")

        # Thanh ống phun sương phía trên và 3 đầu béc
        p.setPen(QPen(edge, 2.2))
        p.setBrush(QBrush(QColor("#CFFAFE") if self.is_on else QColor("#E2E8F0")))
        p.drawRoundedRect(QRectF(8, 10, 52, 8), 3.0, 3.0)

        for nx in (18.0, 34.0, 50.0):
            p.drawRect(QRectF(nx - 2.5, 18, 5, 6))

        # Hạt sương rơi tản xuống dưới khi bật
        if self.is_on:
            shift = (self.phase / 360.0) * 18.0
            p.setPen(Qt.NoPen)
            for nx in (18.0, 34.0, 50.0):
                for row in range(3):
                    dy = 27.0 + ((shift + row * 10.0) % 30.0)
                    spread = (dy - 26.0) * 0.18
                    alpha = max(60, int(230 - (dy - 26.0) * 4.5))
                    p.setBrush(QBrush(QColor(6, 182, 212, alpha)))
                    p.drawEllipse(QRectF(nx - spread - 2.2, dy, 4.4, 4.4))
                    p.drawEllipse(QRectF(nx + spread - 2.2, dy + 2.0, 4.4, 4.4))
        else:
            p.setPen(QPen(QColor("#94A3B8"), 1.4, Qt.DashLine))
            for nx in (18.0, 34.0, 50.0):
                p.drawLine(QPointF(nx, 28), QPointF(nx, 44))

    def _draw_grow_light(self, p: QPainter):
        # Dây treo và máng đèn LED quang hợp
        p.setPen(QPen(QColor("#64748B"), 1.5))
        p.drawLine(QPointF(20, 4), QPointF(20, 13))
        p.drawLine(QPointF(48, 4), QPointF(48, 13))

        bar_edge = QColor("#9333EA") if self.is_on else QColor("#64748B")
        bar_fill = QColor("#F3E8FF") if self.is_on else QColor("#E2E8F0")
        p.setPen(QPen(bar_edge, 1.8))
        p.setBrush(QBrush(bar_fill))
        p.drawRoundedRect(QRectF(10, 13, 48, 10), 3.0, 3.0)

        # Dải bóng LED tím-hồng đặc trưng nông nghiệp
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(QColor("#D946EF") if self.is_on else QColor("#94A3B8")))
        p.drawRoundedRect(QRectF(15, 21, 38, 4), 1.5, 1.5)

        # Chùm sáng quang hợp khi bật
        if self.is_on:
            beam = QPainterPath()
            beam.moveTo(15, 25)
            beam.lineTo(53, 25)
            beam.lineTo(62, 56)
            beam.lineTo(6, 56)
            beam.closeSubpath()
            pulse = 55 + int(22 * math.sin(math.radians(self.phase)))
            p.setBrush(QBrush(QColor(217, 70, 239, pulse)))
            p.drawPath(beam)

        # Cây non bên dưới
        stem_color = QColor("#15803D") if self.is_on else QColor("#64748B")
        leaf_color = QColor("#22C55E") if self.is_on else QColor("#94A3B8")
        p.setPen(QPen(stem_color, 2.2, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(34, 58), QPointF(34, 44))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(leaf_color))
        p.drawEllipse(QRectF(23, 40, 12, 7))
        p.drawEllipse(QRectF(33, 38, 12, 7))

    def _draw_fan(self, p: QPainter):
        cx, cy = 34.0, 34.0
        frame_edge = QColor("#059669") if self.is_on else QColor("#64748B")

        # Khung vuông quạt hút công nghiệp
        p.setPen(QPen(frame_edge, 2.0))
        p.setBrush(QBrush(QColor("#ECFDF5") if self.is_on else QColor("#F8FAFC")))
        p.drawRoundedRect(QRectF(8, 8, 52, 52), 9.0, 9.0)

        p.setPen(QPen(QColor("#10B981") if self.is_on else QColor("#CBD5E1"), 1.5))
        p.drawEllipse(QRectF(cx - 21, cy - 21, 42, 42))

        # 4 cánh quạt xoay
        blade_fill = QColor("#34D399") if self.is_on else QColor("#CBD5E1")
        blade_edge = QColor("#047857") if self.is_on else QColor("#64748B")
        for i in range(4):
            p.save()
            p.translate(QPointF(cx, cy))
            p.rotate(self.phase + i * 90.0)
            p.setPen(QPen(blade_edge, 1.4))
            p.setBrush(QBrush(blade_fill))
            p.drawEllipse(QRectF(-4.5, -18.5, 9.0, 17.5))
            p.restore()

        p.setPen(QPen(blade_edge, 1.4))
        p.setBrush(QBrush(QColor("#064E3B") if self.is_on else QColor("#64748B")))
        p.drawEllipse(QRectF(cx - 4.5, cy - 4.5, 9.0, 9.0))


class DeviceCard(QFrame):
    """Thẻ điều khiển 1 thiết bị nhà kính."""
    def __init__(self, key: str, title: str, active_color: str, on_toggle_cb, parent=None):
        super().__init__(parent)
        self.key = key
        self.title = title
        self.active_color = active_color
        self.on_toggle_cb = on_toggle_cb
        self.setObjectName("deviceCard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)
        layout.setAlignment(Qt.AlignCenter)

        self.lbl_title = QLabel(title)
        self.lbl_title.setAlignment(Qt.AlignCenter)
        self.lbl_title.setWordWrap(True)
        self.lbl_title.setFont(QFont("Segoe UI", 9, QFont.Bold))
        self.lbl_title.setStyleSheet("color: #0F172A; border: none;")

        self.icon_widget = GreenhouseIconWidget(key)

        self.lbl_status = QLabel("TẮT (OFF)")
        self.lbl_status.setAlignment(Qt.AlignCenter)
        self.lbl_status.setFont(QFont("Segoe UI", 8, QFont.Bold))

        self.switch = ToggleSwitch(active_color=active_color)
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
            self.lbl_status.setText("ĐANG CHẠY (ON)")
            self.lbl_status.setStyleSheet(
                f"color: #FFFFFF; background: {self.active_color}; "
                "border-radius: 6px; padding: 2px 8px; border: none;"
            )
            self.setStyleSheet(
                f"#deviceCard {{ background: #FFFFFF; border: 2px solid {self.active_color}; border-radius: 12px; }}"
            )
        else:
            self.lbl_status.setText("TẮT (OFF)")
            self.lbl_status.setStyleSheet(
                "color: #64748B; background: #F1F5F9; border-radius: 6px; padding: 2px 8px; border: none;"
            )
            self.setStyleSheet(
                "#deviceCard { background: #FFFFFF; border: 1.5px solid #CBD5E1; border-radius: 12px; }"
            )


class HumidityChartWidget(QWidget):
    """Biểu đồ độ ẩm không khí & độ ẩm đất thời gian thực (0% - 100%)."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(300, 225)
        self.air_vals = [71.0, 71.5, 70.8, 72.0, 71.4, 72.2, 71.8, 71.2, 72.1, 71.9]
        self.soil_vals = [51.2, 50.8, 51.5, 50.9, 51.1, 50.6, 51.0, 50.7, 51.2, 50.9]

    def add_point(self, air_h: float, soil_h: float):
        self.air_vals.append(air_h)
        self.soil_vals.append(soil_h)
        if len(self.air_vals) > 18:
            self.air_vals.pop(0)
            self.soil_vals.pop(0)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        w, h = float(self.width()), float(self.height())
        p.fillRect(QRectF(0, 0, w, h), QColor("#FFFFFF"))

        left, right, top, bottom = 44.0, 16.0, 28.0, 26.0
        cw = w - left - right
        ch = h - top - bottom
        y_min, y_max = 0.0, 100.0

        # Chú thích 2 đường
        p.setFont(QFont("Segoe UI", 8, QFont.Bold))
        p.setPen(QPen(QColor("#0284C7"), 2.5))
        p.drawLine(QPointF(left + 2, 12), QPointF(left + 18, 12))
        p.setPen(QPen(QColor("#1E293B"), 1.0))
        p.drawText(QRectF(left + 22, 4, 120, 16), Qt.AlignVCenter, "Độ ẩm không khí")

        p.setPen(QPen(QColor("#059669"), 2.5))
        p.drawLine(QPointF(left + 148, 12), QPointF(left + 164, 12))
        p.setPen(QPen(QColor("#1E293B"), 1.0))
        p.drawText(QRectF(left + 168, 4, 95, 16), Qt.AlignVCenter, "Độ ẩm đất")

        # Lưới ngang và nhãn trục Y (0% - 100%)
        p.setFont(QFont("Segoe UI", 8))
        for val in range(0, 101, 20):
            ratio = (val - y_min) / (y_max - y_min)
            y = top + ch * (1.0 - ratio)
            p.setPen(QPen(QColor("#E2E8F0"), 1.0, Qt.DashLine))
            p.drawLine(QPointF(left, y), QPointF(w - right, y))

            p.setPen(QPen(QColor("#475569"), 1.0))
            p.drawText(QRectF(2, y - 8, left - 6, 16), Qt.AlignRight | Qt.AlignVCenter, f"{val}%")

        # Trục tọa độ và nhãn trục X
        p.setPen(QPen(QColor("#334155"), 1.5))
        p.drawLine(QPointF(left, top), QPointF(left, top + ch))
        p.drawLine(QPointF(left, top + ch), QPointF(w - right, top + ch))

        p.setFont(QFont("Segoe UI", 7))
        p.setPen(QPen(QColor("#64748B"), 1.0))
        p.drawText(QRectF(left, top + ch + 4, cw, 16), Qt.AlignCenter, "Thời gian (cập nhật mỗi 1,5 giây)")

        def build_pts(vals):
            step_x = cw / (len(vals) - 1)
            pts = []
            for idx, v in enumerate(vals):
                clamped = max(y_min, min(y_max, v))
                px = left + idx * step_x
                py = top + ch * (1.0 - (clamped - y_min) / (y_max - y_min))
                pts.append(QPointF(px, py))
            return pts

        if len(self.air_vals) >= 2:
            pts_air = build_pts(self.air_vals)
            pts_soil = build_pts(self.soil_vals)

            # Tránh 2 nhãn cuối chồng lên nhau
            y_air, y_soil = pts_air[-1].y(), pts_soil[-1].y()
            if abs(y_air - y_soil) < 18:
                off_air = -17 if y_air <= y_soil else 6
                off_soil = 6 if y_air <= y_soil else -17
            else:
                off_air, off_soil = -17, 6

            for pts, vals, color_hex, alpha, dy_lbl in [
                (pts_air, self.air_vals, "#0284C7", 24, off_air),
                (pts_soil, self.soil_vals, "#059669", 28, off_soil),
            ]:
                area = QPainterPath()
                area.moveTo(pts[0].x(), top + ch)
                for pt in pts:
                    area.lineTo(pt)
                area.lineTo(pts[-1].x(), top + ch)
                area.closeSubpath()
                fill_c = QColor(color_hex)
                fill_c.setAlpha(alpha)
                p.setPen(Qt.NoPen)
                p.setBrush(QBrush(fill_c))
                p.drawPath(area)

                line = QPainterPath()
                line.moveTo(pts[0])
                for pt in pts[1:]:
                    line.lineTo(pt)
                p.setPen(QPen(QColor(color_hex), 2.2))
                p.setBrush(Qt.NoBrush)
                p.drawPath(line)

                last_pt = pts[-1]
                p.setBrush(QBrush(QColor(color_hex)))
                p.drawEllipse(QRectF(last_pt.x() - 3.5, last_pt.y() - 3.5, 7.0, 7.0))
                p.setFont(QFont("Segoe UI", 8, QFont.Bold))
                p.drawText(
                    QRectF(last_pt.x() - 44, last_pt.y() + dy_lbl, 46, 15),
                    Qt.AlignRight, f"{vals[-1]:.1f}%"
                )
        p.end()


class SmartGreenhouseApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Hệ Thống Điều Khiển Nhà Kính Thông Minh (4 Thiết Bị) - PyQt5")
        self.setFixedSize(930, 625)
        self.setStyleSheet("QMainWindow { background-color: #ECFDF5; }")

        self.cards = []
        self.cards_by_key = {}

        # Giá trị khởi tạo của 4 cảm biến nhà kính
        self.temp = 30.8
        self.air_humi = 71.5
        self.soil_humi = 51.0
        self.light = 470.0

        self._build_ui()

        # Timer chạy hiệu ứng động (60 ms)
        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self._tick_animation)
        self.anim_timer.start(60)

        # Timer cập nhật 4 cảm biến và biểu đồ mỗi 1.5 giây
        self.sensor_timer = QTimer(self)
        self.sensor_timer.timeout.connect(self._update_sensors)
        self.sensor_timer.start(1500)
        self._update_sensors()
        self._refresh_summary()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(14, 10, 14, 12)
        main_layout.setSpacing(10)

        # ================= 1. HEADER TRƯỜNG / MÔN / SINH VIÊN =================
        header = QFrame()
        header.setStyleSheet(
            "QFrame { background: #FFFFFF; border: 1.5px solid #A7F3D0; border-radius: 12px; }"
        )
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(14, 8, 16, 8)

        lbl_logo = QLabel()
        lbl_logo.setFixedSize(64, 64)
        lbl_logo.setAlignment(Qt.AlignCenter)
        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo_ute.png")
        if os.path.exists(logo_path):
            pix = QPixmap(logo_path).scaled(62, 62, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            lbl_logo.setPixmap(pix)
            lbl_logo.setStyleSheet("border: none;")
        else:
            lbl_logo.setText("HCM-UTE")
            lbl_logo.setFont(QFont("Segoe UI", 9, QFont.Bold))
            lbl_logo.setStyleSheet(
                "background: #065F46; color: #FFFFFF; border-radius: 32px; border: 2px solid #10B981;"
            )

        mid_box = QVBoxLayout()
        mid_box.setSpacing(1)
        for text, size, color in [
            ("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ KỸ THUẬT TP.HCM", 11, "#064E3B"),
            ("KHOA ĐIỆN - ĐIỆN TỬ  |  CƠ SỞ VÀ ỨNG DỤNG IOT (ITFA436064)", 9, "#334155"),
            ("HỆ THỐNG GIÁM SÁT & ĐIỀU KHIỂN NHÀ KÍNH THÔNG MINH", 10, "#059669"),
        ]:
            lbl = QLabel(text)
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setFont(QFont("Segoe UI", size, QFont.Bold))
            lbl.setStyleSheet(f"color: {color}; border: none;")
            mid_box.addWidget(lbl)

        right_box = QVBoxLayout()
        right_box.setSpacing(2)
        lbl_sv = QLabel("MAI ĐĂNG HUY")
        lbl_sv.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lbl_sv.setFont(QFont("Segoe UI", 10, QFont.Bold))
        lbl_sv.setStyleSheet("color: #0F172A; border: none;")

        lbl_mssv = QLabel("MSSV: 24119136")
        lbl_mssv.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lbl_mssv.setFont(QFont("Segoe UI", 9, QFont.Bold))
        lbl_mssv.setStyleSheet("color: #475569; border: none;")
        right_box.addWidget(lbl_sv)
        right_box.addWidget(lbl_mssv)

        h_layout.addWidget(lbl_logo)
        h_layout.addStretch(1)
        h_layout.addLayout(mid_box)
        h_layout.addStretch(1)
        h_layout.addLayout(right_box)
        main_layout.addWidget(header)

        # ================= 2. HÀNG 4 CẢM BIẾN MÔI TRƯỜNG =================
        sensor_row = QHBoxLayout()
        sensor_row.setSpacing(10)

        s1, self.lcd_temp = self._make_sensor_card("NHIỆT ĐỘ (°C)", "#DC2626", "#FEF2F2", "#FECACA")
        s2, self.lcd_air = self._make_sensor_card("ĐỘ ẨM KHÔNG KHÍ (%)", "#0284C7", "#F0F9FF", "#BAE6FD")
        s3, self.lcd_soil = self._make_sensor_card("ĐỘ ẨM ĐẤT (%)", "#059669", "#ECFDF5", "#A7F3D0")
        s4, self.lcd_light = self._make_sensor_card("ÁNH SÁNG (LUX)", "#D97706", "#FFFBEB", "#FDE68A")

        for s in (s1, s2, s3, s4):
            sensor_row.addWidget(s)
        main_layout.addLayout(sensor_row)

        # ================= 3. KHU VỰC CHÍNH: TRÁI (4 THIẾT BỊ) + PHẢI (BIỂU ĐỒ) =================
        body_layout = QHBoxLayout()
        body_layout.setSpacing(12)

        # Khung trái: 4 thiết bị xếp lưới 2x2
        left_panel = QFrame()
        left_panel.setStyleSheet(
            "QFrame { background: #FFFFFF; border: 1.5px solid #A7F3D0; border-radius: 12px; }"
        )
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(12, 10, 12, 12)
        left_layout.setSpacing(8)

        lbl_ctrl = QLabel("BẢNG ĐIỀU KHIỂN 4 THIẾT BỊ NHÀ KÍNH (ON - OFF)")
        lbl_ctrl.setFont(QFont("Segoe UI", 9, QFont.Bold))
        lbl_ctrl.setStyleSheet("color: #065F46; border: none;")
        left_layout.addWidget(lbl_ctrl)

        grid = QGridLayout()
        grid.setSpacing(10)

        devices_cfg = [
            ("pump", "MÁY BƠM TƯỚI", "#0284C7", 0, 0),
            ("mist", "PHUN SƯƠNG", "#0891B2", 0, 1),
            ("grow_light", "ĐÈN QUANG HỢP", "#9333EA", 1, 0),
            ("fan", "QUẠT THÔNG GIÓ", "#059669", 1, 1),
        ]
        for key, title, color, r, c in devices_cfg:
            card = DeviceCard(key, title, color, self._on_device_changed)
            self.cards.append(card)
            self.cards_by_key[key] = card
            grid.addWidget(card, r, c)

        left_layout.addLayout(grid)

        # Khung phải: Biểu đồ độ ẩm + Nút điều khiển nhanh + Trạng thái
        right_panel = QFrame()
        right_panel.setStyleSheet(
            "QFrame { background: #FFFFFF; border: 1.5px solid #A7F3D0; border-radius: 12px; }"
        )
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(12, 10, 12, 12)
        right_layout.setSpacing(8)

        lbl_chart = QLabel("BIỂU ĐỒ ĐỘ ẨM NHÀ KÍNH THỜI GIAN THỰC (%)")
        lbl_chart.setFont(QFont("Segoe UI", 9, QFont.Bold))
        lbl_chart.setStyleSheet("color: #065F46; border: none;")
        right_layout.addWidget(lbl_chart)

        self.chart = HumidityChartWidget()
        right_layout.addWidget(self.chart)

        # Nút Bật tất cả / Tắt tất cả
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        btn_all_on = QPushButton("BẬT TẤT CẢ (ALL ON)")
        btn_all_on.setCursor(Qt.PointingHandCursor)
        btn_all_on.setFixedHeight(36)
        btn_all_on.setFont(QFont("Segoe UI", 9, QFont.Bold))
        btn_all_on.setStyleSheet(
            "QPushButton { background: #059669; color: white; border: none; border-radius: 8px; }"
            "QPushButton:hover { background: #047857; }"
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

        self.lbl_summary = QLabel()
        self.lbl_summary.setAlignment(Qt.AlignCenter)
        self.lbl_summary.setFont(QFont("Segoe UI", 9, QFont.Bold))
        self.lbl_summary.setStyleSheet(
            "background: #ECFDF5; color: #065F46; border: 1px solid #6EE7B7; "
            "border-radius: 8px; padding: 8px;"
        )
        right_layout.addWidget(self.lbl_summary)

        body_layout.addWidget(left_panel, stretch=5)
        body_layout.addWidget(right_panel, stretch=5)
        main_layout.addLayout(body_layout)

    def _make_sensor_card(self, label_text: str, text_color: str, bg_color: str, border_color: str):
        box = QFrame()
        box.setStyleSheet(
            f"QFrame {{ background: {bg_color}; border: 1.5px solid {border_color}; border-radius: 10px; }}"
        )
        lay = QVBoxLayout(box)
        lay.setContentsMargins(10, 6, 10, 8)
        lay.setSpacing(4)

        lbl = QLabel(label_text)
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setFont(QFont("Segoe UI", 8, QFont.Bold))
        lbl.setStyleSheet(f"color: {text_color}; border: none;")

        lcd = QLCDNumber()
        lcd.setDigitCount(5)
        lcd.setFixedHeight(32)
        lcd.setSegmentStyle(QLCDNumber.Flat)
        lcd.setStyleSheet(
            "QLCDNumber { background: #FFFFFF; color: #0F172A; border: 1px solid #CBD5E1; border-radius: 6px; }"
        )

        lay.addWidget(lbl)
        lay.addWidget(lcd)
        return box, lcd

    def _on_device_changed(self, name: str, state: bool):
        now = datetime.now().strftime("%H:%M:%S")
        status_str = "ON" if state else "OFF"
        print(f"[{now}] NHA KINH | {name} -> {status_str}")
        self._refresh_summary()

    def _set_all_devices(self, state: bool):
        for card in self.cards:
            card.switch.setChecked(state)
        self._refresh_summary()

    def _refresh_summary(self):
        on_count = sum(1 for c in self.cards if c.switch.isChecked())
        now = datetime.now().strftime("%H:%M:%S")
        self.lbl_summary.setText(f"Trạng thái nhà kính: Đang bật {on_count} / 4 thiết bị  |  {now}")

    def _tick_animation(self):
        for card in self.cards:
            card.icon_widget.step_animation()

    def _update_sensors(self):
        pump_on = self.cards_by_key["pump"].switch.isChecked()
        mist_on = self.cards_by_key["mist"].switch.isChecked()
        light_on = self.cards_by_key["grow_light"].switch.isChecked()
        fan_on = self.cards_by_key["fan"].switch.isChecked()

        # Mô phỏng thông số thay đổi thực tế theo trạng thái 4 thiết bị
        target_soil = 80.0 if pump_on else 48.0
        target_air = 86.0 if mist_on else 68.0
        target_temp = 31.5 - (2.3 if fan_on else 0.0) - (1.8 if mist_on else 0.0)
        target_light = 1280.0 if light_on else 460.0

        self.soil_humi = max(20.0, min(95.0, self.soil_humi + (target_soil - self.soil_humi) * 0.2 + random.uniform(-0.7, 0.7)))
        self.air_humi = max(30.0, min(98.0, self.air_humi + (target_air - self.air_humi) * 0.2 + random.uniform(-0.6, 0.6)))
        self.temp = max(18.0, min(45.0, self.temp + (target_temp - self.temp) * 0.22 + random.uniform(-0.25, 0.25)))
        self.light = max(100.0, min(2000.0, self.light + (target_light - self.light) * 0.35 + random.uniform(-15.0, 15.0)))

        self.lcd_temp.display(f"{self.temp:.1f}")
        self.lcd_air.display(f"{self.air_humi:.1f}")
        self.lcd_soil.display(f"{self.soil_humi:.1f}")
        self.lcd_light.display(f"{int(round(self.light))}")

        self.chart.add_point(self.air_humi, self.soil_humi)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SmartGreenhouseApp()
    window.show()
    sys.exit(app.exec_())