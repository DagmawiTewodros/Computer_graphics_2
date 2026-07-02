"""
tools.py — Drawing tool state machines (Line, Polyline, Polygon, Select)
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional, List

from math_utils import Vec2, Color, regular_polygon_vertices
from base import (
    Shape, LineShape, PolylineShape, PolygonShape,
    make_line, make_polyline, make_polygon,
)


class DrawingTool(ABC):
    def __init__(self, color_provider):
        self._color_provider = color_provider
        self.preview: Optional[Shape] = None

    @property
    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    def on_mouse_press(self, pos: Vec2) -> Optional[Shape]: ...

    @abstractmethod
    def on_mouse_move(self, pos: Vec2) -> None: ...

    def on_right_press(self, pos: Vec2) -> Optional[Shape]: return None

    def cancel(self):
        self.preview = None

    def _next_color(self) -> Color:
        return self._color_provider()


class LineTool(DrawingTool):
    def __init__(self, color_provider):
        super().__init__(color_provider)
        self._start: Optional[Vec2] = None

    @property
    def name(self): return "LINE"

    def on_mouse_press(self, pos: Vec2) -> Optional[Shape]:
        if self._start is None:
            self._start = pos
            self.preview = make_line(pos, pos, self._next_color())
            return None
        else:
            shape = make_line(self._start, pos, self.preview.color)
            self.cancel()
            return shape

    def on_mouse_move(self, pos: Vec2):
        if self.preview and self._start:
            self.preview.vertices = [self._start, pos]

    def cancel(self):
        super().cancel()
        self._start = None


class PolylineTool(DrawingTool):
    def __init__(self, color_provider):
        super().__init__(color_provider)
        self._anchors: List[Vec2] = []

    @property
    def name(self): return "POLYLINE"

    def on_mouse_press(self, pos: Vec2) -> Optional[Shape]:
        if not self._anchors:
            self._anchors = [pos]
            self.preview = PolylineShape(self._next_color())
            self.preview.vertices = [pos, pos]
        else:
            self._anchors.append(pos)
            self.preview.vertices = list(self._anchors) + [pos]
        return None

    def on_mouse_move(self, pos: Vec2):
        if self.preview and self._anchors:
            self.preview.vertices = list(self._anchors) + [pos]

    def on_right_press(self, pos: Vec2) -> Optional[Shape]:
        if len(self._anchors) >= 2:
            shape = make_polyline(self._anchors, self.preview.color)
            self.cancel()
            return shape
        self.cancel()
        return None

    def cancel(self):
        super().cancel()
        self._anchors = []


class PolygonTool(DrawingTool):
    def __init__(self, color_provider, sides_provider):
        super().__init__(color_provider)
        self._sides_provider = sides_provider
        self._center: Optional[Vec2] = None

    @property
    def name(self): return "POLYGON"

    def on_mouse_press(self, pos: Vec2) -> Optional[Shape]:
        if self._center is None:
            self._center = pos
            self.preview = PolygonShape(self._next_color(), self._sides_provider())
            self.preview.vertices = [pos]
            return None
        else:
            shape = make_polygon(self._center, pos,
                                 self._sides_provider(), self.preview.color)
            self.cancel()
            return shape

    def on_mouse_move(self, pos: Vec2):
        if self.preview and self._center:
            sides = self._sides_provider()
            self.preview.sides    = sides
            self.preview.vertices = regular_polygon_vertices(self._center, pos, sides)

    def cancel(self):
        super().cancel()
        self._center = None


class SelectTool(DrawingTool):
    @property
    def name(self): return "SELECT"
    def on_mouse_press(self, pos): return None
    def on_mouse_move(self, pos):  pass
