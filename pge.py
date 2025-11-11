import numpy as np
import string
from decoder import TERMINAL, NON_TERMINAL, treeToValue



train = [[3.4, 2.64],
[5.4, 65.04],
[6.7, 122.76],
[8.2, 206.16],
[9.12, 266.2176],
[10.25, 349.25],
[12.34, 529.7424],
[21.43, 1721.26],
[23.76, 2133.11],
[25.32, 2433.13]]

def initPopulation(headSize, chromosomeAmount, popSize=10, argAmount=2,):
    tailSize = headSize * (argAmount - 1) + 1
    population = []
    for _ in range(popSize):
        chromosome = []
        for _ in range(chromosomeAmount):
            head = ''.join(np.random.choice(list(NON_TERMINAL.keys()) + list(TERMINAL), headSize))
            tail = ''.join(np.random.choice(list(TERMINAL), tailSize))
            chromosome.append([head, tail])
        population.append(chromosome)
    return np.array(population)

def fitness(chromosomes, trainData, M=100, operator="+"):
    chromAmount = len(chromosomes)
    fMax = []
    for args in trainData:
        C = 0
        for i in range(chromAmount):
            NON_TERMINAL[operator](C, treeToValue(0, "".join(chromosomes[i]), args[0]))
            fMax.append(M - np.abs(C - args[-1]))

    return np.sum(fMax)

pop = initPopulation(6, 3)
for ind in pop:
    print(f"{fitness(ind, train)}/1000")
