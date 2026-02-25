import sys
from PyQt6.QtWidgets import QApplication

# Ensure src is in the python path if running directly from root
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.ui.main_window import MainWindow
from src.services.chord_service import ChordService

def main():
    app = QApplication(sys.argv)
    
    # Establish a reliable global style so QPainter colors don't clash with OS dark mode
    app.setStyle("Fusion")
    app.setStyleSheet("""
        QMainWindow {
            background-color: #2D2D30;
        }
        QWidget {
            color: #E0E0E0;
        }
    """)
    
    # Initialize backend services
    chord_service = ChordService()
    
    # Always seed the DB on startup to ensure latest config from YAML is loaded
    seed_yaml_path = os.path.join(os.path.dirname(__file__), "src", "data", "seed_chords.yaml")
    chord_service.seed_database(seed_yaml_path)
    
    # Initialize and show the main application window
    window = MainWindow(chord_service)
    window.show()
    
    # Start the event loop
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
