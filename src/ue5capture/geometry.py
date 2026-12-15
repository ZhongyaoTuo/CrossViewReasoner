"""Coordinate helpers. World/body axes follow simulator NED (x,y,z down)."""
import math
import numpy as np


def quaternion_from_rpy(roll_deg, pitch_deg, yaw_deg):
    """Active Rz(yaw) Ry(pitch) Rx(roll), returned as x,y,z,w."""
    r, p, y = np.radians([roll_deg, pitch_deg, yaw_deg]) / 2
    cr, sr, cp, sp, cy, sy = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(y), math.sin(y)
    return np.array([sr*cp*cy-cr*sp*sy, cr*sp*cy+sr*cp*sy,
                     cr*cp*sy-sr*sp*cy, cr*cp*cy+sr*sp*sy])


def rotation_from_quaternion(xyzw):
    q = np.asarray(xyzw, dtype=float)
    if q.shape != (4,) or not np.isfinite(q).all() or np.linalg.norm(q) < 1e-12:
        raise ValueError("Invalid quaternion")
    x, y, z, w = q / np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                     [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])


def quaternion_product(a, b):
    x,y,z,w = a; X,Y,Z,W = b
    return np.array([w*X+x*W+y*Z-z*Y, w*Y-x*Z+y*W+z*X,
                     w*Z+x*Y-y*X+z*W, w*W-x*X-y*Y-z*Z])


def camera_to_world_cv(position, xyzw):
    # CV right/down/forward -> body forward/right/down -> NED world.
    T = np.eye(4)
    T[:3, :3] = rotation_from_quaternion(xyzw) @ np.array([[0,0,1],[1,0,0],[0,1,0]])
    T[:3, 3] = position
    return T


def intrinsics(width, height, hfov_degrees):
    if width <= 0 or height <= 0 or not 0 < hfov_degrees < 180:
        raise ValueError("Invalid image dimensions or horizontal FOV")
    f = width / (2 * math.tan(math.radians(hfov_degrees) / 2))
    return np.array([[f, 0, width/2], [0, f, height/2], [0, 0, 1.]])


def vectors_from_pose(pose):
    p, q = pose.position, pose.orientation
    return np.array([p.x_val,p.y_val,p.z_val]), np.array([q.x_val,q.y_val,q.z_val,q.w_val])


def pose_error(position_a, quaternion_a, position_b, quaternion_b):
    a = np.asarray(quaternion_a) / np.linalg.norm(quaternion_a)
    b = np.asarray(quaternion_b) / np.linalg.norm(quaternion_b)
    return float(np.linalg.norm(np.asarray(position_a)-position_b)), float(2*np.degrees(np.arccos(np.clip(abs(a@b),0,1))))
