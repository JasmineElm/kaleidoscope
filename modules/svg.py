#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
SVG functions
"""

import sys
from collections.abc import Mapping, Sequence
from typing import Any
from pathlib import Path


def dict_to_tags(tag_dict: str | Mapping[str, object]) -> str:
    """convert a dict to a string of tags"""
    if isinstance(tag_dict, str):
        return tag_dict
    if not tag_dict:
        return ""
    return " ".join([f"{key}='{value}'" for key, value in tag_dict.items()])


def svg_header(
    paper_size: Sequence[float | int],
    drawable_area: Sequence[float | int],
    background: str = "white",
) -> str:
    xml1 = "<?xml version='1.0' encoding='UTF-8' standalone='no'?>\n"
    xml1 += f"<svg width='{paper_size[0]}' height='{paper_size[1]}' "
    xml1 += f"viewBox='{drawable_area[0]} {drawable_area[1]} "
    xml1 += f"{drawable_area[2]} {drawable_area[3]}' "
    xml1 += f"style='background-color: {background};' "
    xml1 += "xmlns='http://www.w3.org/2000/svg' version='1.1'>"
    return xml1


def svg_footer() -> str:
    return "</svg>"


def build_svg_file(paper_size: Sequence[float | int], drawable_area: Sequence[float | int], svg_list: list[str], background: str = "white") -> list[str] | None:
    if not svg_list:
        return
    svg_list.insert(0, svg_header(paper_size, drawable_area, background=background))
    svg_list.append(svg_footer())
    return svg_list


def write_file(filename: str | Path, svg_list: list[str] | None, mini: bool = False) -> None:
    if not svg_list:
        return
    with open(filename, "w", encoding="utf-8") as svg_file:
        for line in svg_list:
            if mini:
                svg_file.write(line)
            else:
                svg_file.write(line + "\n")


def scale_to_fit(object_list: list[tuple[tuple[float, float], tuple[float, float], float]], target_size: Sequence[float | int], bleed: float) -> list[tuple[tuple[float, float], tuple[float, float], float]]:
    if not object_list:
        sys.exit("Object list is empty")

    xs = [coord[0] for obj in object_list for coord in (obj[0], obj[1])]
    ys = [coord[1] for obj in object_list for coord in (obj[0], obj[1])]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    width = max_x - min_x
    height = max_y - min_y
    if width == 0:
        width = 1
    if height == 0:
        height = 1

    target_width = target_size[0] - 2 * bleed
    target_height = target_size[1] - 2 * bleed

    scale = min(target_width / width, target_height / height)

    scaled_width = width * scale
    scaled_height = height * scale

    x_offset = bleed + (target_width - scaled_width) / 2.0 - (min_x * scale)
    y_offset = bleed + (target_height - scaled_height) / 2.0 - (min_y * scale)

    new_object_list = [
        (
            (obj[0][0] * scale + x_offset, obj[0][1] * scale + y_offset),
            (obj[1][0] * scale + x_offset, obj[1][1] * scale + y_offset),
            obj[2] if len(obj) > 2 else 1.0
        )
        for obj in object_list
    ]
    return new_object_list


def line(
    start_xy: tuple[float, float], end_xy: tuple[float, float], addnl_styles: dict[str, Any] | None = None
) -> str:
    styles = f" {dict_to_tags(addnl_styles)}" if addnl_styles else ""
    return f"<line x1='{start_xy[0]}' y1='{start_xy[1]}' x2='{end_xy[0]}' y2='{end_xy[1]}'{styles} />"


def path(points: list[tuple[float, float]], addnl_styles: dict[str, Any] | None = None, closed: bool = False, bezier: bool = True) -> str:
    if not points:
        return ""
    styles = f" {dict_to_tags(addnl_styles)}" if addnl_styles else ""
    
    if len(points) < 3 or not bezier:
        d = f"M {points[0][0]} {points[0][1]} " + " ".join([f"L {p[0]} {p[1]}" for p in points[1:]])
    else:
        d = f"M {points[0][0]} {points[0][1]} "
        tension = 0.2
        
        def control_point(current, prev_pt, next_pt, reverse=False):
            p = prev_pt if prev_pt else current
            n = next_pt if next_pt else current
            dx = (n[0] - p[0]) * tension
            dy = (n[1] - p[1]) * tension
            if reverse:
                dx = -dx
                dy = -dy
            return (current[0] + dx, current[1] + dy)
            
        for i in range(1, len(points)):
            p0 = points[i-2] if i > 1 else points[i-1]
            p1 = points[i-1]
            p2 = points[i]
            p3 = points[i+1] if i < len(points)-1 else points[i]
            
            cp1 = control_point(p1, p0, p2, False)
            cp2 = control_point(p2, p1, p3, True)
            
            d += f"C {cp1[0]} {cp1[1]}, {cp2[0]} {cp2[1]}, {p2[0]} {p2[1]} "

    if closed:
        d += " Z"
    return f"<path d='{d.strip()}'{styles} />"
