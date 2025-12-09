import math
import matplotlib.pyplot as plt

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

    def render(self, out='output.png'):
        fig, ax = plt.subplots()
        for s in self.shapes:
            if s.kind=='square':
                side = s.params[0]
                rect = plt.Rectangle((s.x, s.y), side, side, fill=False)
                ax.add_patch(rect)
            elif s.kind=='rectangle':
                w,h = s.params[:2]
                rect = plt.Rectangle((s.x, s.y), w, h, fill=False)
                ax.add_patch(rect)
            elif s.kind=='circle':
                r = s.params[0]
                circ = plt.Circle((s.x, s.y), r, fill=False)
                ax.add_patch(circ)
        ax.set_aspect('equal', adjustable='box')
        ax.autoscale_view()
        plt.savefig(out)
        print('Rendered to', out)

