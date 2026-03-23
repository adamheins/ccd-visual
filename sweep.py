"""Sweep out the area of a moving line in 2D."""
import numpy as np
from PIL import Image, ImageDraw, ImageShow
from scipy.spatial import ConvexHull


LENGTH = 200


def rot(a):
    """2D rotation matrix"""
    c = np.cos(a)
    s = np.sin(a)
    return np.array([[c, -s], [s, c]])


im = Image.new("RGBA", (700, 400), (255, 255, 255))
d = ImageDraw.Draw(im)

linvel = np.array([100, -50])
angvel = -1
steps = 100
dt = 1. / steps

start = np.array([200, 100])

# integrate to generate the swept volume
for i in range(steps - 1):
    t = dt * i

    p1 = start + t * linvel
    a1 = t * angvel
    e1 = p1 + rot(a1) @ [0, LENGTH]

    p2 = start + (t + dt) * linvel
    a2 = (t + dt) * angvel
    e2 = p2 + rot(a2) @ [0, LENGTH]

    points = np.array([p1, e1, p2, e2])

    hull = ConvexHull(points)
    vertices = points[hull.vertices]
    d.polygon(vertices.flatten().tolist(), fill=(int(t * 255), 0, 0, 255))

# plot the quadrilateral approximation
p1 = start
e1 = start + [0, LENGTH]

p2 = start + linvel
e2 = p2 + rot(angvel) @ [0, LENGTH]

points = np.array([p1, e1, p2, e2])
hull = ConvexHull(points)
vertices = points[hull.vertices]
d.polygon(vertices.flatten().tolist(), outline=(0, 0, 255, 255), width=3)

im.save("sweep.png")
ImageShow.show(im)
