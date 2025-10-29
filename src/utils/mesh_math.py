"""
网格数学与插值工具

提供重心坐标计算与法线插值等辅助函数，供拾取与投影流程复用。
"""

from typing import Sequence, Tuple

import numpy as np
import vtk


def normalize_vector(vector: Sequence[float],
                     default: Tuple[float, float, float] = (0.0, 0.0, 1.0)) -> np.ndarray:
    """
    对向量进行归一化。

    Args:
        vector: 待归一化的向量
        default: 当向量长度近似为0时返回的默认值

    Returns:
        归一化后的numpy数组
    """
    v = np.asarray(vector, dtype=np.float64)
    norm = np.linalg.norm(v)
    if norm < 1e-10:
        return np.asarray(default, dtype=np.float64)
    return v / norm


def compute_barycentric_coordinates(point: Sequence[float],
                                    p0: Sequence[float],
                                    p1: Sequence[float],
                                    p2: Sequence[float]) -> np.ndarray:
    """
    计算点在三角形上的重心坐标。

    Args:
        point: 三角形内的目标点
        p0, p1, p2: 三角形三个顶点

    Returns:
        [w0, w1, w2] 三个权重
    """
    p = np.asarray(point, dtype=np.float64)
    v0 = np.asarray(p1, dtype=np.float64) - np.asarray(p0, dtype=np.float64)
    v1 = np.asarray(p2, dtype=np.float64) - np.asarray(p0, dtype=np.float64)
    v2 = p - np.asarray(p0, dtype=np.float64)

    d00 = np.dot(v0, v0)
    d01 = np.dot(v0, v1)
    d11 = np.dot(v1, v1)
    d20 = np.dot(v2, v0)
    d21 = np.dot(v2, v1)

    denom = d00 * d11 - d01 * d01
    if abs(denom) < 1e-12:
        return np.array([1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0], dtype=np.float64)

    w1 = (d11 * d20 - d01 * d21) / denom
    w2 = (d00 * d21 - d01 * d20) / denom
    w0 = 1.0 - w1 - w2

    return np.array([w0, w1, w2], dtype=np.float64)


def interpolate_normal(poly_data: vtk.vtkPolyData,
                       cell_id: int,
                       point: Sequence[float],
                       default: Tuple[float, float, float] = (0.0, 0.0, 1.0)) -> np.ndarray:
    """
    在三角形面片上对法线进行插值。

    Args:
        poly_data: 目标网格数据
        cell_id: 三角面索引
        point: 面片上的点坐标
        default: 当无法获得法线时使用的默认值

    Returns:
        插值后的单位法向量
    """
    if poly_data is None or cell_id < 0:
        return np.asarray(default, dtype=np.float64)

    point_normals = poly_data.GetPointData().GetNormals()
    if point_normals is None:
        cell_normals = poly_data.GetCellData().GetNormals()
        if cell_normals:
            return normalize_vector(cell_normals.GetTuple3(cell_id), default)
        return np.asarray(default, dtype=np.float64)

    cell = poly_data.GetCell(cell_id)
    if cell is None or cell.GetPointIds().GetNumberOfIds() != 3:
        return np.asarray(default, dtype=np.float64)

    point_ids = cell.GetPointIds()

    pid0 = point_ids.GetId(0)
    pid1 = point_ids.GetId(1)
    pid2 = point_ids.GetId(2)

    p0 = poly_data.GetPoint(pid0)
    p1 = poly_data.GetPoint(pid1)
    p2 = poly_data.GetPoint(pid2)

    n0 = np.asarray(point_normals.GetTuple3(pid0), dtype=np.float64)
    n1 = np.asarray(point_normals.GetTuple3(pid1), dtype=np.float64)
    n2 = np.asarray(point_normals.GetTuple3(pid2), dtype=np.float64)

    weights = compute_barycentric_coordinates(point, p0, p1, p2)
    normal = weights[0] * n0 + weights[1] * n1 + weights[2] * n2

    return normalize_vector(normal, default)
