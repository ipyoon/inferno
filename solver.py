from simulation import *


# co-written with ai
def planLate(serverData, requestData, plan): 
    # builds a fresh copy of the level with only the requests the plan has placed so far; runs the simulation to the end and counts the late jobs
    servers = []
    for data in serverData:  # data = (col, row, memory GB, speed)
        servers.append(Server(*data)) # * here converts raw data into actual server objects
    requests = []
    for data in requestData[:len(plan)]:  # only the requests the plan has placed so far
        requests.append(Request(*data))  # data = (id, memory GB, work, arrival time, deadline, kind)

    sim = Simulation(servers, requests)  # fresh copy of the level, nothing has happened yet
    sim.policy = 'Solver'  
    sim.plan = plan 
    moveArrived(sim)
    while not isFinished(sim):  # run until every job is done or dropped
        step(sim, 1 / STEPS_PER_SECOND)  # (simulation, 1/30 of a second)
    return lateCount(sim)  # how many jobs finished after their deadline


# co-written with ai
def solve(serverData, requestData):  # (list of server tuples, list of request tuples)
    best = {'late': len(requestData) + 1, 'plan': [], 'tried': 0}  # (fewest late jobs so far, the plan that got it, how many placements tried)
    search(serverData, requestData, [], best)  # start with an empty plan
    return best['plan']  # server index for each request


# co-written with ai
# best plan = whichever assignment plan produces the fewest late jobs
def search(serverData, requestData, plan, best): 
    rid, memory, work, arrival, deadline, kind = requestData[len(plan)] #gets the next unassigned request
    for i in range(len(serverData)):  # try putting it on each server
        col, row, capacity, speed = serverData[i]
        if memory <= capacity and best['late'] > 0 and best['tried'] <= SEARCH_LIMIT:  # it fits, no perfect plan yet, under 3000 tries
            plan.append(i)  # temporarily assigns the request
            best['tried'] += 1
            late = planLate(serverData, requestData, plan)  # late jobs with only this partial plan
            if late < best['late']:  
                if len(plan) == len(requestData):  # every request placed
                    best['late'] = late  # new best full plan
                    best['plan'] = plan[:]  # copy, since plan keeps changing
                else:
                    search(serverData, requestData, plan, best)  # place the next request
            plan.pop()  # undo the choice and try the next server
