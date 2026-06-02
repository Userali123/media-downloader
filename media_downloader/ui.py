from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLineEdit, QPushButton, QProgressBar, QLabel, 
                             QListWidget, QFileDialog, QMessageBox, QGroupBox)
from PyQt6.QtCore import Qt
from database import DatabaseManager
from downloader import DownloadWorker
import os

class MediaDownloaderUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.worker = None
        self.save_directory = os.path.expanduser("~/Downloads")
        
        self.init_ui()
        self.load_history()

    def init_ui(self):
        self.setWindowTitle("Media Downloader Pro")
        self.setGeometry(200, 200, 800, 550)
        
        # Theme and Styles
        self.setStyleSheet("""
            QMainWindow { background-color: #121212; }
            QLabel { color: #E0E0E0; font-family: 'Segoe UI'; font-size: 13px; }
            QLineEdit { 
                background-color: #1E1E1E; color: #00FFCC; 
                border: 1px solid #333; padding: 8px; border-radius: 4px;
            }
            QPushButton { 
                background-color: #2D2D2D; color: #FFFFFF; 
                border: 1px solid #444; padding: 8px 15px; border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #3D3D3D; border: 1px solid #00FFCC; color: #00FFCC; }
            QPushButton:disabled { background-color: #1A1A1A; color: #555; border: 1px solid #222;}
            QProgressBar { 
                border: 1px solid #333; border-radius: 4px; 
                text-align: center; color: white; background-color: #1E1E1E;
            }
            QProgressBar::chunk { background-color: #00FFCC; width: 10px; }
            QListWidget { 
                background-color: #1E1E1E; color: #E0E0E0; 
                border: 1px solid #333; border-radius: 4px; padding: 5px;
            }
            QGroupBox { 
                color: #00FFCC; font-weight: bold; 
                border: 1px solid #333; border-radius: 6px; margin-top: 10px;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 3px 0 3px; }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # --- Input Section ---
        input_group = QGroupBox("Download Settings")
        input_layout = QVBoxLayout()
        
        url_layout = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Paste media URL here (e.g., https://example.com/video.mp4)")
        url_layout.addWidget(QLabel("Media URL:"))
        url_layout.addWidget(self.url_input)
        
        dir_layout = QHBoxLayout()
        self.dir_label = QLabel(f"Save to: {self.save_directory}")
        self.btn_browse = QPushButton("Change Location")
        self.btn_browse.clicked.connect(self.browse_location)
        dir_layout.addWidget(self.dir_label)
        dir_layout.addWidget(self.btn_browse)

        input_layout.addLayout(url_layout)
        input_layout.addLayout(dir_layout)
        input_group.setLayout(input_layout)
        main_layout.addWidget(input_group)

        # --- Media Info & Progress Section ---
        info_group = QGroupBox("Download Status")
        info_layout = QVBoxLayout()
        
        self.lbl_platform = QLabel("Platform: Waiting...")
        self.lbl_title = QLabel("Title: Waiting...")
        self.lbl_status = QLabel("Status: Idle")
        self.lbl_status.setStyleSheet("color: #AAAAAA;")
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        
        btn_layout = QHBoxLayout()
        self.btn_download = QPushButton("Start Download")
        self.btn_download.clicked.connect(self.start_download)
        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.setEnabled(False)
        self.btn_cancel.clicked.connect(self.cancel_download)
        
        btn_layout.addWidget(self.btn_download)
        btn_layout.addWidget(self.btn_cancel)

        info_layout.addWidget(self.lbl_platform)
        info_layout.addWidget(self.lbl_title)
        info_layout.addWidget(self.lbl_status)
        info_layout.addWidget(self.progress_bar)
        info_layout.addLayout(btn_layout)
        
        info_group.setLayout(info_layout)
        main_layout.addWidget(info_group)

        # History Section 
        history_group = QGroupBox("Download History")
        history_layout = QVBoxLayout()
        self.history_list = QListWidget()
        history_layout.addWidget(self.history_list)
        history_group.setLayout(history_layout)
        main_layout.addWidget(history_group)

    def browse_location(self):
        directory = QFileDialog.getExistingDirectory(self, "Select Download Directory")
        if directory:
            self.save_directory = directory
            self.dir_label.setText(f"Save to: {self.save_directory}")

    def load_history(self):
        self.history_list.clear()
        records = self.db.get_history()
        for record in records:
            # record = (url, filename, status, filepath)
            item_text = f"[{record[2]}] {record[1]} - {record[3]}"
            self.history_list.addItem(item_text)

    def start_download(self):
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "Error", "Please enter a valid URL.")
            return

        self.btn_download.setEnabled(False)
        self.btn_cancel.setEnabled(True)
        self.progress_bar.setValue(0)
        self.lbl_status.setText("Status: Downloading...")
        self.lbl_status.setStyleSheet("color: #00FFCC;")

        # Thread setup (sikho sikho kuch mere se, gareeb)
        self.worker = DownloadWorker(url, self.save_directory)
        self.worker.info_signal.connect(self.update_info)
        self.worker.progress_signal.connect(self.update_progress)
        self.worker.finished_signal.connect(self.download_finished)
        self.worker.error_signal.connect(self.download_error)
        self.worker.start()

    def cancel_download(self):
        if self.worker:
            self.worker.cancel()
            self.lbl_status.setText("Status: Cancelling...")

    def update_info(self, platform, title):
        self.lbl_platform.setText(f"Platform: {platform}")
        self.lbl_title.setText(f"Title: {title}")
        self.current_filename = title

    def update_progress(self, percent, speed):
        self.progress_bar.setValue(percent)
        self.lbl_status.setText(f"Status: Downloading... ({speed})")

    def download_finished(self, filepath):
        self.lbl_status.setText("Status: Completed")
        self.lbl_status.setStyleSheet("color: #00FF00;")
        self.cleanup_ui()
        self.db.add_record(self.url_input.text(), self.current_filename, "Completed", filepath)
        self.load_history()
        QMessageBox.information(self, "Success", "Download completed successfully!")

    def download_error(self, error_msg):
        self.lbl_status.setText(f"Status: Failed")
        self.lbl_status.setStyleSheet("color: #FF5555;")
        self.progress_bar.setValue(0)
        self.cleanup_ui()
        self.db.add_record(self.url_input.text(), getattr(self, 'current_filename', 'Unknown'), "Failed", error_msg)
        self.load_history()
        QMessageBox.critical(self, "Download Error", error_msg)

    def cleanup_ui(self):
        self.btn_download.setEnabled(True)
        self.btn_cancel.setEnabled(False)
        self.worker = None