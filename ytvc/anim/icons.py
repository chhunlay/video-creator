"""Flat icons drawn in code. Each draws inside a 200 x 200 box centred on (0, 0); `icon()` places and sizes it."""
import math

from .draw import (BLUE, GREEN, GREY, NAVY, ORANGE, PURPLE, RED, SKIN, WHITE, YELLOW, circle, fill, poly, rrect,
                   shade, stroke)

GOLD = (0.98, 0.76, 0.20)
BROWN = (0.55, 0.36, 0.24)
CREAM = (0.98, 0.95, 0.88)


def _coin(c, x=0, y=0, r=80):
    circle(c, x, y + 8, r)
    fill(c, shade(GOLD, 0.78))
    circle(c, x, y, r)
    fill(c, GOLD)
    circle(c, x, y, r * 0.72)
    fill(c, (1.0, 0.85, 0.35))
    _dollar(c, x, y, r * 0.55)


def _dollar(c, x, y, h, col=(0.80, 0.55, 0.10)):
    c.move_to(x + h * 0.45, y - h * 0.5)
    c.curve_to(x + h * 0.2, y - h * 0.75, x - h * 0.55, y - h * 0.65, x - h * 0.45, y - h * 0.25)
    c.curve_to(x - h * 0.35, y + h * 0.05, x + h * 0.45, y - h * 0.05, x + h * 0.45, y + h * 0.3)
    c.curve_to(x + h * 0.45, y + h * 0.7, x - h * 0.3, y + h * 0.75, x - h * 0.5, y + h * 0.45)
    c.move_to(x, y - h * 0.9)
    c.line_to(x, y + h * 0.9)
    stroke(c, col, h * 0.2)


def coin(c):
    _coin(c)


def cash(c):
    for k, dy in enumerate((24, 0)):
        rrect(c, -95, -55 + dy, 190, 110, 14)
        fill(c, shade(GREEN, 0.85 if k == 0 else 1.0))
    rrect(c, -80, -42, 160, 84, 10)
    fill(c, (0.55, 0.85, 0.55))
    circle(c, 0, 0, 30)
    fill(c, GREEN)
    _dollar(c, 0, 0, 22, WHITE)


def bank(c):
    poly(c, [(-100, -40), (0, -100), (100, -40)])
    fill(c, BLUE)
    c.rectangle(-90, -40, 180, 16)
    fill(c, shade(BLUE, 0.8))
    for x in (-66, -22, 22, 66):
        c.rectangle(x - 12, -20, 24, 90)
        fill(c, CREAM)
    rrect(c, -100, 72, 200, 26, 6)
    fill(c, shade(BLUE, 0.8))
    circle(c, 0, -62, 14)
    fill(c, GOLD)


def house(c):
    c.rectangle(-70, -20, 140, 110)
    fill(c, (0.98, 0.88, 0.72))
    poly(c, [(-95, -10), (0, -95), (95, -10)])
    fill(c, RED)
    rrect(c, -20, 30, 40, 60, 6)
    fill(c, BROWN)
    for x in (-55, 30):
        c.rectangle(x, 0, 26, 26)
        fill(c, (0.60, 0.82, 0.98))


def car(c):
    poly(c, [(-60, -20), (-35, -65), (40, -65), (65, -20)])
    fill(c, shade(RED, 0.9))
    for x0, x1 in ((-45, -5), (5, 50)):
        poly(c, [(x0, -24), (x0 + 10, -55), (x1 - 10, -55), (x1, -24)])
        fill(c, (0.70, 0.88, 1.0))
    rrect(c, -95, -25, 190, 60, 22)
    fill(c, RED)
    for x in (-55, 55):
        circle(c, x, 38, 24)
        fill(c, NAVY)
        circle(c, x, 38, 10)
        fill(c, GREY)


def shop(c):
    c.rectangle(-80, -20, 160, 110)
    fill(c, CREAM)
    for i in range(6):
        poly(c, [(-90 + i * 30, -60), (-60 + i * 30, -60), (-60 + i * 30, -20), (-90 + i * 30, -20)])
        fill(c, RED if i % 2 == 0 else WHITE)
        c.arc(-75 + i * 30, -20, 15, 0, math.pi)
        fill(c, RED if i % 2 == 0 else WHITE)
    rrect(c, -95, -75, 190, 20, 6)
    fill(c, shade(RED, 0.8))
    rrect(c, -60, 15, 50, 75, 4)
    fill(c, (0.60, 0.82, 0.98))
    rrect(c, 10, 15, 50, 40, 4)
    fill(c, (0.60, 0.82, 0.98))


def card(c):
    rrect(c, -95, -60, 190, 120, 16)
    fill(c, PURPLE)
    c.rectangle(-95, -35, 190, 24)
    fill(c, NAVY)
    rrect(c, -75, 5, 40, 30, 6)
    fill(c, GOLD)
    for i in range(3):
        rrect(c, -15 + i * 32, 20, 24, 10, 4)
        fill(c, WHITE, 0.8)


def phone(c):
    rrect(c, -55, -95, 110, 190, 20)
    fill(c, NAVY)
    rrect(c, -45, -75, 90, 145, 8)
    fill(c, (0.60, 0.82, 0.98))
    circle(c, 0, 82, 7)
    fill(c, GREY)
    rrect(c, -30, -50, 60, 14, 5)
    fill(c, WHITE)
    rrect(c, -30, -26, 40, 14, 5)
    fill(c, WHITE)


def _person(c, x, y, s, col):
    circle(c, x, y - 40 * s, 30 * s)
    fill(c, SKIN)
    c.move_to(x - 55 * s, y + 70 * s)
    c.curve_to(x - 55 * s, y - 15 * s, x + 55 * s, y - 15 * s, x + 55 * s, y + 70 * s)
    c.close_path()
    fill(c, col)


def person(c):
    _person(c, 0, -10, 1.3, BLUE)


def people(c):
    _person(c, -50, 5, 0.95, GREEN)
    _person(c, 50, 5, 0.95, ORANGE)
    _person(c, 0, -5, 1.1, BLUE)


def _axes(c):
    c.move_to(-85, -85)
    c.line_to(-85, 85)
    c.line_to(90, 85)
    stroke(c, NAVY, 10)


def chart_up(c):
    _axes(c)
    for i, h in enumerate((40, 70, 110, 150)):
        rrect(c, -65 + i * 40, 75 - h, 28, h, 6)
        fill(c, GREEN if i == 3 else (0.60, 0.82, 0.62))
    c.move_to(-65, 20)
    c.line_to(-15, -10)
    c.line_to(20, 5)
    c.line_to(70, -60)
    stroke(c, RED, 10)
    poly(c, [(85, -80), (50, -70), (78, -45)])
    fill(c, RED)


def chart_down(c):
    _axes(c)
    for i, h in enumerate((150, 110, 70, 40)):
        rrect(c, -65 + i * 40, 75 - h, 28, h, 6)
        fill(c, RED if i == 3 else (0.96, 0.66, 0.62))
    c.move_to(-65, -60)
    c.line_to(-15, -20)
    c.line_to(20, -35)
    c.line_to(70, 25)
    stroke(c, NAVY, 10)
    poly(c, [(85, 45), (78, 8), (52, 32)])
    fill(c, NAVY)


def clock(c):
    circle(c, 0, 0, 90)
    fill(c, BLUE)
    circle(c, 0, 0, 72)
    fill(c, WHITE)
    for k in range(12):
        a = k * math.pi / 6
        c.move_to(math.cos(a) * 58, math.sin(a) * 58)
        c.line_to(math.cos(a) * 66, math.sin(a) * 66)
    stroke(c, NAVY, 5)
    c.move_to(0, 0)
    c.line_to(0, -48)
    c.move_to(0, 0)
    c.line_to(34, 14)
    stroke(c, NAVY, 9)
    circle(c, 0, 0, 8)
    fill(c, RED)


def piggy(c):
    pink = (0.97, 0.62, 0.70)
    for x in (-45, 35):
        rrect(c, x - 12, 40, 24, 45, 8)
        fill(c, shade(pink, 0.85))
    c.save()
    c.scale(1.2, 1)
    circle(c, 0, 0, 72)
    c.restore()
    fill(c, pink)
    poly(c, [(-45, -55), (-20, -95), (-5, -60)])
    fill(c, shade(pink, 0.85))
    rrect(c, 70, -20, 30, 38, 12)
    fill(c, shade(pink, 0.85))
    circle(c, 80, -5, 4)
    circle(c, 90, -5, 4)
    fill(c, NAVY)
    circle(c, 40, -25, 7)
    fill(c, NAVY)
    rrect(c, -25, -68, 50, 10, 4)
    fill(c, NAVY)
    _coin(c, 0, -90, 22)


def gold(c):
    for x, y in ((-50, 30), (50, 30), (0, -30)):
        poly(c, [(x - 50, y + 30), (x - 35, y - 25), (x + 35, y - 25), (x + 50, y + 30)])
        fill(c, GOLD)
        poly(c, [(x - 35, y - 25), (x - 25, y - 15), (x + 25, y - 15), (x + 35, y - 25)])
        fill(c, (1.0, 0.88, 0.45))


def shield(c):
    c.move_to(0, -95)
    c.curve_to(40, -70, 70, -70, 85, -70)
    c.curve_to(85, 20, 50, 70, 0, 95)
    c.curve_to(-50, 70, -85, 20, -85, -70)
    c.curve_to(-70, -70, -40, -70, 0, -95)
    c.close_path()
    fill(c, BLUE)
    c.move_to(-35, 0)
    c.line_to(-8, 28)
    c.line_to(40, -28)
    stroke(c, WHITE, 16)


def lock(c):
    c.arc(0, -25, 48, math.pi, 0)
    c.line_to(48, 0)
    c.move_to(-48, 0)
    c.line_to(-48, -25)
    stroke(c, GREY, 18)
    rrect(c, -75, -10, 150, 105, 18)
    fill(c, GOLD)
    circle(c, 0, 30, 14)
    fill(c, NAVY)
    c.rectangle(-6, 30, 12, 30)
    fill(c, NAVY)


def question(c):
    circle(c, 0, 0, 90)
    fill(c, PURPLE)
    c.arc(0, -25, 32, math.pi * 1.05, math.pi * 2.3)
    c.line_to(0, 22)
    stroke(c, WHITE, 18)
    circle(c, 0, 55, 11)
    fill(c, WHITE)


def idea(c):
    circle(c, 0, -25, 62)
    fill(c, YELLOW)
    rrect(c, -30, 30, 60, 22, 6)
    fill(c, GREY)
    rrect(c, -24, 56, 48, 18, 6)
    fill(c, shade(GREY, 0.8))
    for k in range(7):
        a = math.pi + k * math.pi / 6
        c.move_to(math.cos(a) * 78, -25 + math.sin(a) * 78)
        c.line_to(math.cos(a) * 96, -25 + math.sin(a) * 96)
    stroke(c, YELLOW, 8)
    c.move_to(-15, 5)
    c.line_to(0, -25)
    c.line_to(15, 5)
    stroke(c, ORANGE, 6)


def globe(c):
    circle(c, 0, 0, 90)
    fill(c, BLUE)
    for pts in (((-60, -50), (-10, -70), (10, -30), (-20, 0), (-55, -10)),
                ((20, 10), (70, 0), (60, 55), (25, 60)), ((-50, 30), (-20, 40), (-30, 75))):
        poly(c, pts)
        fill(c, GREEN)
    circle(c, 0, 0, 90)
    stroke(c, shade(BLUE, 0.7), 6)


def factory(c):
    poly(c, [(-95, 90), (-95, -10), (-45, 20), (-45, -10), (5, 20), (5, -10), (55, 20), (55, 90)])
    fill(c, GREY)
    c.rectangle(55, -55, 30, 145)
    fill(c, shade(GREY, 0.8))
    for x in (-75, -25, 25):
        c.rectangle(x, 40, 26, 22)
        fill(c, YELLOW)
    for k, r in enumerate((13, 17, 21)):
        circle(c, 72 + k * 8, -64 - k * 18, r)
        fill(c, (0.85, 0.87, 0.9), 0.9)


def briefcase(c):
    rrect(c, -35, -75, 70, 40, 12)
    stroke(c, BROWN, 14)
    rrect(c, -95, -45, 190, 130, 16)
    fill(c, BROWN)
    c.rectangle(-95, 0, 190, 10)
    fill(c, shade(BROWN, 0.8))
    rrect(c, -16, -8, 32, 26, 5)
    fill(c, GOLD)


def school(c):
    poly(c, [(-100, -20), (0, -70), (100, -20), (0, 30)])
    fill(c, NAVY)
    c.move_to(-55, 0)
    c.line_to(-55, 50)
    c.curve_to(-30, 75, 30, 75, 55, 50)
    c.line_to(55, 0)
    fill(c, shade(NAVY, 1.4))
    c.move_to(75, -12)
    c.line_to(75, 60)
    stroke(c, GOLD, 7)
    circle(c, 75, 66, 12)
    fill(c, GOLD)


def heart(c):
    c.move_to(0, 85)
    c.curve_to(-120, 0, -80, -100, 0, -45)
    c.curve_to(80, -100, 120, 0, 0, 85)
    c.close_path()
    fill(c, RED)


def warning(c):
    poly(c, [(0, -90), (95, 80), (-95, 80)])
    fill(c, YELLOW)
    rrect(c, -10, -35, 20, 70, 8)
    fill(c, NAVY)
    circle(c, 0, 58, 11)
    fill(c, NAVY)


def check(c):
    circle(c, 0, 0, 90)
    fill(c, GREEN)
    c.move_to(-42, 2)
    c.line_to(-12, 34)
    c.line_to(45, -30)
    stroke(c, WHITE, 20)


def cross(c):
    circle(c, 0, 0, 90)
    fill(c, RED)
    for a, b in (((-35, -35), (35, 35)), ((35, -35), (-35, 35))):
        c.move_to(*a)
        c.line_to(*b)
    stroke(c, WHITE, 20)


def cart(c):
    c.move_to(-95, -70)
    c.line_to(-65, -70)
    c.line_to(-40, 40)
    c.line_to(70, 40)
    stroke(c, NAVY, 12)
    poly(c, [(-60, -45), (90, -45), (75, 20), (-45, 20)])
    fill(c, ORANGE)
    for x in (-25, 55):
        circle(c, x, 68, 16)
        fill(c, NAVY)


def gift(c):
    rrect(c, -80, -20, 160, 105, 8)
    fill(c, RED)
    rrect(c, -90, -50, 180, 38, 8)
    fill(c, shade(RED, 0.85))
    c.rectangle(-14, -50, 28, 135)
    fill(c, GOLD)
    for s in (-1, 1):
        c.save()
        c.translate(s * 26, -64)
        c.scale(1.4, 0.8)
        circle(c, 0, 0, 20)
        c.restore()
        stroke(c, GOLD, 9)


def plane(c):
    c.save()
    c.rotate(-0.5)
    rrect(c, -95, -16, 190, 32, 16)
    fill(c, WHITE)
    poly(c, [(-15, -10), (25, -10), (-25, -85), (-45, -85)])
    poly(c, [(-15, 10), (25, 10), (-25, 85), (-45, 85)])
    poly(c, [(-90, -5), (-65, -5), (-80, -45), (-95, -45)])
    fill(c, BLUE)
    c.restore()


def document(c):
    poly(c, [(-70, -95), (40, -95), (75, -60), (75, 95), (-70, 95)])
    fill(c, WHITE)
    poly(c, [(40, -95), (75, -60), (40, -60)])
    fill(c, GREY)
    for i, w in enumerate((100, 110, 80, 110, 60)):
        rrect(c, -50, -55 + i * 28, w, 10, 4)
        fill(c, (0.70, 0.76, 0.84))
    poly(c, [(-70, -95), (40, -95), (75, -60), (75, 95), (-70, 95)])
    stroke(c, NAVY, 6)


def calendar(c):
    rrect(c, -85, -70, 170, 160, 14)
    fill(c, WHITE)
    rrect(c, -85, -70, 170, 45, 14)
    c.rectangle(-85, -45, 170, 20)
    fill(c, RED)
    for x in (-45, 45):
        rrect(c, x - 7, -90, 14, 36, 6)
        fill(c, NAVY)
    for r in range(3):
        for k in range(4):
            rrect(c, -65 + k * 36, -10 + r * 32, 24, 20, 4)
            fill(c, BLUE if (r, k) == (1, 2) else (0.80, 0.85, 0.92))


def percent(c):
    circle(c, 0, 0, 90)
    fill(c, ORANGE)
    c.move_to(40, -45)
    c.line_to(-40, 45)
    stroke(c, WHITE, 14)
    circle(c, -32, -32, 17)
    circle(c, 32, 32, 17)
    stroke(c, WHITE, 11)


def fire(c):
    c.move_to(0, -95)
    c.curve_to(70, -30, 80, 30, 50, 70)
    c.curve_to(25, 100, -25, 100, -50, 70)
    c.curve_to(-80, 30, -55, -20, -30, -40)
    c.curve_to(-25, -10, -10, 0, 0, -95)
    c.close_path()
    fill(c, ORANGE)
    c.move_to(0, -20)
    c.curve_to(35, 15, 35, 60, 15, 78)
    c.curve_to(5, 85, -20, 85, -28, 70)
    c.curve_to(-40, 40, -15, 20, 0, -20)
    fill(c, YELLOW)


def tree(c):
    rrect(c, -14, 0, 28, 95, 8)
    fill(c, BROWN)
    for x, y, r in ((0, -40, 60), (-45, -5, 42), (45, -5, 42)):
        circle(c, x, y, r)
        fill(c, GREEN)


def star(c):
    pts = []
    for k in range(10):
        r = 95 if k % 2 == 0 else 40
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((math.cos(a) * r, math.sin(a) * r + 8))
    poly(c, pts)
    fill(c, YELLOW)


def _flame(c, x, y, h):
    for size, col in ((1.0, ORANGE), (0.6, YELLOW)):
        k = h * size
        c.move_to(x, y - k)
        c.curve_to(x + k * 0.55, y - k * 0.35, x + k * 0.4, y, x, y)
        c.curve_to(x - k * 0.4, y, x - k * 0.55, y - k * 0.35, x, y - k)
        fill(c, col)


def candle(c):
    circle(c, 0, -58, 42)
    fill(c, YELLOW, 0.25)
    rrect(c, -20, -20, 40, 90, 6)
    fill(c, CREAM)
    rrect(c, -20, -20, 14, 38, 6)
    fill(c, shade(CREAM, 0.88))
    c.move_to(0, -20)
    c.line_to(0, -34)
    stroke(c, NAVY, 5)
    _flame(c, 0, -30, 60)
    circle(c, 68, 72, 15)
    stroke(c, shade(GOLD, 0.8), 9)
    rrect(c, -70, 62, 140, 24, 12)
    fill(c, GOLD)


def lamp(c):
    circle(c, 0, -30, 68)
    fill(c, YELLOW, 0.25)
    poly(c, [(-34, 25), (34, 25), (50, -60), (-50, -60)])
    fill(c, (0.99, 0.93, 0.70))
    _flame(c, 0, 18, 55)
    poly(c, [(-34, 25), (34, 25), (50, -60), (-50, -60)])
    stroke(c, NAVY, 8)
    poly(c, [(-60, -60), (60, -60), (0, -95)])
    fill(c, NAVY)
    rrect(c, -10, 25, 20, 55, 4)
    fill(c, NAVY)
    rrect(c, -45, 76, 90, 18, 8)
    fill(c, NAVY)


def ship(c):
    for x in (-38, 34):
        c.move_to(x, 40)
        c.line_to(x, -90)
        stroke(c, BROWN, 8)
    for x, y, w, h in ((-38, -82, 52, 44), (-38, -32, 64, 52), (34, -72, 48, 40), (34, -26, 58, 46)):
        c.move_to(x - w / 2, y)
        c.line_to(x + w / 2, y)
        c.curve_to(x + w / 2 + 12, y + h * 0.5, x + w / 2 + 6, y + h * 0.8, x + w / 2, y + h)
        c.line_to(x - w / 2, y + h)
        c.curve_to(x - w / 2 + 12, y + h * 0.7, x - w / 2 + 10, y + h * 0.3, x - w / 2, y)
        fill(c, CREAM)
    poly(c, [(-95, 32), (95, 26), (66, 84), (-66, 84)])
    fill(c, BROWN)
    poly(c, [(-95, 32), (95, 26), (89, 40), (-91, 44)])
    fill(c, GOLD)


def letter(c):
    rrect(c, -92, -62, 184, 124, 10)
    fill(c, CREAM)
    c.move_to(-88, 56)
    c.line_to(-20, -4)
    c.move_to(88, 56)
    c.line_to(20, -4)
    stroke(c, shade(CREAM, 0.75), 6)
    poly(c, [(-90, -58), (90, -58), (0, 22)])
    fill(c, shade(CREAM, 0.88))
    circle(c, 0, 10, 24)
    fill(c, RED)
    circle(c, 0, 10, 13)
    fill(c, shade(RED, 0.8))


def radio(c):
    rrect(c, -90, -62, 180, 146, 22)
    fill(c, BROWN)
    circle(c, -34, 6, 42)
    fill(c, shade(BROWN, 0.6))
    for r in (32, 20, 8):
        circle(c, -34, 6, r)
        stroke(c, GOLD, 5)
    rrect(c, 22, -38, 54, 36, 6)
    fill(c, (0.99, 0.90, 0.60))
    c.move_to(50, -8)
    c.line_to(60, -34)
    stroke(c, RED, 4)
    for x in (34, 64):
        circle(c, x, 34, 11)
        fill(c, GOLD)
    rrect(c, -70, 82, 24, 12, 4)
    rrect(c, 46, 82, 24, 12, 4)
    fill(c, NAVY)


def tv(c):
    for x in (-44, 44):
        c.move_to(0, -48)
        c.line_to(x, -90)
        stroke(c, NAVY, 7)
    rrect(c, -92, -50, 184, 128, 18)
    fill(c, BROWN)
    rrect(c, -76, -34, 118, 96, 20)
    fill(c, (0.60, 0.82, 0.98))
    poly(c, [(-60, -10), (-20, -24), (-40, 30)])
    fill(c, WHITE, 0.5)
    for y in (-14, 16):
        circle(c, 66, y, 12)
        fill(c, GOLD)
    for x in (-60, 40):
        rrect(c, x, 76, 20, 18, 4)
        fill(c, NAVY)


def bell(c):
    circle(c, 0, 74, 17)
    fill(c, shade(GOLD, 0.7))
    circle(c, 0, -80, 13)
    fill(c, shade(GOLD, 0.8))
    c.move_to(-78, 62)
    c.curve_to(-48, 30, -58, -76, 0, -76)
    c.curve_to(58, -76, 48, 30, 78, 62)
    c.close_path()
    fill(c, GOLD)
    rrect(c, -88, 54, 176, 18, 9)
    fill(c, shade(GOLD, 0.8))


def bed(c):
    rrect(c, -94, -60, 16, 140, 6)
    rrect(c, 78, -8, 16, 88, 6)
    fill(c, BROWN)
    rrect(c, -80, 20, 160, 38, 6)
    fill(c, shade(BROWN, 0.8))
    rrect(c, -80, -6, 160, 34, 10)
    fill(c, WHITE)
    rrect(c, -74, -34, 54, 32, 12)
    fill(c, (0.80, 0.88, 0.96))
    rrect(c, -22, -20, 102, 56, 14)
    fill(c, BLUE)


def laptop(c):
    rrect(c, -72, -70, 144, 108, 10)
    fill(c, NAVY)
    rrect(c, -62, -60, 124, 88, 4)
    fill(c, (0.60, 0.82, 0.98))
    for y, w in ((-44, 70), (-22, 96), (0, 50)):
        rrect(c, -48, y, w, 11, 5)
        fill(c, WHITE)
    poly(c, [(-72, 40), (72, 40), (94, 66), (-94, 66)])
    fill(c, GREY)
    rrect(c, -20, 50, 40, 9, 4)
    fill(c, shade(GREY, 0.75))


def robot(c):
    c.move_to(0, -62)
    c.line_to(0, -82)
    stroke(c, NAVY, 7)
    circle(c, 0, -84, 11)
    fill(c, RED)
    for x in (-90, 72):
        rrect(c, x, -30, 18, 44, 6)
        fill(c, shade(GREY, 0.75))
    rrect(c, -74, -62, 148, 108, 24)
    fill(c, (0.80, 0.85, 0.92))
    rrect(c, -58, -44, 116, 70, 18)
    fill(c, NAVY)
    for x in (-28, 28):
        circle(c, x, -14, 13)
        fill(c, (0.45, 0.90, 0.95))
    c.arc(0, -2, 16, 0.4, math.pi - 0.4)
    stroke(c, (0.45, 0.90, 0.95), 5)
    rrect(c, -46, 52, 92, 40, 14)
    fill(c, BLUE)


def hammer(c):
    c.save()
    c.rotate(0.6)
    rrect(c, -11, -40, 22, 132, 8)
    fill(c, BROWN)
    rrect(c, -58, -80, 116, 46, 10)
    fill(c, GREY)
    rrect(c, -58, -80, 26, 46, 8)
    fill(c, shade(GREY, 0.75))
    c.restore()


def moon(c):
    c.arc(0, 0, 88, 0.35 * math.pi, 1.65 * math.pi)
    c.curve_to(-30, -50, -30, 50, 40, 78.4)
    c.close_path()
    fill(c, (1.0, 0.92, 0.65))
    for x, y, r in ((-52, -20, 11), (-34, 34, 8), (-64, 20, 6)):
        circle(c, x, y, r)
        fill(c, (0.93, 0.82, 0.52))


def tap(c):
    rrect(c, -90, -34, 130, 34, 8)
    fill(c, GREY)
    c.move_to(28, -17)
    c.curve_to(62, -17, 62, 0, 62, 26)
    c.set_line_cap(0)
    c.set_source_rgb(*GREY)
    c.set_line_width(34)
    c.stroke()
    rrect(c, -34, -64, 18, 34, 4)
    fill(c, shade(GREY, 0.75))
    rrect(c, -62, -80, 74, 20, 10)
    fill(c, BLUE)
    c.move_to(62, 40)
    c.curve_to(84, 72, 78, 90, 62, 90)
    c.curve_to(46, 90, 40, 72, 62, 40)
    fill(c, (0.40, 0.70, 0.96))


def train(c):
    for x in (-46, 46):
        circle(c, x, 62, 20)
        fill(c, NAVY)
    rrect(c, -78, -84, 156, 140, 34)
    fill(c, RED)
    rrect(c, -60, -62, 120, 58, 14)
    fill(c, (0.75, 0.90, 1.0))
    c.rectangle(-5, -62, 10, 58)
    fill(c, RED)
    c.rectangle(-78, 12, 156, 14)
    fill(c, CREAM)
    for x in (-50, 50):
        circle(c, x, 38, 10)
        fill(c, YELLOW)
    c.rectangle(-92, 80, 184, 10)
    fill(c, GREY)


def sun(c):
    for i in range(12):
        a = i * math.pi / 6
        poly(c, [(92 * math.cos(a), 92 * math.sin(a)), (60 * math.cos(a - 0.2), 60 * math.sin(a - 0.2)),
                 (60 * math.cos(a + 0.2), 60 * math.sin(a + 0.2))])
        fill(c, ORANGE)
    circle(c, 0, 0, 56)
    fill(c, YELLOW)
    for x, y, r in ((-18, -14, 8), (16, 8, 11), (-6, 26, 5)):
        circle(c, x, y, r)
        fill(c, ORANGE)


def telegraph(c):
    """A telegraph key: a brass lever with a knob on a wooden base."""
    rrect(c, -92, 34, 184, 34, 10)
    fill(c, BROWN)
    for x in (-58, -2):
        c.rectangle(x - 9, -10, 18, 46)
        fill(c, shade(GOLD, 0.78))
    poly(c, [(-82, -22), (70, -8), (70, 8), (-82, -6)])
    fill(c, GOLD)
    c.rectangle(50, 8, 14, 18)
    fill(c, shade(GOLD, 0.78))
    rrect(c, 34, -46, 48, 40, 14)
    fill(c, NAVY)


def hook(c):
    """A grapnel on a rope."""
    c.move_to(0, -96)
    c.line_to(0, -52)
    stroke(c, BROWN, 12)
    circle(c, 0, -44, 15)
    stroke(c, GREY, 10)
    c.move_to(0, -28)
    c.line_to(0, 66)
    stroke(c, GREY, 16)
    for way in (-1, 1):
        c.move_to(0, 66)
        c.curve_to(way * 40, 74, way * 72, 44, way * 70, 4)
        stroke(c, GREY, 16)
        poly(c, [(way * 70, -26), (way * 50, 12), (way * 90, 12)])
        fill(c, GREY)


def drive(c):
    """A portable hard drive with its cable."""
    c.move_to(0, -56)
    c.curve_to(0, -100, 60, -72, 72, -96)
    stroke(c, GREY, 9)
    rrect(c, -58, -56, 116, 144, 16)
    fill(c, NAVY)
    rrect(c, -42, -38, 84, 74, 8)
    fill(c, BLUE)
    for y in (-22, -4, 14):
        c.rectangle(-28, y, 56, 8)
        fill(c, WHITE)
    circle(c, 34, 64, 8)
    fill(c, GREEN)


def microphone(c):
    """An old studio microphone on its stand."""
    c.rectangle(-7, 30, 14, 52)
    fill(c, NAVY)
    rrect(c, -44, 78, 88, 16, 8)
    fill(c, NAVY)
    rrect(c, -42, -94, 84, 132, 40)
    fill(c, GREY)
    for y in (-66, -46, -26):
        rrect(c, -28, y, 56, 9, 4)
        fill(c, NAVY)
    c.rectangle(-42, -8, 84, 12)
    fill(c, GOLD)


def clipboard(c):
    """Notes with ticks on a board."""
    rrect(c, -64, -82, 128, 174, 14)
    fill(c, BROWN)
    c.rectangle(-50, -62, 100, 140)
    fill(c, WHITE)
    rrect(c, -30, -98, 60, 34, 10)
    fill(c, GREY)
    for y in (-34, 4, 42):
        c.move_to(-38, y)
        c.line_to(-31, y + 8)
        c.line_to(-18, y - 9)
        stroke(c, GREEN, 6)
        c.rectangle(-6, y - 4, 44, 8)
        fill(c, NAVY)


ICONS = {f.__name__: f for f in (
    coin, cash, bank, house, car, shop, card, phone, person, people, chart_up, chart_down, clock, piggy, gold,
    shield, lock, question, idea, globe, factory, briefcase, school, heart, warning, check, cross, cart, gift,
    plane, document, calendar, percent, fire, tree, star, candle, lamp, ship,
    letter, radio, tv, bell, bed, laptop, robot, hammer, moon, tap, train, sun, telegraph, hook, drive,
    microphone, clipboard)}


def icon(c, name, x, y, size, k=1.0, rot=0.0):
    """
    Draws icon `name` centred on (x, y), `size` pixels across.

    Parameters:
    k (float): Extra scale for pop-in animation.
    rot (float): Rotation in radians (a little wobble).
    """
    if k <= 0:
        return
    c.new_path()
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    s = size / 200 * k
    c.scale(s, s)
    ICONS[name](c)
    c.restore()
