"""
app_state.py — Single source of truth for all mutable application state
"""
from __future__ import annotations
import math
from typing import List, Optional

from math_utils import Vec2, Color, Transform
from base import Shape
from tools import DrawingTool, LineTool, PolylineTool, PolygonTool, SelectTool
from toolbar import Toolbar, StatusBar

WORLD_LEFT  = -10.0
WORLD_RIGHT =  10.0
WORLD_BOT   =  -7.78
WORLD_TOP   =   7.78


class AppState:
    TRANSLATE_STEP = 0.20
    ROTATE_STEP    = 5.0    # degrees
    SCALE_FACTOR   = 1.05
    SIDES_MIN, SIDES_MAX = 3, 12

    def __init__(self, win_w: int, win_h: int):
        self.win_w = win_w
        self.win_h = win_h

        self._hue: float = 0.0
        self.shapes: List[Shape] = []
        self._selected_idx: Optional[int] = None
        self.polygon_sides: int = 6
        self.mouse_world: Vec2 = Vec2(0, 0)

        self._tools = {
            "LINE":     LineTool(self._next_color),
            "POLYLINE": PolylineTool(self._next_color),
            "POLYGON":  PolygonTool(self._next_color, lambda: self.polygon_sides),
            "SELECT":   SelectTool(self._next_color),
        }
        self._active_tool_name = "LINE"

        self.toolbar    = Toolbar(win_h)
        self.status_bar = StatusBar()

    # ── Tools ──────────────────────────────────────────────
    @property
    def active_tool(self) -> DrawingTool:
        return self._tools[self._active_tool_name]

    def switch_tool(self, name: str):
        if name not in self._tools: return
        self.active_tool.cancel()
        self._active_tool_name = name
        self._selected_idx = None

    # ── Selection ──────────────────────────────────────────
    @property
    def selected_shape(self) -> Optional[Shape]:
        if self._selected_idx is None: return None
        if 0 <= self._selected_idx < len(self.shapes):
            return self.shapes[self._selected_idx]
        self._selected_idx = None
        return None

    def try_select(self, pos: Vec2):
        self._selected_idx = None
        for i in range(len(self.shapes) - 1, -1, -1):
            if self.shapes[i].hit_test(pos):
                self._selected_idx = i
                return

    def deselect(self):       self._selected_idx = None
    def delete_selected(self):
        if self._selected_idx is not None and self._selected_idx < len(self.shapes):
            self.shapes.pop(self._selected_idx)
            self._selected_idx = None

    # ── Shape list ─────────────────────────────────────────
    def add_shape(self, shape: Shape): self.shapes.append(shape)
    def clear_shapes(self):
        self.shapes.clear(); self._selected_idx = None

    # ── Coordinate mapping ─────────────────────────────────
    def screen_to_world(self, sx: int, sy: int) -> Vec2:
        draw_w = self.win_w - Toolbar.WIDTH
        wx = WORLD_LEFT + (sx - Toolbar.WIDTH) / draw_w * (WORLD_RIGHT - WORLD_LEFT)
        wy = WORLD_BOT  + (self.win_h - 1 - sy) / self.win_h * (WORLD_TOP - WORLD_BOT)
        return Vec2(wx, wy)

    # ── Color cycling ──────────────────────────────────────
    def _next_color(self) -> Color:
        c = Color.from_hsv(self._hue, 0.75, 0.95)
        self._hue = (self._hue + 0.13) % 1.0
        return c

    # ── Polygon sides ──────────────────────────────────────
    def inc_sides(self): self.polygon_sides = min(self.SIDES_MAX, self.polygon_sides + 1)
    def dec_sides(self): self.polygon_sides = max(self.SIDES_MIN, self.polygon_sides - 1)

    # ── Transform actions ──────────────────────────────────
    def translate_selected(self, dx: float, dy: float):
        sh = self.selected_shape
        if sh: sh.transform.translate_by(Vec2(dx, dy))

    def rotate_selected(self, direction: int):
        sh = self.selected_shape
        if sh: sh.transform.rotate_by(direction * self.ROTATE_STEP * math.pi / 180)

    def scale_selected(self, factor: float):
        sh = self.selected_shape
        if sh: sh.transform.scale_by(factor)
