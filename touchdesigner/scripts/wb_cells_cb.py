# Script TOP callbacks for 'wb_cells': 24x1 texture for projection mapping.
def onCook(scriptOp):
    a = op('wb_logic').fetch('cells', None)
    if a is not None:
        scriptOp.copyNumpyArray(a)
    return
