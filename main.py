from cmu_graphics import *
import math

#AI data center simulation game; resource management and optimization :)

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
PADDING = 12
CARD_W, CARD_H = 155, 44
CARD_GAP = 8
BAR_W, BAR_H = 44, 6
TITLE_SIZE = 16
TEXT_SIZE = 12
BOTTOM_H = 44

CARD_COLOR = 'steelBlue'
BAR_BACKGROUND = 'dimGray'
BAR_FILL = 'lightGreen'
TEXT_COLOR = 'white'

POLICIES = ['Manual', 'FCFS', 'SJF', 'EDF']
ACTIVE_COLOR = 'steelBlue'
INACTIVE_COLOR = 'dimGray'

SERVER_DATA = [
    (1, 1, 80, 10),
    (2, 2, 24, 5),
    (3, 1, 48, 8)
]

REQUEST_DATA = [
    (1, 12, 20, 0, 5),
    (2, 16, 30, 1, 8),
    (3, 8, 10, 2, 6),
    (4, 24, 40, 3, 10),
    (5, 40, 25, 4, 12),
    (6, 16, 20, 4, 9),
    (7, 8, 15, 5, 11),
    (8, 32, 35, 5, 14)
]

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
        self.policy = 'Manual'


# ==================== SIMULATION ====================

def moveArrived(sim):
    for request in sim.future[:]:
        if request.arrival <= sim.time:
            sim.future.remove(request)
            sim.incoming.append(request)


def assign(sim, request, server):
    if request not in sim.incoming:
        return False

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

    if sim.policy != 'Manual':
        autoPlace(sim)

    for server in sim.servers:
        advanceRunning(server, sim, dt)
        startWaiting(server)

def lateCount(sim):
    total = 0
    for request in sim.finished:
        if request.isLate():
            total += 1
    return total

def isFinished(sim):
    if sim.future or sim.incoming:
        return False

    for server in sim.servers:
        if server.waiting or server.running:
            return False

    return True


# scheduling

def fcfsKey(request):
    return request.arrival

def sjfKey(request):
    return request.work

def edfKey(request):
    return request.deadline

def pickNext(sim):
    if not sim.incoming:
        return None

    if sim.policy == 'FCFS':
        return min(sim.incoming, key=fcfsKey)

    if sim.policy == 'SJF':
        return min(sim.incoming, key=sjfKey)

    if sim.policy == 'EDF':
        return min(sim.incoming, key=edfKey)

    return None

def autoPlace(sim):
    request = pickNext(sim)

    if request == None:
        return

    best = None

    for server in sim.servers:
        if server.capacity >= request.memory:
            if best == None or server.freeMemory() > best.freeMemory():
                best = server

    if best != None:
        assign(sim, request, best)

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
    drawMemory(server)


def drawMemory(server):
    height = server.capacity * SERVER_SCALE
    x, y = toScreen(server.col, server.row, height)
    y -= TILE_H / 2

    used = server.usedMemory()
    fraction = used / server.capacity

    drawBar(x - BAR_W/2, y, BAR_W, fraction)
    drawLabel(f'{used}/{server.capacity} GB',
              x, y - TEXT_SIZE, fill=TEXT_COLOR,
              size=TEXT_SIZE)

def drawBar(x, y, width, fraction):
    drawRect(x, y, width, BAR_H, fill=BAR_BACKGROUND)

    if fraction > 0:
        drawRect(x, y, width * fraction, BAR_H, fill=BAR_FILL)

def serverDepth(server):
    return server.col + server.row

def serverAt(app, x, y):
    servers = sorted(app.sim.servers, key=serverDepth, reverse=True)

    for server in servers:
        sx, sy = toScreen(server.col, server.row)
        height = server.capacity * SERVER_SCALE

        w = TILE_W * (0.5 - SERVER_INSET)
        h = TILE_H * (0.5 - SERVER_INSET)

        if sx-w <= x <= sx+w and sy-height-h <= y <= sy+h:
            return server

    return None

def cardY(index):
    return TITLE_SIZE * 2 + PADDING + index * (CARD_H + CARD_GAP)

def drawWorld(app):
    drawFloor(app)
    for server in sorted(app.sim.servers, key=serverDepth):
        drawServer(server)

def drawCard(request, x, y):
    drawRect(x, y, CARD_W, CARD_H, fill=CARD_COLOR)

    drawLabel(f'R{request.rid}: {request.memory} GB',
              x + CARD_W/2, y + CARD_H/3,
              fill=TEXT_COLOR, bold=True)

    drawLabel(f'Deadline: {request.deadline}s',
              x + CARD_W/2, y + CARD_H*2/3,
              fill=TEXT_COLOR, size=TEXT_SIZE)

def drawIncoming(app):
    drawLabel('INCOMING', PADDING, PADDING,
              align='left-top', fill=TEXT_COLOR,
              size=TITLE_SIZE)

    for i, request in enumerate(app.sim.incoming):
        if cardY(i) + CARD_H > app.height - BOTTOM_H:
            break

        if request != app.dragged:
            drawCard(request, PADDING, cardY(i))

def drawStatus(app):
    sim = app.sim
    x = app.width - CARD_W - PADDING
    y = PADDING

    drawLabel(f'Time: {sim.time:.1f}s', x, y,
              fill=TEXT_COLOR, align='left-top')

    y += TITLE_SIZE * 2

    for server in sim.servers:
        if y + TITLE_SIZE * 2 > app.height - BOTTOM_H:
            break

        drawLabel(f'GPU {server.capacity} GB', x, y,
                  fill=TEXT_COLOR, align='left-top', bold=True)
        y += TITLE_SIZE

        drawLabel(f'Waiting: {len(server.waiting)}', x, y,
                  fill=TEXT_COLOR, align='left-top')
        y += TITLE_SIZE

        for request in server.running:
            if y + TITLE_SIZE * 2 > app.height - BOTTOM_H:
                break

            drawLabel(f'R{request.rid}: {request.progress:.0%}',
                      x, y, fill=TEXT_COLOR, align='left-top')
            y += TITLE_SIZE

            drawBar(x, y, CARD_W, request.progress)
            y += BAR_H + PADDING

        y += PADDING

def drawPolicies(app):
    w = app.width / len(POLICIES)
    y = app.height - BOTTOM_H

    for i, policy in enumerate(POLICIES):
        color = INACTIVE_COLOR

        if app.sim.policy == policy:
            color = ACTIVE_COLOR

        drawRect(i*w, y, w, BOTTOM_H,
                 fill=color, border=BACKGROUND)

        drawLabel(f'{i}: {policy}', i*w + w/2,
                  y + BOTTOM_H/2, fill=TEXT_COLOR)

# ==================== EVENT HANDLERS ====================

def onAppStart(app):
    app.hoverTile = None
    app.dragged = None
    app.dragX = 0
    app.dragY = 0
    app.paused = True
    app.ended = False
    app.stepsPerSecond = STEPS_PER_SECOND

    servers = []
    requests = []

    for data in SERVER_DATA:
        servers.append(Server(*data))

    for data in REQUEST_DATA:
        requests.append(Request(*data))

    app.sim = Simulation(servers, requests)
    moveArrived(app.sim)


def onMouseMove(app, mouseX, mouseY):
    col, row = toGrid(mouseX, mouseY)

    if 0 <= col < BOARD_COLS and 0 <= row < BOARD_ROWS:
        app.hoverTile = (col, row)
    else:
        app.hoverTile = None


def onMousePress(app, mouseX, mouseY):
    if app.ended:
        return

    if app.height - BOTTOM_H <= mouseY < app.height:
        if 0 <= mouseX < app.width:
            w = app.width / len(POLICIES)
            app.sim.policy = POLICIES[int(mouseX / w)]
            app.dragged = None
        return

    if app.sim.policy != 'Manual':
        return

    for i, request in enumerate(app.sim.incoming):
        y = cardY(i)

        if y + CARD_H > app.height - BOTTOM_H:
            break

        if (PADDING <= mouseX <= PADDING + CARD_W and
            y <= mouseY <= y + CARD_H):

            app.dragged = request
            app.dragX = mouseX
            app.dragY = mouseY
            break

def onMouseDrag(app, mouseX, mouseY):
    if app.dragged != None:
        app.dragX = mouseX
        app.dragY = mouseY

def onMouseRelease(app, mouseX, mouseY):
    if app.dragged != None:
        server = serverAt(app, mouseX, mouseY)

        if server != None:
            assign(app.sim, app.dragged, server)

        app.dragged = None

def onKeyPress(app, key):
    if key == 'r':
        onAppStart(app)

    elif key == 'space':
        app.paused = not app.paused

    elif key in ['0', '1', '2', '3']:
        app.sim.policy = POLICIES[int(key)]
        app.dragged = None
        
def onStep(app):
    if not app.paused and not app.ended:
        step(app.sim, 1 / app.stepsPerSecond)

        if isFinished(app.sim):
            app.ended = True

def redrawAll(app):
    drawRect(0, 0, app.width, app.height, fill=BACKGROUND)

    drawWorld(app)
    drawIncoming(app)
    drawStatus(app)
    drawPolicies(app)

    finished = len(app.sim.finished)
    late = lateCount(app.sim)

    drawLabel(f'Finished: {finished} | Late: {late}',
              app.width/2, PADDING,
              fill=TEXT_COLOR, size=TITLE_SIZE)

    if app.ended:
        message = 'Shift complete! Press R to restart'
    elif app.paused:
        message = 'Paused - Press SPACE to start'
    else:
        message = 'SPACE: Pause | R: Restart'

    drawLabel(message, app.width/2,
              app.height-BOTTOM_H-PADDING,
              fill=TEXT_COLOR)

    if app.dragged != None:
        drawCard(app.dragged, app.dragX-CARD_W/2,
                 app.dragY-CARD_H/2)


runApp(width=WINDOW_W, height=WINDOW_H)