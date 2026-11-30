from cmu_graphics import *
import math

# ==================== SETTINGS ====================

WINDOW_W, WINDOW_H = 800, 600
BOARD_COLS, BOARD_ROWS = 6, 6
TILE_W = 64
TILE_H = TILE_W / 2
ORIGIN_X = WINDOW_W / 2
ORIGIN_Y = WINDOW_H / 4

SERVER_SCALE = 1.2
SERVER_INSET = 1 / 6
STEPS_PER_SECOND = 30

BACKGROUND = rgb(17, 18, 22)
FLOOR_COLORS = ['darkSlateGray', 'dimGray']
SERVER_TOP = 'lightGray'
SERVER_LEFT = 'gray'
SERVER_RIGHT = 'darkGray'
HOVER_COLOR = 'gold'


# ==================== CLASSES ====================

class Request:
    def __init__(self, rid, memory, work, arrival, deadline):
        self.rid = rid
        self.memory = memory
        self.work = work
        self.arrival = arrival
        self.deadline = deadline
        self.progress = 0
        self.finishTime = None

    def isLate(self):
        return (self.finishTime != None and
                self.finishTime > self.deadline)


class Server:
    def __init__(self, col, row, capacity, speed):
        self.col = col
        self.row = row
        self.capacity = capacity
        self.speed = speed
        self.waiting = []
        self.running = []

    def usedMemory(self):
        total = 0
        for request in self.running:
            total += request.memory
        return total

    def freeMemory(self):
        return self.capacity - self.usedMemory()


class Simulation:
    def __init__(self, servers, requests):
        self.time = 0
        self.servers = servers
        self.future = requests[:]
        self.incoming = []
        self.finished = []


# ==================== SIMULATION ====================

def moveArrived(sim):
    for request in sim.future[:]:
        if request.arrival <= sim.time:
            sim.future.remove(request)
            sim.incoming.append(request)


def assign(sim, request, server):
    if request.memory > server.capacity:
        return False

    sim.incoming.remove(request)
    server.waiting.append(request)
    return True


def startWaiting(server):
    while server.waiting:
        request = server.waiting[0]

        if request.memory > server.freeMemory():
            break

        server.waiting.pop(0)
        server.running.append(request)


def advanceRunning(server, sim, dt):
    for request in server.running[:]:
        request.progress += dt * server.speed / request.work

        if request.progress >= 1:
            request.progress = 1
            request.finishTime = sim.time
            server.running.remove(request)
            sim.finished.append(request)


def step(sim, dt):
    sim.time += dt
    moveArrived(sim)

    for server in sim.servers:
        advanceRunning(server, sim, dt)
        startWaiting(server)


# ==================== GRAPHICS ====================

def toScreen(col, row, z=0):
    x = ORIGIN_X + (col - row) * TILE_W / 2
    y = ORIGIN_Y + (col + row) * TILE_H / 2 - z
    return x, y


def toGrid(x, y):
    dx = (x - ORIGIN_X) / TILE_W
    dy = (y - ORIGIN_Y) / TILE_H
    return math.floor(dx + dy + 0.5), math.floor(dy - dx + 0.5)


def tileCorners(col, row, z=0, inset=0):
    d = 0.5 - inset
    return (toScreen(col-d, row-d, z),
            toScreen(col+d, row-d, z),
            toScreen(col+d, row+d, z),
            toScreen(col-d, row+d, z))


def drawFloor(app):
    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLS):
            t, r, b, l = tileCorners(col, row)
            color = FLOOR_COLORS[(col + row) % 2]

            if app.hoverTile == (col, row):
                color = HOVER_COLOR

            drawPolygon(*t, *r, *b, *l, fill=color)


def drawServer(server):
    col, row = server.col, server.row
    height = server.capacity * SERVER_SCALE

    t, r, b, l = tileCorners(col, row, 0, SERVER_INSET)
    T, R, B, L = tileCorners(col, row, height, SERVER_INSET)

    drawPolygon(*L, *B, *b, *l, fill=SERVER_LEFT)
    drawPolygon(*R, *B, *b, *r, fill=SERVER_RIGHT)
    drawPolygon(*T, *R, *B, *L, fill=SERVER_TOP)


def serverDepth(server):
    return server.col + server.row


def drawWorld(app):
    drawFloor(app)
    for server in sorted(app.sim.servers, key=serverDepth):
        drawServer(server)


# ==================== EVENT HANDLERS ====================

def onAppStart(app):
    app.hoverTile = None
    app.stepsPerSecond = STEPS_PER_SECOND

    # Temporary level data
    servers = [
        Server(1, 1, 80, 10),
        Server(2, 2, 24, 5),
        Server(3, 1, 48, 8)
    ]

    requests = [
        Request(1, 12, 20, 0, 5),
        Request(2, 16, 30, 1, 8),
        Request(3, 8, 10, 2, 6)
    ]

    app.sim = Simulation(servers, requests)


def onMouseMove(app, mouseX, mouseY):
    col, row = toGrid(mouseX, mouseY)

    if 0 <= col < BOARD_COLS and 0 <= row < BOARD_ROWS:
        app.hoverTile = (col, row)
    else:
        app.hoverTile = None


def onStep(app):
    step(app.sim, 1 / app.stepsPerSecond)


def redrawAll(app):
    drawRect(0, 0, app.width, app.height, fill=BACKGROUND)
    drawWorld(app)


runApp(width=WINDOW_W, height=WINDOW_H)