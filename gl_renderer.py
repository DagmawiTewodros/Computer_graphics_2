"""
gl_renderer.py — ALL OpenGL calls live here and only here
"""
from __future__ import annotations
import math
from typing import List, Sequence

from OpenGL.GL   import *
from OpenGL.GLU  import gluOrtho2D
from OpenGL.GLUT import glutBitmapCharacter, GLUT_BITMAP_8_BY_13

from math_utils import Vec2, Color
from base import Shape, ShapeKind

# ── Viewport helpers ───────────────────────────────────────
def set_canvas_viewport(toolbar_w, win_w, win_h,
                        wl, wr, wb, wt):
    glViewport(toolbar_w, 0, win_w - toolbar_w, win_h)
    glMatrixMode(GL_PROJECTION); glLoadIdentity()
    gluOrtho2D(wl, wr, wb, wt)
    glMatrixMode(GL_MODELVIEW);  glLoadIdentity()

def set_screen_viewport(win_w, win_h):
    glViewport(0, 0, win_w, win_h)
    glMatrixMode(GL_PROJECTION); glLoadIdentity()
    gluOrtho2D(0, win_w, 0, win_h)
    glMatrixMode(GL_MODELVIEW);  glLoadIdentity()

# ── Color helper ───────────────────────────────────────────
def _c(color: Color): glColor4f(color.r, color.g, color.b, color.a)

# ── Primitive emitters ─────────────────────────────────────
def draw_line_strip(pts: Sequence[Vec2]):
    glBegin(GL_LINE_STRIP)
    for p in pts: glVertex2f(p.x, p.y)
    glEnd()

def draw_line_loop(pts: Sequence[Vec2]):
    glBegin(GL_LINE_LOOP)
    for p in pts: glVertex2f(p.x, p.y)
    glEnd()

def draw_points(pts: Sequence[Vec2], size=6.0):
    glPointSize(size)
    glBegin(GL_POINTS)
    for p in pts: glVertex2f(p.x, p.y)
    glEnd()

def draw_filled_rect(x, y, w, h, color: Color):
    _c(color)
    glBegin(GL_QUADS)
    glVertex2i(x,   y);   glVertex2i(x+w, y)
    glVertex2i(x+w, y+h); glVertex2i(x,   y+h)
    glEnd()

def draw_border_rect(x, y, w, h, color: Color):
    _c(color)
    glBegin(GL_LINE_LOOP)
    glVertex2i(x,   y);   glVertex2i(x+w, y)
    glVertex2i(x+w, y+h); glVertex2i(x,   y+h)
    glEnd()

def draw_text(sx, sy, text: str, color: Color):
    _c(color)
    glRasterPos2i(sx, sy)
    for ch in text: glutBitmapCharacter(GLUT_BITMAP_8_BY_13, ord(ch))

# ── Grid ───────────────────────────────────────────────────
def draw_grid(wl, wr, wb, wt):
    glLineWidth(1.0)
    _c(Color(0.20, 0.20, 0.25, 1.0))
    glBegin(GL_LINES)
    for x in range(int(math.floor(wl)), int(math.ceil(wr)) + 1):
        glVertex2f(x, wb); glVertex2f(x, wt)
    for y in range(int(math.floor(wb)), int(math.ceil(wt)) + 1):
        glVertex2f(wl, y); glVertex2f(wr, y)
    glEnd()
    glLineWidth(1.5)
    _c(Color(0.38, 0.38, 0.50, 1.0))
    glBegin(GL_LINES)
    glVertex2f(wl, 0); glVertex2f(wr, 0)
    glVertex2f(0, wb); glVertex2f(0, wt)
    glEnd()
    glLineWidth(2.0)

# ── Shape rendering ────────────────────────────────────────
_HALO  = Color(1.0, 0.85, 0.0, 0.28)
_HNDL  = Color(1.0, 1.0,  0.0, 1.00)

def _emit(kind: ShapeKind, tv: List[Vec2]):
    if kind == ShapeKind.POLYGON: draw_line_loop(tv)
    else:                          draw_line_strip(tv)

def draw_shape(shape: Shape, selected=False):
    if not shape.vertices: return
    tv = shape.transformed_vertices()
    if selected:
        glLineWidth(shape.line_width + 6.0)
        _c(_HALO); _emit(shape.kind, tv)
    glLineWidth(shape.line_width)
    _c(shape.color); _emit(shape.kind, tv)
    if selected:
        _c(_HNDL); draw_points(tv, 7.0)
    glLineWidth(2.0)

def draw_preview(shape: Shape):
    if not shape.vertices: return
    glEnable(GL_LINE_STIPPLE); glLineStipple(2, 0xAAAA)
    tv = shape.transformed_vertices()
    glLineWidth(shape.line_width)
    _c(shape.color); _emit(shape.kind, tv)
    glDisable(GL_LINE_STIPPLE)
    glLineWidth(2.0)

def draw_crosshair(pos: Vec2, wl, wr, wb, wt):
    glLineWidth(1.0)
    _c(Color(1, 1, 1, 0.12))
    glBegin(GL_LINES)
    glVertex2f(pos.x, wb); glVertex2f(pos.x, wt)
    glVertex2f(wl, pos.y); glVertex2f(wr, pos.y)
    glEnd()
    glLineWidth(2.0)
