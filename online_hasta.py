import sys
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QTabWidget, QLabel, QLineEdit, 
                             QPushButton, QComboBox, QTableWidget, QTableWidgetItem, 
                             QMessageBox, QProgressBar, QFormLayout, QHeaderView, 
                             QStackedWidget, QFrame, QTextEdit, QDateEdit)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont

# ==========================================
# 1. VERİ MODELLERİ
# ==========================================

class Hasta:
    def __init__(self, hasta_id, ad, tc, telefon):
        self.hasta_id = hasta_id
        self.ad = ad
        self.tc = tc
        self.telefon = telefon

class Doktor:
    def __init__(self, doktor_id, ad, uzmanlik):
        self.doktor_id = doktor_id
        self.ad = ad
        self.uzmanlik = uzmanlik
        self.uygun_saatler = ["09:00", "10:00", "11:00", "14:00", "15:00", "16:00"]
        self.toplam_seans = len(self.uygun_saatler)

    def saat_rezerve_et(self, saat):
        if saat in self.uygun_saatler:
            self.uygun_saatler.remove(saat)
            return True
        return False

class RandevuSistemi:
    def __init__(self):
        self.doktorlar = {}
        self.hastalar = {}
        self.logs = []
        self.doktor_sayaci = 0
        self.baslangic_verilerini_yukle()

    def log_ekle(self, mesaj):
        zaman = datetime.now().strftime("%H:%M:%S")
        self.logs.append(f"[{zaman}] {mesaj}")

    def baslangic_verilerini_yukle(self):
        self.doktor_ekle("Dr. Umut Yılmaz", "Kardiyoloji")
        self.doktor_ekle("Dr. Ayşe Aslı", "Nöroloji")

    def doktor_ekle(self, ad, uzmanlik):
        self.doktor_sayaci += 1
        yeni_d = Doktor(self.doktor_sayaci, ad, uzmanlik)
        self.doktorlar[self.doktor_sayaci] = yeni_d
        return yeni_d

# ==========================================
# 2. ARAYÜZ (CSS VE TASARIM)
# ==========================================

STYLE_SHEET = """
    QMainWindow { background-color: #0f172a; }
    QWidget { color: #e2e8f0; font-family: 'Segoe UI'; font-size: 14px; }
    QFrame#LoginFrame { background-color: #1e293b; border-radius: 20px; border: 1px solid #334155; }
    QLineEdit, QComboBox, QDateEdit { 
        background-color: #0f172a; border: 1px solid #334155; 
        border-radius: 8px; padding: 10px; color: white; 
    }
    QPushButton { 
        background-color: #3b82f6; color: white; border-radius: 8px; 
        padding: 12px; font-weight: bold; border: none; 
    }
    QPushButton:hover { background-color: #2563eb; }
    QPushButton#EditBtn { background-color: #f59e0b; padding: 5px; font-size: 12px; }
    QTabWidget::pane { border: 1px solid #334155; background: #1e293b; border-radius: 12px; }
    QTabBar::tab { 
        background: #1e293b; padding: 12px 20px; margin: 2px; 
        border-radius: 6px; color: #94a3b8; 
    }
    QTabBar::tab:selected { background: #3b82f6; color: white; }
    QTableWidget { background-color: #1e293b; border: none; gridline-color: #334155; }
    QHeaderView::section { background-color: #0f172a; color: #3b82f6; padding: 10px; border: none; font-weight: bold; }
    QProgressBar { border: 1px solid #334155; border-radius: 10px; text-align: center; background: #0f172a; height: 25px; }
    QProgressBar::chunk { background-color: #10b981; border-radius: 8px; }
    QTextEdit { background-color: #0f172a; color: #10b981; font-family: 'Consolas'; border-radius: 8px; }
"""

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.sistem = RandevuSistemi()
        self.setWindowTitle("MedCare Pro v3.0 - Yönetim Paneli")
        self.resize(1100, 800)
        self.setStyleSheet(STYLE_SHEET)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.ekran_giris_olustur()
        self.ekran_ana_panel_olustur()

    def ekran_giris_olustur(self):
        page = QWidget()
        lay = QVBoxLayout(page); lay.setAlignment(Qt.AlignCenter)
        frame = QFrame(); frame.setObjectName("LoginFrame"); frame.setFixedSize(400, 450)
        f_lay = QVBoxLayout(frame); f_lay.setContentsMargins(40,40,40,40); f_lay.setSpacing(20)
        
        lbl = QLabel("MEDCARE LOGIN"); lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("font-size: 24px; font-weight: bold; color: #3b82f6; margin-bottom: 10px;")
        
        self.u_in = QLineEdit(); self.u_in.setPlaceholderText("Kullanıcı Adı (admin)")
        self.p_in = QLineEdit(); self.p_in.setPlaceholderText("Şifre (1234)"); self.p_in.setEchoMode(QLineEdit.Password)
        btn = QPushButton("SİSTEME GİRİŞ YAP"); btn.clicked.connect(self.login_kontrol)
        
        f_lay.addWidget(lbl); f_lay.addWidget(self.u_in); f_lay.addWidget(self.p_in); f_lay.addWidget(btn)
        lay.addWidget(frame)
        self.stack.addWidget(page)

    def login_kontrol(self):
        if self.u_in.text() == "admin" and self.p_in.text() == "1234":
            self.sistem.log_ekle("Yönetici girişi yapıldı.")
            self.stack.setCurrentIndex(1)
            self.arayuzu_tazele()
        else:
            QMessageBox.critical(self, "Hata", "Giriş bilgileri geçersiz!")

    def ekran_ana_panel_olustur(self):
        page = QWidget()
        main_lay = QVBoxLayout(page)
        self.tabs = QTabWidget()
        
        self.t_dash = QWidget(); self.t_hasta = QWidget(); self.t_doktor = QWidget(); self.t_randevu = QWidget(); self.t_log = QWidget()
        
        self.tabs.addTab(self.t_dash, "Dashboard")
        self.tabs.addTab(self.t_hasta, "Hasta İşlemleri")
        self.tabs.addTab(self.t_doktor, "Doktor Yönetimi")
        self.tabs.addTab(self.t_randevu, "Randevu Al")
        self.tabs.addTab(self.t_log, "Sistem Kayıtları")

        self.setup_dash(); self.setup_hasta(); self.setup_doktor(); self.setup_randevu(); self.setup_log()
        
        main_lay.addWidget(self.tabs)
        self.stack.addWidget(page)

    def setup_dash(self):
        lay = QVBoxLayout(self.t_dash)
        self.dash_stats = QHBoxLayout()
        self.dash_bars = QVBoxLayout()
        lay.addLayout(self.dash_stats)
        lay.addSpacing(20)
        lay.addWidget(QLabel("DOKTOR DOLULUK ORANLARI"))
        lay.addLayout(self.dash_bars)
        lay.addStretch()

    def setup_hasta(self):
        lay = QVBoxLayout(self.t_hasta)
        form_fr = QFrame(); f_lay = QFormLayout(form_fr)
        self.h_ad = QLineEdit(); self.h_tc = QLineEdit(); self.h_tel = QLineEdit()
        self.btn_h_kaydet = QPushButton("HASTAYI KAYDET / GÜNCELLE")
        self.btn_h_kaydet.clicked.connect(self.hasta_kaydet_click)
        
        f_lay.addRow("Ad Soyad:", self.h_ad); f_lay.addRow("TC Kimlik:", self.h_tc); f_lay.addRow("Telefon:", self.h_tel)
        f_lay.addWidget(self.btn_h_kaydet)
        
        self.h_tablo = QTableWidget(); self.h_tablo.setColumnCount(4)
        self.h_tablo.setHorizontalHeaderLabels(["ID", "AD SOYAD", "TC NO", "DÜZENLE"])
        self.h_tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        lay.addWidget(form_fr); lay.addWidget(self.h_tablo)

    def setup_doktor(self):
        lay = QVBoxLayout(self.t_doktor); lay.setContentsMargins(50,50,50,50)
        f = QFormLayout()
        self.d_ad = QLineEdit(); self.d_uzm = QLineEdit()
        btn = QPushButton("YENİ DOKTOR EKLE"); btn.clicked.connect(self.doktor_ekle_click)
        f.addRow("Doktor Adı:", self.d_ad); f.addRow("Uzmanlık Alanı:", self.d_uzm)
        lay.addLayout(f); lay.addWidget(btn); lay.addStretch()

    def setup_randevu(self):
        lay = QVBoxLayout(self.t_randevu); lay.setContentsMargins(50,50,50,50)
        f = QFormLayout()
        
        self.r_h = QComboBox()
        self.r_d = QComboBox()
        
        # --- YENİ EKLENEN TARİH KISMI ---
        self.r_tarih = QDateEdit()
        self.r_tarih.setCalendarPopup(True) # Takvim açılır penceresini aktif et
        self.r_tarih.setDate(QDate.currentDate()) # Varsayılan olarak bugünü seç
        self.r_tarih.setMinimumDate(QDate.currentDate()) # Geçmiş tarihe randevuyu engelle
        # -------------------------------
        
        self.r_s = QComboBox()
        self.r_d.currentIndexChanged.connect(self.randevu_saat_yukle)
        
        btn = QPushButton("RANDEVUYU ONAYLA"); btn.clicked.connect(self.randevu_onayla_click)
        
        f.addRow("Hasta Seçin:", self.r_h)
        f.addRow("Doktor Seçin:", self.r_d)
        f.addRow("Tarih Seçin:", self.r_tarih) # Arayüze eklendi
        f.addRow("Saat Seçin:", self.r_s)
        
        lay.addLayout(f); lay.addWidget(btn); lay.addStretch()

    def setup_log(self):
        lay = QVBoxLayout(self.t_log)
        self.log_box = QTextEdit(); self.log_box.setReadOnly(True)
        lay.addWidget(self.log_box)

    def hasta_kaydet_click(self):
        ad, tc, tel = self.h_ad.text(), self.h_tc.text(), self.h_tel.text()
        if not ad or not tc: return
        
        hedef_id = None
        for h in self.sistem.hastalar.values():
            if h.tc == tc: hedef_id = h.hasta_id
            
        if hedef_id:
            self.sistem.hastalar[hedef_id].ad = ad
            self.sistem.hastalar[hedef_id].telefon = tel
            self.sistem.log_ekle(f"Hasta Güncellendi: {ad} (ID: {hedef_id})")
        else:
            new_id = len(self.sistem.hastalar) + 1
            self.sistem.hastalar[new_id] = Hasta(new_id, ad, tc, tel)
            self.sistem.log_ekle(f"Yeni Hasta: {ad}")
            
        self.h_ad.clear(); self.h_tc.clear(); self.h_tel.clear()
        self.arayuzu_tazele()

    def doktor_ekle_click(self):
        ad, uzm = self.d_ad.text(), self.d_uzm.text()
        if ad and uzm:
            self.sistem.doktor_ekle(ad, uzm)
            self.sistem.log_ekle(f"Yeni Doktor: {ad} ({uzm})")
            self.d_ad.clear(); self.d_uzm.clear()
            self.arayuzu_tazele()

    def randevu_saat_yukle(self):
        self.r_s.clear()
        d_id = self.r_d.currentData()
        if d_id in self.sistem.doktorlar:
            self.r_s.addItems(self.sistem.doktorlar[d_id].uygun_saatler)

    def randevu_onayla_click(self):
        h_id = self.r_h.currentData()
        d_id = self.r_d.currentData()
        saat = self.r_s.currentText()
        tarih_str = self.r_tarih.date().toString("dd.MM.yyyy") # Tarihi al
        
        if h_id and d_id and saat:
            if self.sistem.doktorlar[d_id].saat_rezerve_et(saat):
                self.sistem.log_ekle(f"Randevu: {self.sistem.hastalar[h_id].ad} -> {self.sistem.doktorlar[d_id].ad} | Tarih: {tarih_str} | Saat: {saat}")
                QMessageBox.information(self, "Başarılı", f"{tarih_str} tarihli randevunuz kaydedildi.")
                self.arayuzu_tazele()
            else:
                QMessageBox.warning(self, "Hata", "Bu saat artık uygun değil!")
        else:
            QMessageBox.warning(self, "Hata", "Lütfen tüm alanları doldurun.")

    def arayuzu_tazele(self):
        self.r_d.blockSignals(True) # Tazeleme sırasında tetiklenmeyi önle
        self.r_d.clear(); self.r_h.clear()
        for d in self.sistem.doktorlar.values(): self.r_d.addItem(d.ad, d.doktor_id)
        for h in self.sistem.hastalar.values(): self.r_h.addItem(h.ad, h.hasta_id)
        self.r_d.blockSignals(False)
        self.randevu_saat_yukle()
        
        self.h_tablo.setRowCount(0)
        for h in self.sistem.hastalar.values():
            row = self.h_tablo.rowCount()
            self.h_tablo.insertRow(row)
            self.h_tablo.setItem(row, 0, QTableWidgetItem(str(h.hasta_id)))
            self.h_tablo.setItem(row, 1, QTableWidgetItem(h.ad))
            self.h_tablo.setItem(row, 2, QTableWidgetItem(h.tc))
            
            btn = QPushButton("Düzenle"); btn.setObjectName("EditBtn")
            btn.clicked.connect(lambda ch, obj=h: self.h_ad.setText(obj.ad) or self.h_tc.setText(obj.tc) or self.h_tel.setText(obj.telefon))
            self.h_tablo.setCellWidget(row, 3, btn)

        for i in reversed(range(self.dash_bars.count())): 
            item = self.dash_bars.itemAt(i).widget()
            if item: item.setParent(None)
            
        for d in self.sistem.doktorlar.values():
            dolu = d.toplam_seans - len(d.uygun_saatler)
            yuzde = int((dolu / d.toplam_seans) * 100)
            p = QProgressBar(); p.setValue(yuzde); p.setFormat(f"{d.ad} (%p%)")
            self.dash_bars.addWidget(p)

        self.log_box.setText("\n".join(self.sistem.logs))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    pencere = MainWindow()
    pencere.show()
    sys.exit(app.exec_())