# Main.py

import sys
from PyQt6.QtWidgets import QApplication, QDialog
from PyQt6.QtCore import QThread, pyqtSignal

from mainwindow_ui import Ui_Dialog
from markierungsfenster import Markierungsfenster
from datenquelle import empfang_xg_daten

class DatenThread(QThread):
    daten_signal = pyqtSignal(list)

    def __init__(self, simulation: bool, speed: float, mm_per_trigger: float):
        super().__init__()
        self._running = True
        # cycle_length_m bleibt immer 1.0
        self.generator = empfang_xg_daten(
            simulation       = simulation,
            speed_m_per_min  = speed,
            mm_per_trigger   = mm_per_trigger,
            cycle_length_m   = 1.0
        )

    def run(self):
        for werte in self.generator:
            if not self._running:
                break
            self.daten_signal.emit(werte)

    def stop(self):
        self._running = False
        self.quit()

class Hauptfenster(QDialog):
    def __init__(self):
        super().__init__()
        self.ui = Ui_Dialog()
        self.ui.setupUi(self)
        self.thread = None
        self.beamer_fenster = None

        # Checkboxen
        # objectName="check_calibration", text="Kalibrierung aktivieren"
        # objectName="check_simulation", text="Simulation"
        self.ui.check_calibration.toggled.connect(self.update_einstellungen)
        self.ui.check_simulation.toggled.connect(self.update_einstellungen)

        # Kern-Steuerelemente
        self.ui.btn_start.clicked.connect(self.start_beamer)
        self.ui.btn_stop.clicked.connect(self.stop_beamer)
        self.ui.slider_groesse.valueChanged.connect(self.update_einstellungen)
        self.ui.slider_y.valueChanged.connect(self.update_einstellungen)
        self.ui.combo_form.currentTextChanged.connect(self.update_einstellungen)
        self.ui.check_kreuz.toggled.connect(self.update_einstellungen)
        self.ui.spin_offset.valueChanged.connect(self.update_einstellungen)

        # Kalibrier-Slider
        self.ui.slider_calib_start.valueChanged.connect(self.update_einstellungen)
        self.ui.slider_calib_end.valueChanged.connect(self.update_einstellungen)

        # Initialzustand
        self.update_einstellungen()

    def start_beamer(self):
        # UI-Werte lesen
        g           = self.ui.slider_groesse.value()
        y           = self.ui.slider_y.value()
        f           = self.ui.combo_form.currentText()
        k           = self.ui.check_kreuz.isChecked()
        o           = self.ui.spin_offset.value()
        calib_on    = self.ui.check_calibration.isChecked()
        calib_start = self.ui.slider_calib_start.value()
        calib_end   = self.ui.slider_calib_end.value()
        sim_on      = self.ui.check_simulation.isChecked()

        # Markierungsfenster erzeugen
        self.beamer_fenster = Markierungsfenster(
            groesse      = g,
            y_position   = y,
            form         = f,
            show_kreuz   = k,
            offset       = o,
            calib_active = calib_on,
            calib_start  = calib_start,
            calib_end    = calib_end
        )
        self.beamer_fenster.show_on_second_screen()

        # Daten-Thread starten (cycle_length_m fix = 1.0 m)
        self.thread = DatenThread(
            simulation     = sim_on,
            speed          = 8.0,
            mm_per_trigger = 41.3
        )
        self.thread.daten_signal.connect(self.aktualisiere_markierung)
        self.thread.start()

    def update_einstellungen(self):
        # Slider nur aktiv, wenn Kalibrierung an
        calib_on = self.ui.check_calibration.isChecked()
        for w in (self.ui.slider_calib_start, self.ui.slider_calib_end):
            w.setEnabled(calib_on)

        # Parameter ins Beamer-Fenster schieben
        if self.beamer_fenster:
            self.beamer_fenster.update_einstellungen(
                groesse      = self.ui.slider_groesse.value(),
                y_position   = self.ui.slider_y.value(),
                form         = self.ui.combo_form.currentText(),
                show_kreuz   = self.ui.check_kreuz.isChecked(),
                offset       = self.ui.spin_offset.value(),
                calib_active = calib_on,
                calib_start  = self.ui.slider_calib_start.value(),
                calib_end    = self.ui.slider_calib_end.value()
            )

    def aktualisiere_markierung(self, werte):
        self.ui.listWidget.clear()
        self.ui.listWidget.addItems([f"{w:.3f} m" for w in werte])
        if self.beamer_fenster:
            self.beamer_fenster.update_markierungen(werte)

    def stop_beamer(self):
        if self.thread:
            self.thread.stop()
        if self.beamer_fenster:
            self.beamer_fenster.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = Hauptfenster()
    w.show()
    sys.exit(app.exec())
