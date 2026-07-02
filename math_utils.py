"""
math_utils.py — Vec2, Color, Transform, geometry helpers
"""
from __future__ import annotations
import math
from dataclasses import dataclass, field
from typing import Tuple, List


@dataclass(frozen=True)
class Vec2:
    x: float = 0.0
    y: float = 0.0

    def __add__(self, other): return Vec2(self.x + other.x, self.y + other.y)
    def __sub__(self, other): return Vec2(self.x - other.x, self.y - other.y)
    def __mul__(self, s: float): return Vec2(self.x * s, self.y * s)
    def __rmul__(self, s: float): return self.__mul__(s)
    def __neg__(self): return Vec2(-self.x, -self.y)

    def dot(self, other) -> float:   return self.x*other.x + self.y*other.y
    def length_sq(self) -> float:    return self.dot(self)
    def length(self) -> float:       return math.sqrt(self.length_sq())

    def rotate(self, angle_rad: float) -> Vec2:
        c, s = math.cos(angle_rad), math.sin(angle_rad)
        return Vec2(c*self.x - s*self.y, s*self.x + c*self.y)

    def __repr__(self): return f"Vec2({self.x:.3f}, {self.y:.3f})"


@dataclass(frozen=True)
class Color:
    r: float = 1.0
    g: float = 1.0
    b: float = 1.0
    a: float = 1.0

    def with_alpha(self, a: float): return Color(self.r, self.g, self.b, a)

    @staticmethod
    def from_hsv(h: float, s: float, v: float, a: float = 1.0) -> Color:
        i = int(h * 6)
        f = h * 6 - i
        p, q, t = v*(1-s), v*(1-f*s), v*(1-(1-f)*s)
        seg = i % 6
        if   seg == 0: r, g, b = v, t, p
        elif seg == 1: r, g, b = q, v, p
        elif seg == 2: r, g, b = p, v, t
        elif seg == 3: r, g, b = p, q, v
        elif seg == 4: r, g, b = t, p, v
        else:          r, g, b = v, p, q
        return Color(r, g, b, a)


@dataclass
class Transform:
    translation: Vec2  = field(default_factory=lambda: Vec2(0, 0))
    rotation:    float = 0.0
    scale:       float = 1.0

    def apply(self, point: Vec2, centroid: Vec2) -> Vec2:
        v = point - centroid
        v = v * self.scale
        v = v.rotate(self.rotation)
        return v + centroid + self.translation

    def translate_by(self, delta: Vec2):  self.translation = self.translation + delta
    def rotate_by(self, dr: float):       self.rotation += dr
    def scale_by(self, f: float):         self.scale = max(0.05, self.scale * f)
    def reset(self):
        self.translation = Vec2(0, 0); self.rotation = 0.0; self.scale = 1.0


def point_segment_dist_sq(p: Vec2, a: Vec2, b: Vec2) -> float:
    ab = b - a
    denom = ab.length_sq()
    if denom == 0:
        return (p - a).length_sq()
    t = max(0.0, min(1.0, (p - a).dot(ab) / denom))
    proj = a + ab * t
    return (p - proj).length_sq()


def centroid_of(points: List[Vec2]) -> Vec2:
    if not points: return Vec2(0, 0)
    return Vec2(sum(p.x for p in points) / len(points),
                sum(p.y for p in points) / len(points))


def regular_polygon_vertices(center: Vec2, radius_point: Vec2, sides: int) -> List[Vec2]:
    r     = (radius_point - center).length()
    start = math.atan2(radius_point.y - center.y, radius_point.x - center.x)
    step  = 2 * math.pi / sides
    return [Vec2(center.x + r*math.cos(start + i*step),
                 center.y + r*math.sin(start + i*step))
            for i in range(sides)]
