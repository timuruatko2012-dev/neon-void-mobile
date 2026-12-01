import math, random, socket
import pygame
from pygame.math import Vector2 as V2

BOT_NAMES = ["CyberFox", "ShadowX", "Vortex", "Killa_UA", "NeoPro", "StarLord", "ZeroCool", "Blaze", "Ghost77", "Hyperion", "Maverick", "Sniper"]
ROAD_STEPS = [(50, 150), (150, 250), (300, 400), (500, 600), (800, 900), (1200, 1500)]

def total_trophies(save):
    return sum(save.get("trophies", {}).values())

def ship_rank(tr):
    return min(35, 1 + tr // 30)

def trophy_delta(tr, win):
    rk = ship_rank(tr)
    if win: return 8 if rk < 15 else 6
    return 0 if rk <= 2 else (-2 if rk < 6 else (-4 if rk < 12 else -6))

class ArenaBot:
    def __init__(self, team, sid, kid, name, skill, x, y, pwr=1):
        self.team, self.sid, self.kid, self.name, self.skill = team, sid, kid, name, skill
        self.pos, self.vel = V2(x, y), V2()
        base_hp = 52 if sid in ("scout","dart","spark") else (92 if sid in ("titan","rhino","hammer","ironclad","bastion") else 68); self.pwr = pwr; self.max_hp = int((base_hp + skill * 24) * (1.0 + (pwr - 1) * 0.10))
        self.hp, self.r = self.max_hp, (12 if sid == "viper" else (16 if sid == "titan" else 10))
        self.spd = (240 if sid == "titan" else 320) * (0.65 + skill * 0.45)
        self.cd, self.acd, self.inv, self.od, self.alive, self.flash = random.uniform(0.3, 1.0), 3.0, 0.0, 0.0, True, 0.0
        self.strafe = random.choice((-1, 1))
        self.st_timer = random.uniform(0.6, 1.8)

    def hurt(self, d):
        if self.inv > 0: return
        self.hp -= d; self.flash = 0.06
        if self.hp <= 0: self.hp = 0; self.alive = False

class MatchController:
    def __init__(self, mode, save, W, H):
        self.mode, self.W, self.H = mode, W, H
        self.needed = 2 if mode == "1v1" else 4
        self.slots = [dict(name=(("[CREATOR] " if save.get("is_creator") else "") + (save.get("player_name") or "PLAYER")), ship=save["selected_ship"], skin=save["selected_skin"], tr=save["trophies"][save["selected_ship"]], team=0, is_you=True)]
        self.timer = 0.0
        self.next_join = random.uniform(0.6, 1.3)
        self.ready = False
        self.start_delay = 1.0
        self.bots = []
        self.lan_found = False
        self._scan_lan()

    def _scan_lan(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(0.05)
            s.sendto(b"NEONVOID_PING", ("255.255.255.255", 45999))
            s.close()
        except Exception:
            pass
import math, random, socket
import pygame
from pygame.math import Vector2 as V2

BOT_NAMES = ["CyberFox", "ShadowX", "Vortex", "Killa_UA", "NeoPro", "StarLord", "ZeroCool", "Blaze", "Ghost77", "Hyperion", "Maverick", "Sniper"]
ROAD_STEPS = [(50, 150), (150, 250), (300, 400), (500, 600), (800, 900), (1200, 1500)]

def total_trophies(save):
    return sum(save.get("trophies", {}).values())

def ship_rank(tr):
    return min(35, 1 + tr // 30)

def trophy_delta(tr, win):
    rk = ship_rank(tr)
    if win: return 8 if rk < 15 else 6
    return 0 if rk <= 2 else (-2 if rk < 6 else (-4 if rk < 12 else -6))

class ArenaBot:
    def __init__(self, team, sid, kid, name, skill, x, y, pwr=1):
        self.team, self.sid, self.kid, self.name, self.skill = team, sid, kid, name, skill
        self.pos, self.vel = V2(x, y), V2()
        base_hp = 52 if sid in ("scout","dart","spark") else (92 if sid in ("titan","rhino","hammer","ironclad","bastion") else 68); self.pwr = pwr; self.max_hp = int((base_hp + skill * 24) * (1.0 + (pwr - 1) * 0.10))
        self.hp, self.r = self.max_hp, (12 if sid == "viper" else (16 if sid == "titan" else 10))
        self.spd = (240 if sid == "titan" else 320) * (0.65 + skill * 0.45)
        self.cd, self.acd, self.inv, self.od, self.alive, self.flash = random.uniform(0.3, 1.0), 3.0, 0.0, 0.0, True, 0.0
        self.strafe = random.choice((-1, 1))
        self.st_timer = random.uniform(0.6, 1.8)

    def hurt(self, d):
        if self.inv > 0: return
        self.hp -= d; self.flash = 0.06
        if self.hp <= 0: self.hp = 0; self.alive = False

class MatchController:
    def __init__(self, mode, save, W, H):
        self.mode, self.W, self.H = mode, W, H
        self.needed = 2 if mode == "1v1" else 4
        self.slots = [dict(name=(("[CREATOR] " if save.get("is_creator") else "") + (save.get("player_name") or "PLAYER")), ship=save["selected_ship"], skin=save["selected_skin"], tr=save["trophies"][save["selected_ship"]], team=0, is_you=True)]
        self.timer = 0.0
        self.next_join = random.uniform(0.6, 1.3)
        self.ready = False
        self.start_delay = 1.0
        self.bots = []
        self.lan_found = False
        self._scan_lan()

    def _scan_lan(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(0.05)
            s.sendto(b"NEONVOID_PING", ("255.255.255.255", 45999))
            s.close()
        except Exception:
            pass
    def update_search(self, dt, save, skins_dict, ships_dict):
        self.timer += dt
        if len(self.slots) < self.needed:
            self.next_join -= dt
            if self.next_join <= 0:
                my_tr = save["trophies"][save["selected_ship"]]
                skill = min(1.0, max(0.15, my_tr / 350.0))
                team = 1 if (self.mode == "1v1" or len(self.slots) >= 2) else 0
                used = {x["name"] for x in self.slots}
                bname = random.choice([n for n in BOT_NAMES if n not in used])
                my_pwr = save.get("power_lv", {}).get(save["selected_ship"], 1); bpwr = max(1, min(11, my_pwr + random.randint(-1, 1))); skill = min(0.95, max(0.10, my_tr / 450.0)); pool = [k for k in ships_dict.keys() if k != "overlord"]; bship = random.choice(pool)
                bskin = random.choice(list(skins_dict.keys()))
                btr = max(0, my_tr + random.randint(-25, 35))
                self.slots.append(dict(name=bname, ship=bship, skin=bskin, tr=btr, team=team, is_you=False, skill=skill, pwr=bpwr))
                self.next_join = random.uniform(0.5, 1.2)
        else:
            self.start_delay -= dt
            if self.start_delay <= 0 and not self.ready:
                self.ready = True
                self._spawn_bots()

    def _spawn_bots(self):
        self.bots.clear()
        t0_x, t1_x = [self.W * 0.68], ([self.W * 0.5] if self.mode == "1v1" else [self.W * 0.32, self.W * 0.68])
        i0 = i1 = 0
        for s in self.slots:
            if s.get("is_you"): continue
            if s["team"] == 0:
                x, y = t0_x[i0 % len(t0_x)], self.H - 120; i0 += 1
            else:
                x, y = t1_x[i1 % len(t1_x)], 130; i1 += 1
            self.bots.append(ArenaBot(s["team"], s["ship"], s["skin"], s["name"], s["skill"], x, y, s.get("pwr", 1)))

    def step_bots(self, dt, player, ebul, pbul, Bullet, fx, sfx):
        new_pbul, new_ebul = [], []
        for b in self.bots:
            if not b.alive: continue
            b.inv = max(0.0, b.inv - dt); b.od = max(0.0, b.od - dt); b.acd = max(0.0, b.acd - dt)
            b.cd -= dt; b.flash = max(0.0, b.flash - dt); b.st_timer -= dt
            if b.st_timer <= 0:
                b.strafe *= -1; b.st_timer = random.uniform(0.5, 1.5)

            # Выбор цели
            targets = [x for x in self.bots if x.alive and x.team != b.team]
            if b.team == 1 and player.alive: targets.append(player)
            if not targets: continue
            trg = min(targets, key=lambda t: (t.pos - b.pos).length())

            # Уклонение от пуль (зависит от ранга / skill)
            dodge = V2()
            incoming = pbul if b.team == 1 else ebul
            for bul in incoming:
                dist = (bul.pos - b.pos).length()
                if dist < 130 + b.skill * 110:
                    diff = b.pos - bul.pos
                    if diff.length_squared() > 0:
                        dodge += diff.normalize() * (1.8 * b.skill)

            desired_y = 140 if b.team == 1 else self.H - 140
            move = V2(b.strafe * (0.6 + b.skill * 0.5), (desired_y - b.pos.y) * 0.02) + dodge
            if move.length_squared() > 0: move = move.normalize()
            b.vel += (move * b.spd - b.vel) * min(1.0, 9 * dt)
            b.pos += b.vel * dt
            b.pos.x = max(35, min(self.W - 35, b.pos.x))
            b.pos.y = max(60, min(280, b.pos.y)) if b.team == 1 else max(self.H - 280, min(self.H - 50, b.pos.y))

            # Ульта у опытных ботов
            if b.acd <= 0 and b.skill >= 0.45 and random.random() < 0.02:
                b.acd = 7.0; sfx.play("ability")
                if b.sid == "viper": b.inv = 1.0; fx.ring(b.pos, (0, 240, 255), 70)
                elif b.sid == "titan": fx.ring(b.pos, (255, 140, 30), 140)
                else: b.od = 2.2; fx.ring(b.pos, (255, 60, 200), 80)

            # Стрельба (слабые боты мажут и стреляют реже)
            if b.cd <= 0:
                b.cd = max(0.18, (0.62 - b.skill * 0.36)) * (0.5 if b.od > 0 else 1.0)
                d = (trg.pos - b.pos).normalize() if (trg.pos - b.pos).length_squared() > 1 else V2(0, 1 if b.team == 1 else -1)
                spread = (1.0 - b.skill) * 26
                d = d.rotate(random.uniform(-spread, spread))
                bul = Bullet(b.pos + d * 18, d * (520 + b.skill * 240), int((6 + b.skill * 5) * (1.0 + (getattr(b,"pwr",1) - 1) * 0.08)) if b.team == 1 else 3, b.team == 0, 4, (255, 55, 70) if b.team == 1 else (0, 240, 255))
                if b.team == 0: new_pbul.append(bul)
                else: new_ebul.append(bul)
        return new_pbul, new_ebul

