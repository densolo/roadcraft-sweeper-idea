"""How full the bucket can be at every angle before sand slides over the edge: the share of the side view that lies under the sand's natural slope.
The printed list is HOLD in prop_l34_sand_bucket (bucket angle -40 to 40, every 10 degrees). usage: python hold_table.py [slope in degrees]"""
import math, sys
SLOPE = math.radians(float(sys.argv[1]) if len(sys.argv) > 1 else 33)
# side view of the full load, the same points as in build_sand.py: up, forward; the first one is the edge
SIDE = [(-1.20, 1.37), (-1.175, 1.25), (-1.022, .55), (-.995, .41), (-.93, .285), (-.822, .195), (-.68, .145), (-.50, .135), (.115, .175), (.29, .235),
        (.44, .355), (.40, .54), (.18, .76), (-.10, .93), (-.42, 1.08), (-.76, 1.20), (-1.02, 1.29)]
area = lambda p: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2


def held(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); out = []
    def over(q):                                   # above the slope that starts at the edge and rises to the back
        u, f = q[0] - SIDE[0][0], q[1] - SIDE[0][1]
        return (u * c + f * s) - (u * s - f * c) * math.tan(SLOPE)
    for a, b in zip(SIDE, SIDE[1:] + SIDE[:1]):
        x, y = over(a), over(b)
        if x <= 0: out.append(a)
        if x * y < 0: k = x / (x - y); out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
    return area(out) / area(SIDE) if len(out) > 2 else 0


print([round(held(d), 2) for d in range(-40, 41, 10)])
