"""Finds, numbers and straightens the separate panels in a photo (Experiment 10)."""
import itertools

import cv2
import numpy as np


def few_points(points):
    """Smooth an outline until it has only a few points."""
    hull = cv2.convexHull(np.array(points, np.float32))
    size = cv2.arcLength(hull, True)
    for wobble in (0.01, 0.02, 0.03, 0.05):
        few = cv2.approxPolyDP(hull, wobble * size, True)
        if len(few) <= 9:
            break
    return hull, few


def is_triangle(points):
    """A panel cut off by the edge of the photo can be a triangle. It has no 4 corners, so it can't be straightened."""
    return len(few_points(points)[1]) < 4


def four_corners(points):
    """Turn an outline with many points into 4 corners, clockwise from the top left."""
    hull, few = few_points(points)
    few = few[:, 0]
    if len(few) < 4:
        few = cv2.boxPoints(cv2.minAreaRect(hull))
    best = max(itertools.combinations(few, 4), key=lambda c: cv2.contourArea(np.array(c)))
    q = np.array(best, np.float32)
    middle = q.mean(0)
    q = q[np.argsort(np.arctan2(*(q - middle).T[::-1]))]          # clockwise on screen
    top = min(range(4), key=lambda i: q[i][1] + q[(i + 1) % 4][1])  # the highest edge is the top
    return np.roll(q, -top, axis=0)


def overlap(a, b):
    return cv2.intersectConvexConvex(np.array(a, np.float32), np.array(b, np.float32))[0]


def pick_panels(found, width, height):
    """found = [(confidence, outline points)]. Drops specks, triangles, doubles and outlines around several panels."""
    q = [(c, four_corners(p)) for c, p in found if len(p) >= 3 and not is_triangle(p)]
    q = [(c, p, cv2.contourArea(p)) for c, p in q]
    q = [t for t in q if t[2] >= 0.003 * width * height]
    drop = set()
    for i, t in enumerate(q):
        inside = [j for j, o in enumerate(q) if j != i and o[2] < 0.7 * t[2] and overlap(o[1], t[1]) > 0.7 * o[2]]
        if len(inside) == 2:
            a, b = (q[j] for j in inside)
            if a[2] + b[2] > 0.75 * t[2] and overlap(a[1], b[1]) < 0.2 * min(a[2], b[2]):
                drop.update(inside)  # two halves of one panel: keep the whole panel
                continue
        if len(inside) >= 2:
            drop.add(i)              # an outline around several panels: keep the separate ones
    keep = []
    for t in sorted((t for i, t in enumerate(q) if i not in drop), key=lambda t: -t[0]):
        if all(overlap(t[1], k[1]) < 0.5 * min(t[2], k[2]) for k in keep):
            keep.append(t)
    return number_panels([t[1] for t in keep])


def number_panels(quads):
    """Order them like reading a page: along each row, then the next row down."""
    after = {}
    for i, a in enumerate(quads):
        right, wide = (a[1] + a[2]) / 2, np.linalg.norm((a[1] + a[2] - a[0] - a[3]) / 2)
        near = [(np.linalg.norm((b[0] + b[3]) / 2 - right), j) for j, b in enumerate(quads) if j != i]
        if near and min(near)[0] < 0.35 * wide and min(near)[1] not in after.values():
            after[i] = min(near)[1]
    rows, starts = [], [i for i in range(len(quads)) if i not in after.values()]
    for i in starts:
        row = [i]
        while row[-1] in after and after[row[-1]] not in row:
            row.append(after[row[-1]])
        rows.append(row)
    if not rows:
        return quads
    slope = np.median([np.arctan2(*(q[1] - q[0])[::-1]) for q in quads])  # how much the rows lean
    down = np.array([-np.sin(slope), np.cos(slope)])
    rows.sort(key=lambda r: np.mean([quads[i].mean(0) @ down for i in r]))
    order = [i for r in rows for i in r]
    order += [i for i in range(len(quads)) if i not in order]
    return [quads[i] for i in order]


def straighten(img, q):
    """Cut one panel out of the photo (a numpy picture) and make it a straight rectangle."""
    side = lambda i, j: np.linalg.norm(q[i] - q[j])
    w, h = round(max(side(0, 1), side(3, 2))), round(max(side(0, 3), side(1, 2)))
    w, h = max(w, 8), max(h, 8)
    turn = cv2.getPerspectiveTransform(q.astype(np.float32), np.array([(0, 0), (w, 0), (w, h), (0, h)], np.float32))
    return cv2.warpPerspective(img, turn, (w, h), flags=cv2.INTER_CUBIC)
