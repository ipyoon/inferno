from settings import *
import copy
import math


class Request: #an individual AI request
    # co-written with aii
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

    # ai-assisted implementation based on my design
    def isLate(self):
        return self.finishTime != None and self.finishTime > self.deadline
    #check if the request has actually finished AND its finishing time is later than its deadline


class Server: #an individual GPU
    # ai-assisted implementation based on my design
    def __init__(self, col, row, capacity, speed):
        self.col = col
        self.row = row
        self.capacity = capacity
        self.speed = speed
        self.waiting = []
        self.running = []

    # ai-assisted implementation based on my design
    def usedMemory(self):
        total = 0
        for request in self.running:
            total += request.memory
        return total

    # ai-assisted implementation based on my design
    def freeMemory(self):
        return self.capacity - self.usedMemory()

    # co-written with ai
    def hotAt(self):
        return math.ceil(HOT_LEVEL * self.capacity) #the proportion of memory usage considered hot * gpu's total capacity

    # co-written with ai
    def isHot(self):
        return self.usedMemory() >= self.hotAt()


class Simulation: #the entire data center and its current state
    # co-written with ai
    def __init__(self, servers, requests):
        self.time = 0 #current simulation time
        self.servers = servers
        self.requests = requests[:]
        self.future = requests[:]
        # [:] means create a shallow copy of the list, so that the original list is not modified 
        # shallow copy -->  (new list but same object)
        self.incoming = []
        self.finished = []
        self.dropped = [] # requests that expired before assignment
        self.policy = 'Manual' # scheduling algorithm being used
        self.plan = [] # server assignments from the solver
        self.nextPlace = 0 # earliest next automatic placement time


# co-written with ai
def moveArrived(sim):
    # moves requests whose arrival time has been reached from future into incoming
    for request in sim.future[:]:
        if request.arrival <= sim.time:
            sim.future.remove(request)
            sim.incoming.append(request)

    # removes unassigned requests whose deadlines have passed and puts them into dropped
    for request in sim.incoming[:]:
        if sim.time > request.deadline:
            sim.incoming.remove(request)
            sim.dropped.append(request)


# co-written with ai
def assign(sim, request, server):
    # is the request actually available?
    if request not in sim.incoming:
        return False
    
    # could the request ever fit on this GPU?
    if request.memory > server.capacity:
        return False
    
    # assigns a request to a GPU's waiting queue
    sim.incoming.remove(request)
    server.waiting.append(request)
    request.server = server
    request.assignedAt = sim.time
    return True


# ai-assisted implementation based on my design
def startWaiting(server):
    while server.waiting:
        request = server.waiting[0]

        if request.memory > server.freeMemory():
            break

        server.waiting.pop(0)
        server.running.append(request)


# co-written with ai
def advanceRunning(server, sim, dt):
    speed = server.speed
    if server.isHot():
        speed *= HOT_SPEED

    for request in server.running[:]:
        request.progress += dt * speed / request.work 
        # dt = delta time: the amount of time that passes during one simulation step

        if request.progress >= 1:
            request.progress = 1
            request.finishTime = sim.time
            server.running.remove(request)
            sim.finished.append(request)


# co-written with ai
def step(sim, dt):
    #what happens every time the simulation moves forward a little bit in time (dt)
    # update time and bring in new requests
    sim.time += dt
    moveArrived(sim)

    if sim.policy == 'Solver':
        for request in sim.incoming[:]:
          assign(sim, request, sim.servers[sim.plan[request.rid - 1]])

    elif sim.policy != 'Manual':
        autoPlace(sim)

    # advance the progress of all running requests on all GPUs
    for server in sim.servers:
        advanceRunning(server, sim, dt)
        startWaiting(server)


# self-written
def lateCount(sim):
    total = 0
    for request in sim.finished:
        if request.isLate():
            total += 1
    return total


# co-written with ai
def isFinished(sim):
    if len(sim.future) > 0 or len(sim.incoming) > 0:
        return False

    for server in sim.servers:
        if len(server.waiting) > 0 or len(server.running) > 0:
            return False

    return True


# co-written with ai
def pay(request):
    value = 5 + request.memory // 4
    if request.isLate():
        return value // 2
    return value


# co-written with ai
# bonus points if you can get a streak of on-time requests
def combo(streak):
    return min(1 + streak // 3, 3)


# co-written with ai
# if finishTime == None, the request has no recorded completion time, so return its deadline
# otherwise, return the actual time it finished
def endTime(request):
    if request.finishTime == None:
        return request.deadline
    return request.finishTime


# co-written with ai
def tally(sim):
    total = 0
    streak = 0
    top = 0
    done = sim.finished + sim.dropped
    done.sort(key=endTime) #sorts them chronologically

    for request in done:
        if request in sim.dropped:
            total -= WALK_COST # penalty when a request waits too long without being assigned to a GPU and leaves
            streak = 0
        elif request.isLate():
            total += pay(request)
            streak = 0
        else:
            streak += 1
            total += pay(request) * combo(streak)

        if streak > top:
            top = streak

    return total, streak, top  # total earnings, current streak, highest streak


# co-written with ai
def earnings(sim):
    total, streak, top = tally(sim)
    return total


# co-written with ai
def predict(sim, request, server):
    if request.memory > server.capacity:
        return 'NO ROOM', RED

    copyServer = copy.deepcopy(server) #deep copy so I don't accidnetly modify the original server's state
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
        advanceRunning(copyServer, copySim, 0.1) # copied GPU being tested, temporary simulation, amount of simulation time to process (dt)

    money = pay(copyJob)
    if copyJob.isLate():
        return f'+{money} LATE', YELLOW
    if gotHot:
        return f'+{money} HOT', ORANGE
    return f'+{money}', GREEN


# scheduling

# ai-assisted implementation based on my design
def fcfsKey(request): # earliest arrival
    return request.arrival


# ai-assisted implementation based on my design
def sjfKey(request): # smallest workload
    return request.work


# ai-assisted implementation based on my design
def edfKey(request): # earliest deadline
    return request.deadline


# co-written with ai
def memoryKey(request): # largest memory requirement
    return -request.memory


# co-written with ai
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


# co-written with ai
def waitingMemory(server):
    total = 0
    for request in server.waiting:
        total += request.memory
    return total


# co-written with ai
#exempt code
def better(policy, server, best):
    if policy == 'FCFS':
        return False
    if policy == 'SJF':
        return server.speed > best.speed
    if policy == 'Mem-Fit':
        return server.freeMemory() < best.freeMemory()
    return server.freeMemory() > best.freeMemory()


# co-written with ai
def autoPlace(sim):
    if not sim.incoming or sim.time < sim.nextPlace: #sim.nextPlace is the earliest time that the next automatic placement can occur
        return

    request = pickNext(sim)
    best = None #initially we haven't found a suitable server to place the request on yet

    for server in sim.servers:
        # no suitable GPU yet or the current GPU is better than our previously selected GPU according to the scheduling policy
        if server.freeMemory() >= request.memory + waitingMemory(server):
            if best == None or better(sim.policy, server, best):
                best = server

    if best != None:
        assign(sim, request, best)
        sim.nextPlace = sim.time + PLACE_DELAY
