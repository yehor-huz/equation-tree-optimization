import copy
import random
import numpy as np
import string
from decoder import TERMINAL, NON_TERMINAL, treeToExpression, treeToValue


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


def initPopulation(headSize, chromosomeAmount, popSize=10, argAmount=2):
    tailSize = headSize * (argAmount - 1) + 1
    population = []
    choices_head = list(NON_TERMINAL.keys()) + list(TERMINAL)
    choices_tail = list(TERMINAL)
    for _ in range(popSize):
        chromosome = []
        for _ in range(chromosomeAmount):
            head = ''.join(np.random.choice(choices_head, headSize))
            tail = ''.join(np.random.choice(choices_tail, tailSize))
            chromosome.append([head, tail])
        population.append(chromosome)
    return population


def fitness(chromosomes, trainData, M=100, operator="+"):
    chromAmount = len(chromosomes)
    fMax = []
    for args in trainData:
        C = 0
        for i in range(chromAmount):
            trVal = treeToValue(0, "".join(chromosomes[i]), args[0])
            C = NON_TERMINAL[operator](C, trVal)
        fMax.append(M - np.abs(C - args[-1]))
    return np.sum(fMax)


def mutation(chromosome):
    randomChromeId = np.random.choice(range(0, len(chromosome)))
    headLength = len(chromosome[0][0])
    tailLength = len(chromosome[0][-1])

    randomId = np.random.choice(range(0, headLength + tailLength))
    if randomId >= headLength:
        chromeList = list(chromosome[randomChromeId][-1])
        chromeList[randomId % tailLength] = "".join(np.random.choice(list(TERMINAL), 1))
        chromosome[randomChromeId][-1] = "".join(chromeList)
    else:
        chromeList = list(chromosome[randomChromeId][0])
        chromeList[randomId % headLength] = "".join(np.random.choice(list(NON_TERMINAL.keys()) + list(TERMINAL), 1))
        chromosome[randomChromeId][0] = "".join(chromeList)


def ISReplacement(chromosome, length=3):
    randomChromeId = np.random.choice(range(0, len(chromosome)))
    headLength = len(chromosome[0][0])

    chromeList = list(chromosome[randomChromeId][0]) + list(chromosome[randomChromeId][1])
    L = len(chromeList)
    if L <= length or headLength <= 1:
        return 0

    randSegStartId = np.random.choice(range(0, L - length))
    randSeg = chromeList[randSegStartId:randSegStartId + length]
    randSegPasteId = np.random.choice(range(1, headLength))
    chromeList = chromeList[:randSegPasteId] + randSeg + chromeList[randSegPasteId:]
    newHead = "".join(chromeList[:headLength])
    chromosome[randomChromeId][0] = newHead
    return 0


def RISReplacement(chromosome, length=3):
    randomChromeId = np.random.choice(range(0, len(chromosome)))
    headLength = len(chromosome[0][0])

    chromeList = list(chromosome[randomChromeId][0]) + list(chromosome[randomChromeId][1])
    L = len(chromeList)
    if L <= length or headLength <= 0:
        return 0

    counter = 0
    randSegStartId = np.random.choice(range(0, L - length))
    while chromeList[randSegStartId] not in NON_TERMINAL.keys():
        randSegStartId = np.random.choice(range(0, L - length))
        counter += 1
        if counter > headLength:
            return 0
    randSeg = chromeList[randSegStartId:randSegStartId + length]

    chromeList = randSeg + chromeList 
    newHead = "".join(chromeList[:headLength])
    chromosome[randomChromeId][0] = newHead
    return 0


def GenReplacement(population):
    popSize = len(population)
    if popSize < 2:
        return 0
    chromeAmount = len(population[0])
    randChromes = np.random.choice(range(0, popSize), 2, replace=False)
    randGenes = np.random.choice(range(0, chromeAmount), 2)
    population[randChromes[0]][randGenes[0]][0] = population[randChromes[1]][randGenes[1]][0]
    return 0


def GenRecombination(chrOne, chrTwo):
    chrLen = len(chrOne)
    if chrLen == 0:
        return copy.deepcopy(chrOne), copy.deepcopy(chrTwo)
    rndId = np.random.randint(0, chrLen)
    cpyChrOne = copy.deepcopy(chrOne)
    cpyChrTwo = copy.deepcopy(chrTwo)
    cpyChrOne[rndId], cpyChrTwo[rndId] = cpyChrTwo[rndId], cpyChrOne[rndId]
    return cpyChrOne, cpyChrTwo


def OnePointRecombination(chrOne, chrTwo):
    headLength = len(chrOne[0][0])
    tailLength = len(chrOne[0][-1])
    c1 = flattenToList(chrOne)
    c2 = flattenToList(chrTwo)
    L = len(c1)
    if L == 0:
        return reconstructFromList(c1, headLength, tailLength), reconstructFromList(c2, headLength, tailLength)
    recombinationPoint = np.random.randint(0, L)
    new1 = c1[:recombinationPoint] + c2[recombinationPoint:]
    new2 = c2[:recombinationPoint] + c1[recombinationPoint:]
    return reconstructFromList(new1, headLength, tailLength), reconstructFromList(new2, headLength, tailLength)


def TwoPointRecombination(chrOne, chrTwo):
    headLength = len(chrOne[0][0])
    tailLength = len(chrOne[0][-1])
    c1 = flattenToList(chrOne)
    c2 = flattenToList(chrTwo)
    L = len(c1)
    if L < 2:
        return reconstructFromList(c1, headLength, tailLength), reconstructFromList(c2, headLength, tailLength)
    p1 = np.random.randint(0, L)
    p2 = np.random.randint(0, L)
    if p1 > p2:
        p1, p2 = p2, p1
    new1 = c1[:p1] + c2[p1:p2] + c1[p2:]
    new2 = c2[:p1] + c1[p1:p2] + c2[p2:]
    return reconstructFromList(new1, headLength, tailLength), reconstructFromList(new2, headLength, tailLength)


def flattenToList(chromosome):
    return list("".join(np.ravel(chromosome)))


def reconstructFromList(char_list, headSize, tailSize):
    reconstructed_list = []

    chromosome_length = headSize + tailSize
    if chromosome_length == 0:
        return []

    num_rows = len(char_list) // chromosome_length

    for i in range(num_rows):
        start_index = i * chromosome_length
        end_index = start_index + chromosome_length

        chromosome_chars = char_list[start_index:end_index]

        head = "".join(chromosome_chars[:headSize])
        tail = "".join(chromosome_chars[headSize:])

        reconstructed_list.append([head, tail])

    return reconstructed_list


PARAMETER_DICTIONARY = {
    "Population size": 20,
    "Chromosome size": 1,
    "Head size": 8,
    "MR": 0.05,
    "ORec": 0.3,
    "TRec": 0.3,
    "GRec": 0.1,
    "IS": 0.1,
    "RIS": 0.1,
    "GS": 0.1,
}


def runGeneticProgramming(paramDictionary, iterations=100, fitnessThreshold=700, operator="+"):
    popSize = paramDictionary["Population size"]
    chromSize = paramDictionary["Chromosome size"]
    headSize = paramDictionary["Head size"]
    mutationRate = paramDictionary["MR"]
    onePointRecRate = paramDictionary["ORec"]
    twoPointRecRate = paramDictionary["TRec"]
    genRecRate = paramDictionary["GRec"]
    ISRepRate = paramDictionary["IS"]
    RISRepRate = paramDictionary["RIS"]
    GSRepRate = paramDictionary["GS"]

    population = initPopulation(headSize, chromSize, popSize)
    fitness_vals = np.array([fitness(chrm, train, operator=operator) for chrm in population], dtype=float)

    bestF = float(np.max(fitness_vals))
    bestTree = copy.deepcopy(population[int(np.argmax(fitness_vals))])
    history = {"best": [bestF], "mean": [np.mean(fitness_vals)]}

    gen = 0
    while bestF < fitnessThreshold and gen < iterations:
        gen += 1

        f_shifted = fitness_vals - np.min(fitness_vals) + 1e-8
        probs = f_shifted / np.sum(f_shifted)

        parent_indices = np.random.choice(range(popSize), size=popSize, replace=True, p=probs)
        parents = [population[idx] for idx in parent_indices]

        new_population = []
        while len(new_population) < popSize:
            idx1 = np.random.randint(0, len(parents))
            idx2 = np.random.randint(0, len(parents))
            p1 = copy.deepcopy(parents[idx1])
            p2 = copy.deepcopy(parents[idx2])
            r = np.random.rand()

            if r < onePointRecRate:
                child1, child2 = OnePointRecombination(p1, p2)
            elif r < onePointRecRate + twoPointRecRate:
                child1, child2 = TwoPointRecombination(p1, p2)
            elif r < onePointRecRate + twoPointRecRate + genRecRate:
                child1, child2 = GenRecombination(p1, p2)
            else:
                child1, child2 = p1, p2

            new_population.append(child1)
            if len(new_population) < popSize:
                new_population.append(child2)

        population = new_population[:popSize]

        if np.random.rand() < GSRepRate:
            GenReplacement(population)

        for ind in population:
            if np.random.rand() < ISRepRate:
                ISReplacement(ind)
            if np.random.rand() < RISRepRate:
                RISReplacement(ind)
            if np.random.rand() < mutationRate:
                mutation(ind)

        fitness_vals = np.array([fitness(chrm, train, operator=operator) for chrm in population], dtype=float)
        gen_best_idx = int(np.argmax(fitness_vals))
        gen_best_f = float(fitness_vals[gen_best_idx])

        if gen_best_f > bestF:
            bestF = gen_best_f
            bestTree = copy.deepcopy(population[gen_best_idx])

        history["best"].append(bestF)
        history["mean"].append(np.mean(fitness_vals))

        # print(f"Gen {gen}: best={bestF:.3f}, mean={history['mean'][-1]:.3f}")

    print("\nBest Chromosome")
    for idx, chrom in enumerate(bestTree):
        print(f"Gen {idx + 1}: head='{chrom[0]}', tail='{chrom[1]}'")
    print(f"Best fitness: {bestF:.4f}")

    print("\nFunctional expressions for best chromosome:")
    for idx, chrom in enumerate(bestTree):
        expr = treeToExpression(0, "".join(chrom))
        print(f"Gen {idx + 1} expression: {expr}")


    print(f"\n{'x':>8} | {'y_real':>10} | {'y_pred':>12}")
    print("-" * 36)
    for x_val, y_real in train:
        C = 0
        for i in range(len(bestTree)):
            trVal = treeToValue(0, "".join(bestTree[i]), x_val)
            C = NON_TERMINAL[operator](C, trVal)
        print(f"{x_val:8.3f} | {y_real:10.3f} | {C:12.3f}")

    print(f"\n{'x':>8} | {'y_pred':>12}")
    print("-" * 36)
    for x_val in range(10, 40, 10):
        C = 0
        for i in range(len(bestTree)):
            trVal = treeToValue(0, "".join(bestTree[i]), x_val)
            C = NON_TERMINAL[operator](C, trVal)
        print(f"{x_val:8.3f} | {C:12.3f}")

    return bestTree, bestF


if __name__ == "__main__":
    best_tree, best_f = runGeneticProgramming(PARAMETER_DICTIONARY, iterations=10000, fitnessThreshold=1000, operator="+")
