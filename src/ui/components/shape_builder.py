from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox, QPushButton, QGridLayout, QMessageBox
)
from PyQt6.QtCore import pyqtSignal
from src.core.models import ChordShape

PITCHES = {
    6: 0,
    5: 5,
    4: 10,
    3: 15,
    2: 19,
    1: 24
}

INTERVAL_NAMES = {
    0: "R",
    1: "b2",
    2: "2",
    3: "b3",
    4: "3",
    5: "4",
    6: "b5",
    7: "5",
    8: "b6",
    9: "6",
    10: "b7",
    11: "7"
}

class ShapeBuilderDialog(QDialog):
    # Emitted when the user successfully saves a new shape
    shapeCreated = pyqtSignal(ChordShape)
    # Emitted when the user updates an existing shape (original_name, new_shape)
    shapeUpdated = pyqtSignal(str, ChordShape)

    def __init__(self, parent=None, existing_shape: ChordShape = None):
        super().__init__(parent)
        self.existing_shape = existing_shape
        self.is_edit_mode = existing_shape is not None
        
        self.setWindowTitle("Edit Custom Chord Shape" if self.is_edit_mode else "Build Custom Chord Shape")
        self.setMinimumWidth(350)
        
        layout = QVBoxLayout(self)
        
        # --- Name ---
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("Shape Name:"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. Major 7 (Drop 2)")
        name_layout.addWidget(self.name_input)
        layout.addLayout(name_layout)
        
        # --- Root String ---
        root_layout = QHBoxLayout()
        root_layout.addWidget(QLabel("Root String:"))
        self.root_combo = QComboBox()
        self.root_combo.addItems([str(i) for i in range(6, 0, -1)]) # 6 down to 1
        root_layout.addWidget(self.root_combo)
        layout.addLayout(root_layout)
        
        # --- Strings Configuration ---
        instruction_label = QLabel("\nConfigure Fret Offsets (1=High E, 6=Low E):\n*Note: The Root String offset should normally be 0.")
        instruction_label.setStyleSheet("color: #B0B0B0; font-style: italic;")
        layout.addWidget(instruction_label)
        
        grid = QGridLayout()
        grid.addWidget(QLabel("String"), 0, 0)
        grid.addWidget(QLabel("Offset"), 0, 1)
        grid.addWidget(QLabel("Interval (Opt)"), 0, 2)
        
        self.string_inputs = {}
        row = 1
        for string_idx in range(6, 0, -1):
            grid.addWidget(QLabel(f"{string_idx}:"), row, 0)
            
            # Fret combobox (Muted, -5 to 12)
            fret_combo = QComboBox()
            fret_combo.addItem("Muted", userData=None)
            for f in range(-5, 13):
                # Ensure we add a '+' sign to positive numbers to reinforce the "offset" concept
                display_text = f"+{f}" if f > 0 else str(f)
                fret_combo.addItem(display_text, userData=f)
            grid.addWidget(fret_combo, row, 1)
            
            # Interval input (e.g. R, b3, 5, b7)
            int_input = QLineEdit()
            int_input.setPlaceholderText("e.g. R, 3, b5")
            int_input.setMaximumWidth(80)
            grid.addWidget(int_input, row, 2)
            
            self.string_inputs[string_idx] = (fret_combo, int_input)
            row += 1
            
        layout.addLayout(grid)
        
        # --- Pre-fill Data if Editing ---
        if self.is_edit_mode:
            self.name_input.setText(self.existing_shape.name)
            # We now allow renaming so users can "Save As New Shape"
            
            # Find the index of the root string in the combobox (6 is index 0, 1 is index 5)
            root_idx = self.root_combo.findText(str(self.existing_shape.root_string))
            if root_idx >= 0:
                self.root_combo.setCurrentIndex(root_idx)
                
            # Pre-fill strings
            for string_idx, (fret_combo, int_input) in self.string_inputs.items():
                offset = self.existing_shape.string_offsets.get(string_idx)
                if offset is None:
                    fret_combo.setCurrentIndex(0) # Muted
                else:
                    # offset is an int, find text 'offset'
                    offset_idx = fret_combo.findData(offset)
                    if offset_idx >= 0:
                        fret_combo.setCurrentIndex(offset_idx)
                        
                # Pre-fill intervals
                if self.existing_shape.intervals:
                    interval = self.existing_shape.intervals.get(string_idx)
                    if interval:
                        int_input.setText(interval)
        
        # --- Wire Auto-Calculation Responses ---
        self.root_combo.currentIndexChanged.connect(self._auto_calculate_intervals)
        for _, (fret_combo, _) in self.string_inputs.items():
            fret_combo.currentIndexChanged.connect(self._auto_calculate_intervals)
        
        # --- Buttons ---
        btn_layout = QHBoxLayout()
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        if self.is_edit_mode:
            save_as_new_btn = QPushButton("Save as New")
            save_as_new_btn.clicked.connect(self.compile_shape_as_new)
            save_as_new_btn.setStyleSheet("background-color: #9C27B0; color: white;")
            btn_layout.addWidget(save_as_new_btn)
            
            save_btn = QPushButton("Update Shape")
            save_btn.clicked.connect(self.compile_shape)
            save_btn.setStyleSheet("background-color: #2196F3; color: white;")
            btn_layout.addWidget(save_btn)
        else:
            save_btn = QPushButton("Save Shape")
            save_btn.clicked.connect(self.compile_shape)
            save_btn.setStyleSheet("background-color: #2196F3; color: white;")
            btn_layout.addWidget(save_btn)
            
        layout.addLayout(btn_layout)
        
    def compile_shape_as_new(self):
        """Forces the current state to be saved as a brand new shape."""
        # Optional: auto-append a suffix if they didn't change the name
        if self.name_input.text() == self.existing_shape.name:
            self.name_input.setText(self.name_input.text() + " (Copy)")
            
        self._compile_and_emit(force_new=True)

    def compile_shape(self):
        """Validates inputs and updates the current shape (or saves if new)."""
        self._compile_and_emit(force_new=False)
        
    def _compile_and_emit(self, force_new=False):
        """Core logic to harvest fields and emit the correct signal."""
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Validation Error", "Please provide a shape name.")
            return
            
        root_string = int(self.root_combo.currentText())
        
        fret_offsets = {}
        intervals = {}
        
        has_root = False
        
        for string_idx, (fret_combo, int_input) in self.string_inputs.items():
            fret_val = fret_combo.currentData()
            fret_offsets[string_idx] = fret_val
            
            # Collect interval if the string is NOT muted and interval text exists
            int_val = int_input.text().strip()
            if fret_val is not None and int_val:
                intervals[string_idx] = int_val
                if int_val.upper() == "R":
                    has_root = True
        
        shape = ChordShape(
            name=name,
            root_string=root_string,
            string_offsets=fret_offsets,
            intervals=intervals if intervals else None
        )
        
        shape = ChordShape(
            name=name,
            root_string=root_string,
            string_offsets=fret_offsets,
            intervals=intervals if intervals else None
        )
        
        # If in edit mode, BUT the user explicitly clicked "Save as New", or they changed the name
        is_updating = self.is_edit_mode and not force_new and name == self.existing_shape.name
        
        if is_updating:
            self.shapeUpdated.emit(self.existing_shape.name, shape)
        else:
            self.shapeCreated.emit(shape)
            
        self.accept()

    def _auto_calculate_intervals(self):
        """Automatically computes and fills intervals based on string pitches and fret offsets."""
        root_string = int(self.root_combo.currentText())
        
        if root_string not in self.string_inputs:
            return 
            
        root_combo_widget, _ = self.string_inputs[root_string]
        root_offset = root_combo_widget.currentData()
        
        # Can't calculate relative intervals if the root note itself is muted
        if root_offset is None:
            return 
            
        root_pitch = PITCHES[root_string] + root_offset
        
        for string_idx, (fret_combo, int_input) in self.string_inputs.items():
            fret_val = fret_combo.currentData()
            if fret_val is None:
                # If the string is muted but had an interval string before, clear it to avoid confusion
                if not self.is_edit_mode or not int_input.text():
                    int_input.clear()
                continue
                
            pitch = PITCHES[string_idx] + fret_val
            diff = (pitch - root_pitch) % 12
            
            # Don't blindly overwrite if we are loading an existing shape for the first time
            # Only auto-fill when users are actively clicking
            if not self.sender():
                continue
                
            int_input.setText(INTERVAL_NAMES[diff])
