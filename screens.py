from game import *
import math


# co-written with ai
def drawIncoming(app):
    sim = app.sim
    queue = len(sim.incoming)
    drawPanel(PADDING - 8, TOP_H + 8, CARD_W + 16, app.height - BOTTOM_H - TOP_H - 18,  # card column (left, top, width, height, fill)
              BACKGROUND)
    drawRect(PADDING - 6, TOP_H + 10, CARD_W + 12, 34, fill=CARD_COLOR)  # header strip (left, top, width, height)
    text('INCOMING', PADDING + 6, TOP_H + 27, 12, font=LABEL_FONT, align='left')  # (text, x, y, font size, color, font, align)
    queueColor = YELLOW
    if queue > 8:  # more than 8 waiting turns the count red
        queueColor = RED
    text(queue, PADDING + CARD_W - 8, TOP_H + 27, 26, queueColor, align='right')  # (text, x, y, font size, color, align)

    for i in range(min(queue, MAX_CARDS)):
        request = sim.incoming[i]
        if request != app.dragged:
            y = app.cardPos.get(request.rid, cardY(i))  # sliding y, or its slot y
            drawCard(app, request, PADDING, y)

    for i in range(min(2, len(sim.future))):  # show up to 2 jobs that are coming next
        if queue + i < MAX_CARDS:
            drawNextCard(app, sim.future[i], cardY(queue + i))  # (request, top)

    if queue > MAX_CARDS:
        text(f'+{queue - MAX_CARDS} MORE', 136, 590, 11, ORANGE, LABEL_FONT)  # (text, x, y, font size, color, font)

    drawGoal(app)


# co-written with ai
def drawNextCard(app, request, y):  # (request that hasn't arrived yet, top)
    x = PADDING
    drawPanel(x, y, CARD_W, CARD_H, BACKGROUND, 2, GRAY)  # (left, top, width, height, fill, shadow offset, border)
    drawShape(request.kind, x + 22, y + 23, 8, GRAY)  # (kind, x, y, size, fill)
    text(f'R{request.rid}', x + 42, y + 15, 22, DIM, align='left')
    text('NEXT', x + 42, y + 33, 13, DIM, FONT, 'left')
    text(f'{request.memory} GB', x + CARD_W - 10, y + 15, 22, DIM, align='right')
    seconds = (request.arrival - app.sim.time) / TIME_SCALE  # seconds until it arrives
    text(f'IN {seconds:.0f}s', x + CARD_W - 10, y + 33, 18, DIM, align='right')


# exempt code
# co-written with ai
def drawGoal(app):
    target = LEVELS[app.level]['goal']
    label = f'GOAL  ${target}'
    value = f'${cash(app)}'
    progress = cash(app) / max(1, target)  # 0 -> 1, how close cash is to the goal

    if endless(app):
        label, value, progress = 'ALL RIVALS BEATEN', '', 1  # (label, value, progress)
        for name, time in app.marks:
            if time > app.sim.time:
                label = f'NEXT  {name}'
                value = f'{time / TIME_SCALE:.0f}s'
                progress = app.sim.time / time  # how close you are to passing the next algorithm
                break

    drawRect(PADDING - 6, 598, CARD_W + 12, 2, fill=INK)  # divider line (left, top, width, height)
    text(label, PADDING + 6, 614, 10, DIM, LABEL_FONT, 'left')  # (text, x, y, font size, color, font, align)
    valueColor = TEXT_COLOR
    if progress >= 1:
        valueColor = GREEN
    text(value, PADDING + CARD_W - 6, 612, 22, valueColor, align='right')
    drawRect(PADDING + 6, 625, CARD_W - 12, 7, fill=GRAY)  # empty goal bar (left, top, width, height)
    if progress > 0:
        drawRect(PADDING + 6, 625, (CARD_W - 12) * min(1, progress), 7, fill=GREEN)  # filled part of the goal bar


# exempt code
# co-written with ai
def drawBottomBar(app):
    drawRect(0, app.height - BOTTOM_H, app.width, BOTTOM_H, fill=CARD_COLOR)  # bar background (left, top, width, height)
    drawRect(0, app.height - BOTTOM_H - 2, app.width, 3, fill=INK)  # divider line on top
    drawButton(24, 668, 36, 36, '')  # pause button (left, top, width, height, text)
    if app.running:
        drawRect(36, 678, 4, 16, fill=TEXT_COLOR)  # pause icon: 2 bars (left, top, width, height)
        drawRect(44, 678, 4, 16, fill=TEXT_COLOR)
    else:
        drawPolygon(37, 677, 49, 686, 37, 695, fill=TEXT_COLOR)  # play icon: triangle (x1, y1, x2, y2, x3, y3)
    drawButton(68, 668, 44, 36, f'{app.speed}x', size=24, font=NUM_FONT)  # speed button (left, top, width, height, text, font size)
    text(f'{int(app.sim.time):02d}s', 126, 686, 24, DIM, align='left')  # simulation time (text, x, y, font size, color, align)

    money = cash(app)
    powers = powerList(app)
    for i in range(len(powers)):
        name, price, info = powers[i]  # (power name, price, tooltip text)
        x = 190 + i * 150  # power buttons 150 px apart
        label = f'{name} ${price}'
        if active(app, name):
            drawButton(x, 668, 140, 36, label, YELLOW, INK)  # yellow while active
            timeLeft = (app.until[name] - app.clock) / POWER_TIME  # 1 -> 0 as the power runs out
            drawRect(x + 4, 698, 132 * timeLeft, 3, fill=INK)  # time-left bar (left, top, width, height)
        elif price > money or (name == 'HINT' and app.hinted):
            drawButton(x, 668, 140, 36, label, opacity=40)  # faded when you can't buy it
        else:
            drawButton(x, 668, 140, 36, label)
    text('CASH', 1110, 677, 10, DIM, LABEL_FONT, 'left')  # (text, x, y, font size, color, font, align)
    text(f'${money}', 1110, 697, 24, YELLOW, align='left')


# co-written with ai
def caption(app):
    sim = app.sim
    if app.clock - app.noteAt < 3:  # latest note shows for 3 seconds
        return app.noteTag, app.noteText
    power = powerAt(app, app.mouseX, app.mouseY)
    if power != None and app.screen == 'run':
        name, price, info = power
        return 'POWER', f'{info} Costs ${price}.'
    if app.clock - app.startAt < 3 and app.level > 0:  # start message shows for 3 seconds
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
            return 'STEP 1', 'Drag the top card onto a server. Time waits until you start.'
        for request in sim.incoming:
            if request.memory > 24:  # a job too big for GPU-1 is waiting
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


# exempt code
# co-written with ai
def drawTopBar(app):
    sim = app.sim
    drawRect(0, 0, app.width, 56, fill=CARD_COLOR)  # bar background (left, top, width, height)
    drawRect(0, 56, app.width, 3, fill=INK)  # divider line under the bar
    drawRect(24, 18, 6, 20, fill=YELLOW)  # logo bars (left, top, width, height)
    drawRect(32, 24, 6, 14, fill=YELLOW)
    text('INFERNO', 48, 29, 28, font=FONT, align='left')  # (text, x, y, font size, font, align)
    text(f'LV {app.level + 1}', 188, 21, 10, YELLOW, LABEL_FONT, 'left')  # (text, x, y, font size, color, font, align)
    text(LEVELS[app.level]['name'], 188, 37, 12, font=LABEL_FONT, align='left')

    if active(app, 'SLOW TIME'):
        drawButton(346, 15, 74, 26, 'SLOW', YELLOW, INK)  # status button (left, top, width, height, text, fill, text color)
    elif active(app, 'FAST GPUS'):
        drawButton(346, 15, 74, 26, 'FAST', YELLOW, INK)
    elif app.running:
        drawButton(346, 15, 74, 26, 'RUN', GREEN, INK)
    else:
        drawButton(346, 15, 74, 26, 'PAUSED', YELLOW, INK)

    money = cash(app)
    stats = [('CASH', f'${money}', YELLOW)]  # each stat is (label, value, color)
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
        stats.append(('MEMORY USED', f'{used * 100 // total}%', TEXT_COLOR))  # percent of all memory in use

    total, streak, top = tally(sim)
    comboColor = TEXT_COLOR
    if combo(streak) > 1:
        comboColor = YELLOW
    stats.append(('COMBO', f'x{combo(streak)} ({streak})', comboColor))

    for i in range(len(stats)):
        label, value, color = stats[i]
        x = 470 + i * 160  # stats 160 px apart
        drawRect(x - 12, 10, 2, 38, fill=INK)  # divider (left, top, width, height)
        text(label, x, 20, 10, DIM, LABEL_FONT, 'left')
        text(value, x, 39, 28, color, align='left')

    drawButton(1176, 15, 80, 26, 'HOME')  # HOME button (left, top, width, height, text)


# co-written with ai
def drawCaption(app):
    tag, message = caption(app)
    w = len(message) * 9 + 110  # box width fits the message
    x = app.width / 2 - w / 2
    drawPanel(x, 588, w, 40, CARD_COLOR)  # (left, top, width, height, fill)
    drawRect(x + 2, 590, 78, 36, fill=YELLOW)  # yellow tag box (left, top, width, height)
    text(tag, x + 41, 608, 11, INK, LABEL_FONT)  # (text, x, y, font size, color, font)
    text(message, x + 94, 608, 18, font=FONT, align='left')  # (text, x, y, font size, font, align)


# exempt code
# co-written with ai
def drawMap(app):
    drawRect(0, 0, app.width, app.height, fill=BACKGROUND)
    drawLabel('INFERNO', 648, 228, fill=INK, size=120, font=FONT, bold=True)  # shadow, 8 px down and right
    drawLabel('INFERNO', 640, 220, fill=TEXT_COLOR, size=120, font=FONT, bold=True)  # title (text, x, y)
    drawRect(440, 282, 400, 8, fill=YELLOW)  # yellow underline (left, top, width, height)
    text('Welcome to your data center!', 640, 328, 24, DIM, FONT)
    text('Drag jobs onto servers. On-time jobs earn cash for power-ups.', 640, 372, 18,
         font=FONT)
    if app.record > 0:
        text(f'ENDLESS BEST {app.record / TIME_SCALE:.0f}s', 1256, 40, 28, YELLOW,
             align='right')

    drawRect(460, 516, 120 * (len(LEVELS) - 1), 8, fill=INK)  # line connecting the level buttons (left, top, width, height)
    for i in range(len(LEVELS)):
        x, y = 460 + i * 120, 520  # level buttons 120 px apart
        stars = app.best[i]  # best stars on this level
        if inBox(app.mouseX, app.mouseY, x - 28, y - 28, 56, 56):  # mouse is over this level button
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
                drawStar(x - 16 + j * 16, y + 70, 7, 5, fill=starColor, border=INK,  # (center x, center y, radius, number of points)
                         borderWidth=2)

    text('CLICK A LEVEL TO START', 640, 694, 11, DIM, LABEL_FONT)
    drawShortcuts()


# co-written with ai
def drawShortcuts():
    shortcuts = [('1-4', 'Jump to a level'), ('R', 'Restart the level'),  # each is (key, what it does)
                 ('M', 'Home'), ('SPACE', 'Pause'), ('H', 'Hint')]
    drawPanel(930, 450, 310, 156, CARD_COLOR)  # (left, top, width, height, fill)
    text('GRADING SHORTCUTS', 946, 470, 10, YELLOW, LABEL_FONT, 'left')
    for i in range(len(shortcuts)):
        key, action = shortcuts[i]
        text(key, 946, 498 + i * 22, 20, YELLOW, align='left')  # rows 22 px apart
        text(action, 1010, 498 + i * 22, 15, DIM, FONT, 'left')


# co-written with ai
def drawIntro(app):
    drawImage(IMAGES + 'intro.png', 0, 0, width=app.width, height=app.height)  # fill the whole window


# co-written with ai
def drawReport(app):
    result = app.result
    drawRect(0, 0, app.width, app.height, fill=rgb(8, 9, 13), opacity=80)  # dark see-through cover (left, top, width, height)

    if endless(app):
        header, title = YELLOW, 'GAME OVER'
    elif result['won']:
        header, title = GREEN, 'SHIFT WON'
    else:
        header, title = RED, 'SHIFT LOST'
    drawPanel(110, 80, 1060, 560, CARD_COLOR, 8)  # (left, top, width, height, fill, shadow offset)
    drawRect(112, 82, 1056, 34, fill=header)  # colored header strip (left, top, width, height)
    text(title, 136, 99, 13, INK, LABEL_FONT, 'left')
    name = LEVELS[app.level]['name']
    text(f'LEVEL {app.level + 1}  {name}', 1144, 99, 11, INK,
         LABEL_FONT, 'right')

    for i in range(3):
        starColor = GRAY
        if i < result['stars']:
            starColor = YELLOW
        drawStar(170 + i * 50, 166, 18, 5, fill=starColor, border=INK, borderWidth=3)  # (center x, center y, radius, number of points)
    text(result['summary'], 310, 166, 18, DIM, FONT, 'left')

    drawLeaderboard(app)
    for i in range(len(result['advice'])):
        text(result['advice'][i], 136, 484 + i * 22, 16, DIM, FONT, 'left')  # advice lines 22 px apart

    buttons = reportButtons(app)
    for i in range(len(buttons)):
        label, x, w = buttons[i]  # (text, left, width)
        if i == 0:
            drawButton(x, 560, w, 40, label, YELLOW, INK)  # first button is yellow
        else:
            drawButton(x, 560, w, 40, label)

    drawRect(644, 136, 3, 480, fill=INK)  # divider between the left and right halves (left, top, width, height)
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
        name, score, count = board[i]  # (name, cash or time, jobs on time or done)
        y = 240 + i * 34  # rows 34 px apart
        color = TEXT_COLOR
        if name == 'YOU':
            color = YELLOW
            drawRect(128, y - 15, 484, 30, fill=INACTIVE_COLOR)  # highlight your row (left, top, width, height)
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
    text(f'{app.sim.time / TIME_SCALE:.0f}s', 906, 250, 120, YELLOW)  # (text, x, y, font size, color)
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
    text(f'${earned}', 906, 250, 120, color)  # (text, x, y, font size, color)
    text(f'GOAL ${target}', 906, 330, 28, DIM)
    drawRect(706, 356, 400, 14, fill=GRAY)  # empty goal bar (left, top, width, height)
    if earned > 0:
        drawRect(706, 356, 400 * min(1, earned / target), 14, fill=color)  # filled part of the goal bar
    text(f'BEST COMBO {result["top"]} IN A ROW', 906, 410, 11, YELLOW, LABEL_FONT)
    if app.spent > 0:
        text(f'POWER-UPS -${app.spent}', 906, 440, 11, RED, LABEL_FONT)
