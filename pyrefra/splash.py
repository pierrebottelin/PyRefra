# -*- coding: utf-8 -*-
"""
Start screen of PyRefra: authors, affiliations, logos and the references to
cite. Imports PyQt5 only, so that it can be shown before the slow imports
(obspy, matplotlib, pyGIMLi).

Usage (see pyrefra_script.py):
    app = QtWidgets.QApplication(sys.argv)
    splash = show_splash(app)
    ... slow imports ...
    close_splash(splash)          # before the file dialog opens

The logos in resources/ are the property of their owners (see
resources/NOTICE.md).
"""
import importlib.util
import time
from pathlib import Path

from PyQt5 import QtCore, QtGui, QtWidgets

from .version import APP_NAME

RESOURCES = Path(__file__).resolve().parent / "resources"

AUTHORS = [
    ("Hermann Zeyen", "author", ["Université Paris-Saclay"],
     [("logo_saclay.png", 46)]),
    ("Pierre Bottelin", "contributions",
     ["Polytech Grenoble, Grenoble-INP, UGA",
      "ISTerre - Institut des Sciences de la Terre"],
     [("logo_ginp.png", 46), ("logo_isterre.png", 62)]),
]
PYREFRA_CITATION = ("Zeyen, H. and Léger, E. (2024). PyRefra - Refraction "
                    "seismic data treatment and inversion. Computers & "
                    "Geosciences, 185, 105556. doi:10.1016/j.cageo.2024.105556")
PYGIMLI_CITATION = ("Rücker, C., Günther, T., Wagner, F.M. (2017). pyGIMLi: "
                    "An open-source library for modelling and inversion in "
                    "geophysics. Computers & Geosciences, 109, 106-123. "
                    "doi:10.1016/j.cageo.2017.07.011")

FONT = "DejaVu Sans Mono"
INK, MUTED, ACCENT, LINE = "#1f2933", "#52606d", "#2b5c8a", "#c3ccd5"
WIDTH, HEIGHT = 800, 540
# The start screen stays at least this long, so that it can be read
MIN_SECONDS = 3.0


def load_fonts():
    """DejaVu Sans Mono from matplotlib's data folder, without importing
    matplotlib (slow)."""
    spec = importlib.util.find_spec("matplotlib")
    if spec is None or not spec.submodule_search_locations:
        return
    folder = Path(list(spec.submodule_search_locations)[0]) / "mpl-data" \
        / "fonts" / "ttf"
    for f in folder.glob("DejaVuSansMono*.ttf"):
        QtGui.QFontDatabase.addApplicationFont(str(f))


def _font(size, bold=False):
    """
    Font of size points at 96 dpi, given in pixels: the start screen is drawn
    in logical pixels, so the text must not grow with the Windows display
    scaling (125%, 150%...), or it overlaps.
    """
    f = QtGui.QFont(FONT)
    f.setPixelSize(int(round(size*96./72.)))
    f.setBold(bold)
    return f


def _logo(name, height, dpr):
    """Image of resources/ scaled to height logical pixels."""
    pm = QtGui.QPixmap(str(RESOURCES / name))
    if pm.isNull():
        return pm
    pm = pm.scaledToHeight(int(round(height*dpr)),
                           QtCore.Qt.SmoothTransformation)
    pm.setDevicePixelRatio(dpr)
    return pm


APP_SHORT = "SR"            # seismic refraction
APP_ID = f"geoseisrefra.{APP_NAME.lower()}"
# Optional images of a derived program (resources/<name>_icon.png,
# <name>_logo.png); without them, the drawn "SR" icon and the PyRefra logo
APP_ICON_FILE = RESOURCES / f"{APP_NAME.lower()}_icon.png"


def icon_pixmap(size=256):
    """
    Application icon (window, task bar, start screen): rounded square in the
    accent colour, travel time picks of a shot in the middle of a spread
    (a 'V' of coloured dots, as on a travel time plot) and the short name.
    Same style as the icons of the geoelec applications (ERT, VES).
    A derived program with its own icon image (APP_ICON_FILE) uses it.
    """
    if APP_ICON_FILE.exists():
        pm = QtGui.QPixmap(str(APP_ICON_FILE))
        if not pm.isNull():
            return pm.scaled(size, size, QtCore.Qt.KeepAspectRatio,
                             QtCore.Qt.SmoothTransformation)
    s = size/256.
    img = QtGui.QImage(size, size, QtGui.QImage.Format_ARGB32)
    img.fill(QtCore.Qt.transparent)
    p = QtGui.QPainter(img)
    p.setRenderHint(QtGui.QPainter.Antialiasing)
    p.setPen(QtCore.Qt.NoPen)
    p.setBrush(QtGui.QColor(ACCENT))
    p.drawRoundedRect(QtCore.QRectF(8*s, 8*s, 240*s, 240*s), 44*s, 44*s)
# Picks: time increases upwards from the shot (bottom centre) to both
# sides, with a break in slope (refraction) on each side
    colours = ["#3288bd", "#99d594", "#fee08b", "#fc8d59", "#d53e4f"]
    x0, y0 = 128., 132.
    for k in range(1, 6):
        dx = 19.*k
        dy = 20.*k if k <= 2 else 40.+10.*(k-2)
        for side in (-1, 1):
            p.setBrush(QtGui.QColor(colours[k-1]))
            p.drawEllipse(QtCore.QPointF((x0+side*dx)*s, (y0-dy)*s),
                          10*s, 10*s)
# The shot: white star-like triangle at the bottom of the 'V'
    p.setBrush(QtGui.QColor("white"))
    p.drawPolygon(QtGui.QPolygonF([QtCore.QPointF((x0-11)*s, (y0+8)*s),
                                   QtCore.QPointF((x0+11)*s, (y0+8)*s),
                                   QtCore.QPointF(x0*s, (y0-10)*s)]))
    font = QtGui.QFont(FONT)
    font.setPixelSize(int(round(62*s)))
    font.setBold(True)
    p.setFont(font)
    p.setPen(QtGui.QColor("white"))
    p.drawText(QtCore.QRectF(0, 150*s, size, 90*s), QtCore.Qt.AlignCenter,
               APP_SHORT)
    p.end()
    return QtGui.QPixmap.fromImage(img)


def app_icon():
    """QIcon of the application, in several sizes."""
    icon = QtGui.QIcon()
    for size in (16, 24, 32, 48, 64, 128, 256):
        icon.addPixmap(icon_pixmap(size))
    return icon


def set_windows_app_id():
    """
    On Windows, give the process its own application id, so that the task
    bar shows the PyRefra icon instead of the Python icon. Call before the
    QApplication is created.
    """
    import sys
    if sys.platform != "win32":
        return
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
    except (AttributeError, OSError):
        pass


def _version():
    try:
        from .version import __version__
        return __version__
    except ImportError:
        return ""


def render_splash(dpr=1.0):
    """The start screen as a pixmap (WIDTH x HEIGHT logical pixels)."""
    W, H = WIDTH, HEIGHT
    left = QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter
    right = QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter
    pm = QtGui.QPixmap(int(W*dpr), int(H*dpr))
    pm.setDevicePixelRatio(dpr)
    pm.fill(QtGui.QColor("white"))
    p = QtGui.QPainter(pm)
    p.setRenderHint(QtGui.QPainter.Antialiasing)
    p.setRenderHint(QtGui.QPainter.SmoothPixmapTransform)
    p.fillRect(QtCore.QRectF(0, 0, W, 6), QtGui.QColor(ACCENT))
    p.setPen(QtGui.QPen(QtGui.QColor(LINE), 1))
    p.drawRect(QtCore.QRectF(0.5, 0.5, W-1, H-1))

# Title block: application icon top left, PyRefra logo top right
    icon = icon_pixmap(int(round(64*dpr)))
    icon.setDevicePixelRatio(dpr)
    p.drawPixmap(QtCore.QPointF(32, 30), icon)
    app_logo = _logo("pyrefra_logo.png", 56, dpr)
    if not app_logo.isNull():
        xl = W-32-app_logo.width()/dpr
        p.drawPixmap(QtCore.QPointF(xl, 30 if APP_NAME == "PyRefra" else 22),
                     app_logo)
        if APP_NAME != "PyRefra":
# A derived program: the PyRefra logo is the credit to the original program
            p.setFont(_font(8))
            p.setPen(QtGui.QColor(MUTED))
            p.drawText(QtCore.QRectF(xl-60, 80, app_logo.width()/dpr+92, 16),
                       QtCore.Qt.AlignCenter, "based on PyRefra")
    tx = 32+64+22
    p.setPen(QtGui.QColor(INK))
    p.setFont(_font(26, True))
    p.drawText(QtCore.QRectF(tx, 26, W-tx-20, 40), left, APP_NAME)
    p.setFont(_font(10))
    p.setPen(QtGui.QColor(MUTED))
    p.drawText(QtCore.QRectF(tx, 64, W-tx-20, 20), left,
               "Refraction seismic data treatment and tomography")
    p.drawText(QtCore.QRectF(tx, 84, W-tx-20, 20), left,
               f"version {_version()}")

# Authors, affiliations and institution logos, in two columns
    y = 122
    for x, (name, role, affiliation, logos) in zip((32, 420), AUTHORS):
        p.setPen(QtGui.QColor(INK))
        p.setFont(_font(14, True))
        p.drawText(QtCore.QRectF(x, y, 360, 26), left, name)
        p.setFont(_font(9))
        p.setPen(QtGui.QColor(ACCENT))
        p.drawText(QtCore.QRectF(x, y+24, 360, 18), left, role)
        p.setFont(_font(10))
        p.setPen(QtGui.QColor(MUTED))
        for k, line in enumerate(affiliation):
            p.drawText(QtCore.QRectF(x, y+44+19*k, 380, 19), left, line)
        lx = x
        for f, h in logos:
            lg = _logo(f, h, dpr)
            p.drawPixmap(QtCore.QPointF(lx, y+96+(62-h)/2), lg)
            lx += lg.width()/dpr+22

# References to cite: PyRefra, and pyGIMLi for the tomography
    y = 302
    p.fillRect(QtCore.QRectF(20, y, W-40, 172), QtGui.QColor("#f3f5f7"))
    gim = _logo("logo_pygimli.png", 74, dpr)
    p.drawPixmap(QtCore.QPointF(36, y+88), gim)
    x_gim = 36+gim.width()/dpr+20
    for k, (head, text) in enumerate([
            (f"When using {APP_NAME}, please cite:", PYREFRA_CITATION),
            ("Tomography: pyGIMLi (www.pygimli.org). Please cite:",
             PYGIMLI_CITATION)]):
        x0 = x_gim if k else 36
        yy = y+8+82*k
        p.setPen(QtGui.QColor(INK))
        p.setFont(_font(11, True))
        p.drawText(QtCore.QRectF(x0, yy, W-x0-30, 22), left, head)
        p.setFont(_font(8))
        p.setPen(QtGui.QColor(MUTED))
        p.drawText(QtCore.QRectF(x0, yy+24, W-x0-30, 52),
                   QtCore.Qt.TextWordWrap, text)

# Footer
    p.setFont(_font(8))
    p.setPen(QtGui.QColor(MUTED))
    p.drawText(QtCore.QRectF(24, H-48, W-48, 18), left,
               "Free software (GNU GPL v3), WITHOUT ANY WARRANTY.")
    p.drawText(QtCore.QRectF(24, H-30, W-48, 18), left,
               "Logos: property of their owners.")
    p.setPen(QtGui.QColor(ACCENT))
    p.drawText(QtCore.QRectF(24, H-30, W-48, 18), right, "loading...")
    p.end()
    return pm


def show_splash(app):
    """Show the start screen now. Returns a handle for close_splash()."""
    load_fonts()
    app.setWindowIcon(app_icon())
    screen = app.primaryScreen()
    dpr = screen.devicePixelRatio() if screen is not None else 1.0
    splash = QtWidgets.QSplashScreen(render_splash(dpr),
                                     QtCore.Qt.WindowStaysOnTopHint)
    splash.show()
    for _ in range(3):
        app.processEvents()
    return splash, time.monotonic()


def close_splash(handle):
    """
    Close the start screen, but not before MIN_SECONDS. Called before the
    file dialog opens, so that the start screen never hides it. A click on
    the start screen closes it at once.
    """
    splash, t0 = handle
    while splash.isVisible() and time.monotonic()-t0 < MIN_SECONDS:
        QtWidgets.QApplication.processEvents()
        time.sleep(0.02)
    splash.close()
    QtWidgets.QApplication.processEvents()


# Logos at the bottom right of every PyRefra window (as in geoelec-ert and
# geoelec-ves): institutions of the authors
CORNER_LOGOS = (("logo_saclay.png", "Université Paris-Saclay"),
                ("logo_ginp.png", "Grenoble INP - UGA (Polytech Grenoble)"),
                ("logo_isterre.png",
                 "ISTerre - Institut des Sciences de la Terre"))
CORNER_HEIGHT = 22
# Top-level widgets that are dialogs, not windows (no logos)
NO_LOGO_CLASSES = ("Dialog", "QProgressBar", "QSplashScreen")


def show_about(parent=None):
    """Start screen (authors, logos, references) until clicked."""
    screen = QtWidgets.QApplication.primaryScreen()
    dpr = screen.devicePixelRatio() if screen is not None else 1.0
    splash = QtWidgets.QSplashScreen(render_splash(dpr),
                                     QtCore.Qt.WindowStaysOnTopHint)
    splash.show()
    return splash


def logo_bar(height=CORNER_HEIGHT, dpr=1.0):
    """Row of the institution logos; a click shows the start screen."""
    w = QtWidgets.QWidget()
    w.setObjectName("pyrefra_logo_bar")
    lay = QtWidgets.QHBoxLayout(w)
    lay.setContentsMargins(4, 0, 6, 0)
    lay.setSpacing(8)
    for name, tip in CORNER_LOGOS:
        pm = _logo(name, height, dpr)
        if pm.isNull():
            continue
        b = QtWidgets.QToolButton()
        b.setAutoRaise(True)
        b.setIcon(QtGui.QIcon(pm))
        b.setIconSize(QtCore.QSize(int(round(pm.width()/dpr)), height))
        b.setToolTip(tip + f"  (click: about {APP_NAME})")
        b.setStyleSheet("QToolButton { border: none; padding: 0; }")
        b.setCursor(QtCore.Qt.PointingHandCursor)
        # keep a reference: a splash screen without one is closed at once
        b.clicked.connect(lambda _=False, w=w: setattr(w, "about",
                                                       show_about()))
        lay.addWidget(b)
    return w


def add_logos(window):
    """
    Logos at the bottom right of a window: in the status bar of a
    QMainWindow, else in a row added below the content of the window.
    Returns False if the window cannot take them (no layout).
    """
    if window.findChild(QtWidgets.QWidget, "pyrefra_logo_bar") is not None:
        return True
    dpr = window.devicePixelRatioF()
    if isinstance(window, QtWidgets.QMainWindow):
        window.statusBar().addPermanentWidget(logo_bar(dpr=dpr))
        return True
    # Qt's layout(): some windows hide it with an attribute "layout"
    lay = QtWidgets.QWidget.layout(window)
    if lay is None:
        return False
    bar = logo_bar(dpr=dpr)
    if isinstance(lay, QtWidgets.QVBoxLayout):
        lay.addWidget(bar, 0, QtCore.Qt.AlignRight)
    elif isinstance(lay, QtWidgets.QGridLayout):
        lay.addWidget(bar, lay.rowCount(), 0, 1, max(lay.columnCount(), 1),
                      QtCore.Qt.AlignRight)
    else:
        # other layout (e.g. horizontal): the content moves into a widget,
        # with the logos below it
        content = QtWidgets.QWidget()
        content.setLayout(lay)          # takes the layout and its widgets
        outer = QtWidgets.QVBoxLayout(window)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        outer.addWidget(content, 1)
        outer.addWidget(bar, 0, QtCore.Qt.AlignRight)
    return True


class _LogoInstaller(QtCore.QObject):
    """Adds the logos to every window when it is shown for the first time."""

    def eventFilter(self, obj, event):
        if event.type() == QtCore.QEvent.Show and \
                isinstance(obj, QtWidgets.QWidget) and obj.isWindow() and \
                not obj.property("pyrefra_logos_done"):
            obj.setProperty("pyrefra_logos_done", True)
            if obj.windowType() in (QtCore.Qt.Window, QtCore.Qt.Widget) and \
                    not isinstance(obj, (QtWidgets.QDialog,
                                         QtWidgets.QMenu)) and \
                    type(obj).__name__ not in NO_LOGO_CLASSES:
                try:
                    add_logos(obj)
                except Exception as err:   # never break a window for logos
                    print(f"logos not added to {type(obj).__name__}: {err}")
        return False


def install_logo_corners(app=None):
    """Install (once) the logos at the bottom right of all windows."""
    app = app or QtWidgets.QApplication.instance()
    if app is None or getattr(app, "_pyrefra_logos", None) is not None:
        return
    app._pyrefra_logos = _LogoInstaller(app)
    app.installEventFilter(app._pyrefra_logos)
