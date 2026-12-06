# Rebuilds the Whisper Building network inside /project1.
# Usage: open TouchDesigner, Alt+T (Textport), then run:
#   exec(open(r'<path to this repo>/touchdesigner/build_network.py').read())
# The XIAO must be plugged in; change PORT if it is not COM4. Close the Arduino Serial Plotter first.
import os
PORT = 'COM4'
HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else project.folder
def src(name):
    return open(os.path.join(HERE, 'scripts', name), encoding='utf-8').read()

p = op('/project1')
for n in ['serial_xiao', 'wb_settings', 'wb_logic', 'wb_cells', 'wb_cells_cb', 'wb_preview', 'wb_preview_cb']:
    o = p.op(n)
    if o:
        o.destroy()

s = p.create(serialDAT, 'serial_xiao')
s.par.port = PORT
s.par.baudrate = 115200
s.par.maxlines = 20
s.par.active = True

c = p.create(constantCHOP, 'wb_settings')
for k, (name, value) in enumerate([('talk', 100), ('shout', 700), ('half_life_seconds', 60),
                                   ('gap_seconds', 0.3), ('warm_at', 0.25), ('bright_seconds', 1.5), ('invite_seconds', 20)]):
    setattr(c.par, 'name%d' % k, name)
    setattr(c.par, 'value%d' % k, value)

cb = p.create(textDAT, 'wb_cells_cb');   cb.text = src('wb_cells_cb.py')
pcb = p.create(textDAT, 'wb_preview_cb'); pcb.text = src('wb_preview_cb.py')
t = p.create(scriptTOP, 'wb_cells');     t.par.callbacks = 'wb_cells_cb'
pv = p.create(scriptTOP, 'wb_preview');  pv.par.callbacks = 'wb_preview_cb'
logic = p.create(executeDAT, 'wb_logic')
logic.text = src('wb_logic.py')
logic.par.framestart = True
logic.par.active = True

for o, (x, y) in zip([s, c, logic, cb, t, pcb, pv], [(0, 0), (0, -200), (250, -100), (500, 100), (500, -100), (750, 100), (750, -100)]):
    o.nodeX, o.nodeY = x, y
pv.viewer = True
print('Whisper Building network built')
