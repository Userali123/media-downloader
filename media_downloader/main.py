import sys
from PyQt6.QtWidgets import QApplication
from ui import MediaDownloaderUI

def main():
    app = QApplication(sys.argv)
    
    # Optional: Set global font (if you want) waise ye mst font hai
    font = app.font()
    font.setPointSize(10)
    app.setFont(font)
    
    window = MediaDownloaderUI()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()