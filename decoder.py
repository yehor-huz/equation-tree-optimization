import numpy as np
import operator

NON_TERMINAL = {"+" : operator.add, "-" : operator.sub, "/" : operator.truediv, "*" : operator.mul}
TERMINAL = {"A"}

test = "-++*A/*A+AA+AA+AAAAAAAAAAAAAAAAAAAAAAAAA"

#left child = 2*i+1
#right child = 2*i+2
#put terminals everywhere
def treeToValue(id, string, x):
    if string[id] in TERMINAL:
        return x
    left_id = 2*id + 1
    right_id = 2*id + 2
    result = NON_TERMINAL[string[id]](treeToValue(left_id, string, x), treeToValue(right_id, string, x))
    return result if result != 0 else 1e-20


