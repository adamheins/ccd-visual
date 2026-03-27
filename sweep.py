"""Sweep out the area of a moving line in 2D."""

import numpy as np
from scipy.spatial import ConvexHull
import drawsvg as draw


LENGTH = 200
STEPS = 100
DT = 1.0 / STEPS

COLOR_START = np.array([47, 103, 177])
COLOR_END = np.array([191, 44, 35])


def rot(a):
    """2D rotation matrix"""
    c = np.cos(a)
    s = np.sin(a)
    return np.array([[c, -s], [s, c]])


def interp_svg_color(color1, color2, t):
    r, g, b = (1 - t) * color1 + t * color2
    return f"rgb({r}, {g}, {b})"


def generate_swept_area(start, linvel, angvel, add_approx=False):
    start = np.array(start)
    linvel = np.array(linvel)

    polys = []

    # integrate to generate the swept volume
    for i in range(STEPS):
        t = DT * i

        p1 = start + t * linvel
        a1 = t * angvel
        e1 = p1 + rot(a1) @ [0, LENGTH]

        p2 = start + (t + DT) * linvel
        a2 = (t + DT) * angvel
        e2 = p2 + rot(a2) @ [0, LENGTH]

        points = np.array([p1, e1, p2, e2])

        hull = ConvexHull(points)
        vertices = points[hull.vertices]
        color = interp_svg_color(COLOR_START, COLOR_END, t)
        poly = draw.Lines(
            *vertices.flatten().tolist(),
            stroke=color,
            fill=color,
            close=True,
            fill_opacity=1,
            stroke_opacity=1,
        )
        polys.append(poly)

    # plot the quadrilateral approximation
    if add_approx:
        p1 = start
        e1 = start + [0, LENGTH]

        p2 = start + linvel
        e2 = p2 + rot(angvel) @ [0, LENGTH]

        points = np.array([p1, e1, p2, e2])
        hull = ConvexHull(points)
        vertices = points[hull.vertices]
        color = "black"
        poly = draw.Lines(
            *vertices.flatten().tolist(),
            stroke=color,
            fill="transparent",
            stroke_width=3,
            close=True,
        )
        polys.append(poly)

    return polys


ele1 = generate_swept_area(
    start=[100, 75], linvel=[100, -50], angvel=-1, add_approx=False
)
ele2 = generate_swept_area(
    start=[525, 75], linvel=[100, -50], angvel=1, add_approx=False
)

# TODO maybe could do this with keyframes by frame index

d = draw.Drawing(700, 300)
d.extend(ele1)
d.extend(ele2)
d.save_svg("sweep.svg")
