from simulation import *
import math


# ai-assisted implementation based on my design
def toScreen(col, row, z=0):  # (grid column, grid row, height above the floor in pixels)
    x = ORIGIN_X + (col - row) * TILE_W / 2
    y = ORIGIN_Y + (col + row) * TILE_H / 2 - z
    return x, y


# ai-assisted implementation based on my design
def toGrid(x, y):  # (screen x, screen y) -> (col, row)
    dx = (x - ORIGIN_X) / TILE_W
    dy = (y - ORIGIN_Y) / TILE_H
    return math.floor(dx + dy + 0.5), math.floor(dy - dx + 0.5)


# co-written with ai
def tileCorners(col, row, z=0, inset=0):  # (col, row, height, how much to shrink the tile on each side)
    d = 0.5 - inset  # half a tile minus the shrink
    return [toScreen(col - d, row - d, z), toScreen(col + d, row - d, z),
            toScreen(col + d, row + d, z), toScreen(col - d, row + d, z)]


# co-written with ai
def flat(points):  # [(x, y), (x, y)] -> [x, y, x, y] for drawPolygon
    result = []
    for x, y in points:
        result.append(x)
        result.append(y)
    return result


# co-written with ai
def inBox(x, y, left, top, w, h):  # (point x, point y, box left, box top, box width, box height)
    return left <= x <= left + w and top <= y <= top + h


# co-written with ai
def text(label, x, y, size, color=TEXT_COLOR, font=NUM_FONT, align='center',  # (text, center x, center y, font size, color, font, align)
         opacity=100):
    drawLabel(label, x, y, size=size, fill=color, font=font, align=align,
              bold=font == LABEL_FONT, opacity=opacity)


# co-written with ai
def drawPanel(x, y, w, h, fill, shadow=4, border=INK, opacity=100):  # (left, top, width, height, fill, shadow offset, border color)
    drawRect(x + shadow, y + shadow, w, h, fill=INK, opacity=opacity)  # shadow: the same box moved down and right
    drawRect(x, y, w, h, fill=fill, border=border, borderWidth=2, opacity=opacity)


# co-written with ai
def drawButton(x, y, w, h, label, fill=INACTIVE_COLOR, color=TEXT_COLOR,  # (left, top, width, height, text, fill, text color, font size)
               size=11, font=LABEL_FONT, opacity=100):
    drawPanel(x, y, w, h, fill, 3, INK, opacity)
    text(label, x + w / 2, y + h / 2, size, color, font, opacity=opacity)


# exempt code
# co-written with ai
def drawShape(kind, x, y, size, fill, width=2):  # (job kind, center x, center y, size, fill, border width)
    shape = KIND_SHAPE[kind]
    if shape == 'circle':
        drawCircle(x, y, size, fill=fill, border=INK, borderWidth=width)
    elif shape == 'square':
        drawRect(x - size, y - size, 2 * size, 2 * size, fill=fill, border=INK,
                 borderWidth=width)
    elif shape == 'triangle':
        drawRegularPolygon(x, y + size * 0.2, size * 1.25, 3, fill=fill, border=INK,  # (center x, center y, radius, number of sides)
                           borderWidth=width)
    elif shape == 'diamond':
        drawRegularPolygon(x, y, size * 1.15, 4, fill=fill, border=INK, borderWidth=width)  # (center x, center y, radius, number of sides)
    else:
        drawRegularPolygon(x, y, size * 1.15, 6, fill=fill, border=INK, borderWidth=width)  # (center x, center y, radius, number of sides)


# exempt code
# generated with ai
def serverHeight(server):
    return 36 + server.capacity * SERVER_SCALE  # 36 px base plus more height for more memory


# co-written with ai
def statusColor(server):
    fraction = server.usedMemory() / server.capacity
    if server.isHot():
        return RED
    if fraction > 0.6:  # over 60% of memory used
        return YELLOW
    if fraction > 0:
        return GREEN
    return DIM


# exempt code
# generated with ai
def lanePath(server):  # returns (col, row) points: load -> main lane -> server
    if server.row < LANE_ROW:
        end = server.row + 0.5  # stop at the edge of the server tile
    else:
        end = server.row - 0.5
    return [INGRESS, (server.col, LANE_ROW), (server.col, end)]


# exempt code
# generated with ai
def travelTime(server):
    start, corner, end = lanePath(server)
    distance = (corner[0] - start[0]) + abs(end[1] - corner[1])  # tiles along the main lane + tiles toward the server
    return distance / PACKET_SPEED


# exempt code
# generated with ai
def inFlight(sim, request):
    if request.assignedAt == None:
        return False
    return sim.time - request.assignedAt < travelTime(request.server)  # true while the job is still moving down the lane


# co-written with ai
def drawFloor(app):
    middle = (BOARD_COLS - 1) / 2  # center tile of the board
    x, y = toScreen(middle, middle)
    drawImage(IMAGES + 'floor.png', x, y, align='center')
    if app.hoverTile != None:
        col, row = app.hoverTile
        drawPolygon(*flat(tileCorners(col, row)), fill=GRAY)


# exempt code
# co-written with ai
def drawLanes(app):
    lanes = [(INGRESS, (BOARD_COLS - 3, LANE_ROW))]  # (start (col, row), end (col, row)) of the main lane
    for server in app.sim.servers:
        path = lanePath(server)
        lanes.append((path[1], path[2]))

    for start, end in lanes:
        x1, y1 = toScreen(start[0], start[1])
        x2, y2 = toScreen(end[0], end[1])
        drawLine(x1, y1, x2, y2, fill=INK, lineWidth=12)  # (x1, y1, x2, y2), dark outer line
        drawLine(x1, y1, x2, y2, fill=rgb(58, 62, 76), lineWidth=8)  # (x1, y1, x2, y2), lighter inner line

        length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5  # lane length in pixels
        dx = (x2 - x1) / length  # x step for 1 pixel along the lane
        dy = (y2 - y1) / length  # y step for 1 pixel along the lane
        dash = (app.sim.time * 24) % 24  # dashes 24 px apart that slide with time
        while dash < length:
            dashEnd = min(length, dash + 4)  # each dash is 4 px long
            drawLine(x1 + dx * dash, y1 + dy * dash, x1 + dx * dashEnd, y1 + dy * dashEnd,
                     fill=rgb(94, 90, 69), lineWidth=4)
            dash += 24


# exempt code
# co-written with ai
def drawLoad(app):
    col, row = INGRESS
    x, y = toScreen(col, row)
    drawImage(IMAGES + 'load.png', x, y, align='center')
    if math.sin(app.clock * 4) > 0.6:  # blinking light
        x, y = toScreen(col + 0.42, row, 18)  # (col, row, height)
        drawRect(x + 4, y, 4, 4, fill=GREEN)  # (left, top, width, height)
    x, y = toScreen(col, row, 60)  # 60 px above the floor
    text('LOAD', x, y, 10, DIM, LABEL_FONT)  # (text, x, y, font size, color, font)


# exempt code
# co-written with ai
def point(server, dx, dy, z):  # (server, col offset, row offset, height)
    return toScreen(server.col + dx, server.row + dy, z)


# exempt code
# co-written with ai
def drawServer(app, server):
    name = f'server{server.capacity}'
    if server.isHot() and math.sin(app.clock * 14) > 0:  # switch between the normal and hot image
        name += 'hot'
    x, y = toScreen(server.col, server.row)
    drawImage(IMAGES + name + '.png', x, y, align='center')

    d = 0.5 - SERVER_INSET  # half a tile minus the gap around the server
    height = serverHeight(server)
    z = 8  # first block starts 8 px above the floor
    for request in server.running:
        h = (height - 16) * request.memory / server.capacity  # block height = the job's share of the server's memory
        block = [point(server, d, -d * 0.32, z), point(server, d, d * 0.36, z),  # 4 corners of the block on the server's front side
                 point(server, d, d * 0.36, z + h - 2), point(server, d, -d * 0.32, z + h - 2)]
        opacity = 100
        if inFlight(app.sim, request):
            opacity = 45  # faded while the job is still on the lane
        drawPolygon(*flat(block), fill=KIND_COLOR[request.kind], opacity=opacity)
        z += h  # next block goes on top

    if app.hintServer == server and app.noteTag == 'HINT' and app.clock - app.noteAt < 3:  # hint outline shows for 3 seconds
        drawPolygon(*flat(tileCorners(server.col, server.row)), fill=None,
                    border=YELLOW, borderWidth=2, dashes=(6, 4))  # dashes: 6 px line, 4 px gap


# exempt code
# co-written with ai
def drawMemory(app, server, number):  # (server, GPU number shown on the label)
    status = statusColor(server)
    height = serverHeight(server)
    x, y = toScreen(server.col, server.row, height)
    y -= TILE_H / 2 + 14  # move the label above the top of the server
    used = server.usedMemory()

    drawPanel(x - 60, y - 12, 120, 32, CARD_COLOR, 3)  # (left, top, width, height, fill, shadow offset)
    drawRect(x - 54, y - 4, 8, 8, fill=status)  # small status square (left, top, width, height)
    text(f'GPU-{number}', x - 40, y, 20, align='left')  # (text, x, y, font size)
    text(f'{used}/{server.capacity}', x + 54, y, 20, status, align='right')  # (text, x, y, font size, color)
    drawRect(x - 54, y + 11, 108, 4, fill=GRAY)  # empty memory bar (left, top, width, height)
    if used > 0:
        drawRect(x - 54, y + 11, 108 * used / server.capacity, 4, fill=status)  # filled part of the memory bar
    drawRect(x - 55 + 108 * HOT_LEVEL, y + 8, 2, 10, fill=RED)  # red tick at the 90% hot line

    if server.isHot() and math.sin(app.clock * 10) > -0.2:  # blinking
        drawButton(x - 60, y - 40, 120, 20, 'OVERHEAT  1/2 SPEED', RED, INK, 9)  # (left, top, width, height, text, fill, text color, font size)

    if app.flashServer == server and app.clock - app.flashAt < 1.1:  # red X shows for 1.1 seconds
        cx, cy = toScreen(server.col, server.row, height + 2)  # (col, row, height)
        for color, width in [(INK, 10), (RED, 5)]:
            drawLine(cx - 12, cy - 12, cx + 12, cy + 12, fill=color, lineWidth=width)  # (x1, y1, x2, y2)
            drawLine(cx + 12, cy - 12, cx - 12, cy + 12, fill=color, lineWidth=width)  # (x1, y1, x2, y2)


# exempt code
# co-written with ai
def drawPackets(app):
    sim = app.sim
    for server in sim.servers:
        for request in server.waiting + server.running:
            if inFlight(sim, request):
                start, corner, end = lanePath(server)
                distance = (sim.time - request.assignedAt) * PACKET_SPEED  # tiles traveled so far
                col = min(corner[0], start[0] + distance)  # go along the main lane first
                turned = max(0, distance - (corner[0] - start[0]))  # then tiles traveled toward the server
                if end[1] > corner[1]:
                    row = corner[1] + turned
                else:
                    row = corner[1] - turned
                x, y = toScreen(col, row, 6)  # (col, row, height)
                drawShape(request.kind, x, y, 5, KIND_COLOR[request.kind], 1)  # (kind, x, y, size, fill, border width)


# exempt code
# co-written with ai
def drawEffects(app):
    for x, y, born, drift, size in app.smoke:  # (x, y, time made, sideways drift, size)
        age = (app.clock - born) / 1.4  # 0 -> 1 over 1.4 seconds
        s = size + int(age * 8)  # puff grows as it ages
        color = rgb(93, 96, 107)
        if age < 0.15:
            color = ORANGE
        drawRect(x + drift * age * 6 - s / 2, y - age * 52 - s / 2, s, s, fill=color,  # (left, top, width, height), drifts sideways and rises
                 opacity=(1 - age) * 85)

    for x, y, label, color, born in app.popups:  # (x, y, text, color, time made)
        age = (app.clock - born) / 1.2  # 0 -> 1 over 1.2 seconds
        text(label, x + 2, y + 2 - age * 40, 28, INK, opacity=100 * (1 - age))  # shadow 2 px off, rises 40 px
        text(label, x, y - age * 40, 28, color, opacity=100 * (1 - age))  # (text, x, y, font size, color)

    if app.clock - app.flashAt < 1.8:  # flash message shows for 1.8 seconds
        server = app.flashServer
        message = app.flashText
        x, y = toScreen(server.col, server.row, serverHeight(server) + 88)  # 88 px above the top of the server
        w = len(message) * 9 + 28  # box width fits the message
        drawButton(x - w / 2, y - 14, w, 28, message, RED, INK)


# exempt code
# generated with ai
def serverDepth(server):
    return server.col + server.row  # bigger = closer to the front


# co-written with ai
def serverAt(app, x, y):
    w = TILE_W * (0.5 - SERVER_INSET)  # half the server width in pixels
    h = TILE_H * (0.5 - SERVER_INSET)  # half the server depth in pixels
    for server in sorted(app.sim.servers, key=serverDepth, reverse=True):  # front servers checked first
        sx, sy = toScreen(server.col, server.row)
        if sx - w <= x <= sx + w and sy - serverHeight(server) - h <= y <= sy + h:  # inside the box from the bottom of the tile up to the server top
            return server
    return None


# co-written with ai
def cardY(index):
    return CARD_TOP + index * (CARD_H + CARD_GAP)  # top y of the card at this index


# co-written with ai
def drawWorld(app):
    drawFloor(app)
    drawLanes(app)
    drawLoad(app)
    servers = app.sim.servers
    for server in sorted(servers, key=serverDepth):
        drawServer(app, server)
    for i in range(len(servers)):
        drawMemory(app, servers[i], i + 1)
    drawPackets(app)
    drawEffects(app)


# co-written with ai
def drawCard(app, request, x, y, lifted=False):  # (request, left, top, lifted = being dragged)
    color = KIND_COLOR[request.kind]
    if lifted:
        drawPanel(x, y, CARD_W, CARD_H, INACTIVE_COLOR, 8, color)  # (left, top, width, height, fill, shadow offset, border)
    else:
        drawPanel(x, y, CARD_W, CARD_H, CARD_COLOR, 3)  # (left, top, width, height, fill, shadow offset)
    drawShape(request.kind, x + 22, y + 23, 8, color)  # (kind, x, y, size, fill)
    text(f'R{request.rid}', x + 42, y + 15, 22, align='left')  # job id, top line
    text(request.kind, x + 42, y + 33, 13, DIM, FONT, 'left')  # job kind, second line
    memoryColor = TEXT_COLOR
    if request.memory >= 30:  # 30 GB or more shows in orange
        memoryColor = ORANGE
    text(f'{request.memory} GB', x + CARD_W - 10, y + 15, 22, memoryColor, align='right')

    left = max(0, request.deadline - app.sim.time)  # time left before the job leaves
    k = left / (request.deadline - request.arrival)  # fraction of wait time left (1 = full, 0 = gone)
    if k > 0.5:
        color = GREEN
    elif k > 0.25:
        color = YELLOW
    else:
        color = RED
    text(f'{left / TIME_SCALE:.0f}s', x + CARD_W - 10, y + 33, 18, color, align='right')  # seconds left
    drawRect(x + 4, y + CARD_H - 6, CARD_W - 8, 3, fill=GRAY)  # empty timer bar (left, top, width, height)
    if k > 0:
        drawRect(x + 4, y + CARD_H - 6, (CARD_W - 8) * k, 3, fill=color)  # filled part of the timer bar


# co-written with ai
def drawPreview(app):
    target = serverAt(app, app.dragX, app.dragY)
    for server in app.sim.servers:
        label, color = app.preview[server]
        if app.level >= 2 and color != RED:
            continue
        if app.level == 1:
            label = ''
        x, y = toScreen(server.col, server.row, serverHeight(server) + 66)  # 66 px above the top of the server
        w = len(label) * 11 + 24  # box width fits the label
        border = INK
        if server == target:
            border = YELLOW
        drawPanel(x - w / 2, y - 15, w, 30, color, 4, border)  # (left, top, width, height, fill, shadow offset, border)
        text(label, x, y, 24, INK)


# exempt code
# co-written with ai
def drawPointer(app):
    x = PADDING + CARD_W + 18 + math.sin(app.clock * 8) * 6  # bounces left and right next to the first card
    y = cardY(0) + CARD_H / 2
    drawPolygon(x, y, x + 22, y - 14, x + 22, y + 14, fill=YELLOW, border=INK, borderWidth=2)  # triangle (x1, y1, x2, y2, x3, y3) pointing at the card
