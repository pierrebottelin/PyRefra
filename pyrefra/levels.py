# -*- coding: utf-8 -*-
"""
Difficulty levels of the teaching, shown as background colours of menu items
(same code and colours as geoelec):

    GGC3 = Licence 3, GGC4 = Master 1, GGC5 = Master 2.

Qt style sheets cannot colour one ordinary menu item: level_item() replaces
it in its menu by a coloured item (QWidgetAction) that triggers the original
action. The original action stays in the window, so its shortcut still
works, and its enabled state is followed. To re-classify a feature, change
its level where level_item() is called (Pyrefra.py).
"""

from PyQt5 import QtWidgets

#          level: (students, background colour, hover / border colour)
LEVELS = {
    "GGC3": ("Licence 3", "#dcf2d4", "#a9d99a"),   # green
    "GGC4": ("Master 1", "#d9e7fa", "#9fc0ec"),    # blue
    "GGC5": ("Master 2", "#fbdcd2", "#eea58f"),    # orange-red
}


def label(level):
    return f"{level} ({LEVELS[level][0]})"


def level_item(menu, action, level, window=None):
    """
    Show `action` of `menu` in the colour of `level`, at the same place.

    Returns the new QWidgetAction (its button: .button).
    """
    _, bg, hi = LEVELS[level]
    item = QtWidgets.QWidgetAction(menu)
    text = action.text()
    shortcut = action.shortcut().toString()
    if shortcut:
        text += f"  ({shortcut})"
    button = QtWidgets.QPushButton(f"{text}   [{level}]")
    button.setFlat(True)
    tip = action.toolTip()
    button.setToolTip((tip + "\n" if tip and tip != action.text() else "")
                      + f"Level {label(level)}")
    button.setStyleSheet(
        f"QPushButton {{ background: {bg}; padding: 4px 10px 4px 22px;"
        " text-align: left; border: none; }"
        f"QPushButton:hover {{ background: {hi}; }}"
        "QPushButton:disabled { color: #888; }")

    def clicked():
        menu.close()
        action.trigger()

    button.clicked.connect(clicked)
    action.changed.connect(lambda: button.setEnabled(action.isEnabled()))
    button.setEnabled(action.isEnabled())
    item.setDefaultWidget(button)
    item.button = button
    menu.insertAction(action, item)
    menu.removeAction(action)
    # keep the shortcut alive once the action is no longer in a menu
    (window or menu.window()).addAction(action)
    return item
