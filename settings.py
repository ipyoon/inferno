from cmu_graphics import *
import os

IMAGES = os.path.dirname(os.path.abspath(__file__)) + '/images/'

WINDOW_W, WINDOW_H = 1280, 720
BOARD_COLS, BOARD_ROWS = 8, 8
TILE_W = 72
TILE_H = TILE_W / 2
ORIGIN_X = WINDOW_W / 2
ORIGIN_Y = WINDOW_H / 4 + 30

SERVER_SCALE = 0.75
SERVER_INSET = 0.16
STEPS_PER_SECOND = 30
TIME_SCALE = 0.6
SEARCH_LIMIT = 3000
PACKET_SPEED = 30
PLACE_DELAY = 1
HOT_LEVEL = 0.9
HOT_SPEED = 0.5
WALK_COST = 5
LIVES = 3

POWER_TIME = 5 #how long temporary power-ups remain active
POWERS = [('HINT', 10, 'Shows where the solver would send the next job. Once per shift.'),
          ('SLOW TIME', 20, 'Time runs at half speed for 5 seconds.'),
          ('+3 SEC', 20, 'Every waiting job gets 3 more seconds before it leaves.'),
          ('FAST GPUS', 30, 'Every server works 50% faster for 5 seconds.'),
          ('+1 LIFE', 40, 'One more job can leave before the shift ends.')]

BACKGROUND = rgb(18, 19, 25)
GRAY = rgb(52, 56, 73)
PADDING = 24
CARD_W, CARD_H = 224, 46
CARD_GAP = 6
CARD_TOP = 122
TOP_H = 66
BOTTOM_H = 68
MAX_CARDS = 9

CARD_COLOR = rgb(28, 29, 37)
TEXT_COLOR = rgb(236, 230, 214)

POLICIES = ['FCFS', 'SJF', 'EDF', 'Mem-Fit'] #First Come First Served, Shortest Job First, Earliest Deadline First, Memory Fit
INACTIVE_COLOR = rgb(36, 38, 47)

INK = rgb(11, 12, 17)
DIM = rgb(138, 143, 158)
YELLOW = rgb(255, 200, 87)
GREEN = rgb(150, 211, 95)
RED = rgb(240, 96, 77)
TEAL = rgb(94, 196, 182)
VIOLET = rgb(157, 132, 232)
ORANGE = rgb(240, 138, 75)
PINK = rgb(232, 120, 154)
FONT = 'Pixelify Sans'
LABEL_FONT = 'Silkscreen'
NUM_FONT = 'VT323'

KIND_COLOR = {'Chatbot': TEAL, 'Code gen': VIOLET, 'Translate': GREEN, 'Image': ORANGE,
              'Research': PINK}
KIND_SHAPE = {'Chatbot': 'circle', 'Code gen': 'square', 'Translate': 'triangle',
              'Image': 'diamond', 'Research': 'hex'}
LANE_ROW = 3 #exempt code
INGRESS = (-3.2, LANE_ROW) #exempt code

# servers: (column, row, memory GB, speed)
# jobs: (memory GB, work, arrives at, seconds to finish, kind)
LEVELS = [
    {'name': 'FIRST DEPLOY', 'goal': 50, 'cash': 0,
     'servers': [(1, 1, 24, 5), (5, 1, 48, 8)], #col, row, memory capacity, speed
     'jobs': [(8, 10, 0, 8, 'Chatbot'), #memory requirement, workload, arrival time, deadline allowance
              (40, 20, 0.5, 12, 'Image'),
              (10, 10, 1, 8, 'Code gen'),
              (12, 12, 4, 4, 'Translate')]},
    {'name': 'MEMORY', 'goal': 125, 'cash': 20,
     'servers': [(1, 1, 24, 5), (5, 1, 24, 5), (1, 5, 48, 8)],
     'jobs': [(6, 10, 0, 7, 'Chatbot'),
              (40, 30, 1, 14, 'Image'),
              (12, 15, 2, 8, 'Code gen'),
              (8, 10, 3, 6, 'Translate'),
              (36, 30, 4, 14, 'Research'),
              (10, 10, 5, 6, 'Chatbot')]},
    {'name': 'DEADLINES', 'goal': 110, 'cash': 20,
     'servers': [(1, 1, 48, 8), (5, 1, 24, 5)],
     'jobs': [(10, 10, 0, 2.2, 'Chatbot'),
              (15, 18, 1, 3.2, 'Code gen'),
              (7, 6, 2, 1.8, 'Translate'),
              (22, 24, 3, 4.0, 'Research'),
              (13, 8, 4, 2.0, 'Chatbot'),
              (20, 14, 5, 2.8, 'Image'),
              (7, 6, 6, 1.8, 'Translate'),
              (18, 12, 7, 2.5, 'Code gen')]},
    {'name': 'ENDLESS', 'goal': 0, 'cash': 40,
     'servers': [(1, 1, 24, 5), (5, 1, 48, 8), (1, 5, 48, 8), (5, 5, 80, 10)],
     'jobs': None}
]
