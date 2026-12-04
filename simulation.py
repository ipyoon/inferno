from settings import *
import copy
import math


class Request:
    def __init__(self, rid, memory, work, arrival, deadline, kind):
        self.rid = rid
        self.memory = memory
        self.work = work
        self.arrival = arrival
        self.deadline = deadline
        self.kind = kind
        self.progress = 0
        self.finishTime = None
        self.server = None
        self.assignedAt = None

    def isLate(self):
        return self.finishTime != None and self.finishTime > self.deadline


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

    def hotAt(self):
        return math.ceil(HOT_LEVEL * self.capacity)

    def isHot(self):
        return self.usedMemory() >= self.hotAt()


class Simulation:
    def __init__(self, servers, requests):
        self.time = 0
        self.servers = servers
        self.requests = requests[:]
        self.future = requests[:]
        self.incoming = []
        self.finished = []
        self.dropped = []
        self.policy = 'Manual'
        self.plan = []
        self.nextPlace = 0


def moveArrived(sim):
    for request in sim.future[:]:
        if request.arrival <= sim.time:
            sim.future.remove(request)
            sim.incoming.append(request)

    for request in sim.incoming[:]:
        if sim.time > request.deadline:
            sim.incoming.remove(request)
            sim.dropped.append(request)


def assign(sim, request, server):
    if request not in sim.incoming:
        return False

    if request.memory > server.capacity:
        return False

    sim.incoming.remove(request)
    server.waiting.append(request)
    request.server = server
    request.assignedAt = sim.time
    return True


def startWaiting(server):
    while server.waiting:
        request = server.waiting[0]

        if request.memory > server.freeMemory():
            break

        server.waiting.pop(0)
        server.running.append(request)


def advanceRunning(server, sim, dt):
    speed = server.speed
    if server.isHot():
        speed *= HOT_SPEED

    for request in server.running[:]:
        request.progress += dt * speed / request.work

        if request.progress >= 1:
            request.progress = 1
            request.finishTime = sim.time
            server.running.remove(request)
            sim.finished.append(request)


def step(sim, dt):
    sim.time += dt
    moveArrived(sim)

    if sim.policy == 'Solver':
        for request in sim.incoming[:]:
            assign(sim, request, sim.servers[sim.plan[request.rid - 1]])
    elif sim.policy != 'Manual':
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
    if len(sim.future) > 0 or len(sim.incoming) > 0:
        return False

    for server in sim.servers:
        if len(server.waiting) > 0 or len(server.running) > 0:
            return False

    return True


def pay(request):
    value = 5 + request.memory // 4
    if request.isLate():
        return value // 2
    return value


def combo(streak):
    return min(1 + streak // 3, 3)


def endTime(request):
    if request.finishTime == None:
        return request.deadline
    return request.finishTime


def tally(sim):
    total = 0
    streak = 0
    top = 0
    done = sim.finished + sim.dropped
    done.sort(key=endTime)

    for request in done:
        if request in sim.dropped:
            total -= WALK_COST
            streak = 0
        elif request.isLate():
            total += pay(request)
            streak = 0
        else:
            streak += 1
            total += pay(request) * combo(streak)

        if streak > top:
            top = streak

    return total, streak, top


def earnings(sim):
    total, streak, top = tally(sim)
    return total


def predict(sim, request, server):
    if request.memory > server.capacity:
        return 'NO ROOM', RED

    copyServer = copy.deepcopy(server)
    copyJob = copy.deepcopy(request)
    copyServer.waiting.append(copyJob)
    copySim = Simulation([copyServer], [])
    copySim.time = sim.time
    gotHot = False

    while copyJob.finishTime == None:
        copySim.time += 0.1
        startWaiting(copyServer)
        if copyJob in copyServer.running and copyServer.isHot():
            gotHot = True
        advanceRunning(copyServer, copySim, 0.1)

    money = pay(copyJob)
    if copyJob.isLate():
        return f'+{money} LATE', YELLOW
    if gotHot:
        return f'+{money} HOT', ORANGE
    return f'+{money}', GREEN


# scheduling

def fcfsKey(request):
    return request.arrival


def sjfKey(request):
    return request.work


def edfKey(request):
    return request.deadline


def memoryKey(request):
    return -request.memory


def pickNext(sim):
    if sim.policy == 'FCFS':
        key = fcfsKey
    elif sim.policy == 'SJF':
        key = sjfKey
    elif sim.policy == 'EDF':
        key = edfKey
    else:
        key = memoryKey
    return min(sim.incoming, key=key)


def waitingMemory(server):
    total = 0
    for request in server.waiting:
        total += request.memory
    return total


def better(policy, server, best):
    if policy == 'FCFS':
        return False
    if policy == 'SJF':
        return server.speed > best.speed
    if policy == 'Mem-Fit':
        return server.freeMemory() < best.freeMemory()
    return server.freeMemory() > best.freeMemory()


def autoPlace(sim):
    if not sim.incoming or sim.time < sim.nextPlace:
        return

    request = pickNext(sim)
    best = None

    for server in sim.servers:
        if server.freeMemory() >= request.memory + waitingMemory(server):
            if best == None or better(sim.policy, server, best):
                best = server

    if best != None:
        assign(sim, request, best)
        sim.nextPlace = sim.time + PLACE_DELAY
