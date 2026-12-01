import io, math, random, struct, wave, pygame

SOUNDS, TRACKS, MUSIC_CH, CUR_TRACK = {}, {}, None, None
SFX_VOL, MUS_VOL, MUTED = 0.7, 0.5, False

def _wav(samples, rate=44100):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        data = bytearray(len(samples) * 2)
        for i, s in enumerate(samples):
            struct.pack_into("<h", data, i * 2, int(max(-1.0, min(1.0, s)) * 32767))
        w.writeframes(data)
    buf.seek(0)
    return pygame.mixer.Sound(file=buf)

def _tone(dur, fn, vol=0.25, rate=44100):
    return _wav([fn(i / rate, max(0.0, 1.0 - (i / rate) / dur)) * vol for i in range(int(rate * dur))], rate)

def _build_tracks(rate=44100):
    # 1. Мягкий синтвейв для меню
    step, b_menu, a_menu = 0.24, (110.0, 110.0, 87.31, 98.0), (220.0, 261.63, 329.63, 392.0, 440.0, 392.0, 329.63, 261.63)
    out = [0.0] * int(rate * step * 32)
    for i in range(len(out)):
        t = i / rate; st = int(t / step); lt = t - st * step
        env = min(1.0, lt * 40.0) * max(0.0, 1.0 - lt / step)
        bf = b_menu[(st // 8) % 4]; af = a_menu[st % 8] * (1.0 if (st // 16) % 2 == 0 else 1.25)
        out[i] = math.sin(math.tau * bf * t) * 0.065 + math.sin(math.tau * af * t) * 0.075 * env
    TRACKS["menu"] = _wav(out, rate)

    # 2. Напряжённый пульс для босса
    b_step, b_boss, a_boss = 0.16, (73.42, 73.42, 65.41, 82.41), (293.66, 349.23, 440.0, 466.16, 440.0, 349.23, 329.63, 293.66)
    bout = [0.0] * int(rate * b_step * 32)
    for i in range(len(bout)):
        t = i / rate; st = int(t / b_step); lt = t - st * b_step
        env = min(1.0, lt * 50.0) * max(0.0, 1.0 - lt / b_step)
        bf = b_boss[(st // 8) % 4]; af = a_boss[st % 8]
        bout[i] = math.sin(math.tau * bf * t) * 0.08 * env + math.sin(math.tau * af * t) * 0.065 * env
    TRACKS["boss"] = _wav(bout, rate)

def init(sfx_v=0.7, mus_v=0.5):
    global SFX_VOL, MUS_VOL
    SFX_VOL, MUS_VOL = sfx_v, mus_v
    if not pygame.mixer.get_init():
        try: pygame.mixer.init(44100, -16, 1, 512)
        except Exception: return
    if not SOUNDS:
        SOUNDS["shoot"]   = _tone(0.08, lambda t, e: math.sin(math.tau * (950 - t * 6500) * t) * e, 0.16)
        SOUNDS["boom"]    = _tone(0.25, lambda t, e: random.uniform(-1, 1) * (e ** 1.6), 0.30)
        SOUNDS["boss"]    = _tone(0.55, lambda t, e: (random.uniform(-1, 1) * 0.7 + math.sin(math.tau * 70 * t) * 0.5) * e, 0.36)
        SOUNDS["coin"]    = _tone(0.10, lambda t, e: math.sin(math.tau * (980 if t < 0.05 else 1320) * t) * e, 0.20)
        SOUNDS["powerup"] = _tone(0.22, lambda t, e: math.sin(math.tau * (420 + t * 2400) * t) * e, 0.24)
        SOUNDS["ability"] = _tone(0.28, lambda t, e: math.sin(math.tau * (260 + math.sin(t * 45) * 140 + t * 900) * t) * e, 0.28)
        SOUNDS["hurt"]    = _tone(0.20, lambda t, e: (1.0 if math.sin(math.tau * (150 - t * 350) * t) > 0 else -1.0) * e, 0.26)
        _build_tracks()
    apply_vol()

def apply_vol():
    for s in SOUNDS.values(): s.set_volume(0.0 if MUTED else SFX_VOL)
    if MUSIC_CH: MUSIC_CH.set_volume(0.0 if MUTED else MUS_VOL)

def set_music(track):
    global MUSIC_CH, CUR_TRACK
    if not SOUNDS: init()
    if track is True: track = "menu"
    if not track:
        if MUSIC_CH: MUSIC_CH.stop()
        CUR_TRACK = None; return
    if CUR_TRACK == track and MUSIC_CH and MUSIC_CH.get_busy():
        apply_vol(); return
    if MUSIC_CH: MUSIC_CH.stop()
    snd = TRACKS.get(track)
    if snd:
        CUR_TRACK = track; MUSIC_CH = snd.play(loops=-1); apply_vol()

def play(name):
    if MUTED: return
    if not SOUNDS: init()
    snd = SOUNDS.get(name)
    if snd: snd.play()

def toggle():
    global MUTED
    MUTED = not MUTED; apply_vol()
