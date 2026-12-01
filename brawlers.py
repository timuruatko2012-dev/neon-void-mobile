RARITIES = {
    "COMMON": (0, 240, 255),
    "RARE": (90, 255, 110),
    "SUPER RARE": (70, 140, 255),
    "EPIC": (185, 80, 255),
    "MYTHIC": (255, 55, 70),
    "LEGENDARY": (255, 215, 40),
    "CREATOR": (255, 255, 255),
}

# Формат: (id, Имя, Редкость, Источник, Цена_или_Кубки, Атака, Ульта, HP, Скорость, КД, Радиус, Углы)
# Источники: "starter", "road", "shop", "box", "creator"
ROSTER_DATA = [
    ('viper', 'VIPER', 'COMMON', 'starter', 0, 'viper', 'venom_barrage', 95, 410, 0.17, 12, 3),
    ('scout', 'SCOUT', 'COMMON', 'road', 50, 'spectre', 'warp_strike', 85, 450, 0.15, 11, 3),
    ('dart', 'DART', 'COMMON', 'shop', 150, 'viper', 'seeker_volley', 90, 430, 0.16, 11, 4),
    ('pulse', 'PULSE', 'COMMON', 'shop', 250, 'titan', 'chain_bolt', 110, 380, 0.2, 13, 4),
    ('spark', 'SPARK', 'COMMON', 'box', 0, 'spectre', 'plasma_orbs', 95, 420, 0.16, 12, 5),
    ('titan', 'TITAN', 'RARE', 'road', 150, 'titan', 'seismic_slam', 160, 310, 0.24, 16, 6),
    ('bastion', 'BASTION', 'RARE', 'shop', 400, 'titan', 'aegis_dome', 180, 290, 0.26, 17, 6),
    ('rhino', 'RHINO', 'RARE', 'shop', 500, 'titan', 'juggernaut', 150, 340, 0.22, 15, 5),
    ('hammer', 'HAMMER', 'RARE', 'box', 0, 'viper', 'orbital_drop', 145, 330, 0.21, 15, 6),
    ('ironclad', 'IRONCLAD', 'RARE', 'box', 0, 'titan', 'minefield', 170, 300, 0.25, 16, 8),
    ('spectre', 'SPECTRE', 'SUPER RARE', 'road', 300, 'spectre', 'shadow_blink', 80, 490, 0.12, 10, 3),
    ('falcon', 'FALCON', 'SUPER RARE', 'shop', 750, 'viper', 'airstrike', 100, 470, 0.14, 11, 3),
    ('hornet', 'HORNET', 'SUPER RARE', 'shop', 900, 'spectre', 'swarm_drones', 90, 480, 0.13, 11, 4),
    ('striker', 'STRIKER', 'SUPER RARE', 'box', 0, 'viper', 'hyper_barrage', 105, 440, 0.15, 12, 4),
    ('interceptor', 'INTERCEPT', 'SUPER RARE', 'box', 0, 'spectre', 'point_defense', 95, 475, 0.13, 11, 5),
    ('phantom', 'PHANTOM', 'EPIC', 'road', 500, 'spectre', 'phantom_clones', 105, 480, 0.13, 11, 4),
    ('mirage', 'MIRAGE', 'EPIC', 'shop', 1300, 'viper', 'prism_nova', 115, 450, 0.14, 12, 5),
    ('eclipse', 'ECLIPSE', 'EPIC', 'box', 0, 'titan', 'void_siphon', 145, 370, 0.19, 14, 6),
    ('tempest', 'TEMPEST', 'EPIC', 'box', 0, 'spectre', 'ion_storm', 110, 460, 0.13, 12, 5),
    ('vortex', 'VORTEX', 'EPIC', 'box', 0, 'titan', 'gravity_well', 140, 390, 0.18, 14, 6),
    ('nova', 'NOVA', 'MYTHIC', 'road', 800, 'viper', 'supernova', 125, 455, 0.13, 12, 5),
    ('crimson', 'CRIMSON', 'MYTHIC', 'shop', 2000, 'spectre', 'blood_fury', 115, 495, 0.11, 11, 3),
    ('valkyrie', 'VALKYRIE', 'MYTHIC', 'box', 0, 'viper', 'valkyrie_wrath', 135, 445, 0.14, 13, 4),
    ('hyperion', 'HYPERION', 'LEGENDARY', 'shop', 3000, 'titan', 'solar_flare', 175, 410, 0.16, 15, 6),
    ('overlord', 'DEVELOPER', 'CREATOR', 'creator', 0, 'creator', 'apocalypse', 240, 540, 0.09, 13, 6),
    ('omega', 'OMEGA', 'LEGENDARY', 'box', 0, 'spectre', 'omega_collapse', 140, 510, 0.1, 12, 8),
]

ABILITY_NAMES = {'venom_barrage': 'VENOM BARRAGE', 'warp_strike': 'WARP STRIKE', 'seeker_volley': 'SEEKER VOLLEY', 'chain_bolt': 'CHAIN LIGHTNING', 'plasma_orbs': 'PLASMA ORBS', 'seismic_slam': 'SEISMIC SLAM', 'aegis_dome': 'AEGIS DOME', 'juggernaut': 'JUGGERNAUT RAM', 'orbital_drop': 'ORBITAL STRIKE', 'minefield': 'PLASMA MINES', 'shadow_blink': 'SHADOW BLINK', 'airstrike': 'MISSILE AIRSTRIKE', 'swarm_drones': 'HORNET SWARM', 'hyper_barrage': 'HYPER BARRAGE', 'point_defense': 'POINT DEFENSE', 'phantom_clones': 'PHANTOM CLONES', 'prism_nova': 'PRISM NOVA 360', 'void_siphon': 'VOID SIPHON', 'ion_storm': 'ION STORM', 'gravity_well': 'GRAVITY VORTEX', 'supernova': 'SUPERNOVA', 'blood_fury': 'BLOOD FURY', 'valkyrie_wrath': 'VALKYRIE WRATH', 'solar_flare': 'SOLAR FLARE', 'omega_collapse': 'OMEGA COLLAPSE', 'apocalypse': 'DEV OVERRIDE'}

BOX_WEIGHTS = {"COMMON": 45, "RARE": 28, "SUPER RARE": 16, "EPIC": 7, "MYTHIC": 3, "LEGENDARY": 1}

def build_ships():
    ships = {}
    for sid, name, rar, src, val, atk, ult, hp, spd, cd, r, sides in ROSTER_DATA:
        ships[sid] = dict(
            name=name, rarity=rar, col=RARITIES[rar], src=src, cost=val if src == "shop" else 0,
            req_tr=val if src == "road" else 0, atk=atk, ult=ult,
            desc=f"{rar} | ULT: {ABILITY_NAMES[ult]}", hp=hp, spd=spd, cd=cd, acd=6.5, r=r, sides=sides
        )
    return ships