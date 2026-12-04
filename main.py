from cmu_graphics import *
from screens import *

#AI data center simulation game; resource management and optimization :)


#independently written
def onAppStart(app):
    app.setMaxShapeCount(8000)  # allow up to 8000 shapes per frame
    app.stepsPerSecond = STEPS_PER_SECOND
    app.clock = 0
    app.endAt = 0
    app.mouseX = 0
    app.mouseY = 0
    app.dragX = 0
    app.dragY = 0
    app.best = [0] * len(LEVELS)  # best stars for each level
    app.record = 0  # longest ENDLESS time
    app.speed = 1  # 1x, 2x or 3x
    app.hoverTile = None  # (col, row) under the mouse
    startLevel(app, 0)
    app.screen = 'map'


# co-written with ai
def onMouseMove(app, mouseX, mouseY):
    app.mouseX = mouseX
    app.mouseY = mouseY
    col, row = toGrid(mouseX, mouseY)  # tile under the mouse

    if 0 <= col < BOARD_COLS and 0 <= row < BOARD_ROWS:
        app.hoverTile = (col, row)
    else:
        app.hoverTile = None


# co-written with ai
def onMousePress(app, mouseX, mouseY):
    if app.screen == 'map':
        for i in range(len(LEVELS)):
            if inBox(mouseX, mouseY, 432 + i * 120, 492, 56, 56):  # level button i (mouse x, mouse y, left, top, width, height)
                openLevel(app, i)

    elif app.screen == 'intro':
        startLevel(app, 0)

    elif app.screen == 'report':
        for label, x, w in reportButtons(app):  # each button is (text, left, width)
            if inBox(mouseX, mouseY, x, 560, w, 40):  # (mouse x, mouse y, left, top, width, height)
                if label == 'RETRY':
                    startLevel(app, app.level)
                elif label == 'HOME':
                    app.screen = 'map'
                else:
                    startLevel(app, app.level + 1)

    elif inBox(mouseX, mouseY, 1176, 15, 80, 26):  # HOME button in the top bar
        app.screen = 'map'

    elif app.ended:
        return

    elif app.height - BOTTOM_H <= mouseY < app.height:  # click in the bottom bar
        if inBox(mouseX, mouseY, 24, 668, 36, 36):  # pause button
            app.running = not app.running
        elif inBox(mouseX, mouseY, 68, 668, 44, 36):  # speed button
            app.speed = app.speed % 3 + 1  # 1x -> 2x -> 3x -> 1x
        power = powerAt(app, mouseX, mouseY)
        if power != None:
            name, price, info = power  # (power name, price, tooltip text)
            usePower(app, name, price)

    elif inBox(mouseX, mouseY, PADDING, cardY(0), CARD_W, cardY(MAX_CARDS) - cardY(0)):  # click in the card column
        index = int((mouseY - cardY(0)) // (CARD_H + CARD_GAP))  # which card was clicked
        if index < len(app.sim.incoming):
            app.dragged = app.sim.incoming[index]
            app.dragX = mouseX
            app.dragY = mouseY
            app.preview = {}
            for server in app.sim.servers:
                app.preview[server] = predict(app.sim, app.dragged, server)  # (label, color) shown above each server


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
        name, price, info = POWERS[0]  # HINT is the first power
        usePower(app, name, price)


# co-written with ai
def onStep(app):
    app.clock += 1 / STEPS_PER_SECOND  # real seconds since the app started
    sim = app.sim

    if app.screen == 'run' and app.running and not frozen(app):
        for i in range(app.speed):  # run 1, 2 or 3 steps per frame
            if not app.ended:
                runStep(app)
        if app.dragged not in sim.incoming:
            app.dragged = None
        if int(app.clock * 30) % 2 == 0:  # add smoke every other frame
            for server in sim.servers:
                if server.isHot():
                    addSmoke(app, server)

    if app.screen == 'run' and app.ended and app.clock - app.endAt > 0.8:  # wait 0.8 seconds before the results screen
        app.screen = 'report'

    # exempt code
    # ai generated
    removeOldEffects(app)
    for i in range(min(len(sim.incoming), MAX_CARDS)):  # slide each card toward its spot in the list
        request = sim.incoming[i]
        y = app.cardPos.get(request.rid, cardY(i) + 30)  # a new card starts 30 px below its spot
        app.cardPos[request.rid] = y + (cardY(i) - y) * 0.25  # move 25% of the way each frame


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
        drawCard(app, app.dragged, app.dragX - 40, app.dragY - CARD_H / 2, True)  # (request, left, top, lifted)
    elif app.screen == 'run' and app.level == 0 and frozen(app):
        drawPointer(app)

    if app.screen == 'report':
        drawReport(app)


runApp(width=WINDOW_W, height=WINDOW_H)
