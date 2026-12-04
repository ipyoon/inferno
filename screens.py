from game import *
import math


# co-written with ai
def drawIncoming(app):
    sim = app.sim
    queue = len(sim.incoming)
    drawPanel(PADDING - 8, TOP_H + 8, CARD_W + 16, app.height - BOTTOM_H - TOP_H - 18,
              BACKGROUND)
    drawRect(PADDING - 6, TOP_H + 10, CARD_W + 12, 34, fill=CARD_COLOR)
    text('INCOMING', PADDING + 6, TOP_H + 27, 12, font=LABEL_FONT, align='left')
    queueColor = YELLOW
    if queue > 8:
        queueColor = RED
    text(queue, PADDING + CARD_W - 8, TOP_H + 27, 26, queueColor, align='right')

    for i in range(min(queue, MAX_CARDS)):
        request = sim.incoming[i]
        if request != app.dragged:
            y = app.cardPos.get(request.rid, cardY(i))
            drawCard(app, request, PADDING, y)

    for i in range(min(2, len(sim.future))):
        if queue + i < MAX_CARDS:
            drawNextCard(app, sim.future[i], cardY(queue + i))

    if queue > MAX_CARDS:
        text(f'+{queue - MAX_CARDS} MORE', 136, 590, 11, ORANGE, LABEL_FONT)

    drawGoal(app)


# co-written with ai
def drawNextCard(app, request, y):
    x = PADDING
    drawPanel(x, y, CARD_W, CARD_H, BACKGROUND, 2, GRAY)
    drawShape(request.kind, x + 22, y + 23, 8, GRAY)
    text(f'R{request.rid}', x + 42, y + 15, 22, DIM, align='left')
    text('NEXT', x + 42, y + 33, 13, DIM, FONT, 'left')
    text(f'{request.memory} GB', x + CARD_W - 10, y + 15, 22, DIM, align='right')
    seconds = (request.arrival - app.sim.time) / TIME_SCALE
    text(f'IN {seconds:.0f}s', x + CARD_W - 10, y + 33, 18, DIM, align='right')


# co-written with ai
def drawGoal(app):
    target = LEVELS[app.level]['goal']
    label = f'GOAL  ${target}'
    value = f'${cash(app)}'
    progress = cash(app) / max(1, target)

    if endless(app):
        label, value, progress = 'ALL RIVALS BEATEN', '', 1
        for name, time in app.marks:
            if time > app.sim.time:
                label = f'NEXT  {name}'
                value = f'{time / TIME_SCALE:.0f}s'
                progress = app.sim.time / time
                break

    drawRect(PADDING - 6, 598, CARD_W + 12, 2, fill=INK)
    text(label, PADDING + 6, 614, 10, DIM, LABEL_FONT, 'left')
    valueColor = TEXT_COLOR
    if progress >= 1:
        valueColor = GREEN
    text(value, PADDING + CARD_W - 6, 612, 22, valueColor, align='right')
    drawRect(PADDING + 6, 625, CARD_W - 12, 7, fill=GRAY)
    if progress > 0:
        drawRect(PADDING + 6, 625, (CARD_W - 12) * min(1, progress), 7, fill=GREEN)


# co-written with ai
def drawBottomBar(app):
    drawRect(0, app.height - BOTTOM_H, app.width, BOTTOM_H, fill=CARD_COLOR)
    drawRect(0, app.height - BOTTOM_H - 2, app.width, 3, fill=INK)
    drawButton(24, 668, 36, 36, '')
    if app.running:
        drawRect(36, 678, 4, 16, fill=TEXT_COLOR)
        drawRect(44, 678, 4, 16, fill=TEXT_COLOR)
    else:
        drawPolygon(37, 677, 49, 686, 37, 695, fill=TEXT_COLOR)
    drawButton(68, 668, 44, 36, f'{app.speed}x', size=24, font=NUM_FONT)
    text(f'{int(app.sim.time):02d}s', 126, 686, 24, DIM, align='left')

    money = cash(app)
    powers = powerList(app)
    for i in range(len(powers)):
        name, price, info = powers[i]
        x = 190 + i * 150
        label = f'{name} ${price}'
        if active(app, name):
            drawButton(x, 668, 140, 36, label, YELLOW, INK)
            timeLeft = (app.until[name] - app.clock) / POWER_TIME
            drawRect(x + 4, 698, 132 * timeLeft, 3, fill=INK)
        elif price > money or (name == 'HINT' and app.hinted):
            drawButton(x, 668, 140, 36, label, opacity=40)
        else:
            drawButton(x, 668, 140, 36, label)
    text('CASH', 1110, 677, 10, DIM, LABEL_FONT, 'left')
    text(f'${money}', 1110, 697, 24, YELLOW, align='left')


# co-written with ai
def caption(app):
    sim = app.sim
    if app.clock - app.noteAt < 3:
        return app.noteTag, app.noteText
    power = powerAt(app, app.mouseX, app.mouseY)
    if power != None and app.screen == 'run':
        name, price, info = power
        return 'POWER', f'{info} Costs ${price}.'
    if app.clock - app.startAt < 3 and app.level > 0:
        if endless(app):
            return 'READY', 'Jobs never stop. Each one that leaves costs a life.'
        goal = LEVELS[app.level]['goal']
        return 'READY', f'Finish with ${goal}. On-time jobs earn cash.'
    if app.dragged != None:
        if app.level == 0:
            return 'AIM', 'Time is frozen. Drop on a green tag to finish on time.'
        if app.level == 1:
            return 'AIM', 'Green on time, orange overheats, yellow late, red no room.'
        return 'AIM', 'Check memory and deadlines yourself.'
    if not app.running:
        return 'PAUSED', 'Press Space to keep going.'

    if app.level == 0:
        if nothingPlaced(sim):
            return 'STEP 1', 'Drag the top card onto a server. Time waits for you.'
        for request in sim.incoming:
            if request.memory > 24:
                return 'STEP 2', 'Big jobs need big servers. GPU-2 holds 48 GB.'
        return 'STEP 3', 'The bar under a card drains. If it empties, the job leaves.'

    hot = None
    idle = None
    for i in range(len(sim.servers)):
        server = sim.servers[i]
        if server.isHot() and hot == None:
            hot = i + 1
        if len(server.running) == 0 and len(server.waiting) == 0 and idle == None:
            idle = i + 1
    if hot != None and idle != None:
        return 'HOT', f'GPU-{hot} is over 90% full and runs at half speed. GPU-{idle} is idle.'
    if hot != None:
        return 'HOT', f'GPU-{hot} is over 90% full, so it runs at half speed.'
    if len(sim.incoming) > 6:
        return 'SURGE', 'Requests are arriving faster than you can place them.'
    return 'RUN', 'Drag jobs onto servers. Power-ups below cost cash.'


# co-written with ai
def drawTopBar(app):
    sim = app.sim
    drawRect(0, 0, app.width, 56, fill=CARD_COLOR)
    drawRect(0, 56, app.width, 3, fill=INK)
    drawRect(24, 18, 6, 20, fill=YELLOW)
    drawRect(32, 24, 6, 14, fill=YELLOW)
    text('INFERNO', 48, 29, 28, font=FONT, align='left')
    text(f'LV {app.level + 1}', 188, 21, 10, YELLOW, LABEL_FONT, 'left')
    text(LEVELS[app.level]['name'], 188, 37, 12, font=LABEL_FONT, align='left')

    if active(app, 'SLOW TIME'):
        drawButton(346, 15, 74, 26, 'SLOW', YELLOW, INK)
    elif active(app, 'FAST GPUS'):
        drawButton(346, 15, 74, 26, 'FAST', YELLOW, INK)
    elif app.running:
        drawButton(346, 15, 74, 26, 'RUN', GREEN, INK)
    else:
        drawButton(346, 15, 74, 26, 'PAUSED', YELLOW, INK)

    money = cash(app)
    stats = [('CASH', f'${money}', YELLOW)]
    if endless(app):
        livesColor = TEXT_COLOR
        if lives(app) < 2:
            livesColor = RED
        stats.append(('LIVES', f'{lives(app)}/{LIVES}', livesColor))
        stats.append(('TIME', f'{sim.time / TIME_SCALE:.0f}s', TEXT_COLOR))
    else:
        target = LEVELS[app.level]['goal']
        goalColor = TEXT_COLOR
        if money >= target:
            goalColor = GREEN
        used = 0
        total = 0
        for server in sim.servers:
            used += server.usedMemory()
            total += server.capacity
        stats.append(('GOAL', f'${target}', goalColor))
        stats.append(('MEMORY USED', f'{used * 100 // total}%', TEXT_COLOR))

    total, streak, top = tally(sim)
    comboColor = TEXT_COLOR
    if combo(streak) > 1:
        comboColor = YELLOW
    stats.append(('COMBO', f'x{combo(streak)} ({streak})', comboColor))

    for i in range(len(stats)):
        label, value, color = stats[i]
        x = 470 + i * 160
        drawRect(x - 12, 10, 2, 38, fill=INK)
        text(label, x, 20, 10, DIM, LABEL_FONT, 'left')
        text(value, x, 39, 28, color, align='left')

    drawButton(1176, 15, 80, 26, 'HOME')


# co-written with ai
def drawCaption(app):
    tag, message = caption(app)
    w = len(message) * 9 + 110
    x = app.width / 2 - w / 2
    drawPanel(x, 588, w, 40, CARD_COLOR)
    drawRect(x + 2, 590, 78, 36, fill=YELLOW)
    text(tag, x + 41, 608, 11, INK, LABEL_FONT)
    text(message, x + 94, 608, 18, font=FONT, align='left')


# co-written with ai
def drawMap(app):
    drawRect(0, 0, app.width, app.height, fill=BACKGROUND)
    drawLabel('INFERNO', 648, 228, fill=INK, size=120, font=FONT, bold=True)
    drawLabel('INFERNO', 640, 220, fill=TEXT_COLOR, size=120, font=FONT, bold=True)
    drawRect(440, 282, 400, 8, fill=YELLOW)
    text('You run the data center. Every request has a deadline.', 640, 328, 24, DIM, FONT)
    text('Drag jobs onto servers. On-time jobs earn cash for power-ups.', 640, 372, 18,
         font=FONT)
    if app.record > 0:
        text(f'ENDLESS BEST {app.record / TIME_SCALE:.0f}s', 1256, 40, 28, YELLOW,
             align='right')

    drawRect(460, 516, 120 * (len(LEVELS) - 1), 8, fill=INK)
    for i in range(len(LEVELS)):
        x, y = 460 + i * 120, 520
        stars = app.best[i]
        if inBox(app.mouseX, app.mouseY, x - 28, y - 28, 56, 56):
            drawPanel(x - 26, y - 26, 52, 52, YELLOW)
            text(i + 1, x, y, 32, INK)
        else:
            drawPanel(x - 22, y - 22, 44, 44, INACTIVE_COLOR)
            text(i + 1, x, y, 32)
        text(LEVELS[i]['name'], x, y + 48, 10, font=LABEL_FONT)
        if stars > 0:
            for j in range(3):
                starColor = GRAY
                if j < stars:
                    starColor = YELLOW
                drawStar(x - 16 + j * 16, y + 70, 7, 5, fill=starColor, border=INK,
                         borderWidth=2)

    text('CLICK A LEVEL TO START', 640, 694, 11, DIM, LABEL_FONT)
    drawShortcuts()


# co-written with ai
def drawShortcuts():
    shortcuts = [('1-4', 'Jump to a level'), ('R', 'Restart the level'),
                 ('M', 'Home'), ('SPACE', 'Pause'), ('H', 'Hint')]
    drawPanel(930, 450, 310, 156, CARD_COLOR)
    text('GRADING SHORTCUTS', 946, 470, 10, YELLOW, LABEL_FONT, 'left')
    for i in range(len(shortcuts)):
        key, action = shortcuts[i]
        text(key, 946, 498 + i * 22, 20, YELLOW, align='left')
        text(action, 1010, 498 + i * 22, 15, DIM, FONT, 'left')


# co-written with ai
def drawIntro(app):
    drawImage(IMAGES + 'intro.png', 0, 0, width=app.width, height=app.height)


# co-written with ai
def drawReport(app):
    result = app.result
    drawRect(0, 0, app.width, app.height, fill=rgb(8, 9, 13), opacity=80)

    if endless(app):
        header, title = YELLOW, 'GAME OVER'
    elif result['won']:
        header, title = GREEN, 'SHIFT WON'
    else:
        header, title = RED, 'SHIFT LOST'
    drawPanel(110, 80, 1060, 560, CARD_COLOR, 8)
    drawRect(112, 82, 1056, 34, fill=header)
    text(title, 136, 99, 13, INK, LABEL_FONT, 'left')
    name = LEVELS[app.level]['name']
    text(f'LEVEL {app.level + 1}  {name}', 1144, 99, 11, INK,
         LABEL_FONT, 'right')

    for i in range(3):
        starColor = GRAY
        if i < result['stars']:
            starColor = YELLOW
        drawStar(170 + i * 50, 166, 18, 5, fill=starColor, border=INK, borderWidth=3)
    text(result['summary'], 310, 166, 18, DIM, FONT, 'left')

    drawLeaderboard(app)
    for i in range(len(result['advice'])):
        text(result['advice'][i], 136, 484 + i * 22, 16, DIM, FONT, 'left')

    buttons = reportButtons(app)
    for i in range(len(buttons)):
        label, x, w = buttons[i]
        if i == 0:
            drawButton(x, 560, w, 40, label, YELLOW, INK)
        else:
            drawButton(x, 560, w, 40, label)

    drawRect(644, 136, 3, 480, fill=INK)
    if endless(app):
        drawSurvival(app)
    else:
        drawFinalCash(app)


# co-written with ai
def drawLeaderboard(app):
    text('LEADERBOARD', 136, 210, 10, DIM, LABEL_FONT, 'left')
    if endless(app):
        text('JOBS DONE', 450, 210, 10, DIM, LABEL_FONT, 'right')
        text('SURVIVED', 600, 210, 10, YELLOW, LABEL_FONT, 'right')
    else:
        text('ON TIME', 450, 210, 10, DIM, LABEL_FONT, 'right')
        text('CASH', 600, 210, 10, YELLOW, LABEL_FONT, 'right')

    board = app.result['board']
    for i in range(len(board)):
        name, score, count = board[i]
        y = 240 + i * 34
        color = TEXT_COLOR
        if name == 'YOU':
            color = YELLOW
            drawRect(128, y - 15, 484, 30, fill=INACTIVE_COLOR)
        text(f'{i + 1}. {name}', 136, y, 24, color, align='left')
        text(count, 450, y, 24, color, align='right')
        if endless(app):
            text(f'{score / TIME_SCALE:.0f}s', 600, y, 24, color, align='right')
        else:
            text(f'${score}', 600, y, 24, color, align='right')


# co-written with ai
def drawSurvival(app):
    result = app.result
    text('YOU SURVIVED', 906, 170, 11, DIM, LABEL_FONT)
    text(f'{app.sim.time / TIME_SCALE:.0f}s', 906, 250, 120, YELLOW)
    text(f'BEST {app.record / TIME_SCALE:.0f}s', 906, 330, 28, DIM)
    text(f'{len(app.sim.finished)} JOBS DONE   ${result["earned"]} CASH', 906, 380, 11,
         DIM, LABEL_FONT)
    text(f'BEST COMBO {result["top"]} IN A ROW', 906, 410, 11, YELLOW, LABEL_FONT)


# co-written with ai
def drawFinalCash(app):
    result = app.result
    earned = result['earned']
    target = LEVELS[app.level]['goal']
    color = RED
    if result['won']:
        color = GREEN
    text('FINAL CASH', 906, 170, 11, DIM, LABEL_FONT)
    text(f'${earned}', 906, 250, 120, color)
    text(f'GOAL ${target}', 906, 330, 28, DIM)
    drawRect(706, 356, 400, 14, fill=GRAY)
    if earned > 0:
        drawRect(706, 356, 400 * min(1, earned / target), 14, fill=color)
    text(f'BEST COMBO {result["top"]} IN A ROW', 906, 410, 11, YELLOW, LABEL_FONT)
    if app.spent > 0:
        text(f'POWER-UPS -${app.spent}', 906, 440, 11, RED, LABEL_FONT)
