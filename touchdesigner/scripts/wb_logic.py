# Execute DAT 'wb_logic' (Frame Start on): reads the XIAO voice level and updates 24 light cells.
import numpy as np, random
N = 24
COOL = np.array([0.30, 0.55, 1.00])   # whisper colour
MID  = np.array([0.35, 0.95, 0.55])   # middle: green
WARM = np.array([1.00, 0.62, 0.22])   # louder voice colour
LIGHTABLE = 18                         # W1-W16, S1, S2 can light up
BASE = 0.06                            # faint glow on door, sign, frame, roof

STOPS = np.array([[0.30, 0.50, 1.00], [0.25, 0.85, 1.00], [0.35, 0.95, 0.50], [1.00, 0.90, 0.30], [1.00, 0.55, 0.20], [1.00, 0.40, 0.65]])   # blue, cyan, green, yellow, orange, pink

def ramp(t):
    t = min(1.0, max(0.0, t)) * (len(STOPS) - 1)
    k = min(int(t), len(STOPS) - 2)
    f = t - k
    return STOPS[k] + (STOPS[k + 1] - STOPS[k]) * f

def st(k, d):
    v = me.fetch(k, None)
    if v is None:
        me.store(k, d)
        v = d
    return v

def onFrameStart(frame):
    s = op('serial_xiao')
    lvl = 0
    knocks = -1
    if s.numRows > 0:
        try:
            d = dict(kv.split(':') for kv in s[s.numRows - 1, 0].val.split(','))
            lvl = int(d.get('level', 0))
            knocks = int(d.get('knocks', -1))
        except Exception:
            lvl = 0
    cfg = op('wb_settings')
    TALK = cfg['talk'][0]
    SHOUT = cfg['shout'][0]
    fade = max(1.0, cfg['half_life_seconds'][0])
    gap = max(0.1, cfg['gap_seconds'][0])
    warm_lvl = TALK + (SHOUT - TALK) * max(0.05, cfg['warm_at'][0])

    b   = st('bright', np.zeros(N))
    tgt = st('target', np.zeros(N))
    col = st('color', np.tile(COOL, (N, 1)))
    m   = st('state', {'sm': 0.0, 'avg': 0.0, 'active': False, 'silent': 0,
                       'talkf': 0, 'shoutf': 0, 'dark': 0, 'cur': -1})

    m['sm'] = m['sm'] * 0.6 + lvl * 0.4

    # knock twice on the mailbox -> the door and sign light up for invite_seconds
    if knocks >= 0:
        if m.get('knocks', -1) >= 0 and knocks > m['knocks']:
            m['invite'] = int(cfg['invite_seconds'][0] * 60)
        m['knocks'] = knocks
    if m.get('invite', 0) > 0:
        m['invite'] -= 1

    if m['dark'] > 0:
        m['dark'] -= 1
        m['invite'] = 0
        tgt[:] = 0
        b *= 0.80
    elif lvl > SHOUT:
        m['shoutf'] += 1
        if m['shoutf'] >= 2:
            m['dark'] = 150          # about 2.5 s of darkness
            m['cur'] = -1
            m['active'] = False
            m['talkf'] = 0
            tgt[:] = 0
    else:
        m['shoutf'] = 0
        if m['sm'] > TALK:
            m['silent'] = 0
            if not m['active']:
                m['talkf'] += 1
                if m['talkf'] >= 6:
                    free = [i for i in range(LIGHTABLE) if tgt[i] < 0.05]
                    i = random.choice(free) if free else int(np.argmin(tgt[:LIGHTABLE]))
                    m['active'] = True
                    m['cur'] = i
                    m['avg'] = m['sm']
                    m['jit'] = random.uniform(-0.15, 0.15)
                    tgt[i] = 0.12
            if m['active'] and m['cur'] >= 0:
                i = m['cur']
                tgt[i] = min(1.0, tgt[i] + 0.88 / (max(0.2, cfg['bright_seconds'][0]) * 60.0))   # seconds to full brightness
                m['avg'] = max(m['avg'], m['sm'])   # colour keeps the loudest moment of this sentence
                t = min(1.0, max(0.0, (m['avg'] - TALK) / max(1.0, warm_lvl - TALK)))
                col[i] = ramp(t + m.get('jit', 0.0))
        else:
            m['talkf'] = 0
            if m['active']:
                m['silent'] += 1
                if m['silent'] > gap * 60:        # sentence finished
                    m['active'] = False
                    m['cur'] = -1

    keep = 0.5 ** (1.0 / (fade * 60.0))   # brightness halves every half_life_seconds
    for i in range(N):
        if i != m['cur']:
            tgt[i] *= keep
    b += (tgt - b) * 0.10

    cells = np.zeros((1, N, 4), np.float32)
    cells[0, :, :3] = col * b[:, None]
    if m['dark'] == 0:
        cells[0, LIGHTABLE:, :3] += BASE
    if m.get('invite', 0) > 0 and m['dark'] == 0:
        pulse = 0.55 + 0.45 * np.sin(frame * 0.12)            # gentle breathing light
        cells[0, 18, :3] += np.array([1.0, 0.85, 0.55]) * pulse  # DOOR
        cells[0, 19, :3] += np.array([1.0, 0.85, 0.55]) * 0.8    # SIGN
    cells[0, :, 3] = 1
    me.store('cells', cells)
    me.store('level', lvl)
    op('wb_cells').cook(force=True)
    op('wb_preview').cook(force=True)
    return
