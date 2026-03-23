"""Sweep out the area of a moving line in 2D."""

import numpy as np
from scipy.spatial import ConvexHull
import svg


LENGTH = 200
STEPS = 100
DT = 1.0 / STEPS


def rot(a):
    """2D rotation matrix"""
    c = np.cos(a)
    s = np.sin(a)
    return np.array([[c, -s], [s, c]])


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
        color = f"rgb({int(t*255)}, {int((1-t)*255)}, 0)"
        poly = svg.Polygon(points=vertices.flatten().tolist(), stroke=color, fill=color)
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
        poly = svg.Polygon(
            points=vertices.flatten().tolist(),
            stroke=color,
            fill="transparent",
            stroke_width=3,
        )
        polys.append(poly)

    return polys


ele1 = generate_swept_area(
    start=[150, 100], linvel=[100, -50], angvel=-1, add_approx=True
)
ele2 = generate_swept_area(
    start=[550, 100], linvel=[100, -50], angvel=1, add_approx=True
)
im = svg.SVG(width=700, height=400, elements=ele1 + ele2)
with open("sweep.svg", "w") as f:
    f.write(str(im))
