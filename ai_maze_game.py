import tkinter as tk
from collections import deque
import heapq
import random

# ==========================================================
# 1. جزء إعدادات المشكلة (Problem Setup & Helper Functions)
# ==========================================================

# 0 = طريق عادي (تكلفة 1) | 1 = حيطة | 2 = فخ (تكلفة 5)
MAZE = [
    [0, 0, 2, 0, 0, 0],
    [1, 0, 1, 0, 1, 0],
    [0, 0, 0, 2, 1, 0],
    [0, 1, 1, 0, 0, 0],
    [0, 0, 2, 0, 1, 2],
    [1, 0, 0, 0, 0, 0],
]

ROWS = len(MAZE)
COLS = len(MAZE[0])
START = (0, 0)
GOAL = (5, 5)
MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # فوق، تحت، شمال، يمين


def is_goal(state):
    """بتتأكد هل وصلنا للهدف ولا لأ"""
    return state == GOAL


def cost(r, c):
    """تكلفة الخلية: 5 لو فخ، و 1 لو طريق عادي"""
    return 5 if MAZE[r][c] == 2 else 1


def neighbors(state):
    """بترجع الخلايا المجاورة (Children / Neighbors) المتاحة للحركة"""
    r, c = state
    res = []
    for dr, dc in MOVES:
        nr, nc = r + dr, c + dc
        if 0 <= nr < ROWS and 0 <= nc < COLS and MAZE[nr][nc] != 1:
            res.append((nr, nc))
    return res


def heuristic(a, b=GOAL):
    """مسافة مانهاتن بين أي خلية والهدف (تستخدم في A* و Genetic)"""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def get_path(parent, goal=GOAL):
    """بترجع المسار الكامل من البداية للهدف باستخدام قاموس الـ parent"""
    if goal not in parent:
        return []
    path = []
    curr = goal
    while curr is not None:
        path.append(curr)
        curr = parent[curr]
    path.reverse()
    return path


def path_cost(path):
    """بتحسب التكلفة الإجمالية للمسار"""
    if not path:
        return 0
    return sum(cost(r, c) for r, c in path[1:])


# ==========================================================
# 2. جزء الخوارزميات الـ 6 (AI Search Algorithms)
# ==========================================================

def bfs():
    q = deque([START])
    parent = {START: None}

    while q:
        curr = q.popleft()
        if is_goal(curr):
            return get_path(parent, curr)
        for nxt in neighbors(curr):
            if nxt not in parent:
                parent[nxt] = curr
                q.append(nxt)
    return []


def ucs():
    pq = [(0, START)]
    parent = {START: None}
    best_cost = {START: 0}

    while pq:
        g, curr = heapq.heappop(pq)
        if is_goal(curr):
            return get_path(parent, curr)
        for nxt in neighbors(curr):
            ng = g + cost(*nxt)
            if ng < best_cost.get(nxt, float("inf")):
                best_cost[nxt] = ng
                parent[nxt] = curr
                heapq.heappush(pq, (ng, nxt))
    return []


def dfs():
    stack = [START]
    parent = {START: None}
    visited = set()

    while stack:
        curr = stack.pop()
        if curr in visited:
            continue
        visited.add(curr)
        if is_goal(curr):
            return get_path(parent, curr)
        for nxt in neighbors(curr):
            if nxt not in visited:
                parent[nxt] = curr
                stack.append(nxt)
    return []


def dls(limit=12):
    stack = [(START, 0)]
    parent = {START: None}
    best_depth = {START: 0}

    while stack:
        curr, depth = stack.pop()
        if is_goal(curr):
            return get_path(parent, curr)
        if depth < limit:
            for nxt in neighbors(curr):
                if nxt not in best_depth or depth + 1 < best_depth[nxt]:
                    best_depth[nxt] = depth + 1
                    parent[nxt] = curr
                    stack.append((nxt, depth + 1))
    return []


def astar():
    pq = [(heuristic(START), 0, START)]
    parent = {START: None}
    best_g = {START: 0}

    while pq:
        f, g, curr = heapq.heappop(pq)
        if is_goal(curr):
            return get_path(parent, curr)
        for nxt in neighbors(curr):
            ng = g + cost(*nxt)
            if ng < best_g.get(nxt, float("inf")):
                best_g[nxt] = ng
                parent[nxt] = curr
                heapq.heappush(pq, (ng + heuristic(nxt), ng, nxt))
    return []


def genetic():
    pop = [[random.randint(0, 3) for _ in range(25)] for _ in range(80)]
    best_path = []

    def fitness(chrom):
        r, c = START
        path = [(r, c)]
        for m in chrom:
            nr, nc = r + MOVES[m][0], c + MOVES[m][1]
            if 0 <= nr < ROWS and 0 <= nc < COLS and MAZE[nr][nc] != 1:
                r, c = nr, nc
                path.append((r, c))
                if is_goal((r, c)):
                    return 1000 - len(path), path
        return 100 / (1 + heuristic((r, c))), path

    for _ in range(150):
        scored = sorted([(fitness(ch), ch) for ch in pop], key=lambda x: x[0][0], reverse=True)
        best_path = scored[0][0][1]
        if is_goal(best_path[-1]):
            return best_path
        parents = [x[1] for x in scored[:20]]
        pop = parents[:]
        while len(pop) < 80:
            p1, p2 = random.sample(parents, 2)
            child = p1[:12] + p2[12:]
            if random.random() < 0.2:
                child[random.randint(0, 24)] = random.randint(0, 3)
            pop.append(child)
    return best_path


# ==========================================================
# 3. جزء الواجهة الرسومية (GUI - Tkinter)
# ==========================================================

root = tk.Tk()
root.title("AI Maze Game")
root.configure(bg="#1E272E")
root.resizable(False, False)

player = list(START)

# العنوان
tk.Label(
    root, text="AI Treasure Hunt Game",
    font=("Arial", 16, "bold"), bg="#1E272E", fg="#F5F6FA"
).pack(pady=(12, 6))

# المتاهة
canvas = tk.Canvas(
    root, width=COLS * 60, height=ROWS * 60,
    bg="white", highlightthickness=2, highlightbackground="#485460"
)
canvas.pack(padx=15, pady=5)

# دليل الألوان (Legend)
legend = tk.Frame(root, bg="#1E272E")
legend.pack(pady=4)
for text, color in [("Start", "#2ECC71"), ("Goal", "#F1C40F"), ("Wall", "#2C3E50"), ("Trap(5)", "#E67E22"), ("Path", "#3498DB")]:
    tk.Label(legend, text="■ " + text, fg=color, bg="#1E272E", font=("Arial", 9, "bold")).pack(side="left", padx=5)

# شريط النتيجة
info = tk.Label(
    root, text="العب بالأسهم أو اختار Algorithm",
    font=("Arial", 11, "bold"), bg="#2C3A47", fg="#00CEC9", width=38, pady=6
)
info.pack(pady=8)


def draw(path=[]):
    canvas.delete("all")
    for r in range(ROWS):
        for c in range(COLS):
            color = "white"
            if MAZE[r][c] == 1:
                color = "#2C3E50"
            elif MAZE[r][c] == 2:
                color = "#E67E22"
            if (r, c) in path:
                color = "#3498DB"
            if (r, c) == START:
                color = "#2ECC71"
            if (r, c) == GOAL:
                color = "#F1C40F"

            canvas.create_rectangle(c * 60, r * 60, c * 60 + 60, r * 60 + 60, fill=color, outline="#BDC3C7")
            if MAZE[r][c] == 2:
                canvas.create_text(c * 60 + 30, r * 60 + 30, text="5", font=("Arial", 11, "bold"), fill="white")

    pr, pc = player
    canvas.create_oval(pc * 60 + 15, pr * 60 + 15, pc * 60 + 45, pr * 60 + 45, fill="#E74C3C", outline="white", width=2)


def run_algo(name, func):
    path = func()
    draw(path)
    if path and is_goal(path[-1]):
        info.config(text=f"{name}  |  Steps: {len(path) - 1}  |  Cost: {path_cost(path)}")
    else:
        info.config(text=f"{name}  |  لم يصل للهدف")


def reset_game():
    player[0], player[1] = START
    draw()
    info.config(text="العب بالأسهم أو اختار Algorithm")


def move(dr, dc):
    nr, nc = player[0] + dr, player[1] + dc
    if 0 <= nr < ROWS and 0 <= nc < COLS and MAZE[nr][nc] != 1:
        player[0], player[1] = nr, nc
        draw()
        if is_goal(tuple(player)):
            info.config(text="مبروك! وصلت للكنز 🎉")


# زراير الخوارزميات
btn_frame = tk.Frame(root, bg="#1E272E")
btn_frame.pack(pady=(4, 12))

algos = [
    ("BFS", bfs, "#0984E3"), ("UCS", ucs, "#6C5CE7"), ("DFS", dfs, "#00B894"),
    ("DLS", dls, "#00CEC9"), ("A*", astar, "#E17055"), ("Genetic", genetic, "#D63031")
]
for i, (name, fn, col) in enumerate(algos):
    tk.Button(
        btn_frame, text=name, width=10, bg=col, fg="white",
        font=("Arial", 10, "bold"), relief="flat", pady=4,
        command=lambda n=name, f=fn: run_algo(n, f)
    ).grid(row=i // 3, column=i % 3, padx=5, pady=4)

# زرار Reset
tk.Button(
    root, text="Reset Game", width=20, bg="#7F8C8D", fg="white",
    font=("Arial", 10, "bold"), relief="flat", pady=4, command=reset_game
).pack(pady=(0, 12))

root.bind("<Up>", lambda e: move(-1, 0))
root.bind("<Down>", lambda e: move(1, 0))
root.bind("<Left>", lambda e: move(0, -1))
root.bind("<Right>", lambda e: move(0, 1))

draw()
root.mainloop()