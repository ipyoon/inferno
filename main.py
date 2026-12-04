from cmu_graphics import *
from screens import *

#AI data center simulation game; resource management and optimization :)


#independently written
def onAppStart(app):
    app.setMaxShapeCount(8000)
    app.stepsPerSecond = STEPS_PER_SECOND
    app.clock = 0
    app.endAt = 0
    app.mouseX = 0
    app.mouseY = 0
    app.dragX = 0
    app.dragY = 0
    app.best = [0] * len(LEVELS)
    app.record = 0
    app.speed = 1
    app.hoverTile = None
    startLevel(app, 0)
    app.screen = 'map'


# co-written with ai
def onMouseMove(app, mouseX, mouseY):
    app.mouseX = mouseX
    app.mouseY = mouseY
    col, row = toGrid(mouseX, mouseY)

    if 0 <= col < BOARD_COLS and 0 <= row < BOARD_ROWS:
        app.hoverTile = (col, row)
    else:
        app.hoverTile = None


# co-written with ai
def onMousePress(app, mouseX, mouseY):
    if app.screen == 'map':
        for i in range(len(LEVELS)):
            if inBox(mouseX, mouseY, 432 + i * 120, 492, 56, 56):
                openLevel(app, i)

    elif app.screen == 'intro':
        startLevel(app, 0)

    elif app.screen == 'report':
        for label, x, w in reportButtons(app):
            if inBox(mouseX, mouseY, x, 560, w, 40):
                if label == 'RETRY':
                    startLevel(app, app.level)
                elif label == 'HOME':
                    app.screen = 'map'
                else:
                    startLevel(app, app.level + 1)

    elif inBox(mouseX, mouseY, 1176, 15, 80, 26):
        app.screen = 'map'

    elif app.ended:
        return

    elif app.height - BOTTOM_H <= mouseY < app.height:
        if inBox(mouseX, mouseY, 24, 668, 36, 36):
            app.running = not app.running
        elif inBox(mouseX, mouseY, 68, 668, 44, 36):
            app.speed = app.speed % 3 + 1
        power = powerAt(app, mouseX, mouseY)
        if power != None:
            name, price, info = power
            usePower(app, name, price)

    elif inBox(mouseX, mouseY, PADDING, cardY(0), CARD_W, cardY(MAX_CARDS) - cardY(0)):
        index = int((mouseY - cardY(0)) // (CARD_H + CARD_GAP))
        if index < len(app.sim.incoming):
            app.dragged = app.sim.incoming[index]
            app.dragX = mouseX
            app.dragY = mouseY
            app.preview = {}
            for server in app.sim.servers:
                app.preview[server] = predict(app.sim, app.dragged, server)


# co-written with ai
def onMouseDrag(app, mouseX, mouseY):
    onMouseMove(app, mouseX, mouseY)
    if app.dragged != None:
        app.dragX = mouseX
        app.dragY = mouseY


# co-written with ai
def onMouseRelease(app, mouseX, mouseY):
    if app.dragged != None:
        server = serverAt(app, mouseX, mouseY)

        if server != None and not assign(app.sim, app.dragged, server):
            note(app, 'MEMORY', 'That job does not fit on this server.')
            app.flashServer = server
            app.flashText = f'NEEDS {app.dragged.memory} GB, MAX {server.capacity} GB'
            app.flashAt = app.clock

        app.dragged = None


# co-written with ai
def onKeyPress(app, key):
    if key in ['1', '2', '3', '4']:
        startLevel(app, int(key) - 1)

    elif app.screen == 'map':
        if key == 'enter':
            openLevel(app, 0)

    elif app.screen == 'intro':
        if key in ['enter', 'space']:
            startLevel(app, 0)

    elif key == 'r':
        startLevel(app, app.level)

    elif key == 'm':
        app.screen = 'map'

    elif key == 'enter' and app.screen == 'report':
        if not lastLevel(app):
            startLevel(app, app.level + 1)

    elif app.screen != 'run' or app.ended:
        return

    elif key == 'space':
        app.running = not app.running

    elif key == 'h' and not endless(app):
        name, price, info = POWERS[0]
        usePower(app, name, price)


# co-written with ai
def onStep(app):
    app.clock += 1 / STEPS_PER_SECOND
    sim = app.sim

    if app.screen == 'run' and app.running and not frozen(app):
        for i in range(app.speed):
            if not app.ended:
                runStep(app)
        if app.dragged not in sim.incoming:
            app.dragged = None
        if int(app.clock * 30) % 2 == 0:
            for server in sim.servers:
                if server.isHot():
                    addSmoke(app, server)

    if app.screen == 'run' and app.ended and app.clock - app.endAt > 0.8:
        app.screen = 'report'

    removeOldEffects(app)
    for i in range(min(len(sim.incoming), MAX_CARDS)):
        request = sim.incoming[i]
        y = app.cardPos.get(request.rid, cardY(i) + 30)
        app.cardPos[request.rid] = y + (cardY(i) - y) * 0.25


# co-written with ai
def redrawAll(app):
    if app.screen == 'map':
        drawMap(app)
        return
    if app.screen == 'intro':
        drawIntro(app)
        return

    drawRect(0, 0, app.width, app.height, fill=BACKGROUND)

    drawWorld(app)
    drawIncoming(app)
    drawBottomBar(app)
    drawTopBar(app)
    drawCaption(app)

    if app.dragged != None:
        drawPreview(app)
        drawCard(app, app.dragged, app.dragX - 40, app.dragY - CARD_H / 2, True)
    elif app.screen == 'run' and app.level == 0 and frozen(app):
        drawPointer(app)

    if app.screen == 'report':
        drawReport(app)


runApp(width=WINDOW_W, height=WINDOW_H)
