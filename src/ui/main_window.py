from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QMessageBox, QFileDialog, QLabel
from PyQt6.QtCore import Qt
from src.core.models import Voicing, ChordShape
from src.ui.components.chord_diagram import ChordDiagram
from src.ui.components.selector import ChordSelector
from src.ui.components.shape_builder import ShapeBuilderDialog
from src.services.chord_service import ChordService
from src.services.file_io import FileIOService

class MainWindow(QMainWindow):
    def __init__(self, chord_service: ChordService):
        super().__init__()
        self.chord_service = chord_service
        self.current_progression = []
        self.selected_index = None
        
        self.setWindowTitle("Guitar Chord Progression Practice App")
        # Set a reasonable default size for displaying up to 5 horizontal chords
        self.resize(1000, 450)
        
        # Create the central widget and main vertical layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_v_layout = QVBoxLayout(central_widget)
        
        # --- Top Control Panel ---
        control_layout = QHBoxLayout()
        main_v_layout.addLayout(control_layout)
        
        self.new_shape_btn = QPushButton("+ New Shape")
        self.new_shape_btn.setStyleSheet("background-color: #9C27B0; color: white;")
        self.new_shape_btn.clicked.connect(self.open_shape_builder)
        control_layout.addWidget(self.new_shape_btn)
        
        self.selector = ChordSelector(self.chord_service)
        self.selector.chordAdded.connect(self.on_chord_added)
        self.selector.editRequested.connect(self.open_edit_shape_builder)
        control_layout.addWidget(self.selector)
        
        self.delete_btn = QPushButton("Delete Selected")
        self.delete_btn.setStyleSheet("background-color: #F44336; color: white;")
        self.delete_btn.clicked.connect(self.delete_selected_chord)
        self.delete_btn.setEnabled(False) # Initial state
        control_layout.addWidget(self.delete_btn)
        
        # Add spacing/stretch to push buttons to the right
        control_layout.addStretch()
        
        self.save_btn = QPushButton("Save Sequence")
        self.save_btn.clicked.connect(self.save_progression)
        control_layout.addWidget(self.save_btn)
        
        self.load_btn = QPushButton("Load Sequence")
        self.load_btn.clicked.connect(self.load_progression)
        control_layout.addWidget(self.load_btn)
        
        self.clear_btn = QPushButton("Clear")
        self.clear_btn.clicked.connect(self.clear_chords)
        control_layout.addWidget(self.clear_btn)
        
        # --- Bottom Area containing Diagrams and Legend ---
        bottom_area_layout = QHBoxLayout()
        main_v_layout.addLayout(bottom_area_layout)
        
        # --- Left: Diagram Box ---
        self.main_layout = QHBoxLayout()
        self.main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Wrap diagram layout in a widget so it takes up primary space
        diagram_widget = QWidget()
        diagram_widget.setLayout(self.main_layout)
        bottom_area_layout.addWidget(diagram_widget, stretch=1)
        
        # --- Right: Legend Panel ---
        legend_layout = QVBoxLayout()
        legend_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight)
        
        legend_title = QLabel("<b>Interval Legend</b>")
        legend_title.setStyleSheet("font-size: 14px; margin-bottom: 10px;")
        legend_layout.addWidget(legend_title)
        
        # Root Item
        root_label = QLabel("◆ Root (1st)")
        root_label.setStyleSheet("color: #4CAF50; font-weight: bold; font-size: 14px;")
        legend_layout.addWidget(root_label)
        
        # 5th Item
        fifth_label = QLabel("■ Perfect 5th")
        fifth_label.setStyleSheet("color: #8BC34A; font-weight: bold; font-size: 14px;")
        legend_layout.addWidget(fifth_label)
        
        # Other intervals
        other_label = QLabel("● Other (3rd, 7th)")
        other_label.setStyleSheet("color: #F0F0F0; font-size: 14px;")
        legend_layout.addWidget(other_label)
        
        bottom_area_layout.addLayout(legend_layout)
        
    def open_shape_builder(self):
        """Launches the ShapeBuilderDialog."""
        dialog = ShapeBuilderDialog(self)
        dialog.shapeCreated.connect(self._handle_new_shape)
        dialog.exec()
        
    def open_edit_shape_builder(self, existing_shape: ChordShape):
        """Launches the ShapeBuilderDialog in edit mode."""
        dialog = ShapeBuilderDialog(self, existing_shape=existing_shape)
        dialog.shapeUpdated.connect(self._handle_updated_shape)
        dialog.shapeCreated.connect(self._handle_new_shape)
        dialog.exec()
        
    def _handle_new_shape(self, shape: ChordShape):
        """Saves a newly constructed shape to the DB and refreshes the selector."""
        try:
            self.chord_service.add_shape(shape)
            self.selector.refresh_shapes()
            
            # Auto-select the newly added shape in the dropdown
            idx = self.selector.shape_combo.findText(shape.name)
            if idx >= 0:
                self.selector.shape_combo.setCurrentIndex(idx)
                
            QMessageBox.information(self, "Success", f"Added new shape: {shape.name}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save custom shape:\n{str(e)}")
            
    def _handle_updated_shape(self, original_name: str, shape: ChordShape):
        """Updates an existing shape in the DB/YAML and refreshes the selector."""
        try:
            self.chord_service.update_shape(original_name, shape)
            self.selector.refresh_shapes()
            
            # Optionally re-calculate the diagrams already on screen if they used this shape
            # Identifying which 'Voicing' originated from which 'ChordShape' is complex,
            # so we'll just leave the current sequence as-is, but future additions use the new shape.
            
            # Re-select it in the dropdown
            idx = self.selector.shape_combo.findText(shape.name)
            if idx >= 0:
                self.selector.shape_combo.setCurrentIndex(idx)
                
            QMessageBox.information(self, "Success", f"Updated shape: {shape.name}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update custom shape:\n{str(e)}")
            
    def on_diagram_clicked(self, index: int):
        """Called when a ChordDiagram is clicked."""
        if self.selected_index == index:
            self.selected_index = None # Deselect
        else:
            self.selected_index = index # Select
            
        # Update UI state
        self.selector.set_mode(is_replace=(self.selected_index is not None))
        self.delete_btn.setEnabled(self.selected_index is not None)
        self.redraw_chords()
        
    def delete_selected_chord(self):
        """Removes the currently selected chord from the progression."""
        if self.selected_index is not None:
            self.current_progression.pop(self.selected_index)
            self._reset_selection_state()
        
    def on_chord_added(self, voicing: Voicing):
        """Called when the Selector emits a chordAdded signal."""
        if self.selected_index is not None:
            # Replace mode
            self.current_progression[self.selected_index] = voicing
            self._reset_selection_state()
        else:
            # Add mode
            if len(self.current_progression) >= 5:
                QMessageBox.warning(self, "Limit Reached", "You can only add up to 5 chords in a progression.")
                return
                
            self.current_progression.append(voicing)
            self.redraw_chords()
            
    def _reset_selection_state(self):
        """Helper to clear selection variables and UI."""
        self.selected_index = None
        self.selector.set_mode(is_replace=False)
        self.delete_btn.setEnabled(False)
        self.redraw_chords()
        
    def clear_chords(self):
        """Wipes the progression and clears the screen."""
        self.current_progression = []
        self._reset_selection_state()
        
    def save_progression(self):
        """Opens a file dialog to save the current progression to YAML."""
        if not self.current_progression:
            QMessageBox.warning(self, "Empty Progression", "There are no chords to save.")
            return
            
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Save Progression", "", "YAML Files (*.yaml);;All Files (*)"
        )
        if filepath:
            try:
                FileIOService.save_progression(self.current_progression, filepath)
                QMessageBox.information(self, "Success", "Progression saved successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save progression:\n{str(e)}")
                
    def load_progression(self):
        """Opens a file dialog to load a progression from YAML."""
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Load Progression", "", "YAML Files (*.yaml);;All Files (*)"
        )
        if filepath:
            try:
                loaded = FileIOService.load_progression(filepath)
                self.current_progression = loaded
                self._reset_selection_state()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to load progression:\n{str(e)}")
        
    def redraw_chords(self):
        """Clears the current layout and adds new ChordDiagram widgets from the state."""
        # Clear existing items
        while self.main_layout.count():
            item = self.main_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
                
        # Add new chord diagrams
        for i, voicing in enumerate(self.current_progression):
            diagram = ChordDiagram(voicing)
            diagram.is_selected = (i == self.selected_index)
            # Use default argument binding to capture the loop variable correctly
            diagram.clicked.connect(lambda checked=False, idx=i: self.on_diagram_clicked(idx))
            self.main_layout.addWidget(diagram)
