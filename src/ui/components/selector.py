from PyQt6.QtWidgets import QWidget, QHBoxLayout, QComboBox, QPushButton, QLabel
from PyQt6.QtCore import pyqtSignal
from src.core.models import Voicing, ChordShape
from src.services.chord_service import ChordService, CHROMATIC_SCALE

class ChordSelector(QWidget):
    # This signal emits a calculated Voicing whenever the user clicks "Add"
    chordAdded = pyqtSignal(Voicing)
    # This signal emits a ChordShape when the user clicks "Edit Shape"
    editRequested = pyqtSignal(ChordShape)
    
    def __init__(self, chord_service: ChordService, parent=None):
        super().__init__(parent)
        self.chord_service = chord_service
        
        # UI Layout
        layout = QHBoxLayout(self)
        
        # Root Note Dropdown
        layout.addWidget(QLabel("Root Note:"))
        self.root_combo = QComboBox()
        self.root_combo.addItems(CHROMATIC_SCALE)
        layout.addWidget(self.root_combo)
        
        # Chord Shape Dropdown
        layout.addWidget(QLabel("Shape:"))
        self.shape_combo = QComboBox()
        self.populate_shapes()
        layout.addWidget(self.shape_combo)
        
        # Edit Shape Button
        self.edit_btn = QPushButton("Edit Shape")
        self.edit_btn.setStyleSheet("background-color: #607D8B; color: white;")
        self.edit_btn.clicked.connect(self._on_edit_clicked)
        layout.addWidget(self.edit_btn)
        
        # Add Button
        self.add_btn = QPushButton("Add Chord")
        self.add_btn.clicked.connect(self._on_add_clicked)
        layout.addWidget(self.add_btn)
        
        # Optional: styling
        self.add_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 5px;")
        
    def populate_shapes(self):
        """Fetches all abstract shapes from the database via the service."""
        shapes = self.chord_service.get_all_shapes()
        for shape in shapes:
            self.shape_combo.addItem(shape.name, userData=shape)
            
    def refresh_shapes(self):
        """Clears the dropdown and rebuilds it from the database."""
        self.shape_combo.clear()
        self.populate_shapes()
        
    def set_mode(self, is_replace: bool):
        if is_replace:
            self.add_btn.setText("Replace Selected")
            self.add_btn.setStyleSheet("background-color: #FF9800; color: white; padding: 5px;")
        else:
            self.add_btn.setText("Add Chord")
            self.add_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 5px;")
            
    def _on_edit_clicked(self):
        shape = self.shape_combo.currentData()
        if shape:
            self.editRequested.emit(shape)
            
    def _on_add_clicked(self):
        root_note = self.root_combo.currentText()
        shape = self.shape_combo.currentData()
        
        if shape:
            voicing = self.chord_service.generate_voicing(shape, root_note)
            self.chordAdded.emit(voicing)
