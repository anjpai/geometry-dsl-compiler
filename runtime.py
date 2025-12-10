# runtime.py
import math
import matplotlib.pyplot as plt
from math import floor, ceil

class Shape:
    def __init__(self, kind, params):
        self.kind = kind
        self.params = list(params)
        self.x = 0; self.y = 0
        self.angle = 0

class Runtime:
    def __init__(self):
        self.shapes = []

    def create_square(self, side):
        s = Shape('square',[side])
        self.shapes.append(s); return s

    def create_circle(self, r):
        s = Shape('circle',[r]); self.shapes.append(s); return s

    def create_rectangle(self, w,h):
        s = Shape('rectangle',[w,h]); self.shapes.append(s); return s

    def move(self, shape, x, y):
        shape.x = x; shape.y = y

    def resize(self, shape, a, b=None):
        if shape.kind=='square':
            shape.params[0]=a
        elif shape.kind=='circle':
            shape.params[0]=a
        elif shape.kind=='rectangle' and b is not None:
            shape.params[0]=a; shape.params[1]=b

    def rotate(self, shape, angle):
        shape.angle = angle

    def render(self, out='output.png', dpi=150, pad_frac=0.05, show_grid=True):
        """
        Render shapes to PNG with clear axes and annotations.

        - pad_frac: fraction of total span to add as margin (default 5%)
        - dpi: image DPI for crisp text
        """
        if not self.shapes:
            fig, ax = plt.subplots()
            ax.text(0.5, 0.5, 'No shapes', ha='center', va='center')
            plt.savefig(out, dpi=dpi)
            print('Rendered to', out)
            return

        # Determine extents of all shapes
        minx = float('inf'); miny = float('inf')
        maxx = float('-inf'); maxy = float('-inf')

        def shape_bounds(s):
            if s.kind == 'square':
                side = float(s.params[0])
                x0 = s.x; y0 = s.y
                return x0, y0, x0 + side, y0 + side
            if s.kind == 'rectangle':
                w = float(s.params[0]); h = float(s.params[1])
                x0 = s.x; y0 = s.y
                return x0, y0, x0 + w, y0 + h
            if s.kind == 'circle':
                r = float(s.params[0])
                return s.x - r, s.y - r, s.x + r, s.y + r
            # fallback zero-size
            return s.x, s.y, s.x, s.y

        for s in self.shapes:
            x0,y0,x1,y1 = shape_bounds(s)
            minx = min(minx, x0)
            miny = min(miny, y0)
            maxx = max(maxx, x1)
            maxy = max(maxy, y1)

        # Add small margin
        spanx = maxx - minx if maxx > minx else 1.0
        spany = maxy - miny if maxy > miny else 1.0
        padx = spanx * pad_frac
        pady = spany * pad_frac

        left = minx - padx
        right = maxx + padx
        bottom = miny - pady
        top = maxy + pady

        # Round limits to integer boundaries for easy reading
        # Choose reasonable rounding: floor/ceil to nearest integer
        left = floor(left)
        bottom = floor(bottom)
        right = ceil(right)
        top = ceil(top)

        # Create figure
        fig, ax = plt.subplots(figsize=(8,8))
        ax.set_aspect('equal', adjustable='box')

        # Draw shapes and annotations
        for s in self.shapes:
            if s.kind == 'square':
                side = float(s.params[0])
                rect = plt.Rectangle((s.x, s.y), side, side, fill=False, linewidth=1.2)
                ax.add_patch(rect)
                # bounding box (dashed)
                ax.add_patch(plt.Rectangle((s.x, s.y), side, side, fill=False, linestyle='--', linewidth=0.8))
                # annotate side
                ax.text(s.x + side/2, s.y - (spany*0.02 + 0.5), f"side={side}", ha='center', va='top', fontsize=8)
                # center marker
                cx = s.x + side/2; cy = s.y + side/2
                ax.plot(cx, cy, marker='o', markersize=3)
                ax.text(cx + (spanx*0.01), cy + (spany*0.01), f"({cx:.0f},{cy:.0f})", fontsize=7)

            elif s.kind == 'rectangle':
                w = float(s.params[0]); h = float(s.params[1])
                rect = plt.Rectangle((s.x, s.y), w, h, fill=False, linewidth=1.2)
                ax.add_patch(rect)
                ax.add_patch(plt.Rectangle((s.x, s.y), w, h, fill=False, linestyle='--', linewidth=0.8))
                ax.text(s.x + w/2, s.y - (spany*0.02 + 0.5), f"w={w}, h={h}", ha='center', va='top', fontsize=8)
                cx = s.x + w/2; cy = s.y + h/2
                ax.plot(cx, cy, marker='o', markersize=3)
                ax.text(cx + (spanx*0.01), cy + (spany*0.01), f"({cx:.0f},{cy:.0f})", fontsize=7)

            elif s.kind == 'circle':
                r = float(s.params[0])
                circ = plt.Circle((s.x, s.y), r, fill=False, linewidth=1.2)
                ax.add_patch(circ)
                # bounding box
                ax.add_patch(plt.Rectangle((s.x - r, s.y - r), 2*r, 2*r, fill=False, linestyle='--', linewidth=0.8))
                # annotate radius and center
                ax.plot(s.x, s.y, marker='o', markersize=3)
                ax.text(s.x + r + (spanx*0.01), s.y, f"r={r}", va='center', fontsize=8)
                ax.text(s.x + (spanx*0.01), s.y + (spany*0.01), f"({s.x:.0f},{s.y:.0f})", fontsize=7)

            else:
                # unknown shape: mark center
                ax.plot(s.x, s.y, marker='x')

        # Set limits and ticks that are easy to read
        ax.set_xlim(left, right)
        ax.set_ylim(bottom, top)

        # choose tick interval: aim for ~8-12 ticks across span
        def nice_tick_interval(span):
            # span is positive integer
            target_ticks = 10
            raw = max(1, int(round(span / target_ticks)))
            # round raw to nearest 1,2,5,10...
            for base in (1,2,5,10,20,50,100):
                if raw <= base:
                    return base
            return 100

        xtick = nice_tick_interval(right - left)
        ytick = nice_tick_interval(top - bottom)
        from matplotlib.ticker import MultipleLocator, AutoMinorLocator
        ax.xaxis.set_major_locator(MultipleLocator(xtick))
        ax.yaxis.set_major_locator(MultipleLocator(ytick))
        ax.xaxis.set_minor_locator(AutoMinorLocator(2))
        ax.yaxis.set_minor_locator(AutoMinorLocator(2))

        # Grid and labels
        if show_grid:
            ax.grid(which='major', linestyle='-', linewidth=0.7, alpha=0.7)
            ax.grid(which='minor', linestyle=':', linewidth=0.4, alpha=0.4)

        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_title('DSL Shapes (axes show exact dimensions)')

        # Tight layout and save
        plt.tight_layout()
        plt.savefig(out, dpi=dpi)
        print('Rendered to', out)
