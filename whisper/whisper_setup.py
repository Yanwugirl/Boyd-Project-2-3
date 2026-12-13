# Whisper Building - adds the "many whispers" layer.
# Run inside TouchDesigner's Textport:
#   exec(open('<repository folder>/whisper/whisper_setup.py').read())
# It builds 6 Audio File In CHOPs (voices), mixes them, sends them to the speakers,
# and adds an Execute DAT (wb_whisper) that starts whispers depending on how many
# windows are lit. More lit windows = more voices at once, but each voice gets
# quieter, so the total loudness stays about the same.

import os
P = op('/project1')
FOLDER = os.path.normpath(os.path.join(project.folder, '..', 'whisper', 'sounds')).replace(os.sep, '/')
N = 6

for o in P.ops('wb_wv*') + P.ops('wb_wmix', 'wb_wout', 'wb_whisper'):
    o.destroy()

voices = []
for i in range(N):
    a = P.create(audiofileinCHOP, 'wb_wv%d' % i)
    a.par.file = FOLDER + '/whisper_%02d.wav' % (i + 1)
    a.par.playmode = 'sequential'
    a.par.repeat = 'off'
    a.par.mono = True
    a.par.play = False
    a.par.volume = 0
    a.nodeX = -900
    a.nodeY = -500 - i * 110
    voices.append(a)

mix = P.create(mathCHOP, 'wb_wmix')
mix.par.chopop = 'add'
mix.nodeX, mix.nodeY = -700, -750
for a in voices:
    a.outputConnectors[0].connect(mix)

out = P.create(audiodeviceoutCHOP, 'wb_wout')
out.nodeX, out.nodeY = -500, -750
mix.outputConnectors[0].connect(out)

CTRL = r'''
# wb_whisper: starts quiet whispers in the mailbox, more of them when more windows are lit.
import random, os
P = op('/project1')
FOLDER = os.path.normpath(os.path.join(project.folder, '..', 'whisper', 'sounds')).replace(os.sep, '/')
FILES = sorted(FOLDER + '/' + f for f in os.listdir(FOLDER) if f.lower().endswith('.wav'))
N = 6
MASTER = 0.9        # overall whisper level (0-1). Lower it if the mic starts hearing the whispers.
CLIP = 3.5          # rough length of one whisper clip in seconds

def plan(lit):
    """lit windows -> (voices at once, shortest gap, longest gap) in seconds."""
    if lit == 0:   return 0, 0, 0
    if lit <= 2:   return 1, 6.0, 12.0   # one window: an occasional whisper
    if lit <= 5:   return 2, 3.0, 7.0    # a few windows: two or three whispers
    if lit <= 8:   return 3, 2.0, 5.0
    if lit <= 12:  return 4, 1.0, 3.5
    return 6, 0.3, 2.0                   # almost all lit: many whispers

def onFrameStart(frame):
    cells = op('wb_logic').fetch('cells', None)
    lit = 0
    if cells is not None:
        lit = int((cells[0, :16, :3].max(axis=1) > 0.15).sum())
    target, gmin, gmax = plan(lit)
    vol = MASTER / max(1, target) ** 0.5   # more voices -> each one quieter
    st = me.fetch('st', None) or {'next': [0.0] * N}
    t = absTime.seconds
    for i in range(N):
        a = P.op('wb_wv%d' % i)
        if a is None:
            continue
        if i >= target:
            continue                      # let a running whisper finish on its own
        a.par.volume = vol
        if t >= st['next'][i]:
            if FILES:
                a.par.file = random.choice(FILES)
            a.par.play = True
            a.par.cuepulse.pulse()
            st['next'][i] = t + CLIP + random.uniform(gmin, gmax) + i * 0.37
    me.store('st', st)
    me.store('lit', lit)
    return
'''

ctl = P.create(executeDAT, 'wb_whisper')
ctl.text = CTRL
ctl.par.framestart = True
ctl.par.active = True
ctl.nodeX, ctl.nodeY = -900, -380
print('WHISPER LAYER READY:', [v.name for v in voices], mix.name, out.name, ctl.name)
