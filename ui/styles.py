import math
from typing import Dict, Union

# Base colors for the application (Dark Mode Theme)
COLORS = {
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

TILE_STYLES = {
    "EmptyTile": f"background-color: {COLORS['surface_alt']}; border: 1px solid {COLORS['border']}; border-radius: 4px;",
    "NumberTile": f"background-color: {COLORS['surface']}; border: 1px solid {COLORS['border']}; border-radius: 4px; font-weight: bold;",
    "MineTile": f"background-color: {COLORS['danger']}; color: {COLORS['background']}; border-radius: 4px;",
    "HiddenTile": f"background-color: {COLORS['surface']}; border: 2px outset {COLORS['border']}; border-radius: 4px;",
    "FlaggedTile": f"background-color: {COLORS['surface']}; border: 2px outset {COLORS['border']}; border-radius: 4px; color: {COLORS['danger']};",
}

NUMBER_COLORS = {
    1: "#89b4fa", # Blue
    2: "#a6e3a1", # Green
    3: "#f38ba8", # Red
    4: "#cba6f7", # Mauve
    5: "#fab387", # Peach
    6: "#94e2d5", # Teal
    7: "#f9e2af", # Yellow
    8: "#f5c2e7", # Pink
}

def get_number_style(number: int) -> str:
    color = NUMBER_COLORS.get(number, COLORS["text"])
    return f"{TILE_STYLES['NumberTile']} color: {color};"

def get_probability_color(prob: float) -> str:
    """Returns a color hex string based on probability (0.0 to 1.0)."""
    # Catppuccin-inspired gradient: Green -> Yellow -> Orange -> Red
    if prob <= 0: return COLORS["success"]
    if prob >= 1: return COLORS["danger"]
    
    # Simple linear interpolation for color mapping
    if prob < 0.5:
        # Green to Yellow (0 to 0.5)
        # a6e3a1 (166, 227, 161) to f9e2af (249, 226, 175)
        r = int(166 + (249-166) * (prob * 2))
        g = int(227 + (226-227) * (prob * 2))
        b = int(161 + (175-161) * (prob * 2))
    else:
        # Yellow to Red (0.5 to 1.0)
        # f9e2af (249, 226, 175) to f38ba8 (243, 139, 168)
        adj_prob = (prob - 0.5) * 2
        r = int(249 + (243-249) * adj_prob)
        g = int(226 + (139-226) * adj_prob)
        b = int(175 + (168-175) * adj_prob)
        
    return f"#{r:02x}{g:02x}{b:02x}"

def get_probability_style(prob: float) -> str:
    color = get_probability_color(prob)
    # Increased font size and ensured background contrast for scuffed text fix
    return f"background-color: {COLORS['surface']}; color: {color}; border: 1px solid {color}; font-size: 12px; font-weight: 900; border-radius: 4px;"

MAIN_QSS = f"""
QMainWindow, QWidget {{
    background-color: {COLORS['background']};
    color: {COLORS['text']};
}}

QPushButton {{
    background-color: {COLORS['surface']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
}}

QPushButton:checked {{
    background-color: {COLORS['accent']};
    color: {COLORS['background']};
    border-color: {COLORS['accent_hover']};
}}

/* Target the class directly as requested. Fixes scuffed text by removing padding. */
MineButton {{
    padding: 0px;
    margin: 0px;
    font-size: 14px;
    font-weight: 900;
}}

QPushButton:hover {{
    background-color: {COLORS['surface_alt']};
    border-color: {COLORS['accent']};
}}

/* Fix checked:hover scuffing */
QPushButton:checked:hover {{
    background-color: {COLORS['accent_hover']};
    border-color: {COLORS['accent_hover']};
}}

QPushButton:pressed {{
    background-color: {COLORS['accent']};
    color: {COLORS['background']};
}}

QPushButton:disabled {{
    background-color: {COLORS['background']};
    color: {COLORS['text_muted']};
    border-color: {COLORS['surface']};
}}

QLineEdit {{
    background-color: {COLORS['surface']};
    border: 1px solid {COLORS['border']};
    border-radius: 4px;
    padding: 6px;
    color: {COLORS['text']};
}}

QLineEdit:focus {{
    border-color: {COLORS['accent']};
}}

QTableWidget {{
    background-color: {COLORS['surface']};
    border: 1px solid {COLORS['border']};
    gridline-color: {COLORS['border']};
    border-radius: 8px;
}}

QTableWidget::item {{
    padding: 5px;
}}

QHeaderView::section {{
    background-color: {COLORS['surface_alt']};
    color: {COLORS['text']};
    padding: 6px;
    border: none;
    font-weight: bold;
}}

QSlider::groove:horizontal {{
    border: 1px solid {COLORS['border']};
    height: 8px;
    background: {COLORS['surface']};
    margin: 2px 0;
    border-radius: 4px;
}}

QSlider::handle:horizontal {{
    background: {COLORS['accent']};
    border: 1px solid {COLORS['accent']};
    width: 18px;
    margin: -5px 0;
    border-radius: 9px;
}}

QLabel#TitleLabel {{
    color: {COLORS['accent']};
    font-size: 52px;
    font-weight: 900;
    margin-bottom: 0px;
    padding-bottom: 0px;
}}

QPushButton#QuitButton {{
    background-color: {COLORS['surface']};
    color: {COLORS['danger']};
    border: 2px solid {COLORS['danger']};
    font-size: 20px;
    font-weight: bold;
    border-radius: 8px;
    padding: 0px;
}}

QPushButton#QuitButton:hover {{
    background-color: {COLORS['danger']};
    color: {COLORS['background']};
}}

/* Intuitive Toggle Styling for QCheckBox */
QCheckBox#AdvancedAIToggle {{
    spacing: 8px;
    font-weight: bold;
    color: {COLORS['text_muted']};
}}

QCheckBox#AdvancedAIToggle:checked {{
    color: {COLORS['accent']};
}}

QCheckBox#AdvancedAIToggle::indicator {{
    width: 20px;
    height: 20px;
    border-radius: 4px;
    border: 2px solid {COLORS['border']};
    background-color: {COLORS['surface']};
}}

QCheckBox#AdvancedAIToggle::indicator:checked {{
    background-color: {COLORS['accent']};
    border-color: {COLORS['accent_hover']};
    image: url(none); /* Ensure no checkmark icon covers the color */
}}

QCheckBox#AdvancedAIToggle::indicator:hover {{
    border-color: {COLORS['accent']};
}}

QLabel#MenuHeader {{
    color: {COLORS['accent']};
    font-size: 24px;
    font-weight: bold;
    margin-bottom: 10px;
}}

QLabel#SettingsLabel {{
    color: {COLORS['text_muted']};
    font-size: 16px;
    font-weight: bold;
}}

QPushButton#StartButton {{
    background-color: {COLORS['surface']};
    color: {COLORS['text']};
    font-size: 18px;
    font-weight: bold;
    border: 2px solid {COLORS['accent']};
    border-radius: 8px;
    padding: 12px;
}}

QPushButton#StartButton:hover {{
    background-color: {COLORS['surface_alt']};
    color: {COLORS['text']};
    border-color: {COLORS['accent']};
}}

QPushButton#StartButton:pressed {{
    background-color: {COLORS['accent']};
    color: {COLORS['background']};
}}

QLabel#DashboardLabel {{
    font-weight: bold;
    font-size: 16px;
    color: {COLORS['accent']};
}}
"""
