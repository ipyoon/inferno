from solver import *
from graphics import *
import random


# co-written with ai
def powerList(app):
    if endless(app):
        return POWERS[1:]
    return POWERS[:4]


# co-written with ai
def powerAt(app, x, y):
    powers = powerList(app)
    for i in range(len(powers)):
        if inBox(x, y, 190 + i * 150, 668, 140, 36):
            return powers[i]
    return None


# co-written with ai
def active(app, name):
    return app.clock < app.until.get(name, -9)


# co-written with ai
def usePower(app, name, price):
    sim = app.sim
    if price > cash(app):
        note(app, 'NOTE', f'{name} costs ${price}. You have ${cash(app)}.')
    elif name == 'HINT':
        giveHint(app, price)
    elif active(app, name):
        note(app, 'NOTE', f'{name} is already on.')
    elif name == '+3 SEC' and not sim.incoming:
        note(app, 'NOTE', 'Nothing is waiting right now.')
    else:
        app.spent += price
        popup(app, app.mouseX, 640, f'-${price}', RED)
        if name == '+3 SEC':
            for request in sim.incoming:
                request.deadline += 3 * TIME_SCALE
        elif name == '+1 LIFE':
            app.extraLives += 1
        else:
            app.until[name] = app.clock + POWER_TIME


# co-written with ai
def note(app, tag, message):
    app.noteTag = tag
    app.noteText = message
    app.noteAt = app.clock


# co-written with ai
def endless(app):
    return LEVELS[app.level]['jobs'] == None


# co-written with ai
def cash(app):
    return LEVELS[app.level]['cash'] - app.spent + earnings(app.sim)


# exempt code
# co-written with ai
def openLevel(app, level):
    startLevel(app, level)
    if level == 0:
        app.screen = 'intro'


# co-written with ai
def lastLevel(app):
    return app.level == len(LEVELS) - 1


# exempt code
#  co-written with ai
def reportButtons(app):
    buttons = [('RETRY', 136, 132), ('HOME', 282, 120)]
    if not lastLevel(app):
        buttons.append((f'LEVEL {app.level + 2}  >', 416, 150))
    return buttons


# exempt code
# co-written with ai
def endlessData():
    rng = random.Random(112)
    sizes = [6, 8, 10, 12, 16, 20, 24, 32, 40, 52]
    data = []
    t = 0
    for i in range(400):
        phase = t / 12
        t += rng.uniform(0.5, 1.5) / (1 + phase * 0.3)
        memory = rng.choice(sizes[:5 + int(phase)])
        work = rng.randint(8, 16) + memory // 2
        deadline = t + rng.uniform(3, 7)
        kind = rng.choice(list(KIND_COLOR))
        data.append((i + 1, memory, work, t, deadline, kind))
    return data


# co-written with ai
def requestData(level):
    jobs = LEVELS[level]['jobs']
    if jobs == None:
        return endlessData()
    data = []
    for i in range(len(jobs)):
        memory, work, arrival, slack, kind = jobs[i]
        data.append((i + 1, memory, work, arrival, arrival + slack, kind))
    return data


# self-written
def startLevel(app, level):
    app.sim = newSimulation(level)
    app.level = level
    app.screen = 'run'
    app.running = True
    app.ended = False
    app.dragged = None
    app.flashServer = None
    app.flashText = ''
    app.flashAt = -9
    app.noteTag = ''
    app.noteText = ''
    app.noteAt = -9
    app.result = None
    app.hintServer = None
    app.hinted = False
    app.popups = []
    app.smoke = []
    app.cardPos = {}
    app.preview = {}
    app.until = {}
    app.marks = []
    app.spent = 0
    app.extraLives = 0
    app.startAt = app.clock
    if endless(app):
        app.plan = []
        for policy in POLICIES:
            app.marks.append((policy.upper(), replay(app, policy).time))
        app.marks.sort(key=rowScore)
    else:
        app.plan = solve(LEVELS[level]['servers'], requestData(level))
    moveArrived(app.sim)


# co-written with ai
def lives(app):
    return LIVES + app.extraLives - len(app.sim.dropped)


# co-written with ai
def over(sim, level, extraLives=0):
    if isFinished(sim):
        return True
    if LEVELS[level]['jobs'] == None:
        return len(sim.dropped) >= LIVES + extraLives
    return False


# co-written with ai
def newSimulation(level):
    servers = []
    for data in LEVELS[level]['servers']:
        servers.append(Server(*data))
    requests = []
    for data in requestData(level):
        requests.append(Request(*data))
    return Simulation(servers, requests)


# co-written with ai
def replay(app, policy):
    sim = newSimulation(app.level)
    sim.policy = policy
    sim.plan = app.plan
    moveArrived(sim)
    while not over(sim, app.level):
        step(sim, 1 / STEPS_PER_SECOND)
    return sim


# co-written with ai
def rowScore(row):
    return row[1]


# exempt code
# co-written with ai
def finishLevel(app):
    sim = app.sim
    target = LEVELS[app.level]['goal']
    earned = cash(app)
    start = LEVELS[app.level]['cash']
    board = [('YOU', earned, len(sim.finished) - lateCount(sim))]
    for policy in ['Solver'] + POLICIES:
        rival = replay(app, policy)
        board.append((policy.upper(), start + earnings(rival),
                      len(rival.finished) - lateCount(rival)))

    beaten = 0
    for name, score, onTime in board[2:]:
        if earned >= score:
            beaten += 1
    won = earned >= target
    stars = 0
    if won:
        if beaten >= 2:
            stars += 1
        if beaten == 4:
            stars += 1
        solverName, solverScore, solverCount = board[1]
        if earned >= solverScore:
            stars += 1
        stars = max(stars, 1)
    summary = f'Goal hit. You beat {beaten} of 4 algorithms.'
    if not won:
        summary = f'Short of the ${target} goal. Try again.'

    why = {'SOLVER': 'It tried every placement.',
           'FCFS': 'It takes jobs in arrival order, onto the first server with room.',
           'SJF': 'It takes short jobs first, onto the fastest server.',
           'EDF': 'It takes the most urgent job, onto the emptiest server.',
           'MEM-FIT': 'It takes big jobs first and packs them tight.'}
    aheadName, aheadScore, aheadCount = max(board[1:], key=rowScore)
    advice = ['You beat every algorithm.', '']
    if aheadScore > earned:
        advice[0] = f'{aheadName} beat you by {aheadScore - earned}. {why[aheadName]}'
    for request in sim.requests:
        if request.server != None:
            choice = app.plan[request.rid - 1]
            yours = sim.servers.index(request.server)
            if yours != choice:
                advice[1] = (f'The solver put R{request.rid} on GPU-{choice + 1}, '
                             f'not GPU-{yours + 1}.')
                break

    total, streak, top = tally(sim)
    app.result = {'won': won, 'stars': stars, 'summary': summary, 'advice': advice,
                  'earned': earned, 'top': top,
                  'board': sorted(board, key=rowScore, reverse=True)}
    app.best[app.level] = max(app.best[app.level], stars)


# exempt code
# co-written with ai
def finishEndless(app):
    sim = app.sim
    board = [('YOU', sim.time, len(sim.finished))]
    for policy in POLICIES:
        rival = replay(app, policy)
        board.append((policy.upper(), rival.time, len(rival.finished)))
    beaten = 0
    for name, time, done in board[1:]:
        if sim.time >= time:
            beaten += 1
    stars = 0
    for needed in [1, 3, 4]:
        if beaten >= needed:
            stars += 1
    app.record = max(app.record, sim.time)
    app.best[app.level] = max(app.best[app.level], stars)
    aheadName, aheadTime, aheadCount = max(board[1:], key=rowScore)
    advice = ['You outlasted every algorithm.', 'Save cash for +1 LIFE when the rush hits.']
    if aheadTime > sim.time:
        seconds = (aheadTime - sim.time) / TIME_SCALE
        advice[0] = f'{aheadName} lasted {seconds:.0f}s longer.'
    total, streak, top = tally(sim)
    app.result = {'won': True, 'stars': stars, 'advice': advice, 'earned': cash(app),
                  'summary': f'You outlasted {beaten} of 4 algorithms.', 'top': top,
                  'board': sorted(board, key=rowScore, reverse=True)}


# co-written with ai
def runStep(app):
    sim = app.sim
    dt = TIME_SCALE / STEPS_PER_SECOND
    if active(app, 'SLOW TIME'):
        dt /= 2
    finished = len(sim.finished)
    dropped = len(sim.dropped)
    step(sim, dt)
    if active(app, 'FAST GPUS'):
        for server in sim.servers:
            advanceRunning(server, sim, dt / 2)
            startWaiting(server)

    total, streak, top = tally(sim)
    multiplier = combo(streak)
    for request in sim.finished[finished:]:
        server = request.server
        x, y = toScreen(server.col, server.row, serverHeight(server) + 50)
        if request.isLate():
            label, color = f'+${pay(request)}', YELLOW
        else:
            label, color = f'+${pay(request) * multiplier}', GREEN
            if multiplier > 1:
                label += f' x{multiplier}'
        popup(app, x, y, label, color)
    for request in sim.dropped[dropped:]:
        x, y = toScreen(INGRESS[0], INGRESS[1], 70)
        if endless(app):
            popup(app, x, y, '-1 LIFE', RED)
            note(app, 'LOST', f'A job waited too long and left. {lives(app)} lives left.')
        else:
            popup(app, x, y, f'-${WALK_COST}', RED)
            note(app, 'LOST', f'A job waited too long and left. -${WALK_COST}.')

    for name, time in app.marks:
        if sim.time - dt < time <= sim.time and not over(sim, app.level, app.extraLives):
            note(app, 'PASSED', f'You outlasted {name}.')
            popup(app, 640, 300, f'PASSED {name}', YELLOW)

    if over(sim, app.level, app.extraLives):
        app.ended = True
        app.endAt = app.clock
        if endless(app):
            finishEndless(app)
        else:
            finishLevel(app)


# co-written with ai
def giveHint(app, price):
    app.hintServer = None
    if app.hinted:
        note(app, 'HINT', 'One hint per shift.')
    elif not app.sim.incoming:
        note(app, 'HINT', 'Nothing is waiting right now.')
    else:
        app.hinted = True
        app.spent += price
        request = min(app.sim.incoming, key=edfKey)
        choice = app.plan[request.rid - 1]
        app.hintServer = app.sim.servers[choice]
        note(app, 'HINT', f'The solver would send R{request.rid} to GPU-{choice + 1}.')


# co-written with ai
def popup(app, x, y, label, color):
    app.popups.append((x, y, label, color, app.clock))


# exempt code
# co-written with ai
def addSmoke(app, server):
    x, y = toScreen(server.col + random.random() * 0.4 - 0.2,
                    server.row + random.random() * 0.4 - 0.2, serverHeight(server))
    app.smoke.append((x, y, app.clock, random.random() * 12 - 6, random.choice([4, 6, 8])))


# exempt code
# co-written with ai
def removeOldEffects(app):
    smoke = []
    for puff in app.smoke:
        x, y, born, drift, size = puff
        if app.clock - born < 1.4:
            smoke.append(puff)
    app.smoke = smoke

    popups = []
    for popup in app.popups:
        x, y, label, color, born = popup
        if app.clock - born < 1.2:
            popups.append(popup)
    app.popups = popups


# co-written with ai
def nothingPlaced(sim):
    for request in sim.requests:
        if request.server != None:
            return False
    return True


# exempt code
# co-written with ai
def frozen(app):
    if app.level > 0:
        return app.clock - app.startAt < 2
    if app.dragged != None:
        return True
    return len(app.sim.incoming) > 0 and nothingPlaced(app.sim)
