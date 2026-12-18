class Theme:
    PRIMARY = "#10A37F"
    PRIMARY_LIGHT = "#0F2E28"
    PRIMARY_DARK = "#37D3A8"
    ACCENT = "#8B7BF0"

    # خلفيات شبه شفافة عشان صورة الخلفية تبان من وراها
    BG_MAIN = "rgba(10, 17, 28, 0.86)"
    BG_CANVAS = "rgba(9, 15, 25, 0.78)"
    BG_SIDEBAR = "rgba(8, 13, 22, 0.94)"
    BG_SIDEBAR_HOVER = "rgba(31, 41, 55, 0.85)"
    BG_USER_MSG = "rgba(16, 163, 127, 0.22)"
    BG_AI_MSG = "rgba(255, 255, 255, 0.07)"
    BG_INPUT = "rgba(13, 21, 34, 0.92)"
    BG_HOVER = "rgba(255, 255, 255, 0.08)"
    BG_CODE = "rgba(8, 13, 24, 0.95)"

    TEXT_PRIMARY = "#E9F0F9"
    TEXT_SECONDARY = "#9FB2CB"
    TEXT_LIGHT = "#7E90A8"
    TEXT_ON_DARK = "#F8FAFC"
    TEXT_MUTED_ON_DARK = "#CBD5E1"

    BORDER = "rgba(255, 255, 255, 0.12)"
    BORDER_DARK = "rgba(255, 255, 255, 0.18)"
    BORDER_FOCUS = "#10A37F"

    SUCCESS = "#34D399"
    ERROR = "#F87171"
    WARNING = "#FBBF24"

    SIDEBAR_WIDTH = 292
    INPUT_MAX_HEIGHT = 180

    @staticmethod
    def get_stylesheet():
        return """
        QMainWindow {
            background-color: #060C16;
            color: #E9F0F9;
        }
        QWidget {
            font-family: "Segoe UI";
            font-size: 13px;
        }
        QToolTip {
            background-color: #111827;
            color: #F8FAFC;
            border: 1px solid #263244;
            padding: 6px 8px;
            border-radius: 6px;
        }
        QScrollBar:vertical {
            background: transparent;
            width: 8px;
            margin: 4px 2px 4px 2px;
        }
        QScrollBar::handle:vertical {
            background: rgba(255, 255, 255, 0.22);
            border-radius: 4px;
            min-height: 32px;
        }
        QScrollBar::handle:vertical:hover {
            background: rgba(255, 255, 255, 0.36);
        }
        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {
            height: 0px;
        }
        QScrollBar:horizontal {
            height: 0px;
        }
        """
