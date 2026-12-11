# -*- coding: utf-8 -*-
"""
Generator for 3 static UML diagrams for Lab 6 (SecureBooking, Аксак В. С., гр. 434701)
matching the reference Lab 6 PDF visual style:
  1. Приложение_А_Диаграмма_классов.{drawio,pdf,png}
     - 3-section UML class boxes, light-blue fill for external/library classes & interfaces,
       white fill for application classes, underlined static constants, generalization,
       interface realization, aggregation with role names, <<use>> dependencies.
  2. Приложение_Б_Диаграмма_компонентов.{drawio,pdf,png}
     - UML frame with pentagon tab, 10 components with UML component icon & square ports,
       6 lollipop-socket assembly connectors, 4 dashed port-to-port dependencies.
  3. Приложение_В_Диаграмма_развертывания.{drawio,pdf,png}
     - 2 container <<artifact>> packages with nested <<folder>>, <<file>>, <<library>> and
       gear-document library icon; 3 manifested <<component>> modules at bottom with ports,
       provided interface & assembly connectors; 5 <<manifest>> dashed arrows.
  4. xml_preview.png — side-by-side preview of XML source and rendered class diagram.
"""

import math
import os
import xml.etree.ElementTree as ET
from xml.dom import minidom
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"C:\Users\Nikita\.gemini\antigravity\scratch\securebooking-lab6"
OUT_DIR = os.path.join(BASE_DIR, "diagrams")

FONT_REG = r"C:\Windows\Fonts\arial.ttf"
FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_ITALIC = r"C:\Windows\Fonts\ariali.ttf"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"

SCALE = 3  # 3x supersampling -> downsampled to 2x LANCZOS for crisp typography
FONT_FAMILY = "Arial"

EXT_FILL = "#DCEEFB"  # Light blue for external/library classes & interfaces
APP_FILL = "#FFFFFF"  # White for SecureBooking application classes


class StaticDiagramCanvas:
    """Renders crisp high-DPI PNG/PDF via Pillow AND generates valid draw.io XML."""

    def __init__(self, width, height, diagram_id, diagram_name):
        self.w = width
        self.h = height
        self.s = SCALE
        self.img = Image.new("RGB", (width * self.s, height * self.s), "white")
        self.draw = ImageDraw.Draw(self.img)
        self._font_cache = {}
        self.diagram_id = diagram_id
        self.diagram_name = diagram_name
        self.cells = []
        self._cid = 2

    def _next_id(self):
        cid = str(self._cid)
        self._cid += 1
        return cid

    def _sc(self, v):
        return int(round(v * self.s))

    def font(self, size, bold=False, italic=False):
        px = max(8, int(round(size * self.s)))
        key = (px, bold, italic)
        if key not in self._font_cache:
            path = FONT_BOLD if bold else (FONT_ITALIC if italic else FONT_REG)
            self._font_cache[key] = ImageFont.truetype(path, px)
        return self._font_cache[key]

    def measure_line(self, text, size, bold=False, italic=False):
        f = self.font(size, bold=bold, italic=italic)
        bbox = f.getbbox(text if text else "A")
        return (bbox[2] - bbox[0]) / self.s, (bbox[3] - bbox[1]) / self.s, bbox[1] / self.s

    def draw_text(self, x, y, text, size=13, bold=False, italic=False,
                  anchor="center", bg_pad=None, line_spacing=1.28, underline=False):
        f = self.font(size, bold=bold, italic=italic)
        lines = text.split("\n")
        widths, heights = [], []
        for ln in lines:
            w, h, _ = self.measure_line(ln, size, bold=bold, italic=italic)
            widths.append(w)
            heights.append(h)
        max_w = max(widths) if widths else 0
        line_h = size * line_spacing
        total_h = line_h * (len(lines) - 1) + (heights[-1] if heights else size)

        if anchor == "center":
            start_y = y - total_h / 2.0
            cx = x
        elif anchor == "top-center":
            start_y = y
            cx = x
        elif anchor == "top-left":
            start_y = y
            cx = x + max_w / 2.0
        elif anchor == "left-center":
            start_y = y - total_h / 2.0
            cx = x + max_w / 2.0
        elif anchor == "right-center":
            start_y = y - total_h / 2.0
            cx = x - max_w / 2.0
        else:
            start_y = y - total_h / 2.0
            cx = x

        if bg_pad is not None:
            px, py = bg_pad
            self.draw.rectangle([
                self._sc(cx - max_w / 2.0 - px),
                self._sc(start_y - py),
                self._sc(cx + max_w / 2.0 + px),
                self._sc(start_y + total_h + py),
            ], fill="white")

        cur_y = start_y
        for ln in lines:
            bbox = f.getbbox(ln if ln else "A")
            lw = (bbox[2] - bbox[0]) / self.s
            lh = (bbox[3] - bbox[1]) / self.s
            if anchor in ("top-left", "left-center"):
                tx = x
            elif anchor == "right-center":
                tx = x - lw
            else:
                tx = cx - lw / 2.0
            ty = cur_y - bbox[1] / self.s
            self.draw.text((self._sc(tx), self._sc(ty)), ln, fill="black", font=f)
            if underline and ln.strip():
                uy = self._sc(cur_y + lh + 2.0)
                self.draw.line([self._sc(tx), uy, self._sc(tx + lw), uy],
                               fill="black", width=max(1, self._sc(0.9)))
            cur_y += line_h
        return max_w, total_h

    # --- Low-level drawing ---
    def _draw_segment(self, x1, y1, x2, y2, lw=1.25, dashed=False, dash_len=7, gap_len=5):
        sw = max(1, self._sc(lw))
        if not dashed:
            self.draw.line([self._sc(x1), self._sc(y1), self._sc(x2), self._sc(y2)], fill="black", width=sw)
            return
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy)
        if dist < 1e-6:
            return
        ux, uy = dx / dist, dy / dist
        pos = 0.0
        while pos < dist:
            end = min(pos + dash_len, dist)
            self.draw.line([
                self._sc(x1 + ux * pos), self._sc(y1 + uy * pos),
                self._sc(x1 + ux * end), self._sc(y1 + uy * end),
            ], fill="black", width=sw)
            pos += dash_len + gap_len

    def _draw_marker(self, x1, y1, x2, y2, kind="none", size=11, lw=1.3, at_start=False):
        if kind == "none":
            return
        if at_start:
            dx, dy = x1 - x2, y1 - y2
            tx, ty = x1, y1
        else:
            dx, dy = x2 - x1, y2 - y1
            tx, ty = x2, y2
        dist = math.hypot(dx, dy)
        if dist < 1e-6:
            return
        ux, uy = dx / dist, dy / dist
        px, py = -uy, ux
        sw = max(1, self._sc(lw))

        if kind == "open":
            w = size * 0.48
            p1 = (self._sc(tx - ux * size + px * w), self._sc(ty - uy * size + py * w))
            p2 = (self._sc(tx), self._sc(ty))
            p3 = (self._sc(tx - ux * size - px * w), self._sc(ty - uy * size - py * w))
            self.draw.line([p1, p2], fill="black", width=sw)
            self.draw.line([p3, p2], fill="black", width=sw)
        elif kind == "hollow_triangle":
            s2 = size * 1.25
            w = s2 * 0.52
            pts = [
                (self._sc(tx), self._sc(ty)),
                (self._sc(tx - ux * s2 + px * w), self._sc(ty - uy * s2 + py * w)),
                (self._sc(tx - ux * s2 - px * w), self._sc(ty - uy * s2 - py * w)),
            ]
            self.draw.polygon(pts, fill="white", outline="black")
            for i in range(3):
                self.draw.line([pts[i], pts[(i + 1) % 3]], fill="black", width=sw)
        elif kind == "hollow_diamond":
            s2 = size * 1.45
            w = s2 * 0.36
            pts = [
                (self._sc(tx), self._sc(ty)),
                (self._sc(tx - ux * (s2 * 0.5) + px * w), self._sc(ty - uy * (s2 * 0.5) + py * w)),
                (self._sc(tx - ux * s2), self._sc(ty - uy * s2)),
                (self._sc(tx - ux * (s2 * 0.5) - px * w), self._sc(ty - uy * (s2 * 0.5) - py * w)),
            ]
            self.draw.polygon(pts, fill="white", outline="black")
            for i in range(4):
                self.draw.line([pts[i], pts[(i + 1) % 4]], fill="black", width=sw)

    def polyline(self, pts, lw=1.25, dashed=False, start_marker="none", end_marker="none",
                 marker_size=11, label="", label_pos=None, label_size=11.5, label_bg=(4, 2)):
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]
            x2, y2 = pts[i + 1]
            # Shorten segment slightly under hollow markers so line doesn't poke through
            if i == 0 and start_marker == "hollow_diamond":
                dx, dy = x2 - x1, y2 - y1
                dist = math.hypot(dx, dy)
                if dist > marker_size * 1.45:
                    x1 += dx / dist * marker_size * 1.4
                    y1 += dy / dist * marker_size * 1.4
            if i == len(pts) - 2 and end_marker == "hollow_triangle":
                dx, dy = x2 - x1, y2 - y1
                dist = math.hypot(dx, dy)
                if dist > marker_size * 1.25:
                    x2 -= dx / dist * marker_size * 1.2
                    y2 -= dy / dist * marker_size * 1.2
            self._draw_segment(x1, y1, x2, y2, lw=lw, dashed=dashed)

        if len(pts) >= 2:
            if start_marker != "none":
                self._draw_marker(pts[0][0], pts[0][1], pts[1][0], pts[1][1],
                                  kind=start_marker, size=marker_size, lw=lw, at_start=True)
            if end_marker != "none":
                self._draw_marker(pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1],
                                  kind=end_marker, size=marker_size, lw=lw, at_start=False)
        if label:
            if label_pos is None:
                m1 = pts[len(pts) // 2 - 1]
                m2 = pts[len(pts) // 2]
                lx, ly = (m1[0] + m2[0]) / 2.0, (m1[1] + m2[1]) / 2.0
            else:
                lx, ly = label_pos
            self.draw_text(lx, ly, label, size=label_size, anchor="center", bg_pad=label_bg)

        s_map = {"hollow_diamond": "diamondThin;startFill=0;startSize=12", "none": "none"}
        e_map = {"open": "open;endFill=0;endSize=10",
                 "hollow_triangle": "block;endFill=0;endSize=12",
                 "none": "none"}
        style = (
            f"startArrow={s_map.get(start_marker, 'none')};"
            f"endArrow={e_map.get(end_marker, 'none')};"
            f"html=1;strokeColor=#000000;fontFamily={FONT_FAMILY};fontSize={int(round(label_size))};"
        )
        if dashed:
            style += "dashed=1;dashPattern=6 4;"
        self._add_edge(pts, label, style)

    # --- UML Class Box ---
    def uml_class(self, x, y, w, title_lines, attrs, ops, fill=APP_FILL,
                  stereotype=None, pad_x=10):
        """Draws a 3-section UML class box and returns (x, y, w, total_h)."""
        hdr_size = 12.0
        item_size = 11.0
        line_step = 16.0

        # Header height
        hdr_rows = (1 if stereotype else 0) + len(title_lines)
        hdr_h = max(36, 12 + hdr_rows * 16.5)

        # Attrs height
        attr_h = max(22, 12 + len(attrs) * line_step) if attrs is not None else 0
        # Ops height
        op_h = max(24, 12 + len(ops) * line_step) if ops is not None else 0
        total_h = hdr_h + attr_h + op_h

        sw = max(1, self._sc(1.3))
        self.draw.rectangle([self._sc(x), self._sc(y), self._sc(x + w), self._sc(y + total_h)],
                            fill=fill, outline="black", width=sw)

        # Header text
        cy = y + 7
        if stereotype:
            self.draw_text(x + w / 2.0, cy, f"«{stereotype}»", size=11.0, bold=False, anchor="top-center")
            cy += 16.0
        for tl in title_lines:
            self.draw_text(x + w / 2.0, cy, tl, size=hdr_size, bold=True, anchor="top-center")
            cy += 16.5

        # Attrs section
        cur_y = y + hdr_h
        if attrs is not None:
            self.draw.line([self._sc(x), self._sc(cur_y), self._sc(x + w), self._sc(cur_y)],
                           fill="black", width=sw)
            ty = cur_y + 6
            for a in attrs:
                is_static = a.startswith("_") and a.endswith("_")
                txt = a[1:-1] if is_static else a
                self.draw_text(x + pad_x, ty, txt, size=item_size, anchor="top-left", underline=is_static)
                ty += line_step
            cur_y += attr_h

        # Ops section
        if ops is not None:
            self.draw.line([self._sc(x), self._sc(cur_y), self._sc(x + w), self._sc(cur_y)],
                           fill="black", width=sw)
            ty = cur_y + 6
            for o in ops:
                self.draw_text(x + pad_x, ty, o, size=item_size, anchor="top-left")
                ty += line_step

        # Add structured draw.io UML class cell (swimlane + child rows)
        hdr_html = (f"«{stereotype}»<br>" if stereotype else "") + "<b>" + "<br>".join(title_lines) + "</b>"
        attr_html = "<br>".join(
            (f"<u>{a[1:-1]}</u>" if a.startswith("_") and a.endswith("_") else a)
            for a in (attrs or [])
        )
        op_html = "<br>".join(ops or [])
        full_val = hdr_html
        if attr_html:
            full_val += "<hr>" + attr_html
        if op_html:
            full_val += "<hr>" + op_html
        style = (
            f"verticalAlign=top;align=left;overflow=fill;html=1;whiteSpace=wrap;"
            f"fillColor={fill};strokeColor=#000000;fontFamily={FONT_FAMILY};fontSize=11;"
        )
        self._add_vertex(x, y, w, total_h, full_val, style)
        return (x, y, w, total_h)

    # --- UML Component Icon & Box ---
    def draw_component_icon(self, rx, ty):
        """Classic UML 2 component icon (rectangle with 2 small left tabs) at top-right (rx, ty)."""
        sw = max(1, self._sc(1.05))
        iw, ih = 15, 19
        ix = rx - iw - 7
        iy = ty + 6
        self.draw.rectangle([self._sc(ix), self._sc(iy), self._sc(ix + iw), self._sc(iy + ih)],
                            fill="white", outline="black", width=sw)
        for dy in (4, 11):
            self.draw.rectangle([self._sc(ix - 5), self._sc(iy + dy), self._sc(ix + 4), self._sc(iy + dy + 4)],
                                fill="white", outline="black", width=sw)

    def component_box(self, x, y, w, h, title, stereotype=None, ports=None, font_size=12.5):
        sw = max(1, self._sc(1.3))
        self.draw.rectangle([self._sc(x), self._sc(y), self._sc(x + w), self._sc(y + h)],
                            fill="white", outline="black", width=sw)
        self.draw_component_icon(x + w, y)
        if stereotype:
            self.draw_text(x + w / 2.0 - 4, y + h / 2.0 - 11, f"«{stereotype}»",
                           size=11.0, bold=False, anchor="center")
            self.draw_text(x + w / 2.0 - 4, y + h / 2.0 + 7, title,
                           size=font_size, bold=True, anchor="center")
        else:
            self.draw_text(x + w / 2.0 - 5, y + h / 2.0, title,
                           size=font_size, bold=False, anchor="center")
        if ports:
            ps = 10
            for px, py in ports:
                self.draw.rectangle([self._sc(px - ps / 2), self._sc(py - ps / 2),
                                     self._sc(px + ps / 2), self._sc(py + ps / 2)],
                                    fill="white", outline="black", width=sw)

        label_xml = (f"«{stereotype}»<br><b>{title}</b>" if stereotype else title.replace("\n", "<br>"))
        style = (
            f"shape=module;jettyWidth=8;jettyHeight=4;whiteSpace=wrap;html=1;"
            f"fillColor=#ffffff;strokeColor=#000000;fontFamily={FONT_FAMILY};fontSize={int(round(font_size))};"
        )
        self._add_vertex(x, y, w, h, label_xml, style)
        return (x, y, w, h)

    def uml_frame(self, x, y, w, h, title, tab_w=280, tab_h=30):
        sw = max(1, self._sc(1.35))
        self.draw.rectangle([self._sc(x), self._sc(y), self._sc(x + w), self._sc(y + h)],
                            fill="white", outline="black", width=sw)
        pts = [
            (self._sc(x), self._sc(y)),
            (self._sc(x + tab_w), self._sc(y)),
            (self._sc(x + tab_w), self._sc(y + tab_h - 10)),
            (self._sc(x + tab_w - 10), self._sc(y + tab_h)),
            (self._sc(x), self._sc(y + tab_h)),
        ]
        self.draw.polygon(pts, fill="white", outline="black")
        for i in range(len(pts)):
            self.draw.line([pts[i], pts[(i + 1) % len(pts)]], fill="black", width=sw)
        self.draw_text(x + 12, y + tab_h / 2.0, title, size=12.5, bold=False, anchor="left-center")
        style = f"shape=umlFrame;whiteSpace=wrap;html=1;width={tab_w};height={tab_h};fillColor=#ffffff;strokeColor=#000000;fontFamily={FONT_FAMILY};fontSize=12;"
        self._add_vertex(x, y, w, h, title, style)

    def assembly_connector(self, x1, y1, x2, y2, label, orientation="h",
                           label_offset=(0, -18), ball_r=7, socket_r=11):
        """Draws a UML lollipop-socket ('шар - гнездо') assembly connector between two ports."""
        sw = max(1, self._sc(1.25))
        mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0

        if orientation == "h":
            # Provider is on right (x2) -> ball; consumer is on left (x1) -> socket
            if x1 < x2:
                # Line from left port to socket edge
                self._draw_segment(x1, y1, mx - socket_r, my, lw=1.25)
                # Socket arc opening right (around mx, my): angles 110..250 deg
                self.draw.arc([self._sc(mx - socket_r), self._sc(my - socket_r),
                               self._sc(mx + socket_r), self._sc(my + socket_r)],
                              start=110, end=250, fill="black", width=sw)
                # Ball at mx, my
                self.draw.ellipse([self._sc(mx - ball_r), self._sc(my - ball_r),
                                   self._sc(mx + ball_r), self._sc(my + ball_r)],
                                  fill="white", outline="black", width=sw)
                # Line from ball to right port
                self._draw_segment(mx + ball_r, my, x2, y2, lw=1.25)
            else:
                self._draw_segment(x2, y2, mx - ball_r, my, lw=1.25)
                self.draw.ellipse([self._sc(mx - ball_r), self._sc(my - ball_r),
                                   self._sc(mx + ball_r), self._sc(my + ball_r)],
                                  fill="white", outline="black", width=sw)
                self.draw.arc([self._sc(mx - socket_r), self._sc(my - socket_r),
                               self._sc(mx + socket_r), self._sc(my + socket_r)],
                              start=290, end=70, fill="black", width=sw)
                self._draw_segment(mx + socket_r, my, x1, y1, lw=1.25)
        else:
            # Vertical: top (y1) consumer -> socket opening down; bottom (y2) provider -> ball
            self._draw_segment(x1, y1, mx, my - socket_r, lw=1.25)
            self.draw.arc([self._sc(mx - socket_r), self._sc(my - socket_r),
                           self._sc(mx + socket_r), self._sc(my + socket_r)],
                          start=200, end=340, fill="black", width=sw)
            self.draw.ellipse([self._sc(mx - ball_r), self._sc(my - ball_r),
                               self._sc(mx + ball_r), self._sc(my + ball_r)],
                              fill="white", outline="black", width=sw)
            self._draw_segment(mx, my + ball_r, x2, y2, lw=1.25)

        if label:
            self.draw_text(mx + label_offset[0], my + label_offset[1], label,
                           size=11.5, anchor="center", bg_pad=(3, 1))
        self._add_edge([(x1, y1), (x2, y2)], label,
                       f"endArrow=none;html=1;strokeColor=#000000;fontFamily={FONT_FAMILY};fontSize=11;")

    def lollipop_provided(self, x_port, y_port, x_ball, y_ball, label, ball_r=7, label_offset=(0, -16)):
        sw = max(1, self._sc(1.25))
        self._draw_segment(x_port, y_port, x_ball + (ball_r if x_ball < x_port else -ball_r), y_ball, lw=1.25)
        self.draw.ellipse([self._sc(x_ball - ball_r), self._sc(y_ball - ball_r),
                           self._sc(x_ball + ball_r), self._sc(y_ball + ball_r)],
                          fill="white", outline="black", width=sw)
        self.draw_text(x_ball + label_offset[0], y_ball + label_offset[1], label, size=11.5, anchor="center")
        self._add_edge([(x_port, y_port), (x_ball, y_ball)], label,
                       f"endArrow=oval;endFill=0;endSize=10;html=1;strokeColor=#000000;fontFamily={FONT_FAMILY};fontSize=11;")

    # --- Deployment boxes ---
    def artifact_box(self, x, y, w, h, title, header_h=30):
        sw = max(1, self._sc(1.3))
        self.draw.rectangle([self._sc(x), self._sc(y), self._sc(x + w), self._sc(y + h)],
                            fill="white", outline="black", width=sw)
        self.draw.line([self._sc(x), self._sc(y + header_h), self._sc(x + w), self._sc(y + header_h)],
                       fill="black", width=sw)
        self.draw_text(x + w / 2.0, y + header_h / 2.0, title, size=12.5, bold=True, anchor="center")
        style = f"swimlane;startSize={header_h};whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#000000;fontFamily={FONT_FAMILY};fontSize=12;fontStyle=1;"
        self._add_vertex(x, y, w, h, title, style)

    def folder_box(self, x, y, w, h, title, header_h=24):
        sw = max(1, self._sc(1.2))
        self.draw.rectangle([self._sc(x), self._sc(y), self._sc(x + w), self._sc(y + h)],
                            fill="white", outline="black", width=sw)
        self.draw.line([self._sc(x), self._sc(y + header_h), self._sc(x + w), self._sc(y + header_h)],
                       fill="black", width=sw)
        self.draw_text(x + 8, y + header_h / 2.0, title, size=11.0, bold=True, anchor="left-center")
        style = f"swimlane;startSize={header_h};align=left;spacingLeft=6;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#000000;fontFamily={FONT_FAMILY};fontSize=11;fontStyle=1;"
        self._add_vertex(x, y, w, h, title, style)

    def file_box(self, x, y, w, h, stereotype, name):
        sw = max(1, self._sc(1.15))
        self.draw.rectangle([self._sc(x), self._sc(y), self._sc(x + w), self._sc(y + h)],
                            fill="white", outline="black", width=sw)
        self.draw_text(x + w / 2.0, y + h / 2.0 - 9, f"«{stereotype}»", size=10.5, bold=False, anchor="center")
        self.draw_text(x + w / 2.0, y + h / 2.0 + 7, name, size=11.0, bold=True, anchor="center")
        style = f"rounded=0;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#000000;fontFamily={FONT_FAMILY};fontSize=11;"
        self._add_vertex(x, y, w, h, f"«{stereotype}»<br><b>{name}</b>", style)

    def gear_library_icon(self, cx, cy, label):
        """Draws the UML library-document icon with 2 gears (matching reference PDF Fig. 2.5)."""
        sw = max(1, self._sc(1.25))
        dw, dh = 54, 68
        x0, y0 = cx - dw / 2.0, cy - dh / 2.0
        fold = 14
        pts = [
            (self._sc(x0), self._sc(y0)),
            (self._sc(x0 + dw - fold), self._sc(y0)),
            (self._sc(x0 + dw), self._sc(y0 + fold)),
            (self._sc(x0 + dw), self._sc(y0 + dh)),
            (self._sc(x0), self._sc(y0 + dh)),
        ]
        self.draw.polygon(pts, fill="white", outline="black")
        for i in range(len(pts)):
            self.draw.line([pts[i], pts[(i + 1) % len(pts)]], fill="black", width=sw)
        # Fold corner
        self.draw.line([self._sc(x0 + dw - fold), self._sc(y0),
                        self._sc(x0 + dw - fold), self._sc(y0 + fold),
                        self._sc(x0 + dw), self._sc(y0 + fold)], fill="black", width=sw)

        # Two small gears inside document
        for gx, gy, r_out, r_in in ((cx - 9, cy - 4, 8.5, 3.2), (cx + 9, cy + 12, 9.5, 3.6)):
            self.draw.ellipse([self._sc(gx - r_out), self._sc(gy - r_out),
                               self._sc(gx + r_out), self._sc(gy + r_out)],
                              fill="white", outline="black", width=max(1, self._sc(1.1)))
            self.draw.ellipse([self._sc(gx - r_in), self._sc(gy - r_in),
                               self._sc(gx + r_in), self._sc(gy + r_in)],
                              fill="white", outline="black", width=max(1, self._sc(1.0)))
            for deg in range(0, 360, 45):
                rad = math.radians(deg)
                self._draw_segment(gx + math.cos(rad) * r_out, gy + math.sin(rad) * r_out,
                                   gx + math.cos(rad) * (r_out + 2.8), gy + math.sin(rad) * (r_out + 2.8), lw=1.2)

        self.draw_text(cx, y0 + dh + 16, label, size=11.0, bold=False, anchor="center")
        style = f"shape=note;whiteSpace=wrap;html=1;backgroundOutline=1;size=14;fillColor=#ffffff;strokeColor=#000000;fontFamily={FONT_FAMILY};fontSize=11;"
        self._add_vertex(x0, y0, dw, dh, label, style)

    # --- Draw.io XML Helpers ---
    def _add_vertex(self, x, y, w, h, value, style):
        self.cells.append({
            "type": "vertex", "id": self._next_id(),
            "x": x, "y": y, "w": w, "h": h,
            "value": value, "style": style
        })

    def _add_edge(self, pts, value, style):
        self.cells.append({
            "type": "edge", "id": self._next_id(),
            "pts": pts, "value": value, "style": style
        })

    def save(self, basename):
        os.makedirs(OUT_DIR, exist_ok=True)
        out_img = self.img.resize((int(self.w * 2), int(self.h * 2)), Image.Resampling.LANCZOS)

        png_path = os.path.join(OUT_DIR, f"{basename}.png")
        pdf_path = os.path.join(OUT_DIR, f"{basename}.pdf")
        drawio_path = os.path.join(OUT_DIR, f"{basename}.drawio")

        out_img.save(png_path, "PNG", dpi=(300, 300))
        out_img.save(pdf_path, "PDF", resolution=200.0)

        mxfile = ET.Element("mxfile", host="Electron", agent="draw.io", version="24.0.0")
        diagram = ET.SubElement(mxfile, "diagram", name=self.diagram_name, id=self.diagram_id)
        model = ET.SubElement(diagram, "mxGraphModel",
                              dx=str(self.w), dy=str(self.h),
                              grid="1", gridSize="10", guides="1", tooltips="1",
                              connect="1", arrows="1", fold="1", page="1",
                              pageScale="1", pageWidth=str(self.w), pageHeight=str(self.h),
                              background="#ffffff")
        root = ET.SubElement(model, "root")
        ET.SubElement(root, "mxCell", id="0")
        ET.SubElement(root, "mxCell", id="1", parent="0")
        for c in self.cells:
            if c["type"] == "vertex":
                cell = ET.SubElement(root, "mxCell", id=c["id"], value=c["value"],
                                     style=c["style"], vertex="1", parent="1")
                ET.SubElement(cell, "mxGeometry",
                              x=str(round(c["x"], 1)), y=str(round(c["y"], 1)),
                              width=str(round(c["w"], 1)), height=str(round(c["h"], 1)),
                              **{"as": "geometry"})
            else:
                cell = ET.SubElement(root, "mxCell", id=c["id"], value=c["value"],
                                     style=c["style"], edge="1", parent="1")
                geom = ET.SubElement(cell, "mxGeometry", relative="1", **{"as": "geometry"})
                ET.SubElement(geom, "mxPoint", x=str(round(c["pts"][0][0], 1)),
                              y=str(round(c["pts"][0][1], 1)), **{"as": "sourcePoint"})
                ET.SubElement(geom, "mxPoint", x=str(round(c["pts"][-1][0], 1)),
                              y=str(round(c["pts"][-1][1], 1)), **{"as": "targetPoint"})
                if len(c["pts"]) > 2:
                    arr = ET.SubElement(geom, "Array", **{"as": "points"})
                    for px, py in c["pts"][1:-1]:
                        ET.SubElement(arr, "mxPoint", x=str(round(px, 1)), y=str(round(py, 1)))

        xml_str = minidom.parseString(ET.tostring(mxfile, encoding="utf-8")).toprettyxml(indent="  ", encoding="utf-8")
        with open(drawio_path, "wb") as f:
            f.write(xml_str)
        print(f"Saved: {png_path}, {pdf_path}, {drawio_path}")
        return out_img


# ============================================================================
# 1. CLASS DIAGRAM (Приложение А — Диаграмма классов подсистемы бронирования)
# ============================================================================
def build_class_diagram():
    W, H = 1520, 920
    c = StaticDiagramCanvas(W, H, "sb-class-booking", "Диаграмма классов")

    # Column X coordinates and widths (3 balanced columns matching reference PDF Fig. 2.3)
    c1x, c1w = 35, 395
    c2x, c2w = 560, 415
    c3x, c3w = 1090, 395

    # ---- COLUMN 1: Web & Error Handling ----
    b_base_ex = c.uml_class(
        c1x, 28, c1w,
        ["org.springframework.web::", "ResponseEntityExceptionHandler"],
        ["# logger : Log"],
        [
            "# handleExceptionInternal(ex : Exception,",
            "   body : Object, status : HttpStatus) : ResponseEntity",
        ],
        fill=EXT_FILL,
    )

    b_ex_hdl = c.uml_class(
        c1x, 222, c1w,
        ["securebooking::web::BookingExceptionHandler"],
        ["- slotSuggester : SlotSuggester"],
        [
            "+ «create» BookingExceptionHandler(suggester : SlotSuggester)",
            "+ handleConflict(ex : SlotConflictException) : ResponseEntity",
            "+ handleLimitExceeded(ex : LimitExceededException) : ResponseEntity",
        ],
        fill=APP_FILL,
    )

    b_ctrl = c.uml_class(
        c1x, 452, c1w,
        ["securebooking::web::BookingController"],
        [
            "- bookingService : BookingService",
            "- validator : SlotValidator",
        ],
        [
            "+ «create» BookingController(service : BookingService,",
            "   validator : SlotValidator)",
            "+ getFreeRooms(date : LocalDate, slot : TimeSlot) : List<RoomDto>",
            "+ createBooking(req : BookingRequest) : ResponseEntity",
            "+ cancelBooking(id : Long, principal : UserPrincipal) : ResponseEntity",
        ],
        fill=APP_FILL,
    )

    b_val = c.uml_class(
        c1x, 718, c1w,
        ["securebooking::booking::SlotValidator"],
        [
            "_+ WORK_START_HOUR : Integer = 8_",
            "_+ WORK_END_HOUR : Integer = 20_",
            "_+ MAX_HORIZON_DAYS : Integer = 30_",
        ],
        [
            "+ validateRange(date : LocalDate, slot : TimeSlot) : void",
            "+ isCancelAllowed(start : Instant, isAdmin : Boolean) : Boolean",
        ],
        fill=APP_FILL,
    )

    # ---- COLUMN 2: Core Booking Service & Crypto ----
    b_svc = c.uml_class(
        c2x, 28, c2w,
        ["securebooking::booking::BookingService"],
        [
            "_+ MAX_ACTIVE_BOOKINGS : Integer = 5_",
            "_+ CONFIRM_TIMEOUT_MIN : Integer = 30_",
            "- bookingRepo : BookingRepository",
            "- cryptoService : CryptoService",
            "- auditLogger : AuditLogService",
            "- clock : Clock",
        ],
        [
            "+ «create» BookingService(repo, crypto, audit, clock)",
            "+ findFreeRooms(date : LocalDate, slot : TimeSlot) : List<RoomDto>",
            "+ createBooking(cmd : CreateBookingCmd) : Booking",
            "+ confirmBooking(id : Long, adminId : Long) : Booking",
            "+ cancelBooking(id : Long, actor : UserPrincipal) : void",
            "+ suggestNearestSlots(roomId : Long, date : LocalDate) : List<TimeSlot>",
        ],
        fill=APP_FILL,
    )

    b_icrypto = c.uml_class(
        c2x, 385, c2w,
        ["securebooking::crypto::CryptoService"],
        [],
        [
            "+ encryptPersonalData(plain : PersonalData) : Ciphertext",
            "+ decryptPersonalData(cipher : Ciphertext) : PersonalData",
        ],
        fill=EXT_FILL,
        stereotype="interface",
    )

    b_vault = c.uml_class(
        c2x, 540, c2w,
        ["securebooking::crypto::VaultCryptoService"],
        [
            "_+ ALGORITHM : String = \"AES-256-GCM\"_",
            "- keyAlias : String",
            "- kmsClient : KmsVaultClient",
        ],
        [
            "+ «create» VaultCryptoService(client : KmsVaultClient, alias : String)",
            "+ encryptPersonalData(plain : PersonalData) : Ciphertext",
            "+ decryptPersonalData(cipher : Ciphertext) : PersonalData",
        ],
        fill=APP_FILL,
    )

    b_kms = c.uml_class(
        c2x, 748, c2w,
        ["vault::kms::KmsVaultClient"],
        ["- timeoutMs : Integer = 2000"],
        [
            "+ encrypt(keyId : String, data : Byte[]) : Byte[] {final}",
            "+ decrypt(keyId : String, cipher : Byte[]) : Byte[] {final}",
        ],
        fill=EXT_FILL,
    )

    # ---- COLUMN 3: Audit, Repositories & Domain Entity ----
    b_audit = c.uml_class(
        c3x, 28, c3w,
        ["securebooking::audit::AuditLogService"],
        ["- auditRepo : AuditLogRepository"],
        [
            "+ «create» AuditLogService(repo : AuditLogRepository)",
            "+ logCreated(bookingId : Long, userId : Long) : void",
            "+ logConfirmed(bookingId : Long, adminId : Long) : void",
            "+ logCancelled(bookingId : Long, actorId : Long) : void",
        ],
        fill=APP_FILL,
    )

    b_jpa = c.uml_class(
        c3x, 224, c3w,
        ["org.springframework.data::JpaRepository"],
        [],
        [
            "+ findById(id : Long) : Optional<T>",
            "+ save(entity : T) : T",
        ],
        fill=EXT_FILL,
        stereotype="interface",
    )

    b_repo = c.uml_class(
        c3x, 378, c3w,
        ["securebooking::booking::BookingRepository"],
        [],
        [
            "+ countActiveByUserId(userId : Long) : Long",
            "+ existsOverlappingSlot(roomId : Long, slot : TimeSlot) : Boolean",
            "+ findExpiredPending(before : Instant) : List<Booking>",
        ],
        fill=EXT_FILL,
        stereotype="interface",
    )

    b_entity = c.uml_class(
        c3x, 565, c3w,
        ["securebooking::booking::Booking"],
        [
            "- id : Long",
            "- roomId : Long",
            "- userId : Long",
            "- date : LocalDate",
            "- slot : TimeSlot",
            "- encryptedPii : Byte[]",
            "- status : BookingStatus = CREATED",
            "- createdAt : Instant",
        ],
        [
            "+ «create» Booking(roomId, userId, date, slot, encryptedPii)",
            "+ submitForConfirmation() : void",
            "+ confirm() : void",
            "+ cancel(now : Instant, isAdmin : Boolean) : void",
            "+ complete() : void",
        ],
        fill=APP_FILL,
    )

    # ==================== RELATIONSHIPS ====================
    # Helper centers
    def mid_x(box): return box[0] + box[2] / 2.0
    def mid_y(box): return box[1] + box[3] / 2.0
    def bot_y(box): return box[1] + box[3]
    def right_x(box): return box[0] + box[2]

    # 1. Generalization: BookingExceptionHandler --|> ResponseEntityExceptionHandler
    c.polyline([(mid_x(b_ex_hdl), b_ex_hdl[1]), (mid_x(b_base_ex), bot_y(b_base_ex))],
               end_marker="hollow_triangle")

    # 2. Generalization: BookingRepository --|> JpaRepository
    c.polyline([(mid_x(b_repo), b_repo[1]), (mid_x(b_jpa), bot_y(b_jpa))],
               end_marker="hollow_triangle")

    # 3. Interface Realization: VaultCryptoService ..|> CryptoService
    c.polyline([(mid_x(b_vault), b_vault[1]), (mid_x(b_icrypto), bot_y(b_icrypto))],
               dashed=True, end_marker="hollow_triangle")

    # 4. Aggregation: BookingController ◇─ BookingService
    c.polyline([
        (right_x(b_ctrl), b_ctrl[1] + 45),
        (495, b_ctrl[1] + 45),
        (495, b_svc[1] + 150),
        (b_svc[0], b_svc[1] + 150),
    ], start_marker="hollow_diamond", label="- bookingService", label_pos=(495, 328))

    # 5. Aggregation: BookingController ◇─ SlotValidator
    c.polyline([(mid_x(b_ctrl), bot_y(b_ctrl)), (mid_x(b_val), b_val[1])],
               start_marker="hollow_diamond", label="- validator", label_pos=(mid_x(b_ctrl) + 46, 682))

    # 6. Dependency <<use>>: BookingController ..> BookingExceptionHandler
    c.polyline([(mid_x(b_ctrl), b_ctrl[1]), (mid_x(b_ex_hdl), bot_y(b_ex_hdl))],
               dashed=True, end_marker="open", label="«use»", label_pos=(mid_x(b_ctrl) + 34, 412))

    # 7. Aggregation: BookingService ◇─ CryptoService
    c.polyline([(mid_x(b_svc), bot_y(b_svc)), (mid_x(b_icrypto), b_icrypto[1])],
               start_marker="hollow_diamond", label="- cryptoService", label_pos=(mid_x(b_svc) + 56, 355))

    # 8. Aggregation: VaultCryptoService ◇─ KmsVaultClient
    c.polyline([(mid_x(b_vault), bot_y(b_vault)), (mid_x(b_kms), b_kms[1])],
               start_marker="hollow_diamond", label="- kmsClient", label_pos=(mid_x(b_vault) + 48, 720))

    # 9. Aggregation: BookingService ◇─ AuditLogService
    c.polyline([(right_x(b_svc), b_audit[1] + 62), (b_audit[0], b_audit[1] + 62)],
               start_marker="hollow_diamond", label="- auditLogger", label_pos=(1032, b_audit[1] + 44))

    # 10. Aggregation: BookingService ◇─ BookingRepository
    c.polyline([
        (right_x(b_svc), b_svc[1] + 195),
        (1042, b_svc[1] + 195),
        (1042, b_repo[1] + 55),
        (b_repo[0], b_repo[1] + 55),
    ], start_marker="hollow_diamond", label="- bookingRepo", label_pos=(1042, 336))

    # 11. Dependency <<use>>: BookingRepository ..> Booking
    c.polyline([(mid_x(b_repo), bot_y(b_repo)), (mid_x(b_entity), b_entity[1])],
               dashed=True, end_marker="open", label="«use»", label_pos=(mid_x(b_repo) + 30, 526))

    # 12. Dependency <<use>>: BookingService ..> Booking
    c.polyline([
        (right_x(b_svc), b_svc[1] + 235),
        (1002, b_svc[1] + 235),
        (1002, b_entity[1] + 95),
        (b_entity[0], b_entity[1] + 95),
    ], dashed=True, end_marker="open", label="«use»", label_pos=(1046, 642))

    c.save("Приложение_А_Диаграмма_классов")


# ============================================================================
# 2. COMPONENT DIAGRAM (Приложение Б — Диаграмма компонентов подсистемы бронирования)
# ============================================================================
def build_component_diagram():
    W, H = 1480, 680
    c = StaticDiagramCanvas(W, H, "sb-component-booking", "Диаграмма компонентов")

    # Outer UML Frame
    c.uml_frame(20, 18, W - 40, H - 36, "Бронирование в системе SecureBooking", tab_w=310, tab_h=32)

    # 4 columns layout (mirroring reference PDF Fig. 2.4 with zero crossings!)
    # Column 1 (left): Browser, Reverse Proxy, TLS Certs
    x1, w1 = 56, 250
    c.component_box(x1, 108, w1, 96, "Веб-браузер\n(интерфейс расписания)",
                    ports=[(x1 + w1 / 2, 204)])
    c.component_box(x1, 310, w1, 96, "Обратный прокси\n(nginx, HTTPS / TLS)",
                    ports=[(x1 + w1 / 2, 310), (x1 + w1, 358), (x1 + w1 / 2, 406)])
    c.component_box(x1, 514, w1, 92, "Сертификаты TLS\n(fullchain.pem, privkey.pem)",
                    ports=[(x1 + w1 / 2, 514)])

    # Column 2: Config & Web Controller
    x2, w2 = 435, 265
    c.component_box(x2, 108, w2, 96, "Конфигурация правил и БД\n(application.yml, BR-01..BR-05)",
                    ports=[(x2 + w2 / 2, 204)])
    c.component_box(x2, 310, w2, 106, "Веб-контроллер бронирований\n(BookingController / MVC)",
                    ports=[(x2, 358), (x2 + w2 / 2, 310), (x2 + w2, 342), (x2 + w2, 384)])

    # Column 3: CryptoService, BookingService, AuditLogService
    x3, w3 = 835, 265
    c.component_box(x3, 46, w3, 86, "Криптосервис (KMS / Vault)\n(AES-256-GCM, ключи ПДн)",
                    ports=[(x3 + w3 / 2, 132)])
    c.component_box(x3, 210, w3, 108, "Сервис бронирования\nи транзакций (BookingService)",
                    ports=[(x3, 264), (x3 + w3 / 2, 210), (x3 + w3, 264), (x3 + w3 / 2, 318)])
    c.component_box(x3, 456, w3, 100, "Служба аудита бронирований\n(AuditLogService / SLF4J)",
                    ports=[(x3, 506), (x3 + w3 / 2, 456), (x3 + w3, 506)])

    # Column 4 (right): PostgreSQL 16 & Logback file log
    x4, w4 = 1215, 220
    c.component_box(x4, 198, w4, 120, "База данных\nPostgreSQL 16\n(booking, rooms, audit_log)",
                    ports=[(x4, 264)])
    c.component_box(x4, 446, w4, 110, "Системный журнал\nLogback\n(/var/log/securebooking)",
                    ports=[(x4, 506)])

    # ---- 6 Assembly connectors (lollipop - socket) ----
    # 1. Browser --(IHttpsBooking)-- nginx
    c.assembly_connector(x1 + w1 / 2, 209, x1 + w1 / 2, 305,
                         "IHttpsBooking", orientation="v", label_offset=(58, 0))
    # 2. nginx --(IHttpBookingApi)-- BookingController
    c.assembly_connector(x1 + w1 + 5, 358, x2 - 5, 358,
                         "IHttpBookingApi", orientation="h", label_offset=(0, -20))
    # 3. BookingController --(IBookingService)-- BookingService (routed cleanly via vertical bus)
    # Draw port-to-port path with horizontal assembly connector in middle gap
    x_bus1 = 768
    c._draw_segment(x2 + w2 + 5, 342, x_bus1, 342, lw=1.25)
    c._draw_segment(x_bus1, 342, x_bus1, 264, lw=1.25)
    c.assembly_connector(x_bus1, 264, x3 - 5, 264,
                         "IBookingService", orientation="h", label_offset=(-8, -22))
    # 4. BookingController --(IAuditService)-- AuditLogService
    c._draw_segment(x2 + w2 + 5, 384, x_bus1, 384, lw=1.25)
    c._draw_segment(x_bus1, 384, x_bus1, 506, lw=1.25)
    c.assembly_connector(x_bus1, 506, x3 - 5, 506,
                         "IAuditService", orientation="h", label_offset=(-6, 22))
    # 5. BookingService --(IBookingDB)-- PostgreSQL 16
    c.assembly_connector(x3 + w3 + 5, 264, x4 - 5, 264,
                         "IBookingDB", orientation="h", label_offset=(0, -20))
    # 6. AuditLogService --(ILogWriter)-- Logback
    c.assembly_connector(x3 + w3 + 5, 506, x4 - 5, 506,
                         "ILogWriter", orientation="h", label_offset=(0, -20))

    # ---- 4 Dashed dependencies between ports ----
    # 1. nginx ..> TLS Certificates
    c.polyline([(x1 + w1 / 2, 411), (x1 + w1 / 2, 509)], dashed=True, end_marker="open")
    # 2. BookingController ..> Config (application.yml)
    c.polyline([(x2 + w2 / 2, 305), (x2 + w2 / 2, 209)], dashed=True, end_marker="open")
    # 3. BookingService ..> CryptoService (KMS/Vault)
    c.polyline([(x3 + w3 / 2, 205), (x3 + w3 / 2, 137)], dashed=True, end_marker="open")
    # 4. BookingService ..> AuditLogService
    c.polyline([(x3 + w3 / 2, 323), (x3 + w3 / 2, 451)], dashed=True, end_marker="open")

    c.save("Приложение_Б_Диаграмма_компонентов")


# ============================================================================
# 3. DEPLOYMENT DIAGRAM (Приложение В — Диаграмма развёртывания подсистемы бронирования)
# ============================================================================
def build_deployment_diagram():
    W, H = 1480, 740
    c = StaticDiagramCanvas(W, H, "sb-deployment-booking", "Диаграмма развёртывания")

    # ==================== TOP: 2 ARTIFACT PACKAGES ====================
    # Left artifact: securebooking-host-config.tar.gz
    ax1, ay1, aw1, ah1 = 36, 24, 445, 365
    c.artifact_box(ax1, ay1, aw1, ah1, "«artifact» securebooking-host-config.tar.gz")

    # /etc/nginx folder
    c.folder_box(ax1 + 18, ay1 + 48, aw1 - 36, 152, "«folder» /etc/nginx")
    c.file_box(ax1 + 34, ay1 + 92, 165, 62, "file", "securebooking.conf")
    c.folder_box(ax1 + 216, ay1 + 82, 195, 104, "«folder» ssl")
    c.file_box(ax1 + 232, ay1 + 116, 163, 56, "file", "fullchain.pem")

    # /etc/securebooking folder
    c.folder_box(ax1 + 18, ay1 + 218, aw1 - 36, 128, "«folder» /etc/securebooking")
    c.file_box(ax1 + 34, ay1 + 258, 175, 66, "file", "securebooking.env")
    c.file_box(ax1 + 232, ay1 + 258, 175, 66, "file", "securebooking.service")

    # Right artifact: securebooking.jar
    ax2, ay2, aw2, ah2 = 520, 24, 924, 365
    c.artifact_box(ax2, ay2, aw2, ah2, "«artifact» securebooking.jar")

    # BOOT-INF/classes folder
    fx1, fy1, fw1, fh1 = ax2 + 18, ay2 + 48, 385, 298
    c.folder_box(fx1, fy1, fw1, fh1, "«folder» BOOT-INF/classes")
    c.file_box(fx1 + 16, fy1 + 38, 168, 56, "file", "application.yml")
    c.file_box(fx1 + 200, fy1 + 38, 168, 56, "file", "booking.html")

    # Nested folder by/bsuir/securebooking
    c.folder_box(fx1 + 16, fy1 + 108, fw1 - 32, 174, "«folder» by/bsuir/securebooking")
    c.file_box(fx1 + 34, fy1 + 144, fw1 - 68, 48, "file", "db/migration/V1__init.sql")
    c.file_box(fx1 + 34, fy1 + 204, 152, 60, "file", "web/*.class")
    c.file_box(fx1 + 198, fy1 + 204, 152, 60, "file", "booking/*.class")

    # BOOT-INF/lib folder
    fx2, fy2, fw2, fh2 = ax2 + 422, ay2 + 48, 484, 298
    c.folder_box(fx2, fy2, fw2, fh2, "«folder» BOOT-INF/lib")
    c.file_box(fx2 + 18, fy2 + 42, 212, 58, "library", "spring-web-mvc.jar")
    c.file_box(fx2 + 252, fy2 + 42, 212, 58, "library", "vault-kms-crypto.jar")
    c.file_box(fx2 + 18, fy2 + 152, 212, 58, "library", "flyway-core.jar")
    c.gear_library_icon(fx2 + 358, fy2 + 178, "postgresql + logback.jar")

    # ==================== BOTTOM: 3 MANIFESTED COMPONENTS ====================
    cy = 588
    ch = 92
    cw = 250
    cx1, cx2, cx3 = 186, 650, 1115

    c.component_box(cx1, cy, cw, ch, "BookingWebLayer", stereotype="component",
                    ports=[(cx1, cy + ch / 2), (cx1 + cw, cy + ch / 2)])
    c.component_box(cx2, cy, cw, ch, "BookingCoreService", stereotype="component",
                    ports=[(cx2, cy + ch / 2), (cx2 + cw, cy + ch / 2)])
    c.component_box(cx3, cy, cw, ch, "AuditLogService", stereotype="component",
                    ports=[(cx3, cy + ch / 2)])

    # Provided interface IBookingPage on left of BookingWebLayer
    c.lollipop_provided(cx1 - 5, cy + ch / 2, cx1 - 88, cy + ch / 2,
                        "IBookingPage", label_offset=(0, -18))

    # Assembly connectors between components
    c.assembly_connector(cx1 + cw + 5, cy + ch / 2, cx2 - 5, cy + ch / 2,
                         "IBookingService", orientation="h", label_offset=(0, -20))
    c.assembly_connector(cx2 + cw + 5, cy + ch / 2, cx3 - 5, cy + ch / 2,
                         "IAuditLog", orientation="h", label_offset=(0, -20))

    # ==================== 5 <<manifest>> ARROWS ====================
    # 1. host-config.tar.gz -> BookingWebLayer
    c.polyline([(225, ay1 + ah1), (cx1 + 88, cy)], dashed=True, end_marker="open",
               label="«manifest»", label_pos=(242, 488))
    # 2. web/*.class & booking.html -> BookingWebLayer
    c.polyline([(fx1 + 110, fy1 + 264), (cx1 + 190, cy)], dashed=True, end_marker="open",
               label="«manifest»", label_pos=(498, 476))
    # 3. booking/*.class & V1__init.sql -> BookingCoreService
    c.polyline([(fx1 + 274, fy1 + 264), (cx2 + 125, cy)], dashed=True, end_marker="open",
               label="«manifest»", label_pos=(795, 488))
    # 4. BOOT-INF/lib (spring-web-mvc, vault-kms-crypto, flyway) -> BookingCoreService
    c.polyline([(fx2 + 124, fy2 + 210), (cx2 + 185, cy)], dashed=True, end_marker="open",
               label="«manifest»", label_pos=(942, 464))
    # 5. postgresql + logback.jar -> AuditLogService
    c.polyline([(fx2 + 358, fy2 + 252), (cx3 + 125, cy)], dashed=True, end_marker="open",
               label="«manifest»", label_pos=(1268, 488))

    c.save("Приложение_В_Диаграмма_развертывания")


# ============================================================================
# 4. XML + RENDERED CLASS DIAGRAM PREVIEW (matching reference PDF Fig. 2.2)
# ============================================================================
def build_xml_preview():
    drawio_path = os.path.join(OUT_DIR, "Приложение_А_Диаграмма_классов.drawio")
    png_path = os.path.join(OUT_DIR, "Приложение_А_Диаграмма_классов.png")
    with open(drawio_path, "r", encoding="utf-8") as f:
        lines = [ln.rstrip("\r\n") for ln in f.readlines()[:34]]

    W, H = 2200, 1020
    img = Image.new("RGB", (W, H), "#1e1e1e")
    d = ImageDraw.Draw(img)

    d.rectangle([0, 0, W, 54], fill="#252526")
    d.line([0, 54, W, 54], fill="#3c3c3c", width=2)
    d.line([1110, 0, 1110, H], fill="#3c3c3c", width=2)

    ui_font = r"C:\Windows\Fonts\segoeui.ttf"
    f_hdr = ImageFont.truetype(ui_font if os.path.exists(ui_font) else FONT_REG, 22)
    f_sub = ImageFont.truetype(ui_font if os.path.exists(ui_font) else FONT_REG, 17)
    f_code = ImageFont.truetype(FONT_MONO if os.path.exists(FONT_MONO) else FONT_REG, 18)

    d.text((24, 14), "Приложение_А_Диаграмма_классов.drawio", fill="#e0e0e0", font=f_hdr)
    d.text((1134, 14), "Приложение_А_Диаграмма_классов.pdf / .png", fill="#e0e0e0", font=f_hdr)

    d.rectangle([0, 55, 1109, 88], fill="#1e1e1e")
    d.text((24, 60), "docs > uml > Приложение_А_Диаграмма_классов.drawio", fill="#9aa0a6", font=f_sub)

    y = 98
    line_h = 26
    for idx, line in enumerate(lines, 1):
        shown = line if len(line) <= 78 else line[:75] + "..."
        d.text((18, y), f"{idx:2d}", fill="#6e7681", font=f_code)
        color = "#d4d4d4"
        st = shown.lstrip()
        if st.startswith("<?xml"):
            color = "#808080"
        elif st.startswith("</") or st.startswith("<mxfile") or st.startswith("<diagram") or st.startswith("<mxGraphModel") or st.startswith("<root"):
            color = "#569cd6"
        elif st.startswith("<mxCell"):
            color = "#9cdcfe"
        elif st.startswith("<mxGeometry"):
            color = "#ce9178"
        d.text((62, y), shown, fill=color, font=f_code)
        y += line_h

    d.rectangle([1130, 74, W - 20, H - 20], fill="#ffffff", outline="#444444", width=1)
    uc_img = Image.open(png_path).convert("RGB")
    box_w = (W - 20) - 1130 - 24
    box_h = (H - 20) - 74 - 24
    scale = min(box_w / uc_img.width, box_h / uc_img.height)
    nw, nh = int(uc_img.width * scale), int(uc_img.height * scale)
    uc_resized = uc_img.resize((nw, nh), Image.Resampling.LANCZOS)
    px = 1130 + ((W - 20 - 1130) - nw) // 2
    py = 74 + ((H - 20 - 74) - nh) // 2
    img.paste(uc_resized, (px, py))

    out_path = os.path.join(OUT_DIR, "xml_preview.png")
    img.save(out_path, "PNG", dpi=(300, 300))
    print(f"Saved: {out_path}")


if __name__ == "__main__":
    build_class_diagram()
    build_component_diagram()
    build_deployment_diagram()
    build_xml_preview()
    print("All 3 Lab 6 static UML diagrams + XML preview generated successfully!")
