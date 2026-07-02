"""
toolbar.py — Toolbar and StatusBar (delegates all drawing to gl_renderer)
"""
from __future__ import annotations
import math
from dataclasses import dataclass
from typing import List, Optional, TYPE_CHECKING

from math_utils import Color
import gl_renderer as R

if TYPE_CHECKING:
    from app_state import AppState


class UIColors:
    PANEL_BG     = Color(0.12, 0.12, 0.17, 1.0)
    PANEL_BORDER = Color(0.32, 0.32, 0.44, 1.0)
    BTN_NORMAL   = Color(0.19, 0.19, 0.27, 1.0)
    BTN_ACTIVE   = Color(0.22, 0.42, 0.82, 1.0)
    BTN_BORDER_N = Color(0.35, 0.35, 0.45, 1.0)
    BTN_BORDER_A = Color(0.55, 0.75, 1.00, 1.0)
    TEXT_WHITE   = Color(1.0,  1.0,  1.0,  1.0)
    TEXT_HINT    = Color(0.65, 0.75, 0.55, 1.0)
    TEXT_LABEL   = Color(0.72, 0.72, 1.00, 1.0)
    TEXT_DIM     = Color(0.55, 0.55, 0.65, 1.0)
    STATUS_BG    = Color(0.10, 0.10, 0.14, 0.90)
    STATUS_TEXT  = Color(0.72, 0.85, 1.00, 1.0)


@dataclass
class ToolButton:
    label:     str
    shortcut:  str
    tool_name: str
    y_bottom:  int
    height:    int = 40
    margin:    int = 5


class Toolbar:
    WIDTH = 72

    _DEFS = [
        ("LINE",    "L", "LINE"),
        ("POLYLN",  "P", "POLYLINE"),
        ("POLYGON", "G", "POLYGON"),
        ("SELECT",  "S", "SELECT"),
    ]

    def __init__(self, win_h: int):
        self.win_h = win_h
        self.buttons: List[ToolButton] = []
        top = win_h - 45
        for label, key, name in self._DEFS:
            h = 40
            self.buttons.append(ToolButton(label, key, name, top - h))
            top -= h + 6

    def hit_button(self, sx: int, sy: int) -> Optional[str]:
        """sy is GLUT top-down. Returns tool name or None."""
        if sx >= self.WIDTH:
            return None
        for btn in self.buttons:
            glut_top = self.win_h - (btn.y_bottom + btn.height)
            glut_bot = self.win_h - btn.y_bottom
            if glut_top <= sy <= glut_bot:
                return btn.tool_name
        return None

    def draw(self, state: "AppState"):
        R.set_screen_viewport(state.win_w, state.win_h)
        R.draw_filled_rect(0, 0, self.WIDTH, self.win_h, UIColors.PANEL_BG)
        R.draw_border_rect(self.WIDTH-1, 0, 1, self.win_h, UIColors.PANEL_BORDER)
        R.draw_text(8, self.win_h - 22, "PAINT", UIColors.TEXT_LABEL)

        active = state.active_tool.name
        for btn in self.buttons:
            is_active = btn.tool_name == active
            R.draw_filled_rect(btn.margin, btn.y_bottom,
                               self.WIDTH - btn.margin*2, btn.height,
                               UIColors.BTN_ACTIVE if is_active else UIColors.BTN_NORMAL)
            R.draw_border_rect(btn.margin, btn.y_bottom,
                               self.WIDTH - btn.margin*2, btn.height,
                               UIColors.BTN_BORDER_A if is_active else UIColors.BTN_BORDER_N)
            R.draw_text(btn.margin+5, btn.y_bottom + btn.height - 15,
                        btn.label, UIColors.TEXT_WHITE)
            R.draw_text(btn.margin+5, btn.y_bottom + 4,
                        btn.shortcut, UIColors.TEXT_HINT)

        if active == "POLYGON":
            R.draw_text(5, self.buttons[-1].y_bottom - 22,
                        f"n={state.polygon_sides}", UIColors.TEXT_LABEL)
            R.draw_text(5, self.buttons[-1].y_bottom - 36,
                        "+/- sides", UIColors.TEXT_DIM)

        for i, s in enumerate(["Q:quit", "C:clear", "DEL:del", "ESC:cancel"]):
            R.draw_text(4, 14 + i*14, s, UIColors.TEXT_DIM)


class StatusBar:
    HEIGHT = 20

    def draw(self, state: "AppState"):
        R.set_screen_viewport(state.win_w, state.win_h)
        x0 = Toolbar.WIDTH
        R.draw_filled_rect(x0, 0, state.win_w - x0, self.HEIGHT, UIColors.STATUS_BG)

        mp  = state.mouse_world
        sel = state.selected_shape
        parts = [
            f" Tool:{state.active_tool.name}",
            f"  World({mp.x:.2f}, {mp.y:.2f})",
            f"  Shapes:{len(state.shapes)}",
        ]
        if sel:
            tf  = sel.transform
            deg = tf.rotation * 180 / math.pi
            parts += [f"  | T({tf.translation.x:.2f},{tf.translation.y:.2f})",
                      f" R:{deg:.1f}deg  S:{tf.scale:.2f}",
                      "   [Arrows=move  R/F=rot  =/- =scale  DEL=remove]"]

        R.draw_text(x0 + 4, 4, "".join(parts), UIColors.STATUS_TEXT)
