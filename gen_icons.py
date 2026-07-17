#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gen_icons.py
------------
用於產生「探索大阪」PWA 所需的各尺寸 icon 圖檔。

使用方式：
    pip install pillow
    python3 gen_icons.py

執行後會在 ./icons 資料夾內產生下列檔案：
    icon-72.png
    icon-96.png
    icon-128.png
    icon-144.png
    icon-152.png
    icon-192.png
    icon-384.png
    icon-512.png
    icon-maskable-192.png
    icon-maskable-512.png

圖示設計：粉紫漸層背景 + 簡化版鳥居（torii gate）圖形，
呼應網站主色調（pink-600 / purple-900）。
"""

import os
import math
from PIL import Image, ImageDraw

# 輸出資料夾
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")

# 一般用途 icon 尺寸（manifest.json 使用）
ICON_SIZES = [72, 96, 128, 144, 152, 192, 384, 512]

# maskable icon 尺寸（Android 自適應圖示，需要保留安全邊界）
MASKABLE_SIZES = [192, 512]

# 主題色
COLOR_TOP = (219, 39, 119)      # pink-600
COLOR_BOTTOM = (88, 28, 135)    # purple-900
COLOR_TORII = (253, 242, 248)   # 近白的粉色，用於鳥居主體
COLOR_TORII_SHADOW = (240, 171, 199)  # 淡粉，作為鳥居陰影/描邊


def make_gradient_background(size: int) -> Image.Image:
    """建立由上到下的粉->紫漸層正方形背景。"""
    base = Image.new("RGB", (size, size), COLOR_TOP)
    top_r, top_g, top_b = COLOR_TOP
    bot_r, bot_g, bot_b = COLOR_BOTTOM
    pixels = base.load()
    for y in range(size):
        t = y / max(size - 1, 1)
        r = int(top_r + (bot_r - top_r) * t)
        g = int(top_g + (bot_g - top_g) * t)
        b = int(top_b + (bot_b - top_b) * t)
        for x in range(size):
            pixels[x, y] = (r, g, b)
    return base


def draw_torii(draw: ImageDraw.ImageDraw, size: int, scale: float = 1.0):
    """
    在畫布中央繪製簡化版鳥居（torii gate）圖形，
    呼應原網站 nav bar 使用的鳥居意象 icon。
    scale: 圖形佔畫布比例，用於 maskable icon 需要縮小以保留安全區域。
    """
    cx = size / 2
    cy = size / 2

    unit = size * 0.34 * scale  # 基本單位長度

    # 兩根柱子
    pillar_w = unit * 0.16
    pillar_h = unit * 1.55
    pillar_gap = unit * 1.15

    left_x = cx - pillar_gap / 2
    right_x = cx + pillar_gap / 2
    top_y = cy - unit * 0.55
    bottom_y = top_y + pillar_h

    # 柱子（略帶弧度感，使用矩形加圓角模擬）
    for px in (left_x, right_x):
        draw.rounded_rectangle(
            [px - pillar_w / 2, top_y, px + pillar_w / 2, bottom_y],
            radius=pillar_w * 0.3,
            fill=COLOR_TORII,
        )

    # 上方橫梁（笠木，最上層，兩端微翹）
    beam1_y = top_y - unit * 0.18
    beam1_h = unit * 0.20
    beam1_x0 = cx - unit * 0.95
    beam1_x1 = cx + unit * 0.95
    draw.rounded_rectangle(
        [beam1_x0, beam1_y, beam1_x1, beam1_y + beam1_h],
        radius=beam1_h * 0.5,
        fill=COLOR_TORII,
    )
    # 兩端翹起的小三角，營造鳥居上揚的意象
    tip = unit * 0.18
    draw.polygon(
        [
            (beam1_x0, beam1_y + beam1_h * 0.15),
            (beam1_x0 - tip, beam1_y - tip * 0.5),
            (beam1_x0 + beam1_h * 0.6, beam1_y + beam1_h * 0.15),
        ],
        fill=COLOR_TORII,
    )
    draw.polygon(
        [
            (beam1_x1, beam1_y + beam1_h * 0.15),
            (beam1_x1 + tip, beam1_y - tip * 0.5),
            (beam1_x1 - beam1_h * 0.6, beam1_y + beam1_h * 0.15),
        ],
        fill=COLOR_TORII,
    )

    # 下方橫梁（島木，第二層，較短且較粗）
    beam2_y = beam1_y + beam1_h + unit * 0.14
    beam2_h = unit * 0.16
    beam2_x0 = cx - unit * 0.72
    beam2_x1 = cx + unit * 0.72
    draw.rounded_rectangle(
        [beam2_x0, beam2_y, beam2_x1, beam2_y + beam2_h],
        radius=beam2_h * 0.3,
        fill=COLOR_TORII_SHADOW,
    )

    # 中央額束（連接兩根柱子的小橫條）
    mid_y = cy + unit * 0.15
    mid_h = unit * 0.10
    draw.rectangle(
        [left_x + pillar_w / 2 - unit * 0.05, mid_y,
         right_x - pillar_w / 2 + unit * 0.05, mid_y + mid_h],
        fill=COLOR_TORII_SHADOW,
    )


def build_icon(size: int, maskable: bool = False) -> Image.Image:
    img = make_gradient_background(size)
    draw = ImageDraw.Draw(img)
    # maskable icon 需保留約 20% 安全邊界，因此圖形縮小繪製
    scale = 0.72 if maskable else 1.0
    draw_torii(draw, size, scale=scale)
    return img


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for size in ICON_SIZES:
        icon = build_icon(size, maskable=False)
        path = os.path.join(OUTPUT_DIR, f"icon-{size}.png")
        icon.save(path, "PNG")
        print(f"已產生: {path}")

    for size in MASKABLE_SIZES:
        icon = build_icon(size, maskable=True)
        path = os.path.join(OUTPUT_DIR, f"icon-maskable-{size}.png")
        icon.save(path, "PNG")
        print(f"已產生: {path}")

    print("\n所有 icon 已產生完成！請確認 manifest.json 中的路徑對應正確。")


if __name__ == "__main__":
    main()
