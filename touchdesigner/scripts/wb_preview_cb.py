# Script TOP callbacks for 'wb_preview': draws the facade preview.
import numpy as np
# preview layout: W1-W16 (4x4), S1 / DOOR / S2 on the ground floor, SIGN band
def box(img, x0, y0, x1, y1, rgb):
    img[int(y0):int(y1), int(x0):int(x1), :3] = rgb

def onCook(scriptOp):
    a = op('wb_logic').fetch('cells', None)
    lvl = op('wb_logic').fetch('level', 0)
    H, W = 720, 480
    img = np.zeros((H, W, 4), np.float32)
    img[..., 3] = 1
    img[..., :3] = 0.02
    cell = (lambda i: a[0, i, :3]) if a is not None else (lambda i: np.zeros(3))
    x0, x1, y0, y1 = 70, 410, 60, 640
    box(img, x0, y0, x1, y1, 0.08 + cell(20))            # FRAME
    box(img, x0 + 40, y1, x1 - 40, y1 + 30, 0.06 + cell(23))  # ROOF
    box(img, x0, 190, x1, 210, 0.06 + cell(21))          # BAND
    box(img, x0 + 60, 160, x1 - 60, 185, 0.05 + cell(19))     # SIGN
    box(img, x0 + 25, 75, x0 + 120, 150, 0.04 + cell(16))     # S1
    box(img, x1 - 120, 75, x1 - 25, 150, 0.04 + cell(17))     # S2
    box(img, (x0 + x1) / 2 - 30, y0, (x0 + x1) / 2 + 30, 150, 0.04 + cell(18))  # DOOR
    cw = (x1 - x0) / 4
    ch = (y1 - 220) / 4
    for i in range(16):
        r, c = i // 4, i % 4
        box(img, x0 + c * cw + cw * 0.22, 220 + r * ch + ch * 0.2,
            x0 + (c + 1) * cw - cw * 0.22, 220 + (r + 1) * ch - ch * 0.2, 0.04 + cell(i))
    bar = int(min(1.0, lvl / 1000.0) * (W - 40))
    img[20:32, 20:20 + bar, :3] = (0.4, 0.7, 1.0)
    scriptOp.copyNumpyArray(img)
    return
