"""Jalur Timur - Aplikasi Navigasi Multi Tujuan (Python + Tkinter)

Proyek 2 Struktur Data dan Analisa Algoritma (EC234303).
Jalankan:  python navigasi.py
Hanya memakai pustaka standar Python 3 (tkinter, heapq).

Bagian 1: data graf        -> PLACES, EDGES, build_graph
Bagian 2: algoritma        -> dijkstra, path_to, plan_order, plan_greedy
Bagian 3: tampilan (GUI)   -> App
"""
import heapq
import math

# 1. Data graf (titik dan jalan)
# id: (nama, x, y). Nama kosong = persimpangan (tidak bisa dipilih sebagai tujuan).
PLACES = {
    1: ("Asrama Haji", 70, 400), 2: ("Gebang Putih", 110, 255),
    3: ("Kampus ITS", 265, 225), 4: ("PENS", 385, 140),
    5: ("Perpustakaan", 445, 300), 6: ("Pasar Keputih", 410, 425),
    7: ("Hang Tuah", 290, 468), 8: ("Pakuwon City", 595, 150),
    9: ("Pantai Kenjeran", 630, 385),
    10: ("", 490, 205), 11: ("", 215, 340), 12: ("", 335, 330),
}
# (simpul A, simpul B, jarak km) - jarak perkiraan untuk simulasi
EDGES = [
    (1, 11, 3.1), (1, 2, 2.4), (2, 3, 2.6), (2, 11, 1.8), (3, 11, 1.5),
    (3, 4, 2.2), (3, 12, 1.9), (11, 12, 1.7), (4, 10, 1.8), (10, 8, 2.1),
    (10, 5, 1.6), (12, 5, 2.0), (12, 7, 2.4), (5, 6, 1.4), (6, 7, 2.3),
    (6, 9, 3.0), (5, 9, 3.6), (8, 9, 5.0), (7, 11, 3.3),
]


def build_graph(places=PLACES, edges=EDGES):
    """Graf berbobot tak berarah sebagai adjacency list: {simpul: [(tetangga, km), ...]}."""
    graph = {k: [] for k in places}
    for a, b, w in edges:
        graph[a].append((b, w))
        graph[b].append((a, w))  # jalan dua arah
    return graph


# 2. Algoritma pencarian rute
def dijkstra(graph, src):
    """Jarak terpendek dari src ke semua simpul. Return (dist, prev). O((V+E) log V)."""
    dist = {k: float("inf") for k in graph}
    prev = {}
    dist[src] = 0.0
    pq = [(0.0, src)]  # min-heap berisi (jarak, simpul)
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue  # entri usang
        for v, w in graph[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
    return dist, prev


def path_to(prev, src, target):
    """Susun jalur src -> target dengan menelusuri prev mundur."""
    path = [target]
    while path[-1] != src:
        path.append(prev[path[-1]])
    return path[::-1]


def plan_order(graph, start, dests):
    """Cara 1: kunjungi tujuan sesuai urutan yang dimasukkan pengguna."""
    legs, total, cur = [], 0.0, start
    for nxt in dests:
        dist, prev = dijkstra(graph, cur)
        legs.append({"from": cur, "to": nxt, "km": dist[nxt], "path": path_to(prev, cur, nxt)})
        total += dist[nxt]
        cur = nxt
    return legs, total, []


def plan_greedy(graph, start, dests, names=None):
    """Cara 2: dari posisi sekarang selalu menuju tujuan terdekat yang tersisa."""
    names = names or {k: str(k) for k in graph}
    legs, log, total, cur = [], [], 0.0, start
    remaining = list(dests)
    while remaining:
        dist, prev = dijkstra(graph, cur)
        nxt = min(remaining, key=lambda x: dist[x])  # pilihan greedy
        kandidat = ", ".join(f"{names[x]} {dist[x]:.1f}" for x in remaining)
        log.append(f"Dari {names[cur]}: {kandidat} km. Pilih {names[nxt]}.")
        legs.append({"from": cur, "to": nxt, "km": dist[nxt], "path": path_to(prev, cur, nxt)})
        total += dist[nxt]
        remaining.remove(nxt)
        cur = nxt
    return legs, total, log


# 3. Tampilan aplikasi (GUI)
LEG_COLORS = ["#5b3df5", "#00867f", "#b86b00", "#c2255c", "#1c7ed6", "#5c7a00", "#9c36b5", "#d9480f"]
BG, PANEL, INK, MUTED, ROAD, HOT = "#e9eef0", "#f7f9fa", "#10222c", "#435661", "#b3c2ca", "#d6285a"
EMPTY_MSG = (
    "Belum ada rute.\n\n"
    "1. Klik satu tempat di peta sebagai titik awal (S).\n"
    "2. Klik minimal satu tempat lain sebagai tujuan.\n"
    "3. Pilih cara jalan, lalu klik Tampilkan rute."
)


def ease_in_out(t):
    # Mulai pelan, cepat di tengah, lalu melambat saat tiba di akhir
    if t < 0.5:
        return 4 * t * t * t
    return 1 - ((-2 * t + 2) ** 3) / 2


class App:
    def __init__(self, root):
        import tkinter as tk
        self.tk = tk
        self.root = root
        root.title("Jalur Timur - Navigasi Multi Tujuan")
        root.configure(bg=BG)

        self.graph = build_graph()
        self.names = {k: (v[0] or "persimpangan") for k, v in PLACES.items()}
        self.start = None
        self.dests = []
        self.mode = tk.StringVar(value="order")
        self.has_route = False
        self.after_id = None
        self.steps = []
        self.total_px = 0.0

        self.canvas = tk.Canvas(root, width=700, height=520, bg=BG, highlightthickness=0)
        self.canvas.grid(row=0, column=0, padx=10, pady=10)
        self.canvas.bind("<Button-1>", self.on_click)

        side = tk.Frame(root, bg=PANEL, padx=12, pady=12)
        side.grid(row=0, column=1, sticky="ns", padx=(0, 10), pady=10)

        self.title = tk.Label(side, text="", font=("Helvetica", 13, "bold"), anchor="w", bg=PANEL, fg=INK)
        self.title.pack(fill="x")
        self.hint = tk.Label(side, text="", wraplength=300, justify="left", anchor="w", bg=PANEL, fg=MUTED)
        self.hint.pack(fill="x", pady=(2, 8))

        tk.Radiobutton(side, text="Sesuai urutan", variable=self.mode, value="order",
                       command=self.on_mode, bg=PANEL, fg=INK, activebackground=PANEL,
                       cursor="hand2").pack(anchor="w")
        tk.Radiobutton(side, text="Terdekat dulu (Greedy)", variable=self.mode, value="greedy",
                       command=self.on_mode, bg=PANEL, fg=INK, activebackground=PANEL,
                       cursor="hand2").pack(anchor="w")

        row = tk.Frame(side, bg=PANEL)
        row.pack(fill="x", pady=8)
        tk.Button(row, text="Tampilkan rute", command=self.show, bg=HOT, fg="white",
                  relief="flat", padx=10, pady=5, cursor="hand2").pack(side="left")
        tk.Button(row, text="Bandingkan", command=self.compare, bg="#dfe6ea", fg=INK,
                  relief="flat", padx=10, pady=5, cursor="hand2").pack(side="left", padx=6)
        tk.Button(row, text="Ulang", command=self.reset, bg="#dfe6ea", fg=INK,
                  relief="flat", padx=10, pady=5, cursor="hand2").pack(side="left")

        self.out = tk.Text(side, width=42, height=23, wrap="word", state="disabled",
                           relief="flat", bg="white", fg=INK, padx=8, pady=8)
        self.out.pack(fill="both", expand=True)

        self.write(EMPTY_MSG)
        self.redraw()

    def redraw(self):
        c = self.canvas
        c.delete("all")
        for a, b, w in EDGES:
            xa, ya = PLACES[a][1:]
            xb, yb = PLACES[b][1:]
            c.create_line(xa, ya, xb, yb, fill=ROAD, width=5, capstyle="round")
            c.create_text((xa + xb) / 2, (ya + yb) / 2 - 8, text=f"{w:.1f}", fill=MUTED,
                          font=("Helvetica", 9))
        for k, (name, x, y) in PLACES.items():
            if not name:
                c.create_oval(x - 5, y - 5, x + 5, y + 5, fill=ROAD, outline=ROAD)
                continue
            c.create_oval(x - 10, y - 10, x + 10, y + 10, fill="white", outline=INK, width=3)
            c.create_text(x, y + (-22 if y > 440 else 24), text=name, fill=INK,
                          font=("Helvetica", 10, "bold"))
        self.draw_badges()
        self.refresh_text()

    def draw_badges(self):
        self.canvas.delete("badge")
        if self.start is not None:
            self.badge(self.start, "S", HOT)
        for i, d in enumerate(self.dests, 1):
            self.badge(d, str(i), INK)

    def badge(self, k, label, color):
        x, y = PLACES[k][1] + 14, PLACES[k][2] - 14
        self.canvas.create_oval(x - 11, y - 11, x + 11, y + 11, fill=color, outline="white", width=1.5, tags="badge")
        self.canvas.create_text(x, y, text=label, fill="white", font=("Helvetica", 9, "bold"), tags="badge")

    def refresh_text(self):
        if self.start is None:
            self.title.config(text="1. Pilih titik awal")
            self.hint.config(text="Klik satu tempat di peta sebagai titik awal.")
        elif not self.dests:
            self.title.config(text="2. Pilih tujuan")
            self.hint.config(text="Klik minimal satu tempat lain sebagai tujuan. Urutan klik dicatat.")
        else:
            self.title.config(text="3. Pilih cara jalan")
            self.hint.config(text=f"{len(self.dests)} tujuan dipilih. Anda masih bisa menambah tujuan.")

    def write(self, text):
        self.out.config(state="normal")
        self.out.delete("1.0", "end")
        self.out.insert("end", text)
        self.out.config(state="disabled")

    def on_click(self, ev):
        for k, (name, x, y) in PLACES.items():
            if name and (ev.x - x) ** 2 + (ev.y - y) ** 2 <= 16 ** 2:
                self.pick(k)
                return

    def pick(self, k):
        self.clear_anim()
        if self.start is None:
            self.start = k
        elif k == self.start or k in self.dests:
            self.write(f"{PLACES[k][0]} sudah dipilih.")
            return
        else:
            self.dests.append(k)
        self.has_route = False
        self.write("")
        self.redraw()

    def on_mode(self):
        if self.has_route:
            self.show()

    def reset(self):
        self.clear_anim()
        self.start, self.dests = None, []
        self.has_route = False
        self.write(EMPTY_MSG)
        self.redraw()

    def ready(self):
        if self.start is None:
            self.write("Pilih titik awal dulu.")
        elif not self.dests:
            self.write("Pilih minimal satu tujuan.")
        else:
            return True
        return False

    def plan(self, mode):
        if mode == "greedy":
            return plan_greedy(self.graph, self.start, self.dests, self.names)
        return plan_order(self.graph, self.start, self.dests)

    def clear_anim(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.canvas.delete("anim")

    def show(self):
        if not self.ready():
            return
        self.clear_anim()
        self.redraw()
        legs, total, log = self.plan(self.mode.get())
        self.has_route = True

        # Kumpulkan semua ruas jalur jadi daftar segmen agar mudah dianimasikan
        self.steps = []
        self.total_px = 0.0
        for i, leg in enumerate(legs):
            warna = LEG_COLORS[i % len(LEG_COLORS)]
            path = leg["path"]
            for u, v in zip(path, path[1:]):
                x1, y1 = PLACES[u][1:]
                x2, y2 = PLACES[v][1:]
                panjang = math.hypot(x2 - x1, y2 - y1)
                if panjang > 0:
                    self.steps.append((x1, y1, x2, y2, panjang, warna))
                    self.total_px += panjang

        label = "terdekat dulu" if self.mode.get() == "greedy" else "sesuai urutan"
        text = f"TOTAL {total:.1f} km ({label})\n\n"
        for i, leg in enumerate(legs, 1):
            lewat = ", ".join(self.names[k] for k in leg["path"])
            text += f"{i}. {self.names[leg['from']]} -> {self.names[leg['to']]}: {leg['km']:.1f} km\n   lewat {lewat}\n"
        if log:
            text += "\nLangkah Greedy:\n" + "\n".join(log)
        self.write(text)

        if self.steps:
            total_frames = max(60, min(180, int(self.total_px / 4)))
            self.animate(0, total_frames)

    def animate(self, frame, total_frames):
        target = ease_in_out(frame / total_frames) * self.total_px
        self.canvas.delete("anim")

        sudah = 0.0
        cx, cy = self.steps[0][0], self.steps[0][1]
        warna_titik = self.steps[0][5]

        for x1, y1, x2, y2, panjang, warna in self.steps:
            if target >= sudah + panjang:
                self.canvas.create_line(x1, y1, x2, y2, fill=warna, width=6, capstyle="round", tags="anim")
                cx, cy = x2, y2
                warna_titik = warna
                sudah += panjang
            else:
                rasio = (target - sudah) / panjang
                cx = x1 + (x2 - x1) * rasio
                cy = y1 + (y2 - y1) * rasio
                self.canvas.create_line(x1, y1, cx, cy, fill=warna, width=6, capstyle="round", tags="anim")
                warna_titik = warna
                break

        self.draw_badges()
        self.canvas.create_oval(cx - 12, cy - 12, cx + 12, cy + 12, outline=warna_titik, width=2, tags="anim")
        self.canvas.create_oval(cx - 7, cy - 7, cx + 7, cy + 7, fill=warna_titik, outline="white", width=2, tags="anim")

        if frame < total_frames:
            self.after_id = self.root.after(16, self.animate, frame + 1, total_frames)
        else:
            self.after_id = None

    def compare(self):
        if not self.ready():
            return
        a = self.plan("order")[1]
        b = self.plan("greedy")[1]
        selisih = abs(a - b)
        if selisih < 0.05:
            kesimpulan = "Kedua cara menghasilkan jarak yang sama."
        else:
            menang = "Greedy" if b < a else "Urutan Anda"
            kesimpulan = (f"{menang} lebih pendek {selisih:.1f} km.\n"
                          "Greedy tidak selalu optimal karena hanya melihat tujuan terdekat saat ini.")
        self.write(f"Sesuai urutan : {a:.1f} km\nTerdekat dulu : {b:.1f} km\n\n{kesimpulan}")


def main():
    import tkinter as tk
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
