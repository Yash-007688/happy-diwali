import tkinter as tk
import random
import math
import time

WIDTH = 900
HEIGHT = 650


def hex_to_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(v))) for v in rgb)


def blend_to_black(hexcolor, factor):
    # factor 0..1 where 0 -> original, 1 -> black
    r, g, b = hex_to_rgb(hexcolor)
    r = r * (1 - factor)
    g = g * (1 - factor)
    b = b * (1 - factor)
    return rgb_to_hex((r, g, b))


class Rangoli:
    def __init__(self, canvas, cx, cy, max_radius=220, layers=7):
        self.canvas = canvas
        self.cx = cx
        self.cy = cy
        self.max_radius = max_radius
        self.layers = layers
        self.items = []

    def _petal_points(self, cx, cy, a, b, rot, steps=18):
        # param t from -pi/2 to pi/2 to make an elongated petal
        pts = []
        for i in range(steps + 1):
            t = -math.pi/2 + (math.pi * i / steps)
            x = a * math.cos(t)
            y = b * math.sin(t)
            # rotate by rot
            xr = x * math.cos(rot) - y * math.sin(rot)
            yr = x * math.sin(rot) + y * math.cos(rot)
            pts.append(cx + xr)
            pts.append(cy + yr)
        return pts

    def draw(self):
        base_palette = ['#FF6B6B', '#FF9F1C', '#FFD93D', '#6BCB77', '#4D96FF', '#845EC2', '#FF9671']
        layers = self.layers
        for i in range(layers):
            r = self.max_radius * (i + 1) / layers
            petal_count = 8 + i * 2
            a = r * 0.7
            b = r * 0.25
            color = base_palette[i % len(base_palette)]
            for p in range(petal_count):
                theta = 2 * math.pi * p / petal_count
                # petal center offset
                px = self.cx + (r * 0.35) * math.cos(theta)
                py = self.cy + (r * 0.35) * math.sin(theta)
                pts = self._petal_points(px, py, a / (1 + i*0.12), b / (1 + i*0.08), theta)
                item = self.canvas.create_polygon(pts, fill=color, outline='')
                self.items.append(item)
            # decorative ring of dots
            for p in range(petal_count * 2):
                theta = 2 * math.pi * p / (petal_count * 2)
                dx = self.cx + r * 0.9 * math.cos(theta)
                dy = self.cy + r * 0.9 * math.sin(theta)
                dot_color = blend_to_black(color, 0.15 - (i / (layers*10)))
                self.items.append(self.canvas.create_oval(dx-4, dy-4, dx+4, dy+4, fill=dot_color, outline=''))

        # center glow (multiple concentric ovals to simulate glow)
        center_colors = ['#FFF4B2', '#FFD966', '#FFB84D']
        for i, c in enumerate(center_colors):
            r = 30 + i * 18
            alpha_factor = 0.12 * (len(center_colors) - i)
            col = blend_to_black(c, 0)  # leave color
            self.items.append(self.canvas.create_oval(self.cx - r, self.cy - r, self.cx + r, self.cy + r, fill=col, outline=''))


class Particle:
    def __init__(self, canvas, x, y, vx, vy, color, life=80, size=3):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.life = life
        self.size = size
        self.trail = []
        self.id = canvas.create_oval(self.x-size, self.y-size, self.x+size, self.y+size, fill=color, outline='')

    def update(self):
        # gravity
        self.vy += 0.12
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        # record trail
        self.trail.insert(0, (self.x, self.y))
        if len(self.trail) > 6:
            self.trail.pop()
        # update main id
        s = max(1, int(self.size * max(0.3, self.life / 80)))
        self.canvas.coords(self.id, self.x - s, self.y - s, self.x + s, self.y + s)
        # draw trail lines
        # we'll store trail line ids on the canvas as a tag so they can be cleared later
        # color fades to black as life decreases
        fade = 1 - max(0, self.life) / 80
        fill = blend_to_black(self.color, fade)
        # remove previous trail lines by tag
        self.canvas.delete('trail_%d' % id(self))
        for i in range(len(self.trail)-1):
            x1, y1 = self.trail[i]
            x2, y2 = self.trail[i+1]
            lw = max(1, int((len(self.trail)-i) / 2))
            self.canvas.create_line(x1, y1, x2, y2, fill=fill, width=lw, tags=('trail_%d' % id(self)), capstyle=tk.ROUND)
        return self.life > 0 and 0 <= self.x <= WIDTH and 0 <= self.y <= HEIGHT


class Rocket:
    def __init__(self, canvas):
        self.canvas = canvas
        self.x = random.randint(60, WIDTH - 60)
        self.y = HEIGHT + 10
        self.vy = -random.uniform(6, 9)
        self.vx = random.uniform(-1, 1)
        self.color = random.choice(['#FFFFFF', '#FFD700', '#FFA500'])
        self.id = canvas.create_oval(self.x-3, self.y-6, self.x+3, self.y, fill=self.color, outline='')
        self.exploded = False

    def update(self):
        if self.exploded:
            return True
        self.vy += 0.06
        self.x += self.vx
        self.y += self.vy
        self.canvas.coords(self.id, self.x-3, self.y-6, self.x+3, self.y)
        # small spark behind rocket
        self.canvas.create_line(self.x, self.y+2, self.x, self.y+8, fill='#FFA07A', width=2, tags='temp_spark')
        # detach when off top or slowed enough -> explode
        if self.vy > -2 or self.y < HEIGHT * 0.35:
            self.exploded = True
            self.canvas.delete(self.id)
            return False
        return True


class FireworkSystem:
    def __init__(self, canvas):
        self.canvas = canvas
        self.rockets = []
        self.particles = []

    def launch_rocket(self):
        r = Rocket(self.canvas)
        self.rockets.append(r)

    def explode(self, x, y):
        colors = ['#FF3E96', '#FFD700', '#FF6B6B', '#7CFC00', '#00BFFF', '#BA55D3', '#FFFFFF']
        count = random.randint(60, 120)
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1.5, 6.5)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            color = random.choice(colors)
            size = random.uniform(1.5, 3.5)
            life = random.randint(40, 110)
            p = Particle(self.canvas, x, y, vx, vy, color, life=life, size=size)
            self.particles.append(p)

    def update(self):
        # update rockets
        new_rockets = []
        for r in self.rockets:
            alive = r.update()
            if alive:
                new_rockets.append(r)
            else:
                # explode at rocket position
                self.explode(r.x, r.y)
        self.rockets = new_rockets

        # remove temp spark artifacts
        self.canvas.delete('temp_spark')

        # update particles
        new_particles = []
        for p in self.particles:
            alive = p.update()
            if alive:
                new_particles.append(p)
            else:
                # cleanup
                try:
                    self.canvas.delete(p.id)
                    self.canvas.delete('trail_%d' % id(p))
                except Exception:
                    pass
        self.particles = new_particles


class DiwaliApp:
    def __init__(self, root):
        self.root = root
        root.title('Happy Diwali')
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg='black')
        self.canvas.pack()
        self.rangoli_drawn = False
        self.center_text_id = None
        self.fws = FireworkSystem(self.canvas)
        self.frame = 0
        self._draw_background_stars()
        self.root.after(100, self.animate)

    def _draw_background_stars(self):
        # small twinkling stars
        for _ in range(80):
            x = random.randint(0, WIDTH)
            y = random.randint(0, HEIGHT//2)
            s = random.randint(1, 2)
            c = '#%02x%02x%02x' % (random.randint(150, 255), random.randint(150, 255), random.randint(150, 255))
            self.canvas.create_oval(x-s, y-s, x+s, y+s, fill=c, outline='')

    def draw_rangoli(self):
        r = Rangoli(self.canvas, WIDTH//2, HEIGHT//2 + 40, max_radius=180, layers=7)
        r.draw()
        # center bright disk
        self.canvas.create_oval(WIDTH//2-40, HEIGHT//2+40-40, WIDTH//2+40, HEIGHT//2+40+40, fill='#FFF4B2', outline='')
        # glow text shadow
        x, y = WIDTH//2, HEIGHT//2 + 40
        for ofs, col, f in [(-2, '#000000', 36), (0, '#FFFFFF', 32)]:
            self.canvas.create_text(x+ofs, y+ofs, text='Happy Diwali', fill=col, font=('Helvetica', f, 'bold'))
        self.rangoli_drawn = True

    def animate(self):
        self.frame += 1
        if not self.rangoli_drawn and self.frame > 6:
            self.draw_rangoli()
        # show text stays drawn by draw_rangoli

        # occasionally launch rockets
        if self.frame % 18 == 0:
            if random.random() < 0.9:
                self.fws.launch_rocket()

        # occasionally extra burst
        if random.random() < 0.02:
            self.fws.explode(random.randint(100, WIDTH-100), random.randint(80, HEIGHT//2))

        self.fws.update()

        self.root.after(40, self.animate)


def main():
    root = tk.Tk()
    app = DiwaliApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
