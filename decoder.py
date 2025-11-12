import numpy as np
import operator

NON_TERMINAL = {"+" : operator.add, "-" : operator.sub, "/" : operator.truediv, "*" : operator.mul}
TERMINAL = {"A"}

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

def treeToExpression(id, string, x_symbol="x"):
    if id >= len(string):
        return x_symbol
    if string[id] in TERMINAL:
        return x_symbol
    left_id = 2 * id + 1
    right_id = 2 * id + 2
    left_expr = treeToExpression(left_id, string, x_symbol)
    right_expr = treeToExpression(right_id, string, x_symbol)

    op = string[id]

    return f"({left_expr} {op} {right_expr})"
