"""خلفية التطبيق: صورة الشعار مكبّرة تغطي النافذة، وفوقها طبقة غامقة عشان النص يفضل مقروء."""
import os

from PyQt5.QtCore import QRect, Qt
from PyQt5.QtGui import QColor, QPainter, QPixmap
from PyQt5.QtWidgets import QWidget

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "branding")
BACKGROUND_IMAGE = os.path.join(ASSETS, "peacock-codex-background.jpg")

# درجة التعتيم فوق الصورة. أعلى = أغمق = نص أوضح.
OVERLAY_ALPHA = 158


class BackgroundWidget(QWidget):
    """حاوية بترسم صورة الخلفية مقصوصة على مقاس النافذة، من غير تشويه."""

    def __init__(self, parent=None, image_path=BACKGROUND_IMAGE, overlay_alpha=OVERLAY_ALPHA):
        super().__init__(parent)
        self._pixmap = QPixmap(image_path) if os.path.isfile(image_path) else QPixmap()
        self._overlay = QColor(6, 12, 22, overlay_alpha)
        self.setAutoFillBackground(False)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
        rect = self.rect()
        if not self._pixmap.isNull():
            scaled = self._pixmap.scaled(rect.size(), Qt.KeepAspectRatioByExpanding,
                                         Qt.SmoothTransformation)
            source = QRect((scaled.width() - rect.width()) // 2,
                           (scaled.height() - rect.height()) // 2,
                           rect.width(), rect.height())
            painter.drawPixmap(rect, scaled, source)
        else:
            painter.fillRect(rect, QColor(8, 14, 24))
        painter.fillRect(rect, self._overlay)
        painter.end()
