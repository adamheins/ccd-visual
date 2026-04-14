"""Sweep out the area of a moving line in 2D."""

import argparse

import numpy as np
from scipy.spatial import ConvexHull
import drawsvg as draw

SVG_WIDTH = 700
SVG_HEIGHT = 300

LINE_LENGTH = 200
STEPS = 100
DT = 1.0 / STEPS
DURATION = 4

COLOR_START = np.array([47, 103, 177])
COLOR_END = np.array([191, 44, 35])


def rot(a):
    """Construct a 2D rotation matrix.

    Parameters
    ----------
    a : float
        The angle of rotation.

    Returns
    -------
    : np.ndarray, shape (2, 2)
        The rotation matrix.
    """
    c = np.cos(a)
    s = np.sin(a)
    return np.array([[c, -s], [s, c]])


def interp_svg_color(color1, color2, t):
    """Interpolate two RGB colours and return in SVG format.

    Parameters
    ----------
    color1 : np.ndarray, shape (3,)
        The first RGB colour.
    color2 : np.ndarray, shape (3,)
        The second RGB colour.
    t : float
        The interpolation parameter between 0 and 1; values closer to 0 are
        closer to ``color1`` while values closer to 1 are closer to ``color2``.

    Returns
    -------
    : str
        A string representing the colour for an SVG.
    """
    r, g, b = (1 - t) * color1 + t * color2
    return f"rgb({r}, {g}, {b})"


def generate_swept_area(start, linvel, angvel, add_approx=False):
    """Generate a set of SVG elements that collectively make up the swept area
    of a line segment.

    Parameters
    ----------
    start : np.ndarray, shape (2,)
        Starting point of the line segment's origin.
    linvel : np.ndarray, shape (2,)
        Constant linear velocity of the segment.
    angvel : float
        Constant angular velocity of the segment.
    add_approx : bool
        Also draw the quadrilateral approximation on top of the swept area.

    Returns
    -------
    : list
        List of SVG elements.
    """
    start = np.array(start)
    linvel = np.array(linvel)

    delta = np.array([0, LINE_LENGTH])

    polys = []

    # integrate to generate the swept volume
    for i in range(STEPS):
        t = DT * i

        p1 = start + t * linvel
        a1 = t * angvel
        e1 = p1 + rot(a1) @ delta

        p2 = start + (t + DT) * linvel
        a2 = (t + DT) * angvel
        e2 = p2 + rot(a2) @ delta

        points = np.array([p1, e1, p2, e2])

        hull = ConvexHull(points)
        vertices = points[hull.vertices]
        color = interp_svg_color(COLOR_START, COLOR_END, t)
        poly = draw.Lines(
            *vertices.flatten().tolist(),
            stroke=color,
            fill=color,
            close=True,
        )
        polys.append(poly)

    # plot the quadrilateral approximation
    if add_approx:
        p1 = start
        e1 = start + delta

        p2 = start + linvel
        e2 = p2 + rot(angvel) @ delta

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


def animate_elements(elements):
    """Add SVG animation to the list of SVG elements.

    The elements are animated to appear sequentially over the duration of the
    animation.

    Parameters
    ----------
    elements : list
        List of SVG elements.
    """
    n = STEPS + 1
    for i, e in enumerate(elements):
        # show entire thing in first frame then immediately hide it
        e.add_key_frame(0, stroke_opacity=1, fill_opacity=1)
        e.add_key_frame(DURATION / n, stroke_opacity=0, fill_opacity=0)

        # reveal shape by shape
        e.add_key_frame((i + 1) * DURATION / n, stroke_opacity=0, fill_opacity=0)
        e.add_key_frame((i + 2) * DURATION / n, stroke_opacity=1, fill_opacity=1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--animated", action="store_true", help="Generate an animated SVG."
    )
    args = parser.parse_args()

    ele1 = generate_swept_area(
        start=[100, 75], linvel=[100, -50], angvel=-1, add_approx=True
    )
    ele2 = generate_swept_area(
        start=[525, 75], linvel=[100, -50], angvel=1, add_approx=True
    )

    if args.animated:
        animation_config = draw.types.SyncedAnimationConfig(
            duration=DURATION,  # seconds
            show_playback_progress=True,
            show_playback_controls=True,
            pause_on_load=True,
            repeat_count=0,
        )

        animate_elements(ele1)
        animate_elements(ele2)
    else:
        animation_config = None

    d = draw.Drawing(
        SVG_WIDTH,
        SVG_HEIGHT,
        animation_config=animation_config,
    )
    d.extend(ele1)
    d.extend(ele2)
    d.save_svg("sweep.svg")


if __name__ == "__main__":
    main()
