import tkinter as tk
import random

FPS = 60


class Cloud:
    def __init__(self, canvas, x, y, size, speed):
        self.canvas = canvas
        self.speed = speed
        self.item = canvas.create_oval(
            x, y, x + size, y + size/2,
            fill="#ffffff", outline="", width=0
        )

    def update(self):
        self.canvas.move(self.item, self.speed, 0)
        x1, y1, x2, y2 = self.canvas.coords(self.item)
        w = self.canvas.winfo_width()

        if x1 > w:
            self.canvas.coords(self.item, -200, y1, -200 + (x2-x1), y2)


class GameObject:
    def __init__(self, canvas, item):
        self.canvas = canvas
        self.item = item

    def move(self, x, y):
        self.canvas.move(self.item, x, y)

    def coords(self):
        return self.canvas.coords(self.item)

    def delete(self):
        self.canvas.delete(self.item)


class Ball(GameObject):
    def __init__(self, canvas, x, y, speed_multiplier=1.0):
        self.canvas = canvas
        self.radius = 14
        self.fire_fx = []

        ball = canvas.create_oval(
            x - self.radius, y - self.radius,
            x + self.radius, y + self.radius,
            fill="#66ccff", outline=""
        )
        super().__init__(canvas, ball)

        for _ in range(6):
            fx = canvas.create_oval(0, 0, 0, 0, fill="#33aaff", outline="")
            self.fire_fx.append(fx)

        self.dx = 4 * speed_multiplier
        self.dy = -4 * speed_multiplier

    def update_fire(self):
        x1, y1, x2, y2 = self.coords()
        cx = (x1 + x2) / 2
        cy = (y1 + y2) / 2

        for fx in self.fire_fx:
            size = random.randint(8, 13)
            self.canvas.coords(fx, cx - size, cy - size, cx + size, cy + size)
            self.canvas.itemconfig(
                fx,
                fill=random.choice(["#2299ff", "#44bbff", "#88ddff"])
            )

    def update(self):
        self.move(self.dx, self.dy)
        self.update_fire()

        x1, y1, x2, y2 = self.coords()
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()

        if x1 <= 0 or x2 >= w:
            self.dx *= -1
        if y1 <= 0:
            self.dy *= -1


class Paddle(GameObject):
    def __init__(self, canvas):
        self.canvas = canvas
        self.speed = 0

        # Papan berbentuk persegi panjang rata dan panjang
        item = canvas.create_rectangle(300, 550, 500, 575, fill="#66aaff", outline="#44aaff", width=2)
        super().__init__(canvas, item)

    def move(self):
        self.canvas.move(self.item, self.speed, 0)

        x1, y1, x2, y2 = self.coords()
        w = self.canvas.winfo_width()

        if x1 <= 0:
            self.speed = 0
            self.canvas.move(self.item, 3, 0)
        if x2 >= w:
            self.speed = 0
            self.canvas.move(self.item, -3, 0)


class Brick(GameObject):
    def __init__(self, canvas, item, color):
        super().__init__(canvas, item)
        self.color = color


class Game:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Breakout Biru Awan")

        self.canvas = tk.Canvas(self.root, width=800, height=600, bg="#003f7f")
        self.canvas.pack()

        self.running = False
        self.clouds = []
        self.waiting_for_choice = False
        
        # Sistem Skor dan Level
        self.score = 0
        self.level = 1
        self.max_score_per_level = 20
        self.score_text = None
        self.level_text = None
        
        # Pemetaan warna ke poin (DIBALIK: Biru muda lebih banyak, biru tua lebih sedikit)
        self.color_points = {
            "#2255ff": 5,    # Biru paling gelap - 5 poin
            "#3377ff": 6,    # Biru lebih gelap - 6 poin
            "#4499ff": 7,    # Biru gelap - 7 poin
            "#55bbff": 8,    # Biru tengah - 8 poin
            "#66ddff": 10    # Biru muda - 10 poin
        }

        for _ in range(6):
            x = random.randint(0, 800)
            y = random.randint(20, 160)
            size = random.randint(120, 200)
            speed = random.uniform(0.2, 0.8)
            self.clouds.append(Cloud(self.canvas, x, y, size, speed))

        self.btn = tk.Button(self.root, text="START GAME", font=("Arial", 20),
                             command=self.start)
        self.btn.pack()

        self.root.bind("<KeyPress-Left>", self.left)
        self.root.bind("<KeyPress-Right>", self.right)
        self.root.bind("<KeyRelease>", self.stop)
        self.root.bind("<KeyPress-r>", self.handle_restart)
        self.root.bind("<KeyPress-R>", self.handle_restart)
        self.root.bind("<KeyPress-q>", self.handle_quit)
        self.root.bind("<KeyPress-Q>", self.handle_quit)

    def start(self):
        self.canvas.delete("all")
        self.running = True
        self.waiting_for_choice = False
        self.score = 0
        self.level = 1

        self.clouds = []
        for _ in range(6):
            x = random.randint(0, 800)
            y = random.randint(20, 160)
            size = random.randint(120, 200)
            speed = random.uniform(0.2, 0.8)
            self.clouds.append(Cloud(self.canvas, x, y, size, speed))

        self.paddle = Paddle(self.canvas)
        self.ball = Ball(self.canvas, 400, 300, speed_multiplier=1.0)

        self.create_bricks()
        self.update_ui()
        self.loop()

    def create_bricks(self):
        self.bricks = []
        colors = ["#66ddff", "#55bbff", "#4499ff", "#3377ff", "#2255ff"]

        Y = 80
        for r in range(5):
            X = 50
            for c in range(10):
                b = self.canvas.create_rectangle(X, Y, X+60, Y+25,
                                                 fill=colors[r], width=0)
                self.bricks.append(Brick(self.canvas, b, colors[r]))
                X += 70
            Y += 35

    def update_ui(self):
        if self.score_text:
            self.canvas.delete(self.score_text)
        if self.level_text:
            self.canvas.delete(self.level_text)
            
        self.score_text = self.canvas.create_text(
            100, 20, text=f"Score: {self.score}/{self.max_score_per_level}",
            fill="white", font=("Arial", 14)
        )
        self.level_text = self.canvas.create_text(
            700, 20, text=f"Level: {self.level}",
            fill="white", font=("Arial", 14)
        )

    def show_choice_screen(self):
        self.waiting_for_choice = True
        
        # Background dialog
        self.canvas.create_rectangle(150, 180, 650, 420, fill="#0a2350", outline="#66ddff", width=4)
        
        # Judul
        self.canvas.create_text(400, 230, text=f"LEVEL {self.level} SELESAI!",
                                fill="yellow", font=("Arial", 40, "bold"))
        
        # Tombol CONTINUE (R)
        self.canvas.create_rectangle(200, 300, 350, 360, fill="#2196F3", outline="#1976D2", width=2)
        self.canvas.create_text(275, 330, text="CONTINUE (R)",
                                fill="white", font=("Arial", 16, "bold"))
        
        # Tombol QUIT (Q)
        self.canvas.create_rectangle(450, 300, 600, 360, fill="#F44336", outline="#D32F2F", width=2)
        self.canvas.create_text(525, 330, text="QUIT (Q)",
                                fill="white", font=("Arial", 16, "bold"))

    def next_level(self):
        self.level += 1
        self.score = 0
        self.max_score_per_level = 20 * self.level
        
        # Hapus canvas dan buat level baru
        self.canvas.delete("all")
        
        # Recreate clouds
        self.clouds = []
        for _ in range(6):
            x = random.randint(0, 800)
            y = random.randint(20, 160)
            size = random.randint(120, 200)
            speed = random.uniform(0.2, 0.8)
            self.clouds.append(Cloud(self.canvas, x, y, size, speed))

        # Buat paddle dan ball dengan kecepatan yang meningkat (dikurangi)
        self.paddle = Paddle(self.canvas)
        speed_multiplier = 1.0 + (self.level - 1) * 0.1
        self.ball = Ball(self.canvas, 400, 300, speed_multiplier=speed_multiplier)

        self.create_bricks()
        self.update_ui()
        self.running = True
        self.waiting_for_choice = False
        self.loop()

    def add_score(self, color):
        points = self.color_points.get(color, 0)
        self.score += points
        self.update_ui()
        
        if self.score >= self.max_score_per_level:
            self.running = False
            self.show_choice_screen()

    def left(self, e): 
        self.paddle.speed = -7 if self.running else 0
    
    def right(self, e): 
        self.paddle.speed = 7 if self.running else 0
    
    def stop(self, e): 
        self.paddle.speed = 0

    def handle_restart(self, e):
        if self.waiting_for_choice:
            self.next_level()
    
    def handle_quit(self, e):
        if self.waiting_for_choice:
            self.root.destroy()

    def hit_paddle(self):
        bx1, by1, bx2, by2 = self.ball.coords()
        px1, py1, px2, py2 = self.paddle.coords()
        return bx2 >= px1 and bx1 <= px2 and by2 >= py1 and by1 <= py2

    def loop(self):
        if not self.running or self.waiting_for_choice:
            return

        for cloud in self.clouds:
            cloud.update()

        self.ball.update()
        self.paddle.move()

        if self.hit_paddle():
            self.ball.dy = -abs(self.ball.dy)

        for b in self.bricks[:]:
            bx1, by1, bx2, by2 = self.ball.coords()
            x1, y1, x2, y2 = b.coords()

            if bx2 >= x1 and bx1 <= x2 and by2 >= y1 and by1 <= y2:
                self.ball.dy *= -1
                self.add_score(b.color)
                b.delete()
                self.bricks.remove(b)
                break

        if len(self.bricks) == 0 and self.score < self.max_score_per_level:
            self.running = False
            self.canvas.create_text(400, 300, text="SEMUA BALOK PECAH!",
                                    fill="yellow", font=("Arial", 40))
            self.root.after(2000, self.show_choice_screen)
            return

        _, _, _, y2 = self.ball.coords()
        if y2 > 600:
            self.running = False
            self.canvas.create_text(400, 300, text="GAME OVER",
                                    fill="red", font=("Arial", 40))
            self.root.after(2000, self.show_choice_screen)
            return

        self.root.after(int(1000/FPS), self.loop)

    def run(self):
        self.root.mainloop()


Game().run()