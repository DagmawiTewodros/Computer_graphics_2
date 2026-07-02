"""
base.py — Shape classes (Line, Polyline, Polygon) and factory functions
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from enum import Enum, auto
from typing import List, Optional

from math_utils import (
    Vec2, Color, Transform,
    centroid_of, point_segment_dist_sq, regular_polygon_vertices,
)


class ShapeKind(Enum):
    LINE     = auto()
    POLYLINE = auto()
    POLYGON  = auto()


class Shape(ABC):
    HIT_THRESHOLD = 0.25

    def __init__(self, color: Color, line_width: float = 2.5):
        self.vertices:   List[Vec2] = []
        self.color:      Color      = color
        self.line_width: float      = line_width
        self.transform:  Transform  = Transform()

    @property
    @abstractmethod
    def kind(self) -> ShapeKind: ...

    @property
    def centroid(self) -> Vec2:
        return centroid_of(self.vertices)

    def transformed_vertices(self) -> List[Vec2]:
        c = self.centroid
        return [self.transform.apply(v, c) for v in self.vertices]

    @abstractmethod
    def _edge_pairs(self, tv: List[Vec2]): ...

    def hit_test(self, point: Vec2) -> bool:
        tv = self.transformed_vertices()
        if not tv: return False
        th2 = self.HIT_THRESHOLD ** 2
        for a, b in self._edge_pairs(tv):
            if point_segment_dist_sq(point, a, b) < th2:
                return True
        return False


class LineShape(Shape):
    @property
    def kind(self): return ShapeKind.LINE
    def _edge_pairs(self, tv):
        if len(tv) >= 2: yield tv[0], tv[1]


class PolylineShape(Shape):
    @property
    def kind(self): return ShapeKind.POLYLINE
    def _edge_pairs(self, tv):
        for i in range(len(tv) - 1): yield tv[i], tv[i+1]


class PolygonShape(Shape):
    def __init__(self, color: Color, sides: int, line_width: float = 2.5):
        super().__init__(color, line_width)
        self.sides = sides

    @property
    def kind(self): return ShapeKind.POLYGON
    def _edge_pairs(self, tv):
        n = len(tv)
        for i in range(n): yield tv[i], tv[(i+1) % n]


# ── Factories ──────────────────────────────────────────────
def make_line(v1: Vec2, v2: Vec2, color: Color) -> LineShape:
    sh = LineShape(color); sh.vertices = [v1, v2]; return sh

def make_polyline(vertices: List[Vec2], color: Color) -> PolylineShape:
    sh = PolylineShape(color); sh.vertices = list(vertices); return sh

def make_polygon(center: Vec2, edge: Vec2, sides: int, color: Color) -> PolygonShape:
    sh = PolygonShape(color, sides)
    sh.vertices = regular_polygon_vertices(center, edge, sides)
    return sh
