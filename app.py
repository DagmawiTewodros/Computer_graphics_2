"""
app.py — GLUT event loop; thin wiring between AppState and renderer
"""
from __future__ import annotations
import sys

from OpenGL.GL   import (
    glClearColor, glClear, glEnable, glBlendFunc, glHint,
    GL_COLOR_BUFFER_BIT, GL_BLEND, GL_LINE_SMOOTH,
    GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_LINE_SMOOTH_HINT, GL_NICEST,
)
from OpenGL.GLUT import (
    glutInit, glutInitDisplayMode, glutInitWindowSize, glutInitWindowPosition,
    glutCreateWindow, glutMainLoop,
    glutDisplayFunc, glutReshapeFunc, glutMouseFunc,
    glutPassiveMotionFunc, glutMotionFunc,
    glutKeyboardFunc, glutSpecialFunc,
    glutSwapBuffers, glutPostRedisplay, glutReshapeWindow,
    GLUT_DOUBLE, GLUT_RGB,
    GLUT_LEFT_BUTTON, GLUT_RIGHT_BUTTON, GLUT_DOWN,
    GLUT_KEY_LEFT, GLUT_KEY_RIGHT, GLUT_KEY_UP, GLUT_KEY_DOWN,
)

import gl_renderer as R
from app_state import AppState, WORLD_LEFT, WORLD_RIGHT, WORLD_BOT, WORLD_TOP
from toolbar import Toolbar

WIN_W, WIN_H = 920, 700


def run():
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(WIN_W, WIN_H)
    glutInitWindowPosition(120, 80)
    glutCreateWindow(b"Mini Paint  -  OpenGL Vector Drawing")

    glEnable(GL_LINE_SMOOTH)
    glHint(GL_LINE_SMOOTH_HINT, GL_NICEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    state = AppState(WIN_W, WIN_H)

    # ── Display ────────────────────────────────────────────
    def display():
        glClearColor(0.08, 0.08, 0.12, 1.0)
        glClear(GL_COLOR_BUFFER_BIT)

        R.set_canvas_viewport(Toolbar.WIDTH, state.win_w, state.win_h,
                              WORLD_LEFT, WORLD_RIGHT, WORLD_BOT, WORLD_TOP)
        R.draw_grid(WORLD_LEFT, WORLD_RIGHT, WORLD_BOT, WORLD_TOP)

        for i, shape in enumerate(state.shapes):
            R.draw_shape(shape, selected=(state._selected_idx == i))

        if state.active_tool.preview:
            R.draw_preview(state.active_tool.preview)

        if state.active_tool.name == "SELECT":
            R.draw_crosshair(state.mouse_world,
                             WORLD_LEFT, WORLD_RIGHT, WORLD_BOT, WORLD_TOP)

        R.set_screen_viewport(state.win_w, state.win_h)
        state.toolbar.draw(state)
        state.status_bar.draw(state)

        glutSwapBuffers()

    # ── Mouse ──────────────────────────────────────────────
    def mouse(button, btn_state, sx, sy):
        if btn_state != GLUT_DOWN:
            return

        tool_name = state.toolbar.hit_button(sx, sy)
        if tool_name:
            state.switch_tool(tool_name)
            glutPostRedisplay()
            return

        wp   = state.screen_to_world(sx, sy)
        tool = state.active_tool

        if button == GLUT_LEFT_BUTTON:
            if tool.name == "SELECT":
                state.try_select(wp)
            else:
                finished = tool.on_mouse_press(wp)
                if finished:
                    state.add_shape(finished)

        elif button == GLUT_RIGHT_BUTTON:
            finished = tool.on_right_press(wp)
            if finished:
                state.add_shape(finished)

        glutPostRedisplay()

    # ── Motion ─────────────────────────────────────────────
    def motion(sx, sy):
        state.mouse_world = state.screen_to_world(sx, sy)
        state.active_tool.on_mouse_move(state.mouse_world)
        glutPostRedisplay()

    # ── Keyboard ───────────────────────────────────────────
    TOOL_KEYS = {b'l':"LINE", b'L':"LINE",
                 b'p':"POLYLINE", b'P':"POLYLINE",
                 b'g':"POLYGON", b'G':"POLYGON",
                 b's':"SELECT",  b'S':"SELECT"}

    def keyboard(key, x, y):
        if key in TOOL_KEYS:
            state.switch_tool(TOOL_KEYS[key])
        elif key in (b'+', b'='):
            if state.active_tool.name == "POLYGON": state.inc_sides()
            else: state.scale_selected(state.SCALE_FACTOR)
        elif key == b'-':
            if state.active_tool.name == "POLYGON": state.dec_sides()
            else: state.scale_selected(1.0 / state.SCALE_FACTOR)
        elif key in (b'r', b'R'): state.rotate_selected(+1)
        elif key in (b'f', b'F'): state.rotate_selected(-1)
        elif key == b'\x1b':   # ESC
            if state.active_tool.preview: state.active_tool.cancel()
            else: state.deselect()
        elif key in (b'\x7f', b'\x08'):  # DEL / Backspace
            state.delete_selected()
        elif key in (b'c', b'C'):
            state.clear_shapes(); state.active_tool.cancel()
        elif key in (b'q', b'Q'):
            sys.exit(0)
        glutPostRedisplay()

    # ── Special keys (arrows) ──────────────────────────────
    step = AppState.TRANSLATE_STEP
    ARROWS = {GLUT_KEY_LEFT:  (-step, 0),
              GLUT_KEY_RIGHT: ( step, 0),
              GLUT_KEY_UP:    (0,  step),
              GLUT_KEY_DOWN:  (0, -step)}

    def special(key, x, y):
        if key in ARROWS:
            dx, dy = ARROWS[key]
            state.translate_selected(dx, dy)
            glutPostRedisplay()

    # ── Reshape ────────────────────────────────────────────
    def reshape(w, h):
        glutReshapeWindow(state.win_w, state.win_h)

    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutMouseFunc(mouse)
    glutPassiveMotionFunc(motion)
    glutMotionFunc(motion)
    glutKeyboardFunc(keyboard)
    glutSpecialFunc(special)

    print("""
╔══════════════════════════════════════════════╗
║    Mini Paint — Python / OpenGL              ║
╠══════════════════════════════════════════════╣
║  L = Line    P = Polyline    G = Polygon     ║
║  S = Select                                  ║
║  +/- = polygon sides  (G tool active)        ║
╠══════════════════════════════════════════════╣
║  With a shape selected:                      ║
║    Arrow keys  = Translate                   ║
║    R / F       = Rotate CCW / CW             ║
║    = / -       = Scale up / down             ║
║    DELETE      = Remove shape                ║
╠══════════════════════════════════════════════╣
║  ESC = Cancel / Deselect                     ║
║  C   = Clear canvas    Q = Quit              ║
╚══════════════════════════════════════════════╝
""")
    glutMainLoop()
