from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPainter, QPen, QColor, QFont, QPolygonF
from PyQt6.QtCore import Qt, QRectF, QPointF, pyqtSignal
from src.core.models import Voicing
from tests.unit.test_chord_logic import get_fret_bounds

class ChordDiagram(QWidget):
    clicked = pyqtSignal()

    def __init__(self, voicing: Voicing, parent=None):
        super().__init__(parent)
        self.voicing = voicing
        self.is_selected = False
        # Set a fixed size for the widget. Give a bit more height for the extra text row.
        self.setFixedSize(160, 280)
        
        # Calculate visual bounds
        self.min_fret, self.max_fret = get_fret_bounds(self.voicing)
        self.max_fret = max(self.max_fret, self.min_fret + 3)
        self.num_frets_to_draw = self.max_fret - self.min_fret + 1

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
            super().mousePressEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Drawing metrics
        width = self.width()
        height = self.height()
        
        main_color = QColor("#F0F0F0")
        
        # Draw selection highlight
        if self.is_selected:
            # Subtle blue highlight for the background
            painter.fillRect(0, 0, width, height, QColor("#304050"))
            # Bright blue border
            painter.setPen(QPen(QColor("#40C4FF"), 2))
            painter.drawRect(1, 1, width - 2, height - 2)
        else:
            # Draw subtlety distinct background block so chords stand out slightly
            painter.fillRect(0, 0, width, height, QColor("#3A3A3D"))
            # Draw a subtle border for non-selected state
            painter.setPen(QPen(QColor("#555555"), 1))
            painter.drawRect(0, 0, width - 1, height - 1)
        
        # Margins
        top_margin = 55
        bottom_margin = 80 # Increased to fit tablature and interval text
        left_margin = 35
        right_margin = 35
        
        grid_width = width - left_margin - right_margin
        grid_height = height - top_margin - bottom_margin
        
        string_spacing = grid_width / 5  # 5 spaces between 6 strings
        fret_spacing = grid_height / self.num_frets_to_draw
        
        # Set default drawing color to a crisp off-white for contrast
        main_color = QColor("#F0F0F0")
        
        # Draw Name (Smaller font, multi-line wrap support)
        painter.setPen(QPen(main_color))
        painter.setFont(QFont("Arial", 12, QFont.Weight.Bold)) # Reduced from 16 to 12
        # Use a QRectF to bound the text and enable word wrapping
        title_rect = QRectF(0, 2, width, 33)
        # Use TextWordWrap to split long names (e.g., "Dominant 7th Barre")
        painter.drawText(title_rect, Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, self.voicing.chord_name)

        # Settings for grid lines
        pen = QPen(main_color, 1)
        painter.setPen(pen)

        # Draw the Nut (thick line) if min_fret is 1
        if self.min_fret == 1:
            nut_pen = QPen(main_color, 4)
            painter.setPen(nut_pen)
            painter.drawLine(left_margin, top_margin, width - right_margin, top_margin)
            painter.setPen(pen) # Reset
        else:
            # Draw starting fret number text
            painter.setFont(QFont("Arial", 10))
            painter.drawText(5, top_margin + int(fret_spacing/2), f"{self.min_fret}fr")

        # Draw 6 vertical strings (6 to 1)
        for i in range(6):
            x = left_margin + int(i * string_spacing)
            painter.drawLine(x, top_margin, x, height - bottom_margin)
            
        # Draw horizontal frets
        for i in range(self.num_frets_to_draw + 1):
            y = top_margin + int(i * fret_spacing)
            painter.drawLine(left_margin, y, width - right_margin, y)

        # Draw dots, shapes, and tabs
        tab_font = QFont("Courier", 12)
        interval_font = QFont("Arial", 10, QFont.Weight.Bold)
        above_nut_font = QFont("Arial", 10)
        dot_radius = 6
        
        # Strings in model are 1-6 (1=High E, 6=Low E)
        # Visually, Low E (6) is on the left (index 0)
        for string_idx in range(6):
            model_string = 6 - string_idx
            fret_played = self.voicing.frets.get(model_string)
            
            # Look up interval if the dictionary exists
            interval = None
            if self.voicing.intervals:
                interval = self.voicing.intervals.get(model_string)
            
            x = left_margin + int(string_idx * string_spacing)
            
            tab_char = ""
            int_char = ""
            
            if fret_played is None:
                tab_char = "x"
                int_char = ""
                # Draw 'x' above nut
                painter.setFont(above_nut_font)
                painter.setPen(QPen(main_color))
                painter.drawText(int(x - 10), int(top_margin - 20), 20, 20, Qt.AlignmentFlag.AlignCenter, "x")
            elif fret_played == 0:
                tab_char = "0"
                int_char = interval if interval else "-"
                # Draw 'o' above nut
                painter.setFont(above_nut_font)
                painter.setPen(QPen(main_color))
                painter.drawText(int(x - 10), int(top_margin - 20), 20, 20, Qt.AlignmentFlag.AlignCenter, "o")
            else:
                tab_char = str(fret_played)
                int_char = interval if interval else "-"
                
                # Draw shape
                # Calculate Y position relative to min_fret
                relative_fret = fret_played - self.min_fret
                y = top_margin + int(relative_fret * fret_spacing) + int(fret_spacing / 2)
                
                painter.setPen(Qt.PenStyle.NoPen) # No outline for filled shapes
                
                if interval == 'R':
                    painter.setBrush(QColor("#4CAF50")) # Green for Root
                    # Draw a Diamond for the Root
                    poly = QPolygonF([
                        QPointF(x, y - dot_radius - 2),
                        QPointF(x + dot_radius + 2, y),
                        QPointF(x, y + dot_radius + 2),
                        QPointF(x - dot_radius - 2, y)
                    ])
                    painter.drawPolygon(poly)
                elif interval == '5':
                    painter.setBrush(QColor("#8BC34A")) # Light Green for 5th
                    # Draw a Square for the 5th
                    sq_size = dot_radius * 2
                    painter.drawRect(int(x - dot_radius), int(y - dot_radius), sq_size, sq_size)
                else:
                    painter.setBrush(main_color) # Default color
                    # Default: Draw a filled circle for 3rds, 7ths, etc.
                    painter.drawEllipse(int(x - dot_radius), int(y - dot_radius), dot_radius*2, dot_radius*2)
            
            # Draw Tablature character at bottom
            if tab_char:
                painter.setPen(QPen(QColor("#B0B0B0"))) # Slightly dimmer for tab
                painter.setFont(tab_font)
                painter.drawText(int(x - 15), height - 48, 30, 24, Qt.AlignmentFlag.AlignCenter, tab_char)
                
            # Draw Interval character visually below the tablature
            if int_char:
                painter.setPen(QPen(QColor("#80D0FF"))) # Distinct blue tint for intervals
                painter.setFont(interval_font)
                painter.drawText(int(x - 15), height - 24, 30, 24, Qt.AlignmentFlag.AlignCenter, int_char)
