from typing import Dict

BASE_WINDOW_WIDTH: int = 1200

# Base colors for the application (Dark Mode Theme)
COLORS: Dict[str, str] = {
    "background": "#1e1e2e",
    "surface": "#313244",
    "surface_alt": "#45475a",
    "text": "#cdd6f4",
    "text_muted": "#a6adc8",
    "accent": "#89b4fa",
    "accent_hover": "#b4befe",
    "danger": "#f38ba8",
    "warning": "#f9e2af",
    "success": "#a6e3a1",
    "border": "#585b70",
    "empty": "#bac2de",
}

NUMBER_COLORS: Dict[int, str] = {
    1: "#89b4fa",  # Blue
    2: "#a6e3a1",  # Green
    3: "#f38ba8",  # Red
    4: "#cba6f7",  # Mauve
    5: "#fab387",  # Peach
    6: "#94e2d5",  # Teal
    7: "#f9e2af",  # Yellow
    8: "#f5c2e7",  # Pink
}


def get_number_color_style(number: int) -> str:
    return f"color: {NUMBER_COLORS.get(number, COLORS['text'])};"


def get_probability_color_style(probability: float) -> str:
    """Zwraca kod koloru hex na podstawie prawdopodobieństwa (0.0 do 1.0)."""
    # Green -> Yellow -> Orange -> Red
    color: str = ""

    if probability <= 0:
        color = COLORS["success"]
    elif probability >= 1:
        color = COLORS["danger"]

    else:
        if probability < 0.5:
            # Green to Yellow (0 do 0.5)
            r = int(166 + (249 - 166) * (probability * 2))
            g = int(227 + (226 - 227) * (probability * 2))
            b = int(161 + (175 - 161) * (probability * 2))
        else:
            # Yellow to Red (0.5 do 1.0)
            adjusted_prob: float = (probability - 0.5) * 2
            r = int(249 + (243 - 249) * adjusted_prob)
            g = int(226 + (139 - 226) * adjusted_prob)
            b = int(175 + (168 - 175) * adjusted_prob)
        color = f"#{r:02x}{g:02x}{b:02x}"

    return f"color: {color};"


MAIN_QSS = f"""
QMainWindow, QWidget {{
    background-color: {COLORS["background"]};
    color: {COLORS["text"]};
}}

QPushButton {{
    background-color: {COLORS["surface"]};
    border: 1px solid {COLORS["border"]};
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
}}

QPushButton:hover {{
    background-color: {COLORS["surface_alt"]};
    border-color: {COLORS["accent"]};
}}

QPushButton:pressed {{
    background-color: {COLORS["accent"]};
    color: {COLORS["background"]};
}}

QPushButton:disabled {{
    background-color: {COLORS["background"]};
    color: {COLORS["text_muted"]};
    border-color: {COLORS["surface"]};
}}

QPushButton:checked {{
    background-color: {COLORS["accent"]};
    color: {COLORS["background"]};
    border-color: {COLORS["accent_hover"]};
}}

QPushButton:checked:hover {{
    background-color: {COLORS["accent_hover"]};
    border-color: {COLORS["accent_hover"]};
}}

TileButton {{
    padding: 0px;
    margin: 0px;
    font-size: 14px;
    font-weight: 900;
}}

TileButton[type="Hidden"] {{
    background-color: {COLORS["surface"]}; 
    border: 2px outset {COLORS["border"]}; 
    border-radius: 4px;
}}

TileButton[type="Hidden"]:hover {{
    background-color: {COLORS["surface_alt"]};
    border: 2px outset {COLORS["accent"]};
}}

TileButton[type="Flagged"] {{
    background-color: {COLORS["surface"]}; 
    border: 2px outset {COLORS["border"]}; 
    border-radius: 4px;
    color: {COLORS["danger"]};
}}

TileButton[type="Flagged"]:hover {{
    background-color: {COLORS["surface_alt"]};
    border: 2px outset {COLORS["accent"]};
}}

TileButton[type="Flagged"]:pressed {{
    background-color: {COLORS["surface"]};
    border: 2px outset {COLORS["border"]};
}}

TileButton[type="Flagged"]:hover:pressed {{
    background-color: {COLORS["surface_alt"]};
    border: 2px outset {COLORS["accent"]};
}}

TileButton[type="Empty"], TileButton[type="Empty"]:disabled {{
    background-color: {COLORS["surface_alt"]}; 
    border: 1px solid {COLORS["border"]}; 
    border-radius: 4px;
}}

TileButton[type="Number"], TileButton[type="Number"]:disabled {{
    background-color: {COLORS["surface"]}; 
    border: 1px solid {COLORS["border"]}; 
    border-radius: 4px;
}}

TileButton[type="Mine"], TileButton[type="Mine"]:disabled {{
    background-color: {COLORS["danger"]}; 
    border: 1px solid {COLORS["danger"]};
    border-radius: 4px;
    color: {COLORS["background"]};
}}

TileButton[is_percentage="true"] {{
    font-size: 8px; 
}}

TileButton[is_highlighted="true"], TileButton[is_highlighted="true"]:disabled {{
    border: 2px solid {COLORS["success"]};
}}

QLineEdit {{
    background-color: {COLORS["surface"]};
    border: 1px solid {COLORS["border"]};
    border-radius: 4px;
    padding: 6px;
    color: {COLORS["text"]};
}}

QLineEdit:focus {{
    border-color: {COLORS["accent"]};
}}

QTableWidget {{
    background-color: {COLORS["surface"]};
    border: 1px solid {COLORS["border"]};
    gridline-color: {COLORS["border"]};
    border-radius: 8px;
}}

QTableWidget::item {{
    padding: 5px;
}}

QHeaderView::section {{
    background-color: {COLORS["surface_alt"]};
    color: {COLORS["text"]};
    padding: 6px;
    border: none;
    font-weight: bold;
}}

QSlider::groove:horizontal {{
    border: 1px solid {COLORS["border"]};
    height: 8px;
    background: {COLORS["surface"]};
    margin: 2px 0;
    border-radius: 4px;
}}

QSlider::handle:horizontal {{
    background: {COLORS["accent"]};
    border: 1px solid {COLORS["accent"]};
    width: 18px;
    margin: -5px 0;
    border-radius: 9px;
}}

QLabel#TitleLabel {{
    color: {COLORS["accent"]};
    font-size: 52px;
    font-weight: 900;
    margin-bottom: 0px;
    padding-bottom: 0px;
}}

QPushButton#QuitButton {{
    background-color: {COLORS["surface"]};
    color: {COLORS["danger"]};
    border: 2px solid {COLORS["danger"]};
    font-size: 24px;
    font-weight: bold;
    border-radius: 8px;
    padding: 0px;
}}

QPushButton#QuitButton:hover {{
    background-color: {COLORS["danger"]};
    color: {COLORS["background"]};
}}

QCheckBox#AdvancedAIToggle {{
    spacing: 8px;
    font-weight: bold;
    color: {COLORS["text_muted"]};
}}

QCheckBox#AdvancedAIToggle:checked {{
    color: {COLORS["accent"]};
}}

QCheckBox#AdvancedAIToggle::indicator {{
    width: 20px;
    height: 20px;
    border-radius: 4px;
    border: 2px solid {COLORS["border"]};
    background-color: {COLORS["surface"]};
}}

QCheckBox#AdvancedAIToggle::indicator:checked {{
    background-color: {COLORS["accent"]};
    border-color: {COLORS["accent_hover"]};
    image: url(none); /* Ensure no checkmark icon covers the color */
}}

QCheckBox#AdvancedAIToggle::indicator:hover {{
    border-color: {COLORS["accent"]};
}}

QLabel#MenuHeader {{
    color: {COLORS["accent"]};
    font-size: 24px;
    font-weight: bold;
    margin-bottom: 10px;
}}

QLabel#SettingsLabel {{
    color: {COLORS["text_muted"]};
    font-size: 16px;
    font-weight: bold;
}}

QPushButton#StartButton {{
    background-color: {COLORS["surface"]};
    color: {COLORS["text"]};
    font-size: 22px;
    font-weight: bold;
    border: 2px solid {COLORS["accent"]};
    border-radius: 8px;
    padding: 12px;
}}

QPushButton#StartButton:hover {{
    background-color: {COLORS["surface_alt"]};
    color: {COLORS["text"]};
    border-color: {COLORS["accent"]};
}}

QPushButton#StartButton:pressed {{
    background-color: {COLORS["accent"]};
    color: {COLORS["background"]};
}}

QPushButton#DifficultyButton {{
    font-size: 12px;
}}

QLabel#DashboardLabel {{
    font-weight: bold;
    font-size: 16px;
    color: {COLORS["accent"]};
}}
"""
