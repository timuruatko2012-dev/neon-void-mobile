import ctypes
RCOL={'STARTER':(110,235,255),'COMMON':(170,210,235),'CREATOR':(255,225,60),'RARE':(60,255,130),'SUPER RARE':(60,175,255),'EPIC':(200,80,255),'MYTHIC':(255,65,95),'LEGENDARY':(255,215,45),'DEVELOPER':(255,235,90)}
import datetime, json, math, os, random, shutil, sys
IS_CREATOR = ("ANDROID_ARGUMENT" not in os.environ)

import pygame
from pygame.math import Vector2 as V2
import sfx, arena, brawlers

W, H, FPS = 960, 720, 60
BG = (5, 6, 18)
WHITE, GREY, CYAN, MAGENTA, YELLOW, ORANGE, GREEN, RED = (
    (240, 248, 255), (120, 135, 165), (0, 240, 255), (255, 60, 200),
    (255, 225, 65), (255, 130, 35), (65, 255, 135), (255, 55, 70)
)
COMBO_TIME, MAX_UPG = 2.6, 5
BASE_DIR = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
SAVE_FILE = os.path.join(BASE_DIR, "neon_void_save.json")
SAVE_DIR = os.path.join(os.environ.get("APPDATA", BASE_DIR), "NeonVoid")
os.makedirs(SAVE_DIR, exist_ok=True)
if not os.path.exists(SAVE_FILE) and os.path.exists(os.path.join(BASE_DIR, "friend_friend_friend_friend_friend_neon_void_save.json")):
    try: shutil.copy2(os.path.join(BASE_DIR, "friend_friend_friend_friend_friend_neon_void_save.json"), SAVE_FILE)
    except Exception: pass

SHIPS = brawlers.build_ships()
SKINS = {
    "cyan": {"name": "DEFAULT NEON", "cost": 0, "col": CYAN},
    "crimson": {"name": "CRIMSON FURY", "cost": 150, "col": RED},
    "gold": {"name": "SOLAR GOLD", "cost": 300, "col": YELLOW},
    "emerald": {"name": "TOXIC VENOM", "cost": 450, "col": GREEN},
    "violet": {"name": "VOID PULSE", "cost": 600, "col": (185, 80, 255)},
}
UPG_LABELS = {"weapon": "PLASMA CANNON", "hull": "HULL ARMOR", "engine": "THRUSTERS", "ability": "ABILITY CORE"}


def load_save():
    d = {
        "player_name": "", "coins": 500, "max_level": 1, "high_score": 0, "selected_ship": "viper", "selected_skin": "cyan",
        "unlocked_ships": ["viper"] + (["overlord"] if IS_CREATOR else []), "unlocked_skins": ["cyan"], "sfx_vol": 0.7, "mus_vol": 0.5,
        "drone": False, "shield_lv": 0, "q_date": "", "q_kills": 0, "q_coins": 0, "q_boss": 0, "q_claimed": [],
        "ach": [], "tot_kills": 0, "tot_boss": 0, "team_games": 0, "road_claimed": [],
        "trophies": {k: 0 for k in SHIPS}, "power_lv": {k: 1 for k in SHIPS},
        "upgrades": {s: {"weapon": 1, "hull": 1, "engine": 1, "ability": 1} for s in SHIPS}
    }
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            d.update(data)
            pass
            for s in SHIPS:
                d["upgrades"].setdefault(s, {"weapon": 1, "hull": 1, "engine": 1, "ability": 1})
                d["trophies"].setdefault(s, 0)
                d["power_lv"].setdefault(s, 1)
        except Exception:
            pass
    d["unlocked_ships"]=[x for x in d["unlocked_ships"] if x!="overlord"]+(["overlord"] if IS_CREATOR else [])
    if d.get("selected_ship") not in d["unlocked_ships"]: d["selected_ship"] = "viper"
    d["is_creator"] = IS_CREATOR
    if d.get("selected_ship") not in d["unlocked_ships"]: d["selected_ship"] = "viper"
    return d

def write_save(d):
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=2)
    except Exception:
        pass
def fade(c, k): return (max(0, min(255, int(c[0]*k))), max(0, min(255, int(c[1]*k))), max(0, min(255, int(c[2]*k))))
def ngon(x, y, r, n, a0=0.0): return [(x + math.cos(a0 + math.tau*i/n)*r, y + math.sin(a0 + math.tau*i/n)*r) for i in range(n)]

class State:
    MENU, BRAWLERS, BRAWLER_INFO, MODES, BOX_OPEN, SETTINGS, QUESTS, ROAD, MATCHMAKING, PLAYING, PAUSED, OVER, WIN, EXIT_CONFIRM, NAME_INPUT = range(15)

class Effects:
    def __init__(self): self.parts, self.rings, self.texts = [], [], []
    def trail(self, pos, col): self.parts.append([V2(pos), V2(random.uniform(-22, 22), random.uniform(70, 150)), col, 0.22, 0.22, 3])
    def sparks(self, pos, col, n=8):
        for _ in range(n): self.parts.append([V2(pos), V2(1, 0).rotate(random.uniform(0, 360))*random.uniform(70, 260), col, 0.28, 0.28, 3])
    def boom(self, pos, col, n=26, spd=280):
        self.rings.append([V2(pos), 8.0, spd*0.8, col, 0.36, 0.36])
        for _ in range(n):
            lf = random.uniform(0.3, 0.65)
            self.parts.append([V2(pos), V2(1, 0).rotate(random.uniform(0, 360))*random.uniform(40, spd), random.choice([col, WHITE, YELLOW]), lf, lf, random.randint(2, 5)])
    def ring(self, pos, col, r=140, lf=0.35): self.rings.append([V2(pos), 10.0, r, col, lf, lf])
    def text(self, pos, msg, col): self.texts.append([V2(pos), msg, col, 0.75, 0.75])
    def update(self, dt):
        for p in self.parts: p[0] += p[1]*dt; p[1] *= max(0.0, 1.0 - 4*dt); p[3] -= dt
        self.parts = [p for p in self.parts if p[3] > 0]
        for r in self.rings: r[1] += (r[2]-r[1])*min(1.0, 12*dt); r[4] -= dt
        self.rings = [r for r in self.rings if r[4] > 0]
        for t in self.texts: t[0].y -= 36*dt; t[3] -= dt
        self.texts = [t for t in self.texts if t[3] > 0]

class Bullet:
    def __init__(self, pos, vel, dmg, friendly, r, col, pierce=False):
        self.pos, self.vel, self.dmg, self.friendly, self.r, self.col, self.pierce, self.alive = V2(pos), V2(vel), dmg, friendly, r, col, pierce, True
    def update(self, dt):
        self.pos += self.vel * dt
        if not (-50 <= self.pos.x <= W+50 and -60 <= self.pos.y <= H+60): self.alive = False

class Pickup:
    def __init__(self, pos, kind, val=1):
        self.pos, self.vel, self.kind, self.val, self.alive, self.t = V2(pos), V2(random.uniform(-35, 35), random.uniform(60, 110)), kind, val, True, 0.0
    def update(self, dt, ppos):
        self.t += dt; d = ppos - self.pos
        if d.length_squared() < 190*190 and d.length_squared() > 1: self.vel += d.normalize() * 950 * dt
        self.pos += self.vel * dt
        if self.pos.y > H + 40: self.alive = False

class Player:
    def __init__(self, sid, kid, plv):
        c = SHIPS[sid]; self.sid, self.col = sid, c["col"] if kid == "cyan" else SKINS[kid]["col"]
        self.atk, self.ult = c.get("atk", "viper"), c.get("ult", "dash")
        lv = min(6, 1 + plv // 2)
        self.max_hp = c["hp"] + (lv - 1) * 20; self.hp = self.max_hp
        self.spd = c["spd"] + (lv - 1) * 24; self.base_cd = max(0.06, c["cd"] * (0.93 ** (lv - 1)))
        self.acd_max = max(2.8, c["acd"] * (0.91 ** (lv - 1))); self.r, self.lv = c["r"], lv
        self.pos, self.vel = V2(W/2, H - 90), V2()
        self.alive, self.inv, self.cd, self.acd, self.od, self.boost = True, 0.0, 0.0, 0.0, 0.0, 0
        self.shield_ready, self.shield_cd, self.drone_cd = False, 0.0, 0.0

    def update(self, dt, move, fire):
        self.inv = max(0.0, self.inv - dt); self.cd = max(0.0, self.cd - dt)
        self.acd = max(0.0, self.acd - dt); self.od = max(0.0, self.od - dt)
        if move.length_squared() > 0: move = move.normalize()
        self.vel += (move * self.spd - self.vel) * min(1.0, 14*dt); self.pos += self.vel * dt
        self.pos.x = max(26, min(W - 26, self.pos.x)); self.pos.y = max(55, min(H - 32, self.pos.y))
        if fire and self.cd <= 0:
            self.cd = self.base_cd * (0.55 if self.od > 0 else 1.0); sfx.play("shoot")
            return self._shoot()
        return []

    def _shoot(self):
        dmg = 1.0 + (self.lv - 1) * 0.35 + self.boost * 0.45
        if self.atk == "creator":
            return [Bullet(self.pos + V2(a*0.4, -18), V2(0, -980).rotate(a), dmg + 1.5, True, 5, (0, 255, 230), True) for a in (-16, -8, 0, 8, 16)]
        if self.atk == "viper":
            ang = (-12, -4, 4, 12) if (self.lv >= 4 or self.boost >= 2) else ((-6, 6) if (self.lv >= 2 or self.boost >= 1) else (0,))
            return [Bullet(self.pos + V2(a*0.4, -18), V2(0, -860).rotate(a), dmg, True, 4, self.col) for a in ang]
        if self.atk == "titan":
            out = [Bullet(self.pos + V2(0, -20), V2(0, -820), dmg*1.75, True, 6, self.col, self.lv >= 3)]
            if self.lv >= 2 or self.boost >= 1:
                out += [Bullet(self.pos + V2(s*15, -10), V2(s*65, -740), dmg*0.85, True, 4, self.col) for s in (-1, 1)]
            return out
        ang = (-14, -7, 0, 7, 14) if (self.lv >= 4 or self.boost >= 2) else (-9, 0, 9)
        return [Bullet(self.pos + V2(0, -18), V2(0, -900).rotate(a), dmg*0.8, True, 3, self.col) for a in ang]
ENEMIES = {
    "chaser":  {"hp": 3, "spd": 185, "r": 14, "col": MAGENTA, "sc": 120, "cn": 2},
    "shooter": {"hp": 4, "spd": 115, "r": 16, "col": ORANGE,  "sc": 180, "cn": 3},
    "weaver":  {"hp": 3, "spd": 165, "r": 14, "col": YELLOW,  "sc": 150, "cn": 2},
    "tank":    {"hp": 14,"spd": 68,  "r": 25, "col": RED,     "sc": 420, "cn": 6},
}

class Enemy:
    def __init__(self, kind, x, y, hp_sc=1.0):
        c = ENEMIES[kind]; self.kind, self.col, self.r, self.spd = kind, c["col"], c["r"], c["spd"]
        self.max_hp = max(1, int(round(c["hp"] * hp_sc))); self.hp = self.max_hp
        self.sc, self.cn = int(c["sc"] * hp_sc), c["cn"]
        self.pos, self.vel, self.alive, self.flash = V2(x, y), V2(0, self.spd), True, 0.0
        self.t, self.cd, self.ty = random.uniform(0, 6), random.uniform(0.7, 1.8), random.uniform(95, 220)

    def hurt(self, d):
        self.hp -= d; self.flash = 0.06
        if self.hp <= 0: self.hp = 0; self.alive = False

    def update(self, dt, ppos):
        self.t += dt; self.flash = max(0.0, self.flash - dt); self.cd -= dt; out = []
        if self.kind == "chaser":
            d = ppos - self.pos
            if d.length_squared() > 1: self.vel += (d.normalize()*self.spd*1.25 - self.vel)*min(1.0, 3*dt)
        elif self.kind == "weaver":
            self.vel = V2(math.sin(self.t*3.6)*190, self.spd)
        else:
            if self.pos.y < self.ty: self.vel = V2(0, self.spd)
            else: self.vel = V2(math.sin(self.t*(1.8 if self.kind=="shooter" else 1.1))*(130 if self.kind=="shooter" else 75), 0)
            if self.cd <= 0:
                if self.kind == "shooter":
                    self.cd = 1.65; d = (ppos - self.pos).normalize() if (ppos - self.pos).length_squared() > 1 else V2(0, 1)
                    out.append(Bullet(self.pos + V2(0, 14), d*340, 14, False, 5, ORANGE))
                elif self.kind == "tank":
                    self.cd = 2.3; out += [Bullet(self.pos + V2(0, 18), V2(0, 300).rotate(a), 18, False, 6, RED) for a in (-24, 0, 24)]
        self.pos += self.vel * dt
        if self.pos.y > H + 55: self.alive = False
        return out

class Boss:
    def __init__(self, lvl, is_egor=False):
        self.lvl, self.is_egor = lvl, is_egor; names = ["VOID DREADNOUGHT", "CRIMSON HYDRA", "OMEGA NEXUS", "EGOR // GOD OF VOID"]
        self.btype = 3 if is_egor else (lvl % 3); self.name = names[self.btype]; self.col = (255, 215, 45) if is_egor else (RED if self.btype==0 else (MAGENTA if self.btype==1 else ORANGE))
        self.max_hp = 4500 if is_egor else (140 + lvl * 85); self.hp = self.max_hp; self.pos, self.r, self.alive, self.flash, self.t, self.cd, self.ptn = V2(W/2, -90), (68 if is_egor else 54), True, 0.0, 0.0, 1.1, 0
    def hurt(self, d):
        self.hp -= d; self.flash = 0.05
        if self.hp <= 0: self.hp = 0; self.alive = False
    def update(self, dt, ppos):
        self.t += dt; self.flash = max(0.0, self.flash - dt); self.cd -= dt; out = []
        if self.pos.y < 130: self.pos.y += 95 * dt; return out
        self.pos.x = W/2 + math.sin(self.t * (1.35 if self.is_egor else (1.0 + min(2.5, self.lvl*0.08)))) * (W*0.34)
        if self.cd <= 0:
            self.ptn = (self.ptn + 1) % 4
            if self.is_egor:
                self.cd = 0.72
                if self.ptn == 0: out += [Bullet(self.pos + V2(0, 40), V2(0, 390).rotate(a), 22, False, 7, YELLOW) for a in range(-60, 65, 15)]
                elif self.ptn == 1: d = (ppos - self.pos).normalize() if (ppos - self.pos).length_squared() > 1 else V2(0, 1); out += [Bullet(self.pos + V2(0, 35), d.rotate(a)*480, 22, False, 7, MAGENTA) for a in (-16, -8, 0, 8, 16)]
                elif self.ptn == 2: base = (self.t * 130) % 360; out += [Bullet(self.pos, V2(1, 0).rotate(base + i*20)*340, 18, False, 6, CYAN) for i in range(18)]
                else: out += [Bullet(self.pos + V2(x, 30), V2(0, 420), 20, False, 6, RED) for x in (-120, -60, 0, 60, 120)]
            elif self.ptn == 0: self.cd = 1.05; out += [Bullet(self.pos + V2(0, 35), V2(0, 340).rotate(a), 16, False, 6, self.col) for a in range(-45, 50, 15)]
            elif self.ptn == 1: self.cd = 0.85; d = (ppos - self.pos).normalize() if (ppos - self.pos).length_squared() > 1 else V2(0, 1); out += [Bullet(self.pos + V2(0, 30), d.rotate(a)*420, 18, False, 6, MAGENTA) for a in (-10, 0, 10)]
            elif self.ptn == 2 and self.btype >= 1: self.cd = 0.95; out += [Bullet(self.pos + V2(s*40, 25), V2(s*90, 360), 16, False, 6, ORANGE) for s in (-1, 0, 1)]
            else: self.cd = 1.25; base = (self.t * 95) % 360; out += [Bullet(self.pos, V2(1, 0).rotate(base + i*30)*290, 14, False, 5, YELLOW) for i in range(12)]
        return out
class WaveManager:
    def __init__(self, mode, lvl):
        self.mode, self.lvl, self.wave, self.done, self.queue, self.stimer, self.pause = mode, lvl, 0, False, [], 0.0, 0.7
        self.max_waves = min(25, 3 + lvl) if mode == "campaign" else 999999
    def _build(self):
        self.wave += 1
        if (self.mode == "campaign" and self.lvl == 100 and self.wave == self.max_waves) or (self.mode == "endless" and self.wave == 100): return Boss(100, is_egor=True)
        if (self.mode == "campaign" and self.wave == self.max_waves) or (self.mode == "endless" and self.wave % 5 == 0): return Boss(self.wave if self.mode == "endless" else self.lvl)
        pool = ["chaser", "weaver"] + (["shooter"] if (self.lvl >= 2 or self.wave >= 2) else []) + (["tank"] if (self.lvl >= 3 or self.wave >= 4) else [])
        n = 5 + self.wave * 2 + (self.lvl - 1) * 2
        self.queue = [random.choice(pool) for _ in range(n)]; self.stimer = 0.25; return None
    def update(self, dt, active, boss_on):
        sp, cleared, nb = [], False, None
        if self.done or boss_on: return sp, cleared, nb
        if self.queue:
            self.stimer -= dt
            if self.stimer <= 0:
                self.stimer = max(0.22, 0.72 - self.wave * 0.03)
                sp.append((self.queue.pop(0), random.uniform(55, W - 55), -30, 1.0 + (self.lvl - 1)*0.22 + (self.wave - 1)*0.07))
        elif active == 0:
            if self.wave > 0 and self.pause == 0.7: cleared = True
            self.pause -= dt
            if self.pause <= 0:
                self.pause = 0.7
                if self.mode == "campaign" and self.wave >= self.max_waves: self.done = True
                else: nb = self._build()
        return sp, cleared, nb
_CREATOR_DATA = {'coins': 43, 'high_score': 14990, 'max_level': 2, 'selected_ship': 'titan', 'unlocked_ships': ['viper', 'titan'], 'selected_skin': 'cyan', 'unlocked_skins': ['cyan'], 'upgrades': {'viper': {'weapon': 2, 'hull': 1, 'engine': 1, 'ability': 1}, 'titan': {'weapon': 1, 'hull': 1, 'engine': 1, 'ability': 1}, 'spectre': {'weapon': 1, 'hull': 1, 'engine': 1, 'ability': 1}}, 'sfx_vol': 0.4, 'mus_vol': 1.0, 'drone': False, 'shield_lv': 0, 'q_date': '2026-11-29', 'q_kills': 53, 'q_coins': 168, 'q_boss': 0, 'q_claimed': [], 'ach': ['fb'], 'tot_kills': 53, 'tot_boss': 0, 'trophies': {'viper': 0, 'titan': 0, 'spectre': 0}, 'road_claimed': []}
class Game:
    def __init__(self):
        os.environ['SDL_VIDEO_WINDOW_POS']='0,0'; pygame.init()
_REAL_SCR = None
_GAME_SURF = None
_VP = [0, 0, W, H]
_PIN_OPEN = False
_PIN_BUF = ""
_GAME_REF = None
def _to_game_pos(pos):
    vx, vy, vw, vh = _VP
    gx = int((pos[0] - vx) * W / max(1, vw))
    gy = int((pos[1] - vy) * H / max(1, vh))
    return (max(0, min(W - 1, gx)), max(0, min(H - 1, gy)))
_orig_set_mode = pygame.display.set_mode
def _scaled_set_mode(*a, **kw):
    global _REAL_SCR, _GAME_SURF
    fl = pygame.FULLSCREEN if "ANDROID_ARGUMENT" in os.environ else pygame.NOFRAME
    _REAL_SCR = _orig_set_mode((0, 0), fl)
    _GAME_SURF = pygame.Surface((W, H)).convert()
    return _GAME_SURF
pygame.display.set_mode = _scaled_set_mode
pygame.display.get_surface = lambda: _GAME_SURF
_orig_get_pos = pygame.mouse.get_pos
pygame.mouse.get_pos = lambda: _to_game_pos(_orig_get_pos())
def _pin_rects():
    keys = ["1","2","3","4","5","6","7","8","9","C","0","OK"]
    res = []
    bx0, by0 = W//2 - 135, H//2 - 60
    for i, k in enumerate(keys):
        r, c = divmod(i, 3)
        res.append((k, pygame.Rect(bx0 + c*95, by0 + r*65, 82, 54)))
    res.append(("X", pygame.Rect(W//2 + 135, H//2 - 155, 36, 36)))
    return res
def _draw_pin(surf):
    ov = pygame.Surface((W, H), pygame.SRCALPHA); ov.fill((0, 0, 0, 195)); surf.blit(ov, (0, 0))
    box = pygame.Rect(W//2 - 180, H//2 - 165, 360, 385)
    pygame.draw.rect(surf, (14, 20, 38), box, border_radius=16)
    pygame.draw.rect(surf, (0, 240, 255), box, 3, border_radius=16)
    fnt = pygame.font.SysFont("arial", 28, bold=True)
    t1 = fnt.render("CREATOR CODE", True, (0, 240, 255)); surf.blit(t1, t1.get_rect(center=(W//2, H//2 - 135)))
    disp = pygame.Rect(W//2 - 135, H//2 - 110, 272, 40)
    pygame.draw.rect(surf, (6, 10, 20), disp, border_radius=8); pygame.draw.rect(surf, (255, 40, 180), disp, 2, border_radius=8)
    t2 = fnt.render("*" * len(_PIN_BUF), True, (255, 255, 255)); surf.blit(t2, t2.get_rect(center=disp.center))
    for k, rc in _pin_rects():
        col = (0, 180, 110) if k == "OK" else ((180, 50, 70) if k in ("C", "X") else (26, 36, 64))
        pygame.draw.rect(surf, col, rc, border_radius=10); pygame.draw.rect(surf, (0, 240, 255), rc, 2, border_radius=10)
        tk = fnt.render(k, True, (255, 255, 255)); surf.blit(tk, tk.get_rect(center=rc.center))
def _handle_pin_click(pos):
    global _PIN_OPEN, _PIN_BUF, IS_CREATOR
    for k, rc in _pin_rects():
        if rc.collidepoint(pos):
            if k == "X": _PIN_OPEN = False; _PIN_BUF = ""
            elif k == "C": _PIN_BUF = ""
            elif k == "OK":
                if _PIN_BUF == "3011" and _GAME_REF is not None:
                    IS_CREATOR = True
                    seed = os.path.join(os.path.dirname(os.path.abspath(__file__)), "creator_seed.json")
                    if os.path.exists(seed): _GAME_REF.save.update(json.load(open(seed, encoding="utf-8")))
                    if "overlord" not in _GAME_REF.save["unlocked_ships"]: _GAME_REF.save["unlocked_ships"].append("overlord")
                    _GAME_REF.state = State.MENU; write_save(_GAME_REF.save); sfx.play("unlock")
                _PIN_OPEN = False; _PIN_BUF = ""
            else:
                if len(_PIN_BUF) < 6: _PIN_BUF += k
            return True
    return True
_orig_ev_get = pygame.event.get
def _scaled_ev_get(*a, **kw):
    evs = _orig_ev_get(*a, **kw); out = []
    for ev in evs:
        if hasattr(ev, "pos"):
            try: ev.pos = _to_game_pos(ev.pos)
            except Exception: pass
        if hasattr(ev, "x") and hasattr(ev, "y") and _REAL_SCR is not None:
            rw, rh = _REAL_SCR.get_size(); vx, vy, vw, vh = _VP
            gx = (ev.x * rw - vx) * W / max(1, vw); gy = (ev.y * rh - vy) * H / max(1, vh)
            try: ev.x = max(0.0, min(1.0, gx / float(W))); ev.y = max(0.0, min(1.0, gy / float(H)))
            except Exception: pass
        if _PIN_OPEN:
            if ev.type == pygame.MOUSEBUTTONDOWN: _handle_pin_click(ev.pos)
            continue
        out.append(ev)
    return out
pygame.event.get = _scaled_ev_get
_orig_flip = pygame.display.flip
def _scaled_flip():
    if _REAL_SCR is not None and _GAME_SURF is not None:
        rw, rh = _REAL_SCR.get_size()
        _VP[:] = [0, 0, rw, rh]
        if _PIN_OPEN: _draw_pin(_GAME_SURF)
        _REAL_SCR.blit(_GAME_SURF if (rw, rh) == (W, H) else pygame.transform.scale(_GAME_SURF, (rw, rh)), (0, 0))
    _orig_flip()
pygame.display.flip = _scaled_flip
class Game:
    def __init__(self):
        os.environ["SDL_VIDEO_WINDOW_POS"]="0,0"; pygame.init()
        self.is_fs = True; self.scr = pygame.display.set_mode((0, 0), pygame.FULLSCREEN if "ANDROID_ARGUMENT" in os.environ else pygame.NOFRAME); self.joy_fid, self.joy_base, self.joy_vec = None, V2(135, H - 145), V2(0, 0); self.secret_taps = 0
        pygame.display.set_caption("NEON VOID: OVERDRIVE")
        self.clk = pygame.time.Clock()
        self.save = load_save()
        self.nick_buf = self.save.get("player_name", ""); self.intro_t = 2.8; init_st = State.MENU if self.nick_buf else State.NAME_INPUT; self.state, self.prev_state, self.mode, self.clvl = init_st, init_st, "1v1", 1
        self.sel_mode, self.inspect_sid, self.box_res, self.box_anim = "1v1", "viper", None, 0.0
        self.fx, self.hitstop, self.rects, self.match, self.tr_delta = Effects(), 0.0, {}, None, 0
        self.t, self.shake, self.otime, self.mpos = 0.0, 0.0, 0.0, (0, 0)
        self.stars = [[random.uniform(0, W), random.uniform(0, H), random.uniform(25, 160), random.choice([CYAN, MAGENTA, WHITE, GREY])] for _ in range(95)]
        self._check_daily()
        sfx.init(self.save["sfx_vol"], self.save["mus_vol"])
        sfx.set_music("menu")
        self.reset()

    def _check_daily(self):
        today = str(datetime.date.today())
        if self.save.get("q_date") != today:
            self.save.update({"q_date": today, "q_kills": 0, "q_coins": 0, "q_boss": 0, "q_claimed": []})
            write_save(self.save)

    def _unlock_ach(self, aid, title):
        if aid not in self.save['ach']:
            self.save['ach'].append(aid); self.ach_toast = (aid, title, 4.2); sfx.play('powerup'); write_save(self.save)
        if aid not in self.save["ach"]:
            self.save["ach"].append(aid)
            self.fx.text(V2(W/2, 130), f"ACHIEVEMENT: {title}!", CYAN)
            sfx.play("powerup"); write_save(self.save)

    def reset(self):
        sid = self.save["selected_ship"]
        self.p = Player(sid, self.save["selected_skin"], self.save["power_lv"].get(sid, 1))
        self.p.shield_ready = self.save["shield_lv"] > 0
        self.waves = WaveManager(self.mode, self.clvl)
        self.enemies, self.pbul, self.ebul, self.drops, self.boss = [], [], [], [], None
        self.score, self.rcoins, self.combo, self.ctimer = 0, 0, 0, 0.0
        self.obs = [{'r': pygame.Rect(random.randint(120, W-240), random.randint(215, H-215), random.randint(36, 132), 18), 'hp': k[0], 'max': k[0], 'col': k[1], 'bg': k[2]} for k in [random.choice([(3, CYAN, (16, 48, 72)), (8, ORANGE, (64, 34, 12)), (-1, (190, 205, 230), (38, 44, 62))]) for _ in range(random.randint(1, 4))]]
        self.max_egg = V2(random.randint(140, W-140), random.randint(170, H-190)) if random.random() < 0.35 else None
        self.max_anim = 3.2 if self.max_egg else 0.0; self.max_pick = 0.0

    def start(self, mode, lvl=1):
        self.mode, self.clvl = mode, lvl; self.reset()
        self.mod = random.choice(['ENERGY DRINK','METEOR SHOWER','GRAVEYARD SHIFT','HEALING MUSHROOMS','FAST BRAWLERS']) if random.random() < 0.05 else None; self.mod_t = 0.0; self.mod_banner = 3.6 if self.mod else 0.0
        if mode in ("1v1", "2v2"):
            self.match = arena.MatchController(mode, self.save, W, H); self.state = State.MATCHMAKING
        else:
            self.match = None; self.state = State.PLAYING; sfx.set_music(False)

    def _trigger_ability(self):
        p = self.p
        if p.acd > 0 or not p.alive: return
        b = 1.0 + (p.lv - 1) * 0.14; p.acd = p.acd_max; sfx.play("ability"); u = p.ult
        trgs = [x for x in self.enemies] + ([self.boss] if self.boss and self.boss.alive else []) + ([bt for bt in self.match.bots if bt.alive and bt.team == 1] if self.match else [])
        def aim(src, spd, dmg, r=5, col=CYAN, pr=False):
            t = min(trgs, key=lambda x: (x.pos - src).length()).pos if trgs else src + V2(0, -100)
            v = (t - src).normalize() * spd if (t - src).length_squared() > 1 else V2(0, -spd)
            return Bullet(src, v, dmg, True, r, col, pr)
        def ring_s(pos, st, spd, dmg, r, col, pr=False): self.pbul += [Bullet(pos, V2(0, -spd).rotate(a), dmg, True, r, col, pr) for a in range(0, 360, st)]
        def fan_s(pos, a1, a2, st, spd, dmg, r, col, pr=False): self.pbul += [Bullet(pos, V2(0, -spd).rotate(a), dmg, True, r, col, pr) for a in range(a1, a2, st)]
        if u == "apocalypse": self.ebul.clear(); p.hp = p.max_hp; p.inv = 1.6; p.od = 2.5; self.shake = 22; self.fx.ring(p.pos, WHITE, 450, 0.6); self.fx.text(p.pos, "DEVELOPER OVERRIDE!", WHITE); ring_s(p.pos, 15, 960, 4*b, 6, (255,235,80), True)
        elif u == "venom_barrage": p.inv = 0.9; p.pos.y = max(65, p.pos.y - 95); self.fx.ring(p.pos, GREEN, 110); self.fx.text(p.pos, "VENOM BARRAGE!", GREEN); fan_s(p.pos, -36, 40, 9, 860, 2.4*b, 5, GREEN)
        elif u == "warp_strike": old = V2(p.pos); p.inv = 1.1; p.pos.y = max(65, p.pos.y - 165); self.shake = 9; self.fx.ring(old, CYAN, 85); self.fx.ring(p.pos, CYAN, 120); self.fx.text(p.pos, "WARP STRIKE!", CYAN); [x.hurt(5.5*b) for x in trgs if (x.pos-p.pos).length()<160 or (x.pos-old).length()<140]; fan_s(p.pos, -15, 20, 15, 900, 2.5*b, 5, CYAN)
        elif u == "seeker_volley": self.fx.ring(p.pos, YELLOW, 115); self.fx.text(p.pos, "SEEKER VOLLEY!", YELLOW); self.pbul += [aim(p.pos + V2((k-4.5)*10, 0), 820, 2.2*b, 5, YELLOW) for k in range(10)]
        elif u == "chain_bolt": self.shake = 10; self.fx.ring(p.pos, (90,220,255), 240); self.fx.text(p.pos, "CHAIN LIGHTNING!", (90,220,255)); [(x.hurt(6.5*b), self.fx.ring(x.pos, (90,220,255), 55), self.fx.sparks(x.pos, WHITE, 10)) for x in sorted(trgs, key=lambda z: (z.pos-p.pos).length())[:6]]
        elif u == "plasma_orbs": self.fx.ring(p.pos, MAGENTA, 120); self.fx.text(p.pos, "PLASMA ORBS!", MAGENTA); fan_s(p.pos, -40, 45, 20, 430, 4.5*b, 11, MAGENTA, True)
        elif u == "seismic_slam": self.ebul.clear(); p.inv = 1.2; self.shake = 16; self.fx.ring(p.pos, ORANGE, 320); self.fx.text(p.pos, "SEISMIC SLAM!", ORANGE); [x.hurt(8.0*b) for x in trgs if (x.pos-p.pos).length() < 340]
        elif u == "aegis_dome": self.ebul.clear(); p.hp = min(p.max_hp, p.hp + 55*b); p.inv = 1.8; p.shield_ready = True; self.fx.ring(p.pos, GREEN, 150); self.fx.text(p.pos, "AEGIS DOME!", GREEN)
        elif u == "juggernaut": p.inv = 1.4; p.pos.y = max(65, p.pos.y - 210); self.shake = 14; self.fx.ring(p.pos, ORANGE, 150); self.fx.text(p.pos, "JUGGERNAUT RAM!", ORANGE); [x.hurt(9.5*b) for x in trgs if abs(x.pos.x - p.pos.x) < 95]
        elif u == "orbital_drop": self.shake = 14; self.fx.text(p.pos, "ORBITAL STRIKE!", YELLOW); self.pbul += [Bullet(V2(80+i*((W-160)/8), 20), V2(0, 950), 5.0*b, True, 8, YELLOW, True) for i in range(9)]
        elif u == "minefield": self.fx.ring(p.pos, ORANGE, 130); self.fx.text(p.pos, "PLASMA MINES!", ORANGE); self.pbul += [Bullet(p.pos + V2(0,-55).rotate(a), V2(0,-140).rotate(a), 5.5*b, True, 9, ORANGE, True) for a in range(0, 360, 36)]
        elif u == "shadow_blink": p.inv = 1.2; p.pos = V2(max(70, min(W-70, W - p.pos.x)), max(80, p.pos.y - 130)); self.fx.ring(p.pos, (185,80,255), 140); self.fx.text(p.pos, "SHADOW BLINK!", (185,80,255)); ring_s(p.pos, 20, 820, 2.8*b, 5, (185,80,255))
        elif u == "airstrike": self.shake = 12; self.fx.text(p.pos, "MISSILE AIRSTRIKE!", RED); self.pbul += [Bullet(V2(random.uniform(60, W-60), H-10), V2(0, -920), 4.0*b, True, 6, RED, True) for _ in range(12)]
        elif u == "swarm_drones": self.fx.ring(p.pos, YELLOW, 120); self.fx.text(p.pos, "HORNET SWARM!", YELLOW); self.pbul += [aim(p.pos + V2(0,-25).rotate(k*25), 880, 2.0*b, 4, YELLOW) for k in range(14)]
        elif u == "hyper_barrage": p.od = 2.8*b; self.fx.ring(p.pos, CYAN, 130); self.fx.text(p.pos, "HYPER BARRAGE!", CYAN); fan_s(p.pos, -28, 32, 7, 900, 2.6*b, 5, CYAN)
        elif u == "point_defense": cnt = len(self.ebul); self.ebul.clear(); self.shake = 10; self.fx.ring(p.pos, CYAN, 220); self.fx.text(p.pos, f"INTERCEPTED {cnt}!", CYAN); self.pbul += [aim(p.pos, 920, 2.8*b, 5, CYAN, True) for _ in range(max(8, min(24, cnt+6)))]
        elif u == "phantom_clones": p.od = 2.2*b; self.fx.text(p.pos, "PHANTOM CLONES!", (185,80,255)); [fan_s(V2(max(40,min(W-40,p.pos.x+dx)), p.pos.y), -12, 15, 12, 880, 2.7*b, 5, (185,80,255)) for dx in (-75, 0, 75)]
        elif u == "prism_nova": self.fx.ring(p.pos, MAGENTA, 180); self.fx.text(p.pos, "PRISM NOVA!", MAGENTA); ring_s(p.pos, 15, 840, 3.2*b, 6, MAGENTA, True)
        elif u == "void_siphon": self.shake = 13; self.fx.ring(p.pos, (185,80,255), 260); self.fx.text(p.pos, "VOID SIPHON!", (185,80,255)); near = [x for x in trgs if (x.pos-p.pos).length() < 280]; [x.hurt(7.0*b) for x in near]; p.hp = min(p.max_hp, p.hp + max(25, len(near)*10)*b)
        elif u == "ion_storm": p.od = 2.4*b; self.shake = 13; self.fx.ring(p.pos, CYAN, 170); self.fx.text(p.pos, "ION STORM!", CYAN); fan_s(p.pos, -45, 50, 9, 940, 3.3*b, 5, CYAN, True)
        elif u == "gravity_well": self.ebul.clear(); self.shake = 15; c = V2(W/2, H*0.35); self.fx.ring(c, (185,80,255), 280); self.fx.text(p.pos, "GRAVITY VORTEX!", (185,80,255)); [setattr(x, "pos", x.pos.lerp(c, 0.65)) or x.hurt(7.5*b) for x in trgs]
        elif u == "supernova": self.ebul.clear(); self.shake = 18; self.fx.ring(p.pos, RED, 340); self.fx.text(p.pos, "SUPERNOVA!", RED); ring_s(p.pos, 12, 860, 3.6*b, 6, RED, True)
        elif u == "blood_fury": p.od = 3.2*b; p.boost = max(p.boost, 2); p.hp = min(p.max_hp, p.hp + 30*b); self.fx.ring(p.pos, RED, 140); self.fx.text(p.pos, "BLOOD FURY!", RED); fan_s(p.pos, -25, 30, 10, 920, 3.0*b, 5, RED)
        elif u == "valkyrie_wrath": p.hp = min(p.max_hp, p.hp + 50*b); p.inv = 1.5; p.shield_ready = True; self.shake = 14; self.fx.ring(p.pos, YELLOW, 180); self.fx.text(p.pos, "VALKYRIE WRATH!", YELLOW); fan_s(p.pos, -18, 22, 6, 980, 4.2*b, 7, YELLOW, True)
        elif u == "solar_flare": p.od = 2.6*b; self.ebul.clear(); self.shake = 18; self.fx.ring(p.pos, YELLOW, 300); self.fx.text(p.pos, "SOLAR FLARE!", YELLOW); ring_s(p.pos, 11, 940, 3.8*b, 6, YELLOW, True)
        elif u == "omega_collapse": self.ebul.clear(); p.inv = 1.5; p.od = 2.5*b; self.shake = 20; self.fx.ring(p.pos, CYAN, 360); self.fx.text(p.pos, "OMEGA COLLAPSE!", CYAN); [x.hurt(8.5*b) for x in trgs]; ring_s(p.pos, 15, 950, 3.8*b, 6, CYAN, True)
        else: p.od = 2.6*b; self.fx.ring(p.pos, MAGENTA, 110); self.fx.text(p.pos, "OVERDRIVE!", MAGENTA)

    def _hurt_player(self, dmg):
        p = self.p
        if p.inv > 0 or not p.alive: return
        if p.shield_ready:
            p.shield_ready = False; p.shield_cd = max(5.0, 16.0 - self.save["shield_lv"] * 3.0); p.inv = 0.7
            self.fx.ring(p.pos, CYAN, 75, 0.35); self.fx.text(p.pos, "SHIELD BLOCK!", CYAN); sfx.play("ability"); return
        p.hp = max(0, p.hp - dmg); p.inv = 0.85; p.boost = max(0, p.boost - 1); self.shake = 10
        sfx.play("hurt"); self.fx.sparks(p.pos, RED, 14)
        if p.hp <= 0:
            p.alive = False; self.fx.boom(p.pos, p.col, 60, 380); sfx.play("boss")
            if self.mode not in ("1v1", "2v2"): self._end(False)
    def _kill_enemy(self, e):
        sfx.play("boom"); self.combo += 1; self.ctimer = COMBO_TIME
        pts = e.sc * (1 + min(4, self.combo // 5)); self.score += pts
        self.save["q_kills"] += 1; self.save["tot_kills"] += 1
        if self.save["tot_kills"] >= 1: self._unlock_ach("fb", "FIRST BLOOD")
        if self.save["tot_kills"] >= 100: self._unlock_ach("vet", "100 KILLS")
        if self.save["tot_kills"] >= 500: self._unlock_ach("vet500", "500 KILLS")
        if self.save["tot_kills"] >= 1000: self._unlock_ach("vet1000", "1000 KILLS")
        big = e.kind == "tank"
        self.fx.boom(e.pos, e.col, 55 if big else 24, 360 if big else 250); self.fx.text(e.pos, f"+{pts}", e.col)
        self.shake = max(self.shake, 4 + e.r * 0.25)
        if big: self.hitstop = 0.025
        self.drops += [Pickup(e.pos, "coin", 1) for _ in range(e.cn)]
        if random.random() < (0.28 if big else 0.05):
            self.drops.append(Pickup(e.pos, "hp" if random.random() < 0.6 else "wpn"))

    def _kill_boss(self, b):
        sfx.play("boss"); self.score += 5000 * b.lvl; self.shake = 24; self.hitstop = 0.06
        self.fx.boom(b.pos, RED, 95, 460); self.fx.text(b.pos, "BOSS DEFEATED!", YELLOW)
        self.drops += [Pickup(b.pos + V2(random.uniform(-45, 45), random.uniform(-35, 35)), "coin", 2) for _ in range(18)]
        self.boss = None; sfx.set_music(None); self.save["q_boss"] += 1; self.save["tot_boss"] += 1
        self._unlock_ach("bs", "BOSS SLAYER")
        if self.save["tot_boss"] >= 5: self._unlock_ach("bs5", "5 BOSSES")
        if getattr(b, "is_egor", False): self._unlock_ach("egor", "EGOR")
        write_save(self.save)

    def _end(self, vic):
        self.state, self.otime = (State.WIN if vic else State.OVER), 0.0
        if self.mode == "2v2":
            self.save["team_games"] = self.save.get("team_games", 0) + 1
            if self.save["team_games"] >= 100: self._unlock_ach("bf_max", "BEST FRIEND MAX")
        if self.mode in ("1v1", "2v2"):
            sid = self.save["selected_ship"]; cur_tr = self.save["trophies"][sid]
            self.tr_delta = arena.trophy_delta(cur_tr, vic)
            self.save["trophies"][sid] = max(0, cur_tr + self.tr_delta)
            if vic: self.save["coins"] += 35; self.rcoins += 35; self.save["q_coins"] += 35
        else:
            self.tr_delta = 0
        if self.score > self.save["high_score"]: self.save["high_score"] = self.score
        if vic and self.mode == "campaign":
            self.save["max_level"] = min(100, max(self.save["max_level"], self.clvl + 1))
            if self.clvl >= 100: self._unlock_ach("camp100", "STAGE 100")
        sfx.set_music("menu"); write_save(self.save)

    def click(self, pos):
        for act, r in list(self.rects.items()):
            if r.collidepoint(pos):
                if act == "ach_open": self.ach_open = True; return
                if act == "ach_close": self.ach_open = False; return
                if act == "leave": self.prev_state, self.state = self.state, State.EXIT_CONFIRM; continue
                if act == "menu": self.state = State.MENU; sfx.set_music("menu")
                elif act == "leave": self.prev_state, self.state = self.state, State.EXIT_CONFIRM
                elif act == "ach_open": self.ach_open = True; return
                elif act == "ach_close": self.ach_open = False; return
                elif act == "exit_yes": write_save(self.save); pygame.quit(); raise SystemExit
                elif act == "exit_no": self.state = self.prev_state
                elif act == "brawlers": self.state = State.BRAWLERS
                elif act == "modes": self.state = State.MODES
                elif act == "settings": self.state = State.SETTINGS
                elif act == "edit_nick": self.nick_buf = self.save.get("player_name", ""); self.state = State.NAME_INPUT
                elif act == "unlock_creator":
                    IS_CREATOR = True; self.save.update(_CREATOR_DATA)
                    if "overlord" not in self.save["unlocked_ships"]: self.save["unlocked_ships"].append("overlord")
                    write_save(self.save); self.state = State.MENU; sfx.play("unlock")
                elif act == "save_nick" and self.nick_buf.strip():
                    if self.nick_buf.strip() == "3011":
                        IS_CREATOR = True
                        seed = os.path.join(os.path.dirname(os.path.abspath(__file__)), "creator_seed.json")
                        if os.path.exists(seed): self.save.update(json.load(open(seed, encoding="utf-8")))
                        if "overlord" not in self.save["unlocked_ships"]: self.save["unlocked_ships"].append("overlord")
                    else:
                        self.save["player_name"] = self.nick_buf.strip()[:14]
                    write_save(self.save); self.state = State.MENU; sfx.play("unlock")
                elif act == "kb_del": self.nick_buf = self.nick_buf[:-1]
                elif act.startswith("kb_") and len(self.nick_buf) < 14: self.nick_buf += act[3:]
                elif act == "quests": self._check_daily(); self.state = State.QUESTS
                elif act == "road": self.state = State.ROAD
                elif act == "resume": self.state = State.PLAYING
                elif act == "retry": self.start(self.mode, self.clvl)
                elif act == "next": self.start("campaign", min(100, self.clvl + 1))
                elif act == "play_sel": self.start(self.sel_mode, min(self.save["max_level"], 100))
                elif act.startswith("pickmode_"): self.sel_mode = act.split("_")[-1]; self.state = State.MENU
                elif act.startswith("inspect_"): self.inspect_sid = act.split("_")[-1]; self.state = State.BRAWLER_INFO
                elif act == "open_box" and self.save["coins"] >= 200:
                    self.save["coins"] -= 200; sfx.play("boss")
                    av_s = [k for k, v in SHIPS.items() if v["src"] == "box" and k not in self.save["unlocked_ships"]]
                    av_k = [k for k in SKINS if k not in self.save["unlocked_skins"]]
                    r_roll = random.random()
                    if av_s and r_roll < 0.22:
                        drop = random.choices(av_s, weights=[brawlers.BOX_WEIGHTS[SHIPS[k]["rarity"]] for k in av_s], k=1)[0]; self.save["unlocked_ships"].append(drop); self.box_res = ("ship", drop, 0)
                        if len(self.save["unlocked_ships"]) >= 5: self._unlock_ach("col5", "5 BRAWLERS")
                        if len(self.save["unlocked_ships"]) >= 15: self._unlock_ach("col15", "15 BRAWLERS")
                    elif av_k and r_roll < 0.50:
                        drop = random.choice(av_k); self.save["unlocked_skins"].append(drop); self.box_res = ("skin", drop, 0)
                    else:
                        cr = random.choice([65, 80, 95]); self.save["coins"] += cr; self.box_res = ("coins", "cyan", cr)
                    self.box_anim = 1.35; write_save(self.save); self.state = State.BOX_OPEN
                elif act == "equip_insp":
                    sc = SHIPS[self.inspect_sid]
                    if self.inspect_sid in self.save["unlocked_ships"]: self.save["selected_ship"] = self.inspect_sid; write_save(self.save)
                    elif sc["src"] == "shop" and self.save["coins"] >= sc["cost"]:
                        self.save["coins"] -= sc["cost"]; self.save["unlocked_ships"].append(self.inspect_sid); self.save["selected_ship"] = self.inspect_sid; sfx.play("powerup"); write_save(self.save)
                elif act == "pwr_up":
                    sid = self.inspect_sid; cur = self.save["power_lv"].get(sid, 1); cst = cur * 90
                    if sid in self.save["unlocked_ships"] and cur < 11 and self.save["coins"] >= cst:
                        self.save["coins"] -= cst; self.save["power_lv"][sid] = cur + 1; sfx.play("powerup"); write_save(self.save)
                elif act.startswith("skin_"):
                    val = act.split("_")[-1]
                    if val in self.save["unlocked_skins"]: self.save["selected_skin"] = val
                    elif self.save["coins"] >= SKINS[val]["cost"]:
                        self.save["coins"] -= SKINS[val]["cost"]; self.save["unlocked_skins"].append(val); self.save["selected_skin"] = val; sfx.play("powerup")
                    write_save(self.save)
                elif act == "buy_drone" and not self.save["drone"] and self.save["coins"] >= 450:
                    self.save["coins"] -= 450; self.save["drone"] = True; sfx.play("powerup"); write_save(self.save)
                elif act == "buy_shield" and self.save["shield_lv"] < 3:
                    cst = (self.save["shield_lv"] + 1) * 250
                    if self.save["coins"] >= cst: self.save["coins"] -= cst; self.save["shield_lv"] += 1; sfx.play("powerup"); write_save(self.save)
                elif act.startswith("claim_"):
                    qid = act.split("_")[-1]; rewards = {"k": 150, "c": 200, "b": 350}
                    if qid not in self.save["q_claimed"]: self.save["q_claimed"].append(qid); self.save["coins"] += rewards[qid]; sfx.play("coin"); write_save(self.save)
                elif act.startswith("road_"):
                    idx = int(act.split("_")[-1]); req, rew = arena.ROAD_STEPS[idx]
                    if arena.total_trophies(self.save) >= req and idx not in self.save["road_claimed"]:
                        self.save["road_claimed"].append(idx); self.save["coins"] += rew; sfx.play("coin")
                        road_b = {50: "scout", 150: "titan", 300: "spectre", 500: "phantom", 800: "nova"}
                        if req in road_b and road_b[req] not in self.save["unlocked_ships"]: self.save["unlocked_ships"].append(road_b[req])
                        write_save(self.save)
                elif act == "mute": sfx.toggle()
                elif act in ("sfx_dn", "sfx_up"):
                    self.save["sfx_vol"] = round(max(0.0, min(1.0, self.save["sfx_vol"] + (-0.1 if act == "sfx_dn" else 0.1))), 1)
                    sfx.SFX_VOL = self.save["sfx_vol"]; sfx.apply_vol(); sfx.play("coin"); write_save(self.save)
                elif act in ("mus_dn", "mus_up"):
                    self.save["mus_vol"] = round(max(0.0, min(1.0, self.save["mus_vol"] + (-0.1 if act == "mus_dn" else 0.1))), 1)
                    sfx.MUS_VOL = self.save["mus_vol"]; sfx.apply_vol(); write_save(self.save)
                return
    def update(self, dt):
        self.t += dt; self.otime += dt; self.shake = max(0.0, self.shake - 28*dt)
        if self.state == State.BOX_OPEN and self.box_anim > 0:
            prev = int(self.box_anim * 12); self.box_anim = max(0.0, self.box_anim - dt)
            if int(self.box_anim * 12) != prev: sfx.play("coin")
            if self.box_anim == 0.0 and self.box_res: sfx.play("boss"); self.shake = 16; rk, rid, _ = self.box_res; rcol = SHIPS[rid]["col"] if rk=="ship" else (SKINS[rid]["col"] if rk=="skin" else YELLOW); self.fx.ring(V2(W/2, 310), rcol, 240, 0.5)
        for s in self.stars:
            s[1] += s[2] * dt * (1.7 if self.state == State.PLAYING else 0.45)
            if s[1] > H: s[:] = [random.uniform(0, W), -4, s[2], s[3]]
        self.fx.update(dt)
        if self.state == State.MATCHMAKING and self.match:
            self.match.update_search(dt, self.save, SKINS, SHIPS)
            if self.match.ready:
                if self.mode == "2v2": self.p.pos = V2(W * 0.32, H - 120)
                self.state = State.PLAYING; sfx.set_music("boss")
            return
        if self.state != State.PLAYING: return
        if self.hitstop > 0: self.hitstop -= dt; return
        if self.ctimer > 0:
            self.ctimer -= dt
            if self.ctimer <= 0: self.combo = 0
        p, k, mbtn = self.p, pygame.key.get_pressed(), pygame.mouse.get_pressed()
        if p.alive:
            mv = V2((k[pygame.K_d] or k[pygame.K_RIGHT]) - (k[pygame.K_a] or k[pygame.K_LEFT]), (k[pygame.K_s] or k[pygame.K_DOWN]) - (k[pygame.K_w] or k[pygame.K_UP])) + self.joy_vec
            self.pbul += p.update(dt, mv, k[pygame.K_SPACE] or mbtn[0])
            if self.save["shield_lv"] > 0 and not p.shield_ready:
                p.shield_cd -= dt
                if p.shield_cd <= 0: p.shield_ready = True; self.fx.text(p.pos, "SHIELD RECHARGED!", CYAN)
            if self.save["drone"]:
                p.drone_cd -= dt; dpos = p.pos + V2(math.cos(self.t * 4) * 34, math.sin(self.t * 4) * 22)
                trgs = [e for e in self.enemies] + ([self.boss] if self.boss and self.boss.alive else []) + ([b for b in self.match.bots if b.alive and b.team == 1] if self.match else [])
                if p.drone_cd <= 0 and trgs:
                    p.drone_cd = 0.55; trg = min(trgs, key=lambda e: (e.pos - dpos).length()).pos
                    dv = (trg - dpos).normalize() if (trg - dpos).length_squared() > 1 else V2(0, -1)
                    self.pbul.append(Bullet(dpos, dv * 780, 1, True, 3, GREEN))
            self.fx.trail(p.pos + V2(random.uniform(-4, 4), 16), p.col)
        if self.mode in ("1v1", "2v2") and self.match:
            bp, be = self.match.step_bots(dt, p, self.ebul, self.pbul, Bullet, self.fx, sfx)
            self.pbul += bp; self.ebul += be
            for b in self.pbul:
                if not b.alive: continue
                for bot in self.match.bots:
                    if bot.alive and bot.team == 1 and (b.pos - bot.pos).length_squared() < (b.r + bot.r)**2:
                        if not b.pierce: b.alive = False
                        bot.hurt(b.dmg); self.fx.sparks(b.pos, SKINS[bot.kid]["col"])
                        if not bot.alive: self.fx.boom(bot.pos, SKINS[bot.kid]["col"], 45, 320); sfx.play("boom"); self.score += 500
            for b in self.ebul:
                if not b.alive: continue
                for bot in self.match.bots:
                    if bot.alive and bot.team == 0 and (b.pos - bot.pos).length_squared() < (b.r + bot.r)**2:
                        b.alive = False; bot.hurt(b.dmg); self.fx.sparks(b.pos, SKINS[bot.kid]["col"])
                        if not bot.alive: self.fx.boom(bot.pos, SKINS[bot.kid]["col"], 45, 320); sfx.play("boom")
            if p.alive and not any(bot.alive and bot.team == 1 for bot in self.match.bots): self._end(True); return
            if not p.alive and not any(bot.alive and bot.team == 0 for bot in self.match.bots): self._end(False); return
        else:
            sp, clr, nb = self.waves.update(dt, len(self.enemies), self.boss is not None)
            if clr: self.fx.text(V2(W/2, H*0.36), f"WAVE {self.waves.wave} CLEARED!", CYAN)
            if nb: self.boss = nb; self.shake = 14; sfx.set_music("boss")
            for kind, x, y, hps in sp: self.enemies.append(Enemy(kind, x, y, hps))
            if self.waves.done and p.alive: self._end(True); return
        self.max_anim = max(0.0, getattr(self, 'max_anim', 0.0) - dt); self.max_pick = max(0.0, getattr(self, 'max_pick', 0.0) - dt)
        for ob in getattr(self, 'obs', []):
            rc = ob['r']
            if p.alive and rc.inflate(p.r*2, p.r*2).collidepoint(p.pos.x, p.pos.y): p.pos.y = rc.bottom + p.r if p.pos.y > rc.centery else rc.top - p.r
        me = self.match.players[0] if (getattr(self, 'match', None) and getattr(self.match, 'players', None)) else (self.players[0] if getattr(self, 'players', None) else p)
        if getattr(self, 'max_egg', None) and me.alive and (me.pos - self.max_egg).length() < me.r + 32:
            self.fx.sparks(self.max_egg, YELLOW, 14); self.max_egg = None; self.max_pick = 2.6; self.save['coins'] += 250; self.rcoins += 250; self.save['q_coins'] += 250; self._unlock_ach('max_egg', 'PICK UP MAX HEX +250CR'); write_save(self.save); sfx.play('unlock')
        if getattr(self,'mod',None) and p.alive:
            self.mod_t += dt; self.mod_banner = max(0.0, getattr(self,'mod_banner',0.0) - dt)
            if self.mod == 'ENERGY DRINK': p.boost = max(p.boost, 2); p.acd = max(0.0, p.acd - dt*0.6)
            elif self.mod == 'FAST BRAWLERS': p.spd_m = max(getattr(p,'spd_m',1.0), 1.45); p.acd = max(0.0, p.acd - dt*0.4)
            elif self.mod == 'GRAVEYARD SHIFT': p.hp = max(1.0, p.hp - p.max_hp * 0.025 * dt)
            elif self.mod == 'HEALING MUSHROOMS' and self.mod_t >= 5.5: self.mod_t = 0.0; self.drops.append(Drop(V2(random.randint(90,W-90),random.randint(140,H-120)),'hp',0))
            elif self.mod == 'METEOR SHOWER' and self.mod_t >= 3.2:
                self.mod_t = 0.0; mx, my = random.randint(80,W-80), random.randint(110,H-110); mp = V2(mx,my); self.fx.ring(mp,ORANGE,125,0.5); self.fx.sparks(mp,RED,22); self.shake = max(self.shake,8)
                for _e in self.enemies:
                    if (_e.pos - mp).length() < 125: _e.hurt(8)
                if self.boss and self.boss.alive and (self.boss.pos - mp).length() < 145: self.boss.hurt(16)
        for b in self.pbul:
            b.update(dt)
            for ob in getattr(self, 'obs', []):
                if ob['r'].collidepoint(b.pos.x, b.pos.y):
                    b.alive = False; ob['hp'] -= 1 if ob['hp'] > 0 else 0; self.fx.sparks(b.pos, YELLOW if ob['hp']==0 else ob['col'], 10 if ob['hp']==0 else 4); break
        self.obs = [ob for ob in getattr(self, 'obs', []) if ob['hp'] != 0]
        for b in self.ebul:
            b.update(dt)
            for ob in getattr(self, 'obs', []):
                if ob['r'].collidepoint(b.pos.x, b.pos.y):
                    b.alive = False; ob['hp'] -= 1 if ob['hp'] > 0 else 0; self.fx.sparks(b.pos, YELLOW if ob['hp']==0 else ob['col'], 10 if ob['hp']==0 else 4); break
        self.obs = [ob for ob in getattr(self, 'obs', []) if ob['hp'] != 0]
        for e in self.enemies:
            self.ebul += e.update(dt, p.pos)
            if p.alive and (e.pos - p.pos).length_squared() < (e.r + p.r - 3)**2: e.hurt(999); self._hurt_player(22)
        if self.boss and self.boss.alive:
            self.ebul += self.boss.update(dt, p.pos)
            if p.alive and (self.boss.pos - p.pos).length_squared() < (self.boss.r + p.r)**2: self._hurt_player(26)
        for b in self.pbul:
            if not b.alive: continue
            for e in self.enemies:
                if e.alive and (b.pos - e.pos).length_squared() < (b.r + e.r)**2:
                    if not b.pierce: b.alive = False
                    e.hurt(b.dmg); p.hp = min(p.max_hp, p.hp + b.dmg * 1.4) if getattr(self,'mod',None)=='GRAVEYARD SHIFT' else p.hp; self.fx.sparks(b.pos, e.col)
                    if not e.alive: self._kill_enemy(e); break
            if b.alive and self.boss and self.boss.alive and (b.pos - self.boss.pos).length_squared() < (b.r + self.boss.r)**2:
                if not b.pierce: b.alive = False
                self.boss.hurt(b.dmg); self.fx.sparks(b.pos, ORANGE)
                if not self.boss.alive: self._kill_boss(self.boss)
        for b in self.ebul:
            if b.alive and p.alive and (b.pos - p.pos).length_squared() < (b.r + p.r - 2)**2: b.alive = False; self._hurt_player(b.dmg)
        for d in self.drops:
            d.update(dt, p.pos)
            if d.alive and p.alive and (d.pos - p.pos).length_squared() < (p.r + 22)**2:
                d.alive = False
                if d.kind == "coin":
                    self.save["coins"] += d.val; self.rcoins += d.val; self.save["q_coins"] += d.val
                    self.fx.text(d.pos, f"+{d.val} CR", YELLOW); sfx.play("coin")
                    if self.save["coins"] >= 1000: self._unlock_ach("rich", "1000 CREDITS")
                elif d.kind == "hp": p.hp = min(p.max_hp, p.hp + 30); self.fx.text(d.pos, "+30 HP", GREEN); sfx.play("powerup")
                else: p.boost = min(2, p.boost + 1); self.fx.text(d.pos, "WEAPON BOOST!", YELLOW); sfx.play("powerup")
        self.enemies = [e for e in self.enemies if e.alive]; self.pbul = [b for b in self.pbul if b.alive]
        self.ebul = [b for b in self.ebul if b.alive]; self.drops = [d for d in self.drops if d.alive]
class UI:
    def __init__(self):
        self.L = pygame.Surface((W, H), pygame.SRCALPHA)
        self.dim = pygame.Surface((W, H), pygame.SRCALPHA); self.dim.fill((4, 6, 16, 185))
        self.f1 = pygame.font.SysFont("consolas", 16, bold=True)
        self.f2 = pygame.font.SysFont("consolas", 21, bold=True)
        self.f3 = pygame.font.SysFont("consolas", 28, bold=True)
        self.f4 = pygame.font.SysFont("consolas", 42, bold=True)
        self.grid = pygame.Surface((W, H), pygame.SRCALPHA)
        for x in range(0, W, 60): pygame.draw.line(self.grid, (16, 30, 58, 95), (x, 0), (x, H))
        for y in range(0, H, 60): pygame.draw.line(self.grid, (16, 30, 58, 95), (0, y), (W, y))
    def txt(self, surf, s, f, c, **kw):
        im = f.render(str(s), True, c); surf.blit(im, im.get_rect(**kw))
    def poly(self, c, pts, w=2, fill_a=0.14):
        pygame.draw.polygon(self.L, (*c, int(255 * fill_a)), pts)
        pygame.draw.polygon(self.L, (*c, 255), pts, w)
    def btn(self, r, title, c, hov, sub=""):
        pygame.draw.rect(self.L, (*c, 60 if hov else 28), r, border_radius=10)
        pygame.draw.rect(self.L, WHITE if hov else c, r, 3 if hov else 2, border_radius=10)
        self.txt(self.L, title, self.f2, WHITE if hov else c, center=(r.centerx, r.centery - (8 if sub else 0)))
        if sub: self.txt(self.L, sub, self.f1, GREY, center=(r.centerx, r.centery + 13))
    def ship(self, sid, c, x, y, sc=1.0):
        if sid == "overlord":
            self.poly((255, 215, 40), ngon(x, y, 25*sc, 6, math.pi/6), 2, 0.15)
            self.poly((0, 255, 240), ngon(x, y, 18*sc, 3, -math.pi/2), 2, 0.25)
            pygame.draw.circle(self.L, WHITE, (int(x), int(y)), max(3, int(5*sc))); return
        sides = SHIPS.get(sid, {}).get("sides", 3)
        if sid in ("viper", "titan", "spectre"):
            pts = [(x, y-22*sc),(x+16*sc,y+14*sc),(x+7*sc,y+9*sc),(x,y+13*sc),(x-7*sc,y+9*sc),(x-16*sc,y+14*sc)] if sid=="viper" else ([(x, y-20*sc),(x+12*sc,y-10*sc),(x+24*sc,y+12*sc),(x+10*sc,y+16*sc),(x-10*sc,y+16*sc),(x-24*sc,y+12*sc),(x-12*sc,y-10*sc)] if sid=="titan" else [(x, y-26*sc),(x+14*sc,y+16*sc),(x,y+6*sc),(x-14*sc,y+16*sc)])
        else: pts = ngon(x, y, 20*sc, sides, -math.pi/2)
        self.poly(c, pts, 2, 0.18); pygame.draw.circle(self.L, WHITE, (int(x), int(y - 3*sc)), max(2, int(3*sc)))
    def draw(self, g):
        g.rects.clear(); L = self.L; L.fill(BG); L.blit(self.grid, (0, 0)); g.scr.fill(BG)
        if IS_CREATOR and 'overlord' not in g.save['unlocked_ships']: g.save['unlocked_ships'].append('overlord'); write_save(g.save)
        if not hasattr(g, '_it0'): g._it0 = pygame.time.get_ticks()
        _iel = (pygame.time.get_ticks() - g._it0) / 1000.0
        if _iel < 3.5 and not getattr(g, '_iskip', False):
            if _iel > 0.4 and (any(pygame.mouse.get_pressed()) or pygame.key.get_pressed()[pygame.K_SPACE] or pygame.key.get_pressed()[pygame.K_RETURN]): g._iskip = True
            g.rects.clear(); L.fill((6, 10, 20))
            self.poly(CYAN, ngon(W//2, H//2 - 35, 115 + math.sin(_iel*4)*6, 6, _iel*0.9), 3, 0.16)
            self.poly(MAGENTA, ngon(W//2, H//2 - 35, 82 - math.sin(_iel*4)*5, 6, -_iel*1.3), 2, 0.16)
            if not hasattr(self, '_fi'): self._fi = pygame.font.SysFont('consolas', 68, bold=True)
            t1 = self._fi.render('NEON VOID', True, CYAN); L.blit(t1, t1.get_rect(center=(W//2, H//2 - 42)))
            self.txt(L, 'MADE BY Fl1kxz', self.f3, YELLOW, center=(W//2, H//2 + 24))
            pw = int(280 * min(1.0, _iel / 3.3))
            pygame.draw.rect(L, (20, 32, 54), (W//2 - 140, H//2 + 72, 280, 8), border_radius=4)
            pygame.draw.rect(L, CYAN, (W//2 - 140, H//2 + 72, pw, 8), border_radius=4)
            ds = pygame.display.get_surface()
            if ds: ds.blit(pygame.transform.smoothscale(L, ds.get_size()), (0, 0)); pygame.display.flip()
            return
            g.rects.clear(); L.fill((6, 10, 20))
            return
        for sx, sy, sspd, sbri in g.stars:
            pygame.draw.circle(g.scr, sbri if isinstance(sbri, tuple) else (sbri, sbri, min(255, sbri + 25)), (int(sx), int(sy)), 2)
        for pos, r, mr, c, lf, ml in g.fx.rings:
            pygame.draw.circle(L, (*c, int(210 * lf / ml)), (int(pos.x), int(pos.y)), max(2, int(r)), 2)
        for pos, vel, c, lf, ml, sz in g.fx.parts:
            pygame.draw.circle(L, (*c, int(255 * lf / ml)), (int(pos.x), int(pos.y)), sz)
        for d in g.drops:
            dc = YELLOW if d.kind=="coin" else (GREEN if d.kind=="hp" else CYAN)
            self.poly(dc, ngon(d.pos.x, d.pos.y, 9, 4, d.t*4), 2, 0.25)
        for e in g.enemies:
            ec = WHITE if e.flash > 0 else e.col
            n = 3 if e.kind=="chaser" else (4 if e.kind=="weaver" else (5 if e.kind=="shooter" else 6))
            self.poly(ec, ngon(e.pos.x, e.pos.y, e.r, n, math.pi/2), 2, 0.16)
        if g.mode in ("1v1", "2v2") and g.match and g.state in (State.PLAYING, State.PAUSED):
            for bot in g.match.bots:
                if not bot.alive: continue
                bc = WHITE if bot.flash > 0 else SKINS[bot.kid]["col"]
                self.ship(bot.sid, bc, bot.pos.x, bot.pos.y)
                self.txt(L, bot.name, self.f1, CYAN if bot.team==0 else RED, center=(bot.pos.x, bot.pos.y - 34))
                pygame.draw.rect(L, (40, 20, 30), (bot.pos.x - 22, bot.pos.y - 24, 44, 4))
                pygame.draw.rect(L, GREEN if bot.team==0 else RED, (bot.pos.x - 22, bot.pos.y - 24, int(44 * bot.hp / bot.max_hp), 4))
        if g.state in (State.PLAYING, State.PAUSED):
            for ob in getattr(g, 'obs', []):
                rc = ob['r']; rt = 1.0 if ob['hp'] < 0 else max(0.0, ob['hp'] / ob['max'])
                pygame.draw.rect(L, ob['bg'], rc, border_radius=6); pygame.draw.rect(L, ob['col'], rc, 3 if ob['hp'] < 0 else 2, border_radius=6); pygame.draw.rect(L, ob['col'], (rc.x + 5, rc.centery - 1, int((rc.w - 10) * rt), 3))
            if getattr(g, 'max_egg', None):
                pr = 15 + math.sin(g.t * 8) * 3; self.poly(YELLOW, ngon(g.max_egg.x, g.max_egg.y, pr, 6, g.t*3), 2, 0.35); self.txt(L, 'MAX', self.f1, YELLOW, center=(g.max_egg.x, g.max_egg.y - 24))
                if getattr(g, 'max_anim', 0) > 0:
                    wv = (3.2 - g.max_anim) * 65; self.poly(YELLOW, ngon(g.max_egg.x, g.max_egg.y, max(16, wv % 75), 6, -g.t*2), 1, 0.05)
            if getattr(g, 'max_pick', 0) > 0: self.txt(L, '+250 CR', self.f3, YELLOW, center=(W//2, 130 - (2.6 - g.max_pick)*14))
        if g.boss and g.boss.alive:
            bc = WHITE if g.boss.flash > 0 else g.boss.col; self.poly(bc, ngon(g.boss.pos.x, g.boss.pos.y, g.boss.r, 10 if g.boss.is_egor else 8, g.t*0.5), 3, 0.18)
            pygame.draw.rect(L, (45, 16, 26), (W//2 - 220, 26, 440, 12), border_radius=4); pygame.draw.rect(L, g.boss.col, (W//2 - 220, 26, int(440 * g.boss.hp / g.boss.max_hp), 12), border_radius=4); self.txt(L, g.boss.name, self.f1, g.boss.col, center=(W//2, 13))
        for b in g.pbul + g.ebul: pygame.draw.circle(L, b.col, (int(b.pos.x), int(b.pos.y)), b.r)
        if g.p.alive and g.state in (State.PLAYING, State.PAUSED) and (g.p.inv <= 0 or int(g.t * 20) % 2 == 0):
            self.ship(g.p.sid, g.p.col, g.p.pos.x, g.p.pos.y)
            if g.save["drone"]:
                dx, dy = int(g.p.pos.x + math.cos(g.t*4)*34), int(g.p.pos.y + math.sin(g.t*4)*22)
                pygame.draw.circle(L, GREEN, (dx, dy), 6); pygame.draw.circle(L, WHITE, (dx, dy), 2)
            if g.p.shield_ready: pygame.draw.circle(L, CYAN, (int(g.p.pos.x), int(g.p.pos.y)), g.p.r + 12, 2)
        for pos, msg, c, lf, ml in g.fx.texts: self.txt(L, msg, self.f1, (*c, int(255 * lf / ml)), center=(pos.x, pos.y))
        if g.state == State.PLAYING:
            self.txt(L, f"SCORE {g.score:07d}", self.f2, WHITE, topleft=(20, 14))
            if g.mode == "campaign": self.txt(L, f"STAGE {g.clvl} - WAVE {min(g.waves.wave, g.waves.max_waves)}/{g.waves.max_waves}", self.f2, CYAN, topright=(W - 20, 14))
            elif g.mode == "endless": self.txt(L, f"WAVE {g.waves.wave}", self.f2, CYAN, topright=(W - 20, 14))
            self.txt(L, f"COINS +{g.rcoins} CR", self.f1, YELLOW, topleft=(20, 42))
            pygame.draw.rect(L, (22, 32, 55), (20, H - 30, 190, 14), border_radius=4)
            pygame.draw.rect(L, GREEN if g.p.hp > g.p.max_hp*0.3 else RED, (20, H - 30, int(190 * g.p.hp / g.p.max_hp), 14), border_radius=4)
            ar = 1.0 - (g.p.acd / g.p.acd_max)
            pygame.draw.rect(L, (22, 32, 55), (W - 210, H - 30, 190, 14), border_radius=4)
            pygame.draw.rect(L, CYAN if ar >= 1.0 else MAGENTA, (W - 210, H - 30, int(190 * ar), 14), border_radius=4)
            self.txt(L, "TAP ULT: READY" if ar >= 1.0 else "ABILITY CHARGING", self.f1, CYAN if ar >= 1.0 else GREY, bottomright=(W - 20, H - 34))
            jb = g.joy_base; pygame.draw.circle(L, (35, 65, 95), (int(jb.x), int(jb.y)), 66, 3); jk = jb + g.joy_vec * 44; pygame.draw.circle(L, CYAN, (int(jk.x), int(jk.y)), 26); pygame.draw.circle(L, WHITE, (int(jk.x), int(jk.y)), 26, 2)
            ub = (W - 125, H - 145); ucol = CYAN if ar >= 1.0 else (75, 85, 110); pygame.draw.circle(L, (18, 28, 48), ub, 54); pygame.draw.circle(L, ucol, ub, 54, 4); self.txt(L, "ULT", self.f2, ucol, center=ub)
            rp = pygame.Rect(W - 64, 14, 48, 48); pygame.draw.rect(L, (22, 32, 55), rp, border_radius=10); pygame.draw.rect(L, CYAN, rp, 2, border_radius=10); self.txt(L, "II", self.f2, CYAN, center=rp.center)
        elif g.state == State.MENU:
            L.blit(self.dim, (0, 0)); sid, kid = g.save["selected_ship"], g.save["selected_skin"]
            tot_tr = arena.total_trophies(g.save); cur_tr = g.save["trophies"].get(sid, 0); rk = arena.ship_rank(cur_tr); plv = g.save["power_lv"].get(sid, 1)
            self.txt(L, "NEON VOID", self.f4, CYAN, center=(W//2, 52)); self.txt(L, "by Fl1kxz", self.f1, MAGENTA, center=(W//2, 82)); self.txt(L, f"COINS: {g.save['coins']} CR   |   TROPHIES: {tot_tr}", self.f2, YELLOW, center=(W//2, 102))
            rq = pygame.Rect(28, 28, 175, 44); self.btn(rq, "QUESTS", GREEN, rq.collidepoint(g.mpos)); g.rects["quests"] = rq
            rr = pygame.Rect(28, 82, 175, 44); self.btn(rr, "TROPHY ROAD", YELLOW, rr.collidepoint(g.mpos)); g.rects["road"] = rr
            rbw = pygame.Rect(28, 235, 190, 66); self.btn(rbw, f"BRAWLERS ({len(g.save['unlocked_ships'])}/26)", MAGENTA, rbw.collidepoint(g.mpos), "SKINS & UPGRADES"); g.rects["brawlers"] = rbw
            rbx = pygame.Rect(28, 315, 190, 66); self.btn(rbx, "NEON BOX (200 CR)", CYAN if g.save["coins"]>=200 else GREY, rbx.collidepoint(g.mpos), "UNLOCK BRAWLERS"); g.rects["open_box"] = rbx
            rnk = pygame.Rect(W - 342, 26, 255, 48); disp_nick = (("[CREATOR] " if IS_CREATOR else "") + (g.save.get("player_name") or "SET NICK")); self.btn(rnk, disp_nick, YELLOW, rnk.collidepoint(g.mpos), "CHANGE NICK")
            rlv = pygame.Rect(28, H - 72, 150, 46); self.btn(rlv, "LEAVE", RED, rlv.collidepoint(g.mpos)); g.rects["leave"] = rlv; rach = pygame.Rect(W - 238, H - 72, 210, 46); self.btn(rach, "ACHIEVEMENTS", YELLOW, rach.collidepoint(g.mpos)); g.rects["ach_open"] = rach; g.rects["edit_nick"] = rnk
            rg = pygame.Rect(W - 76, 26, 48, 48); self.btn(rg, "", CYAN, rg.collidepoint(g.mpos)); g.rects["settings"] = rg
            cx, cy = rg.center
            for a in range(0, 360, 45): rad = math.radians(a); pygame.draw.line(L, CYAN, (cx+math.cos(rad)*9, cy+math.sin(rad)*9), (cx+math.cos(rad)*15, cy+math.sin(rad)*15), 3)
            pygame.draw.circle(L, CYAN, (cx, cy), 10, 3); pygame.draw.circle(L, BG, (cx, cy), 5)
            stand = pygame.Rect(W//2 - 140, 165, 280, 310); pygame.draw.rect(L, fade(SHIPS[sid]["col"], 0.12), stand, border_radius=16); pygame.draw.rect(L, SHIPS[sid]["col"], stand, 2, border_radius=16)
            g.rects["inspect_" + sid] = stand; self.txt(L, f"RANK {rk}  |  {cur_tr} TROPHIES", self.f2, YELLOW, center=(W//2, 195))
            self.ship(sid, SKINS[kid]["col"], W//2, 315, 2.3); rc=RCOL.get(SHIPS[sid].get("rarity","COMMON"),WHITE); self.txt(L, f"{SHIPS[sid]['name']}  (PWR {plv})", self.f3, WHITE, center=(W//2, 405)); self.txt(L, f"[ {SHIPS[sid].get('rarity','COMMON')} ]", self.f1, rc, center=(W//2, 434)); self.txt(L, SHIPS[sid]["desc"], self.f1, SHIPS[sid]["col"], center=(W//2, 458))
            m_names = {"campaign": "CAMPAIGN", "endless": "ENDLESS", "1v1": "1v1 DUEL", "2v2": "2v2 ARENA"}
            rm = pygame.Rect(W//2 - 260, 540, 290, 68); self.btn(rm, "MODE: " + m_names.get(g.sel_mode, "1v1"), CYAN, rm.collidepoint(g.mpos), "CLICK TO CHANGE"); g.rects["modes"] = rm
            rp = pygame.Rect(W//2 + 50, 540, 210, 68); self.btn(rp, "PLAY!", YELLOW, rp.collidepoint(g.mpos), "START BATTLE"); g.rects["play_sel"] = rp
        elif g.state == State.BOX_OPEN and g.box_res:
            L.blit(self.dim, (0, 0)); rk, rid, rval = g.box_res
            if g.box_anim > 0:
                pool = [k for k, v in SHIPS.items() if v["src"] == "box"]
                cur_sid = pool[int(g.box_anim * 16) % len(pool)]; sc = SHIPS[cur_sid]
                self.txt(L, "DECRYPTING NEON BOX...", self.f4, CYAN, center=(W//2, 115))
                pygame.draw.circle(L, sc["col"], (W//2, 310), int(70 + math.sin(g.t * 35) * 18), 3)
                self.ship(cur_sid, sc["col"], W//2, 310, 2.5 + math.sin(g.t * 30) * 0.25)
            else:
                pulse = 2.8 + math.sin(g.t * 6) * 0.14; self.txt(L, "NEON BOX OPENED!", self.f4, CYAN, center=(W//2, 110))
                if rk == "ship":
                    sc = SHIPS[rid]; self.txt(L, sc["rarity"], self.f3, sc["col"], center=(W//2, 175))
                    pygame.draw.circle(L, fade(sc["col"], 0.25), (W//2, 310), 110); pygame.draw.circle(L, sc["col"], (W//2, 310), 110, 3)
                    self.ship(rid, sc["col"], W//2, 310, pulse); self.txt(L, sc["name"], self.f4, WHITE, center=(W//2, 435)); self.txt(L, "NEW BRAWLER UNLOCKED!", self.f2, GREEN, center=(W//2, 485))
                elif rk == "skin":
                    kc = SKINS[rid]; self.txt(L, "NEON SKIN", self.f3, kc["col"], center=(W//2, 175))
                    pygame.draw.circle(L, fade(kc["col"], 0.25), (W//2, 310), 110); pygame.draw.circle(L, kc["col"], (W//2, 310), 110, 3)
                    self.ship(g.save["selected_ship"], kc["col"], W//2, 310, pulse); self.txt(L, kc["name"], self.f4, WHITE, center=(W//2, 435)); self.txt(L, "NEW SKIN UNLOCKED!", self.f2, MAGENTA, center=(W//2, 485))
                else:
                    pygame.draw.circle(L, fade(YELLOW, 0.25), (W//2, 310), 100); pygame.draw.circle(L, YELLOW, (W//2, 310), 100, 3)
                    self.poly(YELLOW, ngon(W//2, 310, 46, 4, g.t*3), 3, 0.35); self.txt(L, f"+{rval} CREDITS", self.f4, YELLOW, center=(W//2, 435)); self.txt(L, "CREDIT DROP!", self.f2, GREEN, center=(W//2, 485))
                rb = pygame.Rect(W//2 - 110, 540, 220, 56); self.btn(rb, "AWESOME!", GREEN, rb.collidepoint(g.mpos)); g.rects["menu"] = rb
        elif g.state == State.MODES:
            L.blit(self.dim, (0, 0)); self.txt(L, "SELECT GAME MODE", self.f4, CYAN, center=(W//2, 75))
            rb = pygame.Rect(30, 30, 140, 46); self.btn(rb, "< BACK", CYAN, rb.collidepoint(g.mpos)); g.rects["menu"] = rb
            modes_list = [("1v1", "1v1 DUEL", CYAN, "RANKED | +8 TROPHIES"), ("2v2", "2v2 ARENA", ORANGE, "2 ON 2 | +8 TROPHIES"), ("campaign", f"CAMPAIGN (LVL {min(g.save['max_level'], 100)})", GREEN, "100 LEVELS + BOSS EGOR"), ("endless", "ENDLESS MODE", MAGENTA, "INFINITE WAVES")]
            for i, (mid, title, col, desc) in enumerate(modes_list):
                r = pygame.Rect(140 + (i % 2)*350, 180 + (i // 2)*180, 330, 150)
                self.btn(r, title, col, r.collidepoint(g.mpos), desc); g.rects["pickmode_" + mid] = r
        elif g.state == State.BRAWLERS:
            L.blit(self.dim, (0, 0)); self.txt(L, f"BRAWLERS ({len(g.save['unlocked_ships'])}/26)", self.f4, MAGENTA, center=(W//2, 45))
            rb = pygame.Rect(30, 22, 140, 44); self.btn(rb, "< BACK", CYAN, rb.collidepoint(g.mpos)); g.rects["menu"] = rb
            for i, (sid, sc) in enumerate(SHIPS.items()):
                col_i, row_i = i % 6, i // 6; r = pygame.Rect(30 + col_i*152, 92 + row_i*122, 142, 110)
                unl = sid in g.save["unlocked_ships"]; act = sid == g.save["selected_ship"]; rcol = RCOL.get(sc.get("rarity","COMMON"), sc["col"]); bcol = GREEN if act else (rcol if unl else fade(rcol, 0.45))
                pygame.draw.rect(L, fade(bcol, 0.22 if act else 0.1), r, border_radius=8); pygame.draw.rect(L, bcol, r, 3 if act else 2, border_radius=8)
                self.ship(sid, sc["col"] if unl else fade(rcol, 0.5), r.centerx, r.y + 34, 0.8); self.txt(L, sc["name"], self.f1, rcol if unl else fade(rcol, 0.65), center=(r.centerx, r.y + 66))
                tr = g.save["trophies"].get(sid, 0)
                sub = f"RK {arena.ship_rank(tr)} | {tr}" if unl else (f"{sc['cost']} CR" if sc["src"]=="shop" else (f"ROAD {sc['req_tr']}" if sc["src"]=="road" else ("CREATOR" if sc["src"]=="creator" else "NEON BOX")))
                self.txt(L, f"{sc.get('rarity','COMMON')} | {sub}" if unl else sub, self.f1, rcol if unl else ORANGE, center=(r.centerx, r.y + 89)); g.rects["inspect_" + sid] = r
        elif g.state == State.BRAWLER_INFO:
            L.blit(self.dim, (0, 0)); sid = g.inspect_sid; sc = SHIPS[sid]; unl = sid in g.save["unlocked_ships"]
            rb = pygame.Rect(30, 26, 140, 46); self.btn(rb, "< BRAWLERS", CYAN, rb.collidepoint(g.mpos)); g.rects["brawlers"] = rb
            self.txt(L, f"COINS: {g.save['coins']} CR", self.f2, YELLOW, topright=(W - 35, 36))
            tr = g.save["trophies"].get(sid, 0); rk = arena.ship_rank(tr); plv = g.save["power_lv"].get(sid, 1)
            rcol=RCOL.get(sc.get("rarity","COMMON"),sc["col"]); self.txt(L, sc["name"], self.f4, rcol, center=(240, 118)); self.txt(L, f"[ {sc.get('rarity','COMMON')} ]", self.f2, rcol, center=(240, 154)); self.txt(L, f"RANK {rk}   |   {tr} TROPHIES", self.f2, YELLOW, center=(240, 184))
            self.ship(sid, SKINS[g.save["selected_skin"]]["col"] if unl else GREY, 240, 290, 2.2); self.txt(L, sc["desc"], self.f1, WHITE, center=(240, 390))
            act = sid == g.save["selected_ship"]; rsel = pygame.Rect(90, 430, 300, 62)
            lock_txt = f"UNLOCK ({sc['cost']} CR)" if sc["src"]=="shop" else (f"TROPHY ROAD ({sc['req_tr']})" if sc["src"]=="road" else ("DEVELOPER ONLY" if sc.get("src") in ("dev", "creator") else "FROM NEON BOXES"))
            self.btn(rsel, "SELECTED" if act else ("SELECT BRAWLER" if unl else lock_txt), GREEN if act else (CYAN if unl else (YELLOW if sc["src"]=="shop" else GREY)), rsel.collidepoint(g.mpos)); g.rects["equip_insp"] = rsel
            self.txt(L, f"POWER LEVEL: {plv} / 11", self.f3, CYAN, center=(670, 130)); cst = plv * 90; rup = pygame.Rect(480, 165, 380, 68)
            self.btn(rup, "MAX LEVEL" if plv >= 11 else f"UPGRADE POWER ({cst} CR)", GREEN if plv >= 11 else (YELLOW if unl and g.save["coins"] >= cst else GREY), rup.collidepoint(g.mpos), "+HP, +DAMAGE, +SPEED"); g.rects["pwr_up"] = rup
            self.txt(L, "SKINS & COLORS", self.f3, MAGENTA, center=(670, 285))
            for i, (kid, kcfg) in enumerate(SKINS.items()):
                kc, kn, kcst = kcfg["col"], kcfg["name"], kcfg["cost"]; r = pygame.Rect(465 + (i % 3)*145, 325 + (i // 3)*110, 135, 95)
                kunl = kid in g.save["unlocked_skins"]; kact = kid == g.save["selected_skin"]
                pygame.draw.rect(L, fade(kc, 0.25 if kact else 0.08), r, border_radius=10); pygame.draw.rect(L, kc, r, 3 if kact else 2, border_radius=10)
                pygame.draw.circle(L, kc, (r.centerx, r.y + 30), 14); self.txt(L, kn.split().pop(0), self.f1, WHITE, center=(r.centerx, r.y + 56))
                self.txt(L, "ON" if kact else ("EQUIP" if kunl else f"{kcst}"), self.f1, GREEN if kunl else YELLOW, center=(r.centerx, r.y + 76)); g.rects[f"skin_{kid}"] = r
            rd = pygame.Rect(465, 560, 200, 68); d_on = g.save["drone"]; self.btn(rd, "DRONE: ON" if d_on else "DRONE (450 CR)", GREEN if d_on else YELLOW, rd.collidepoint(g.mpos)); g.rects["buy_drone"] = rd
            slv = g.save["shield_lv"]; scst = (slv + 1) * 250; rs = pygame.Rect(680, 560, 200, 68); self.btn(rs, f"SHIELD LV.{slv}" if slv >= 3 else f"SHIELD ({scst} CR)", GREEN if slv >= 3 else YELLOW, rs.collidepoint(g.mpos)); g.rects["buy_shield"] = rs
        elif g.state == State.MATCHMAKING and g.match:
            L.blit(self.dim, (0, 0)); m = g.match
            self.txt(L, f"SEARCHING PLAYERS ({len(m.slots)}/{m.needed})...", self.f4, CYAN, center=(W//2, 95))
            ang = g.t * 3.5; pygame.draw.circle(L, CYAN, (W//2, 185), 34, 2); pygame.draw.line(L, GREEN, (W//2, 185), (W//2 + math.cos(ang)*32, 185 + math.sin(ang)*32), 3)
            for idx, s in enumerate(m.slots):
                y = 250 + idx * 78; col = CYAN if s["team"]==0 else RED; box = pygame.Rect(W//2 - 290, y, 580, 64)
                pygame.draw.rect(L, (15, 22, 45), box, border_radius=10); pygame.draw.rect(L, col, box, 2, border_radius=10)
                self.ship(s["ship"], SKINS[s["skin"]]["col"], W//2 - 245, y + 32, 0.85)
                self.txt(L, f"{s['name']}  [{SHIPS[s['ship']]['name']}]", self.f2, WHITE, midleft=(W//2 - 200, y + 32))
                self.txt(L, f"RANK {arena.ship_rank(s['tr'])} ({s['tr']})", self.f2, YELLOW, midright=(W//2 + 265, y + 32))
            rb = pygame.Rect(30, 30, 140, 46); self.btn(rb, "< CANCEL", RED, rb.collidepoint(g.mpos)); g.rects["menu"] = rb
        elif g.state == State.ROAD:
            L.blit(self.dim, (0, 0)); tot = arena.total_trophies(g.save)
            self.txt(L, f"TROPHY ROAD (TOTAL: {tot})", self.f4, YELLOW, center=(W//2, 65))
            rb = pygame.Rect(30, 30, 140, 46); self.btn(rb, "< BACK", CYAN, rb.collidepoint(g.mpos)); g.rects["menu"] = rb
            r_names = {50: "+ SCOUT", 150: "+ TITAN", 300: "+ SPECTRE", 500: "+ PHANTOM", 800: "+ NOVA"}
            for idx, (req, rew) in enumerate(arena.ROAD_STEPS):
                y = 135 + idx * 82; box = pygame.Rect(110, y, 740, 66)
                pygame.draw.rect(L, (15, 22, 45), box, border_radius=10); pygame.draw.rect(L, YELLOW if tot >= req else GREY, box, 2, border_radius=10)
                self.txt(L, f"{req} TROPHIES  {r_names.get(req, '')}", self.f2, WHITE, midleft=(140, y + 33))
                cl = idx in g.save["road_claimed"]; ok = tot >= req; rc = pygame.Rect(650, y + 11, 180, 44)
                self.btn(rc, "CLAIMED" if cl else (f"CLAIM +{rew}" if ok else f"{rew} CR"), GREY if cl else (GREEN if ok else YELLOW), ok and not cl and rc.collidepoint(g.mpos))
                if ok and not cl: g.rects[f"road_{idx}"] = rc
        elif g.state == State.QUESTS:
            L.blit(self.dim, (0, 0)); self.txt(L, "DAILY QUESTS", self.f4, GREEN, center=(W//2, 65))
            rb = pygame.Rect(30, 30, 140, 46); self.btn(rb, "< BACK", CYAN, rb.collidepoint(g.mpos)); g.rects["menu"] = rb
            q_list = [("k", "DESTROY 30 ENEMIES", g.save["q_kills"], 30, 150), ("c", "COLLECT 40 COINS", g.save["q_coins"], 40, 200), ("b", "DEFEAT 1 BOSS", g.save["q_boss"], 1, 350)]
            for idx, (qid, title, cur, goal, rew) in enumerate(q_list):
                y = 140 + idx * 85; box = pygame.Rect(80, y, 800, 68); pygame.draw.rect(L, (15, 22, 45), box, border_radius=10); pygame.draw.rect(L, CYAN, box, 2, border_radius=10)
                self.txt(L, f"{title} ({min(cur, goal)}/{goal})", self.f2, WHITE, topleft=(105, y + 22)); claimed = qid in g.save["q_claimed"]; done = cur >= goal; rc = pygame.Rect(680, y + 12, 180, 44)
                self.btn(rc, "CLAIMED" if claimed else (f"CLAIM +{rew}" if done else f"{rew} CR"), GREY if claimed else (GREEN if done else YELLOW), done and not claimed and rc.collidepoint(g.mpos))
                if done and not claimed: g.rects["claim_" + qid] = rc
        elif g.state == State.SETTINGS:
            L.blit(self.dim, (0, 0)); self.txt(L, "AUDIO SETTINGS", self.f4, CYAN, center=(W//2, 85))
            rb = pygame.Rect(30, 30, 140, 46); self.btn(rb, "< BACK", CYAN, rb.collidepoint(g.mpos)); g.rects["menu"] = rb
            self.txt(L, f"SFX VOLUME: {int(g.save['sfx_vol']*100)}%", self.f3, WHITE, center=(W//2, 220))
            r1, r2 = pygame.Rect(W//2 - 200, 198, 56, 44), pygame.Rect(W//2 + 144, 198, 56, 44); self.btn(r1, "-", CYAN, r1.collidepoint(g.mpos)); self.btn(r2, "+", CYAN, r2.collidepoint(g.mpos)); g.rects["sfx_dn"], g.rects["sfx_up"] = r1, r2
            self.txt(L, f"MUSIC VOLUME: {int(g.save['mus_vol']*100)}%", self.f3, WHITE, center=(W//2, 310))
            r3, r4 = pygame.Rect(W//2 - 200, 288, 56, 44), pygame.Rect(W//2 + 144, 288, 56, 44); self.btn(r3, "-", MAGENTA, r3.collidepoint(g.mpos)); self.btn(r4, "+", MAGENTA, r4.collidepoint(g.mpos)); g.rects["mus_dn"], g.rects["mus_up"] = r3, r4
            rm = pygame.Rect(W//2 - 140, 410, 280, 56); self.btn(rm, "AUDIO: MUTED" if sfx.MUTED else "AUDIO: ACTIVE", RED if sfx.MUTED else GREEN, rm.collidepoint(g.mpos)); g.rects["mute"] = rm
        elif g.state == State.PAUSED:
            L.blit(self.dim, (0, 0)); self.txt(L, "PAUSED", self.f4, CYAN, center=(W//2, 180))
            for i, (act, lbl, c) in enumerate([("resume", "RESUME", GREEN), ("retry", "RESTART", YELLOW), ("menu", "MAIN MENU", MAGENTA)]):
                r = pygame.Rect(W//2 - 145, 275 + i*80, 290, 58); self.btn(r, lbl, c, r.collidepoint(g.mpos)); g.rects[act] = r
        elif g.state in (State.OVER, State.WIN):
            L.blit(self.dim, (0, 0)); vic = g.state == State.WIN
            self.txt(L, "VICTORY!" if vic else "DEFEAT", self.f4, GREEN if vic else RED, center=(W//2, 165))
            self.txt(L, f"SCORE: {g.score:07d}   |   COINS: +{g.rcoins} CR", self.f2, YELLOW, center=(W//2, 245))
            if g.mode in ("1v1", "2v2"): self.txt(L, f"TROPHIES: {g.tr_delta:+d}", self.f3, GREEN if g.tr_delta >= 0 else RED, center=(W//2, 300))
            btns = ([("next", "NEXT LEVEL", GREEN)] if (vic and g.mode == "campaign" and g.clvl < 5) else []) + [("retry", "PLAY AGAIN", CYAN), ("menu", "MAIN MENU", MAGENTA)]
            for i, (act, lbl, c) in enumerate(btns):
                r = pygame.Rect(W//2 - 145, 375 + i*75, 290, 56); self.btn(r, lbl, c, r.collidepoint(g.mpos)); g.rects[act] = r
        elif g.state == State.NAME_INPUT:
            L.blit(self.dim, (0, 0)); self.txt(L, "ENTER YOUR NICKNAME", self.f4, CYAN, center=(W//2, 62)); self.txt(L, "NEON VOID  -  by Fl1kxz", self.f1, MAGENTA, center=(W//2, 102))
            ib = pygame.Rect(W//2 - 220, 125, 440, 56); pygame.draw.rect(L, (14, 22, 44), ib, border_radius=10); pygame.draw.rect(L, YELLOW, ib, 3, border_radius=10)
            cur = "_" if int(g.t * 2.5) % 2 == 0 else ""; self.txt(L, (g.nick_buf + cur) if g.nick_buf else ("TAP KEYS BELOW..." + cur), self.f3, WHITE if g.nick_buf else GREY, center=ib.center)
            rows = ["1234567890", "QWERTYUIOP", "ASDFGHJKL_", "ZXCVBNM-"]
            for ri, row in enumerate(rows):
                rw_w = len(row) * 66 - 6; sx = (W//2 - 327) if ri == 3 else (W//2 - rw_w//2); ry = 200 + ri * 58
                for ci, ch in enumerate(row):
                    kr = pygame.Rect(sx + ci * 66, ry, 60, 50); pygame.draw.rect(L, (18, 28, 52), kr, border_radius=8); pygame.draw.rect(L, CYAN, kr, 2, border_radius=8); self.txt(L, ch, self.f2, WHITE, center=kr.center); g.rects["kb_" + ch] = kr
            rdel = pygame.Rect(W//2 + 207, 374, 120, 50); self.btn(rdel, "DEL", RED, rdel.collidepoint(g.mpos)); g.rects["kb_del"] = rdel
            rok = pygame.Rect(W//2 - 185, 446, 240, 56); self.btn(rok, "CONFIRM", GREEN if g.nick_buf.strip() else GREY, rok.collidepoint(g.mpos)); g.rects["save_nick"] = rok; rdev = pygame.Rect(W//2 + 75, 446, 165, 56); self.btn(rdev, "CREATOR", MAGENTA, rdev.collidepoint(g.mpos)); g.rects["unlock_creator"] = rdev
        elif g.state == State.EXIT_CONFIRM:
            L.blit(self.dim, (0, 0)); self.txt(L, "EXIT GAME?", self.f4, RED, center=(W//2, 230))
            ry, rn = pygame.Rect(W//2 - 190, 340, 170, 58), pygame.Rect(W//2 + 20, 340, 170, 58)
            self.btn(ry, "SAVE & EXIT", RED, ry.collidepoint(g.mpos)); self.btn(rn, "NO, STAY", GREEN, rn.collidepoint(g.mpos)); g.rects["exit_yes"], g.rects["exit_no"] = ry, rn
        for q,t,c,m in [('k','DESTROY 30 ENEMIES (+150 CR)',g.save['q_kills'],30),('c','COLLECT 40 COINS (+200 CR)',g.save['q_coins'],40),('b','DEFEAT 1 BOSS (+350 CR)',g.save['q_boss'],1)]:
            if c>=m and q not in g.save['q_claimed'] and q not in g.save.setdefault('q_notified',[]): g.save['q_notified'].append(q); g.q_toast=(t,4.0); write_save(g.save)
        if g.state in (State.PLAYING, State.PAUSED) and getattr(g,'mod',None):
            self.txt(L, f"MOD: {g.mod}", self.f1, MAGENTA, center=(W//2, 48))
            if getattr(g,'mod_banner',0) > 0:
                mb = pygame.Rect(W//2-210, 95, 420, 56); pygame.draw.rect(L,(26,10,38),mb,border_radius=10); pygame.draw.rect(L,MAGENTA,mb,2,border_radius=10); self.txt(L,f"MODIFIER: {g.mod}",self.f3,MAGENTA,center=mb.center)
        _ad = {'fb':'Destroy 1 enemy','vet':'Destroy 100 enemies','vet500':'Destroy 500 enemies','vet1000':'Destroy 1000 enemies','bs':'Defeat 1 boss','bs5':'Defeat 5 bosses','egor':'Defeat Boss EGOR','bf_max':'Play 100 2v2 matches','max_egg':'Pick up secret MAX','col5':'Unlock 5 brawlers','col15':'Unlock 15 brawlers','camp100':'Reach Campaign Stage 100'}
        if getattr(g,'ach_open',False):
            g.rects.clear(); L.fill((8,12,24)); self.txt(L,f"ACHIEVEMENTS ({len(g.save['ach'])}/12)",self.f3,YELLOW,center=(W//2,65))
            for i,(a,n) in enumerate([('fb','FIRST BLOOD'),('vet','100 KILLS'),('vet500','500 KILLS'),('vet1000','1000 KILLS'),('bs','BOSS SLAYER'),('bs5','5 BOSSES'),('egor','EGOR'),('bf_max','BEST FRIEND MAX'),('max_egg','PICK UP MAX HEX'),('col5','5 BRAWLERS'),('col15','15 BRAWLERS'),('camp100','STAGE 100')]):
                u=a in g.save['ach']; r=pygame.Rect(42+(i%4)*220,125+(i//4)*120,212,104); pygame.draw.rect(L,(38,34,12) if u else (18,22,36),r,border_radius=10); pygame.draw.rect(L,YELLOW if u else GREY,r,2,border_radius=10); self.txt(L,n,self.f1,YELLOW if u else WHITE,center=(r.centerx,r.y+24)); self.txt(L,_ad[a],self.f1,WHITE if u else GREY,center=(r.centerx,r.y+54)); self.txt(L,'UNLOCKED' if u else 'LOCKED',self.f1,GREEN if u else RED,center=(r.centerx,r.y+82))
            rb=pygame.Rect(30,30,140,46); self.btn(rb,'< BACK',CYAN,rb.collidepoint(g.mpos)); g.rects['ach_close']=rb
        if getattr(g,'ach_toast',None):
            aid,an,at=g.ach_toast
            if at>0: g.ach_toast=(aid,an,at-0.016); ap=min(1.0,(4.2-at)*5.0,at*4.0); x,y=W//2-215,int(-85+98*ap); pygame.draw.rect(L,(36,28,8),(x,y,430,72),border_radius=10); pygame.draw.rect(L,YELLOW,(x,y,430,72),2,border_radius=10); self.txt(L,'ACHIEVEMENT UNLOCKED!',self.f1,YELLOW,center=(W//2,y+18)); self.txt(L,an,self.f2,WHITE,center=(W//2,y+40)); self.txt(L,_ad.get(aid,''),self.f1,CYAN,center=(W//2,y+60))
            else: g.ach_toast=None
        if getattr(g,'q_toast',None):
            qn,qt=g.q_toast
            if qt>0: g.q_toast=(qn,qt-0.016); qp=min(1.0,(4.0-qt)*5.0,qt*4.0); x,y=W//2-200,int(-75+(92 if not getattr(g,'ach_toast',None) else 164)*qp); pygame.draw.rect(L,(10,34,26),(x,y,400,64),border_radius=10); pygame.draw.rect(L,GREEN,(x,y,400,64),2,border_radius=10); self.txt(L,'DAILY QUEST REWARD READY!',self.f1,GREEN,center=(W//2,y+20)); self.txt(L,qn,self.f2,WHITE,center=(W//2,y+44))
        if getattr(g, "intro_t", 0) > 0:
            g.intro_t = max(0.0, g.intro_t - 0.016); p_in = 1.0 - (g.intro_t / 2.8); L.fill((4, 6, 14))
            for st in g.stars: pygame.draw.circle(L, st[3], (int(st[0]), int(st[1])), 2)
            for k in range(3):
                rad = int(60 + k * 48 + math.sin(g.t * 4 + k) * 10)
                pygame.draw.circle(L, CYAN if k % 2 == 0 else MAGENTA, (W//2, H//2 - 20), rad, 2)
            self.ship("overlord", CYAN, W//2, H//2 - 20)
            self.txt(L, "NEON VOID", self.f4, CYAN, center=(W//2, H//2 - 145))
            self.txt(L, "by Fl1kxz", self.f3, YELLOW if int(g.t * 6) % 2 == 0 else MAGENTA, center=(W//2, H//2 + 125))
            bw = int(340 * min(1.0, p_in * 1.15)); pygame.draw.rect(L, (20, 30, 55), (W//2 - 170, H//2 + 168, 340, 8), border_radius=4); pygame.draw.rect(L, CYAN, (W//2 - 170, H//2 + 168, bw, 8), border_radius=4)
        ox, oy = (random.uniform(-g.shake, g.shake), random.uniform(-g.shake, g.shake)) if g.shake > 0.2 else (0, 0)
        sw, sh = g.scr.get_size(); g.scr.blit(L if (sw,sh)==(W,H) else pygame.transform.scale(L, (sw, sh)), (int(ox*sw/W), int(oy*sh/H))); pygame.display.flip()

def main():
    g, ui = Game(), UI()
    while True:
        dt = min(0.05, g.clk.tick(FPS) / 1000.0); sw, sh = g.scr.get_size(); mx, my = pygame.mouse.get_pos(); g.mpos = (int(mx * W / sw), int(my * H / sh))
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                if g.state != State.EXIT_CONFIRM: g.prev_state, g.state = g.state, State.EXIT_CONFIRM
            elif ev.type == pygame.FINGERDOWN:
                fx, fy = int(ev.x * W), int(ev.y * H); g.mpos = (fx, fy)
                if _PIN_OPEN: _handle_pin_click((fx, fy)); continue
                if g.state == State.PLAYING:
                    if pygame.Rect(W - 64, 14, 48, 48).collidepoint((fx, fy)): g.state = State.PAUSED
                    elif (V2(fx, fy) - V2(W - 125, H - 145)).length() <= 68: g._trigger_ability()
                    elif fx < W * 0.55 and g.joy_fid is None: g.joy_fid = ev.finger_id; g.joy_base = V2(fx, fy); g.joy_vec = V2(0, 0)
                else: g.click((fx, fy))
            elif ev.type == pygame.FINGERMOTION and ev.finger_id == g.joy_fid:
                d = V2(ev.x * W, ev.y * H) - g.joy_base; ln = d.length(); g.joy_vec = (d / ln) * min(1.0, ln / 56.0) if ln > 4 else V2(0, 0)
            elif ev.type == pygame.FINGERUP and ev.finger_id == g.joy_fid:
                g.joy_fid = None; g.joy_vec = V2(0, 0); g.joy_base = V2(135, H - 145)
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and "ANDROID_ARGUMENT" not in os.environ:
                if g.state == State.PLAYING:
                    if pygame.Rect(W - 64, 14, 48, 48).collidepoint(g.mpos): g.state = State.PAUSED
                    elif (V2(g.mpos) - V2(W - 125, H - 145)).length() <= 68: g._trigger_ability()
                    elif g.mpos[0] < W * 0.55: g.joy_fid = "mouse"; g.joy_base = V2(g.mpos); g.joy_vec = V2(0, 0)
                else: g.click(g.mpos)
            elif ev.type == pygame.MOUSEMOTION and g.joy_fid == "mouse":
                d = V2(g.mpos) - g.joy_base; ln = d.length(); g.joy_vec = (d / ln) * min(1.0, ln / 56.0) if ln > 4 else V2(0, 0)
            elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1 and g.joy_fid == "mouse":
                g.joy_fid = None; g.joy_vec = V2(0, 0); g.joy_base = V2(135, H - 145)
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 3 and g.state == State.PLAYING: g._trigger_ability()
            elif ev.type == pygame.TEXTINPUT and getattr(g, "state", None) == State.NAME_INPUT:
                if len(g.nick_buf) < 14: g.nick_buf += ev.text
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_F11: g.is_fs = not getattr(g,'is_fs',True); g.scr = pygame.display.set_mode((0, 0) if g.is_fs else (W, H), pygame.NOFRAME if g.is_fs else pygame.RESIZABLE); _h = pygame.display.get_wm_info()['window']; ctypes.windll.user32.SetWindowLongW(_h, -16, 0x90000000 if g.is_fs else 0x10CF0000); ctypes.windll.user32.SetWindowPos(_h, 0, 0 if g.is_fs else 120, 0 if g.is_fs else 80, 0, 0, 0x0065)
                if g.state == State.NAME_INPUT:
                    if ev.key == pygame.K_RETURN and g.nick_buf.strip(): g.save["player_name"] = g.nick_buf.strip()[:14]; write_save(g.save); g.state = State.MENU
                    elif ev.key == pygame.K_BACKSPACE: g.nick_buf = g.nick_buf[:-1]
                    elif ev.unicode and ev.unicode.isprintable() and len(g.nick_buf) < 14: g.nick_buf += ev.unicode
                    continue
                if ev.key == pygame.K_ESCAPE:
                    if g.state == State.PLAYING: g.state = State.PAUSED
                    elif g.state == State.PAUSED: g.state = State.PLAYING
                    elif g.state == State.BRAWLER_INFO: g.state = State.BRAWLERS
                    elif g.state in (State.BRAWLERS, State.MODES, State.BOX_OPEN, State.SETTINGS, State.QUESTS, State.ROAD, State.MATCHMAKING): g.state = State.MENU
                    elif g.state == State.EXIT_CONFIRM: g.state = g.prev_state
                    else: g.prev_state, g.state = g.state, State.EXIT_CONFIRM
                elif ev.key == pygame.K_e and g.state == State.PLAYING: g._trigger_ability()
        g.update(dt); ui.draw(g)

main()
