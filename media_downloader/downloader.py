import os
import re
import yt_dlp
from PyQt6.QtCore import QThread, pyqtSignal

class DownloadWorker(QThread):
    # Signals to communicate with the main UI thread
    progress_signal = pyqtSignal(int, str)  # percent and speed
    finished_signal = pyqtSignal(str)       # suces message
    error_signal = pyqtSignal(str)          # err message
    info_signal = pyqtSignal(str, str)      # platform and filename

    def __init__(self, url, save_dir):
        super().__init__()
        self.url = url
        self.save_dir = save_dir
        self.is_cancelled = False

    def run(self):
        try:
           # yt-dlp config
            ydl_opts = {
                'outtmpl': os.path.join(self.save_dir, '%(title)s.%(ext)s'),
                'progress_hooks': [self.progress_hook],
                'quiet': True,
                'no_warnings': True,
                # agar yaha best likhoge se wo direct single file download karega, merge nahi mangega
                'format': 'best', 
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Fetch info first to update UI (Platform & Title)
                info = ydl.extract_info(self.url, download=False)
                title = info.get('title', 'Unknown Title')
                extractor = info.get('extractor_key', 'Unknown Platform')
                
                self.info_signal.emit(extractor, title)
                
                # 2. Start actual download
                ydl.download([self.url])

        except Exception as e:
            # Send error to UI
            if not self.is_cancelled:
                self.error_signal.emit(f"Download Error: {str(e)}")

    def progress_hook(self, d):
        """Ye function yt-dlp se progress update nikalta hai."""
        if self.is_cancelled:
            raise Exception("Download cancelled by user.")
            
        if d['status'] == 'downloading':
            # Clean percentage string (remove ANSI escape codes yt-dlp might add)
            percent_str = d.get('_percent_str', '0%').replace('%', '').strip()
            percent_str = re.sub(r'\x1b\[[0-9;]*m', '', percent_str)
            
            try:
                percent = int(float(percent_str))
            except ValueError:
                percent = 0
                
            # Clean speed string
            speed_str = d.get('_speed_str', '0 KiB/s')
            speed_str = re.sub(r'\x1b\[[0-9;]*m', '', speed_str)
            
            self.progress_signal.emit(percent, speed_str)
            
        elif d['status'] == 'finished':
            # Job finish hone par filepath bhej de UI ko
            filepath = d.get('filename', '')
            self.finished_signal.emit(filepath)

    def cancel(self):
        self.is_cancelled = True