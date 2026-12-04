from simulation import *


# co-written with ai
def planLate(serverData, requestData, plan):
    servers = []
    for data in serverData:
        servers.append(Server(*data)) # * here converts raw data into actual server objects
    requests = []
    for data in requestData[:len(plan)]:
        requests.append(Request(*data))

    sim = Simulation(servers, requests)
    sim.policy = 'Solver'
    sim.plan = plan
    moveArrived(sim)
    while not isFinished(sim):
        step(sim, 1 / STEPS_PER_SECOND)
    return lateCount(sim)


# co-written with ai
def solve(serverData, requestData):
    best = {'late': len(requestData) + 1, 'plan': [], 'tried': 0}
    search(serverData, requestData, [], best)
    return best['plan']


# co-written with ai
def search(serverData, requestData, plan, best):
    rid, memory, work, arrival, deadline, kind = requestData[len(plan)]
    for i in range(len(serverData)):
        col, row, capacity, speed = serverData[i]
        if memory <= capacity and best['late'] > 0 and best['tried'] <= SEARCH_LIMIT:
            plan.append(i)
            best['tried'] += 1
            late = planLate(serverData, requestData, plan)
            if late < best['late']:
                if len(plan) == len(requestData):
                    best['late'] = late
                    best['plan'] = plan[:]
                else:
                    search(serverData, requestData, plan, best)
            plan.pop()
