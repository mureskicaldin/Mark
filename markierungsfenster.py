# markierungsfenster.py

from PyQt6.QtWidgets import QWidget, QApplication
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush
from PyQt6.QtCore import Qt

class Markierungsfenster(QWidget):
    def __init__(self,
                 groesse=30,
                 y_position=50,
                 form="Quadrat (Rand)",
                 show_kreuz=False,
                 offset=0.0,
                 calib_active=False,
                 calib_start=0,
                 calib_end=1000):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.markierungen   = []
        self.groesse        = groesse
        self.y_position     = y_position
        self.form           = form
        self.show_kreuz     = show_kreuz
        self.offset         = offset
        self.calib_active   = calib_active
        self.calib_start    = calib_start
        self.calib_end      = calib_end

    def show_on_second_screen(self):
        screens = QApplication.screens()
        if len(screens) > 1:
            self.setGeometry(screens[1].geometry())
        self.showFullScreen()

    def update_einstellungen(self,
                             groesse=None,
                             y_position=None,
                             form=None,
                             show_kreuz=None,
                             offset=None,
                             calib_active=None,
                             calib_start=None,
                             calib_end=None):
        for attr, val in [
            ("groesse", groesse),
            ("y_position", y_position),
            ("form", form),
            ("show_kreuz", show_kreuz),
            ("offset", offset),
            ("calib_active", calib_active),
            ("calib_start", calib_start),
            ("calib_end", calib_end)
        ]:
            if val is not None:
                setattr(self, attr, val)
        self.update()

    def update_markierungen(self, werte):
        self.markierungen = werte
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        w, h = self.width(), self.height()
        # Vollflächen-Hintergrund schwarz
        painter.fillRect(0, 0, w, h, QColor("black"))

        y_px = int(h * self.y_position / 100)
        g    = self.groesse

        # 1) Kalibrier-Modus: nur blaue Linien
        if self.calib_active:
            start_px = int(w * self.calib_start / 1000)
            end_px   = int(w * self.calib_end   / 1000)
            pen_c    = QPen(QColor("green"), 2, Qt.PenStyle.DashLine)
            painter.setPen(pen_c)
            painter.drawLine(start_px, 0, start_px, h)
            painter.drawLine(end_px,   0, end_px,   h)
            return

        # 2) Marker-Modus: 1 m = gesamte Fensterbreite
        start_px = int(w * self.calib_start / 1000)
        end_px   = int(w * self.calib_end   / 1000)
        if end_px > start_px:
            px_per_m  = end_px - start_px   # da 1 m
            origin_px = start_px
        else:
            px_per_m, origin_px = w, 0

        pen   = QPen(QColor("red"), 3)
        brush = QBrush(QColor("red")) if "gefüllt" in self.form else Qt.BrushStyle.NoBrush
        painter.setPen(pen)
        painter.setBrush(brush)

        # nur 1 Marker pro Trigger
        if self.markierungen:
            wert = self.markierungen[0]
            if wert >= self.offset:
                x_px = int(origin_px + wert * px_per_m)
                if   self.form == "Quadrat (Rand)":
                    painter.drawRect(x_px - g//2, y_px - g//2, g, g)
                elif self.form == "Quadrat (gefüllt)":
                    painter.fillRect(x_px - g//2, y_px - g//2, g, g, brush)
                elif self.form == "Kreis":
                    painter.drawEllipse(x_px - g//2, y_px - g//2, g, g)
                elif self.form == "Punkt":
                    painter.drawPoint(x_px, y_px)
                elif self.form == "Kreuz":
                    painter.drawLine(x_px - g//2, y_px, x_px + g//2, y_px)
                    painter.drawLine(x_px, y_px - g//2, x_px, y_px + g//2)

        # 3) Fadenkreuz-Vorschau
        if self.show_kreuz:
            pen2 = QPen(QColor("white"), 1, Qt.PenStyle.DashLine)
            painter.setPen(pen2)
            painter.drawLine(0, y_px, w, y_px)
            painter.drawLine(w//2, 0, w//2, h)
