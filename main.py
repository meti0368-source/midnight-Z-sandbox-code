import os
import json
import math
import random
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from PIL import Image, ImageTk
import pygame
import time
import FreeSimpleGUI as sg

# ==========================================
# AUDIO SUBSYSTEM INITIALIZATION
# ==========================================
try:
    pygame.mixer.init()
except Exception as e:
    print("Pygame mixer initialization failed:", e)

# ==========================================
# GLOBAL CONFIG & ENGINE STATE
# ==========================================
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
TILE_SIZE = 48

WORLD_TILES_X = 150  
WORLD_TILES_Y = 150  
WORLD_WIDTH_PX = WORLD_TILES_X * TILE_SIZE
WORLD_HEIGHT_PX = WORLD_TILES_Y * TILE_SIZE

BIOME_COLORS = {
    "Pine Forest": "#2e4c1e",
    "Desert": "#d4a359",
    "Wasteland": "#42382c",
    "Burnt Forest": "#1c1a17",
    "Snow": "#e0e8f0"
}

world_grid = {}  
traders = []
is_zoomed = False
zoom_offset_x = 0
zoom_offset_y = 0
camera_x = 0
camera_y = 0
jumpstart_val = 0
next_boss = 5

sounds = {}
sound_files = {
    "pistol shot": "pistol_shot.wav",
    "pistol reload": "pistol_reload.wav",
    "pump action cock": "pump_action_cock.wav",
    "empty shot": "click.wav",
    "shotgun shot": "shotgun_shot.wav",
    "shotgun tube reload": "shotgun_tube_reload.wav",
    "bolt open": "bolt_open.wav",
    "bolt close": "bolt_close.wav",
    "bolt action": "hunting_rifle_bolt_action.wav",
    "hunting rifle shot": "hunting_rifle_fire.wav",
    "hunting rifle reload": "rifle_internal_box_magazine_load.wav",
    "pellet assault rifle fire": "pellet_assault_rifle_fire.wav",
    "tactical assault rifle fire": "tactical_assault_rifle_fire.wav",
    "pellet rifle reload": "pellet_rifle_reload.wav",
    "m249 turret mode": "m249_lmg_turret_mode_toggle.wav",
    "weapon swap": "smg_deagle_switch.wav",
    "turret mode toggle": "m249_lmg_turret_mode_toggle.wav",
    "stun baton shock": "zap.wav",
    "long bolt action": ".50_anzio_cock.wav",
    "revolver reload": "revolver_reload.wav",
    "revolver open": "revolver_open.wav",
    "revolver close": "revolver_close.wav"
}

for sound_name, file_path in sound_files.items():
    if os.path.exists(file_path):
        try:
            sounds[sound_name] = pygame.mixer.Sound(file_path)
        except Exception:
            pass

difficulty_presets = {
    "Newbie": {
        "zombie_abundance": "Low",
        "animal_abundance": "High",
        "loot_amount": "Abundant",
        "day_speed": "Slow",
        "trader_hours": "Extended",
        "crafting_cost": "Low"
    },
    "Second Chance": {
        "zombie_abundance": "Medium-Low",
        "animal_abundance": "Medium",
        "loot_amount": "Normal",
        "day_speed": "Normal",
        "trader_hours": "Standard",
        "crafting_cost": "Normal"
    },
    "Experienced": {
        "zombie_abundance": "Medium",
        "animal_abundance": "Medium",
        "loot_amount": "Balanced",
        "day_speed": "Normal",
        "trader_hours": "Standard",
        "crafting_cost": "Normal"
    },
    "Know It All": {
        "zombie_abundance": "High",
        "animal_abundance": "Low",
        "loot_amount": "Scarce",
        "day_speed": "Fast",
        "trader_hours": "Restricted",
        "crafting_cost": "High"
    },
    "Veteran": {
        "zombie_abundance": "Extreme",
        "animal_abundance": "Very Low",
        "loot_amount": "Hardcore",
        "day_speed": "Very Fast",
        "trader_hours": "Minimal",
        "crafting_cost": "Very High"
    }
}

game_settings = {
    "preset": "Newbie",
    "world_type": "open world",
    "zombie_abundance": "Low",
    "animal_abundance": "High",
    "loot_amount": "Abundant",
    "day_speed": "Slow",
    "trader_hours": "Extended",
    "crafting_cost": "Low"
}

options_config = {
    "music_enabled": True,
    "music_volume": 80,
    "zombie_volume": 100,
    "gun_volume": 100,
    "trader_censoring": False,
    "zombie_image_pack": "Classic Red",
    "player_image_pack": "Default Survivors",
    "custom_player_image": None, 
    "blood_censoring": False,
    "time_format": "12-Hour",
    "temp_unit": "Fahrenheit"
}

auto_shotgun_mode = 1
turret_mode = False
zombie_has_attacked = False
is_music_playing = False
previous_screen = None
player_x = 640
player_y = 360
base_player_speed = 4
mouse_x = 640
mouse_y = 360
keys_pressed = set()
raw_item_pil_images = {}
item_icons = {}
rotated_icons_cache = {}
custom_player_tk = None

# Day & Time Tracking Variables
world_time_seconds = 28800  # Start at 08:00 AM (8 * 3600 seconds)
day_count = 1

arena_wave = 0
arena_wave_timer = 0
is_wave_in_progress = False

cocked = True
player_stats = {
    "health": 100,
    "max_health": 100,
    "stamina": 100,
    "max_stamina": 100,
    "exp": 0,
    "max_exp": 100,
    "saturation": 100,
    "hydration": 100,
    "temperature": 70,
    "equipped_slot": 0,
    "pistol_ammo_loaded": 12,
    "max_pistol_ammo_loaded": 12,
    "9mm_reserve_ammo": 60,
    "ak_ammo_loaded": 30,
    "max_ak_ammo_loaded": 30,
    "dragunov_ammo_loaded": 10,
    "max_dragunov_ammo_loaded": 10,
    "7.62_reserve_ammo": 90,
    "pellet_assault_rifle_ammo_loaded": 60,
    "max_pellet_assault_rifle_ammo_loaded": 60,
    "tactical_assault_rifle_ammo_loaded": 30,
    "max_tactical_assault_rifle_ammo_loaded": 30,
    "m249_ammo_loaded": 250,
    "pellet_rifle_ammo_loaded": 20,
    "max_pellet_rifle_ammo_loaded": 20,
    "pellet_rifle_charge": 0.0,
    "max_pellet_rifle_charge": 100.0,
    "pellet_reserve_ammo": 180,
    "pump_shotgun_ammo_loaded": 8,
    "max_shotgun_ammo_loaded": 8,
    "hunting_rifle_ammo_loaded": 5,
    "max_hunting_rifle_ammo_loaded": 5,
    "pellet_revolver_ammo_loaded": 12,
    "max_pellet_revolver_ammo_loaded": 12,
    "break_action_ammo_loaded": 1,
    "max_break_action_ammo_loaded": 1,
    "kriss_vector_ammo_loaded": 30,
    "max_kriss_vector_ammo_loaded": 30,
    "duel_deagles_ammo_loaded": 16,
    "max_duel_deagles_ammo_loaded": 16,
    ".44_magnum_ammo_loaded": 6,
    "max_.44_magnum_ammo_loaded": 6,
    ".44_magnum_reserve_ammo": 40,
    "12g_reserve_ammo": 24,
    ".50_anzio_ammo_loaded": 3,
    "max_.50_anzio_ammo_loaded": 3,
    ".50_vulcan_reserve_ammo": 5,
    "current_layer": 0,
    "is_firing": False,
    "last_shot_time": 0,
    "ak_fire_delay": 200,
    "pellet_shotgun_left_barrel_loaded": True,
    "pellet_shotgun_right_barrel_loaded": True,
    "revolver_spin_angle": 0.0,
    "revolver_spin_timer": 0,
    "auto_shotgun_ammo_loaded": 14,
    "max_auto_shotgun_ammo_loaded": 14,
}
BATON_MELEE_RANGE = 50
BATON_SWING_DAMAGE = 60
CHAIN_DAMAGE = 25
CHAIN_RADIUS = 120
MAX_CHAINS = 4
zombies = []
bosses = []
bullets = []
loot_containers = []
ground_items = []
hit_effects = []  

hotbar_items = [""] * 10
inventory_items = [""] * 20

primary_weapons = ["pellet assault rifle", "pellet rifle", "hunting rifle", "ak-47", "pump shotgun", "tactical assault rifle", "dragunov svdk", "auto shotgun", "m249 lmg", ".50 anzio"]
secondary_weapons = ["pellet shotgun", "pellet revolver", "Pistol", ".44 magnum", "kriss vector & duel deagles"]
melee_weapons = ["Knife", "Iron sledgehammer", "stun baton"]

primary_weapons_t1 = ["pellet assault rifle", "pellet rifle"]
secondary_weapons_t1 = ["pellet shotgun", "pellet revolver"]
melee_weapons_t1 = ["Knife"]
tools_t1 = ["stone axe", "stone picaxe"]

primary_weapons_t2 = ["hunting rifle", "ak-47", "pump shotgun"]
secondary_weapons_t2 = ["Pistol"]
melee_weapons_t2 = ["Iron sledgehammer"]
tools_t2 = ["scrap axe", "scrap pickaxe", "claw hammer"]

primary_weapons_t3 = ["tactical assault rifle", "dragunov svdk"]
secondary_weapons_t3 = [".44 magnum"]
melee_weapons_t3 = ["battleaxe"]
tools_t3 = ["iron axe", "iron pickaxe", "wrench"]

primary_weapons_t4 = ["m249 lmg", ".50 anzio", "auto shotgun"]
secondary_weapons_t4 = ["kriss vector & duel deagles"]
melee_weapons_t4 = ["stun baton"]
tools_t4 = ["steel axe", "steel pickaxe", "rachet"]

unlocked_weapons = primary_weapons_t1 + secondary_weapons_t1 + melee_weapons_t1 + tools_t1

item_descriptions = {
    
    #teir 1
    
    #assault rifle teir 1:
    "pellet assault rifle": "despite the exitement you might have felt at its look, this is only an airsoft assault rifle and isnt as powerful as you might have hoped, though its ammo is decenly common and due to it being electric its really quiet so the zombies, having living no pain recepters, will literally have no idea what hit them. Press left click to shoot semi-auto, hold right click to shoot full-auto, and 'R' to reload.", #done
    
    #rifle teir 1:
    "pellet rifle": "a high power pellet rifle that was supposed to be discontinued for too many injuries caused, but the apocolypse got in the way of that. press left click to shoot, hold right click to charge up the next shot (increasing damage), and 'R' to reload", #wip: needs reload and charge up sounds
    
    #shotgun teir 1: 
    "pellet shotgun": "no pellet shotgun does not mean its a 12 guage that shoots pellets, its airsoft, though since airsoft shotguns are made a little different than normal airsoft guns you can load a little extra powder... unfortunaly this does mean that it needed a little extra renforcments and takes a good while to reload. Press left click to shoot the left barrel, right click for the right barrel, and hold 'R' to reload", #wip: needs sounds and a custom ammo counter
    
    #secondary teir 1:
    "pellet revolver": "sling pellets like the cowboys did, just with alot less power, oh and due to the fact that its a gas pistol you will not be a silent killer the way the pellet assault rifle is. Press left click to shoot, hold right click to 'fan the blade', and 'R' to reload.", #done
    
    #melee teir 1:
    "Knife": "Sharp hunting knife. Good for quick close-quarters defence. Press left click to stab",
    
    #teir 2
    
    #assault rifle teir 2:
    "ak-47": "An antique assault rifle, this guns focuses on high firerate rather than high damage. Press left click to shoot semi-auto, hold right click to shoot full-auto, and 'R' to reload.", #wip: needs shot and reload sounds
    
    #rifle teir 2:
    "hunting rifle": "A long-barrelled rifle origanally used to harvest wild game, now used for self preservation from a distance. Press left click to shoot, right click to cock, and hold 'R' to reload", #done
    
    #shotgun teir 2:
    "pump shotgun": "a 12 guage pump action shotgun with what would be an illegally high magazine capacity, if there were laws that is. Press left click to shoot, right click to cock, and hold 'R' to reload", #done
    
    #secondary teir 2:
    "Pistol": "A small pistol calibered in 9mm rounds, not very effective with range but gets the job done if you run out of ammo in your other guns. Press left click to shoot and press 'R' to reload.", #wip: needs a right click function

    #melee teir 2:
    "sledgehammer": "A durable sledgehammer, once used for construction, now use for destruction... of zombies that is. Press left click to do a concentrated slam and right click to do a broad swing", #done
    
    #teir 3
    
    #assault rifle teir 3:
    "tactical assault rifle": "a military grade assault rifle, how on earth did you get you hands on this. Press left click for burst fire, right click for full-auto, and 'R' to reload", #wip: needs shot and reload sounds
    
    #rifle teir 3:
    "dragunov svdk": "a semi-auto marksman rifle that can take down hordes at a distance in seconds. press left click to shoot, right click to use the scope to zoom on an area and see farther than the edge of the screen, and 'R' to reload", #done

    #shotgun teir 3
    
    
    #secondary teir 3
    ".44 magnum": "sling pellets like the cowboys did, but now you CAN have that power! you also found a speed loader so you wont have to deal with the whole one round at a time thing, and with your experience in revolvers you can now trickshot without almost ever missing. Press left click to shoot, right click to do a trickshot (basically aimbot when in range), and 'R' to reload", #done
    
    #melee teir 3:
    "battleaxe": "a doubleheaded axe, never really designed not to kill so it'll get the job done and a little more. Press left click to swing and right click to spin",
    
    #teir 4
    
    #assault rifle teir 4:
    "m249 lmg": "a fully automatic light machine gun, capable of loading 1000 rounds at once, granted unless positioned properly the recoil is... chaotic to say the least. Hold left click to shoot, Press right click to toggle turret mode (removes spread but also removes mobility), and press 'R' to reload.", #wip: needs reload sounds and proper reload animation
    
    #rifle teir 4:
    "anzio 20mm": "An anti-materiel cannon so absurdly massive it fires stupidly rare Vulcan round shells. It weighs enough to break your back, but the sheer kinetic force will turn anything in front of it into dust and its rounds are powerfun enough to kill more than one enemy in one shot (max 5). Press left click to shoot, right click to cock, and 'R' to reload.", #wip: needs reload sounds and balence changes and a fixed reload
    
    #shotgun teir 4:
    "auto shotgun": "A burst/semi-auto shotgun, this thing will make hearing issues more of a problem than zombies. press left click to shoot in whatever mode you have selected, right to switch firing modes, and 'R' to reload",
    
    #secondary teir 4:
    "kriss vector & duel deagles": "A full auto sub machine gun and two desert eagles, i think your set for life. press left click to shoot full-auto, press right click to swich modes, and 'R' to reload (WARNING!: RELOADING ONE GUN DOES NOT RELOAD THE OTHER!)", #done
    "duel deagles & kriss vector": "A full auto sub machine gun and two desert eagles, i think your set for life. press left click to shoot full-auto, press right click to swich modes, and 'R' to reload (WARNING!: RELOADING ONE GUN DOES NOT RELOAD THE OTHER!)", #done
    
    #melee teir 4:
    "stun baton": "A battery powered super charged stun baton, whacking a zombie with this can cause chain reactions, damaging other nearby zombies and/or killing the original victim. press left click to swing and hold right to pull the trigger", #wip: needs the trigger function
    
    
    #consumables
    
    #water teir 1:
    "Water Bottle": "Clean drinking water. Well as clean as it gets in these conditions. Restores 35 Hydration.",
    
    #water teir 2:
    "tea": "made from either tea leaves or packaged tea bags (i dont know where you got this i write enough code i aint tracking that XD). restores 40 Hydration.", 
    
    #water teir 3:
    "Herbal Infusion": "A rich, concentrated herbal brew. Restores 45 Hydration and 10 health.",
    
    #water teir 4:
    "pure mineral water": "water that has helpful nutrients along with, well, H2O. restores 60 hydration and 5 saturation.",
    
    #food teir 1:
    "fruit": "a small fruit, definetly wont keep you alive for more than five minutes but its a good top-up. Restores 15 Saturation.",
    
    #food teir 2:
    "Canned Food": "Preserved rations. Restores 40 Saturation.",
    
    #food teir 3:
    "soup": "a very nutritional and... deliciounal? idk what to say anymore im running out of ideas XD. restores 50 Saturation and 20 Hydration.",
    
    #food teir 4:
    "feast": "a feast fit for a king, at this level you basically are one. restores 100 saturation and 40 Hydration.",
        
    #medical teir 1:
    "scrap cloth": "a peice of cloth you found somewhere, can be used to heal 10 health",
    
    #medical teir 2:
    "First Aid Bandage": "Sterile medical wrap. Restores 25 Health.",
    
    #medical teir 3:
    "sewing kit": "yes your stitching yourself back together, no you dont have painkillers, gotta do what you gotta do. Restores 50 health", 
    
    #medical teir 4:
    "First aid kit": "you may as well have found one of those on the walls and took it with you, this thing has everything one would need to go from half dead to fully alive again. Restores 100 Health",
    
    #ammo teir 1:
    "airsoft pellets": "a bucket of pellets used for airsoft, good thing the zombies are half rotten or these would be useless, unless your making shotgun rounds that is. Adds 30 pellet reserve ammo for pellet weapons.",
    
    #ammo teir 2:
    "Ammo Pack": "a box of all types of amunition. Adds 20 9mm reserve ammo, 10 12 guage rounds, 25 7.62 rounds, 15 .44 magnum rounds, 15 pellets (from ruined shotgun shells, conveinently they fit with your pellet gun), and you might find a .50 Vulcan round in there aswell.",
    
    #ammo teir 3:
    "hunters sachel": "a pack of ammo containing alot of, well, ammo. no vulcan round this time though (no hunter is using that if they still want meat afterwards). Adds 40 9mm reserve ammo, 20 12 guage rounds, 50 7.62 rounds, 30 .44 magnum rounds, 20 pellets (from ruined shotgun shells, conveinently these also fit with your pellet gun)",
    
    #ammo teir 4:
    "military ammunitions box": "you are never running out of bullets again. Adds 100 7.62 rounds, 200 9mm rounds, 50 .44 magnum rounds, 75 12 guage shells (30 slugs), and 5 .50 anzio rounds",
    
    
    #resourses
    
    "log": "a wood log. idk what you expect.",
    
    "sheet metal": "metal in a sheet form",
    
    "currogated metal": "sheet metal but currogated, yes there different due to crafting recipies needing flat sheets of metal so the currogation might get in the way",
    
    "rock": "a small rock that fits perfectly in your palm",
    
    "cobblestone": "rock + clay = this mess",
    
    "stick": "a stick about the length of your forarm",
    
    "long stick": "a stick about the length of your leg",
    
    "scrap": "scrap peices of metal that can be used for small parts inside mechanics",
    
    "gun parts": "parts commonly found in guns, like triggers and striking hammers",
    
    "iron pipe": "a long pipe",
    
    
    #gun parts
    
    #shotguns
        
    "long shotgun barrel": "a long barrel for a shotgun, can also be used as a crude melee weapon but it may damage the part and make it unusable",
    
    "short shotgun barrel": "a short barrel for a shotgun, commonly used for the pellet shotgun but can also be put on the pump and auto shotgun to increase the spread, can also be used as a crude melee weapon but it may damage the part and make it unusable",
    
    "tube magazine": "a basic tube magazine desined for 12 guage shells, used in the assembly of the pump shotgun",
    
    "pump shotgun core": "the main body of the pump shotgun and therefore the most valuble part as the others can be easily made with the right tools and skillset",
    
    "auto shotgun core": "the major parts of the auto shotgun and once again the most valuble part as the others can be easily made with the right tools and skillset",
    
    #multi-use
    
    "rifle stock": "a peice of wood shaped like the stock of a rifle, can be used in the assembly of basic shotguns, rifles, assault rifles, and the dragunov svdk",
    
    
}

selected_inv_slot = None  
slot_hitboxes = []        
pause_button_hitboxes = [] 

action_timer = 0
active_action_type = None
urgent_effects = []

is_reloading = False
is_charging = False
reload_timer = 0
RELOAD_DURATION = 90  
busy = False

game_running = False
is_paused = False
is_inventory_open = False
searching_container = None
search_timer = 0
notice_dist = 280
noise = 0

# ==========================================
# HELPER AUDIO FUNCTIONS
# ==========================================
def update_music_volume():
    if options_config["music_enabled"] and pygame.mixer.get_init():
        vol = options_config["music_volume"] / 100.0
        try:
            pygame.mixer.music.set_volume(vol)
        except Exception:
            pass

# ==========================================
# TKINTER ROOT & ASSET LOADING
# ==========================================
root = tk.Tk()
root.title("MIDNIGHT Z")
root.geometry(f"{SCREEN_WIDTH}x{SCREEN_HEIGHT}")
root.config(bg="#111111")

SETTLEMENT_WIDTH = 300
SETTLEMENT_HEIGHT = 180

tk_img = None
bg_image = None
settlement_image = None
start_game_thingy = None

try:
    if os.path.exists("midnight_Z_logo.png"):
        raw_img = Image.open("midnight_Z_logo.png")
        tk_img = ImageTk.PhotoImage(raw_img)
    bg_candidates = [f for f in ["backround_image_1.jpeg", "backround_image_2.jpeg", "backround_image_3.jpeg", "backround_image_5.jpeg", "backround_image_6.jpeg", "backround_image_7.jpeg"] if os.path.exists(f)]
    if bg_candidates:
        background_image = random.choice(bg_candidates)
        raw_bg = Image.open(background_image)
        bg_image = ImageTk.PhotoImage(raw_bg.resize((1280, 720)))
    if os.path.exists("settlement picture.jpeg"):
        raw_settlement = Image.open("settlement picture.jpeg")
        settlement_image = ImageTk.PhotoImage(raw_settlement.resize((SETTLEMENT_WIDTH, SETTLEMENT_HEIGHT)))
    if os.path.exists("start_game_thingy.png"):
        start_game_text = Image.open("start_game_thingy.png")
        start_game_thingy = ImageTk.PhotoImage(start_game_text.resize((SETTLEMENT_WIDTH, SETTLEMENT_HEIGHT)))
except Exception as e:
    print("Error loading menu background images:", e)

DEFAULT_PLAYER_FILE = "default_player.png"
default_player_tk = None

try:
    if os.path.exists(DEFAULT_PLAYER_FILE):
        raw_p = Image.open(DEFAULT_PLAYER_FILE).resize((64, 64))
        default_player_tk = ImageTk.PhotoImage(raw_p)
        options_config["custom_player_image"] = DEFAULT_PLAYER_FILE
except Exception as e:
    print("Default player image not found:", e)

menu_frame = tk.Frame(root, bg="#111111")
newgame_frame = tk.Frame(root, bg="#111111")
options_frame = tk.Frame(root, bg="#111111")
world_frame = tk.Frame(root, bg="#000000")

world_canvas = tk.Canvas(world_frame, width=SCREEN_WIDTH, height=SCREEN_HEIGHT, bg="#111111", highlightthickness=0)
world_canvas.pack(fill=tk.BOTH, expand=True)

def show_screen(frame_to_show):
    global previous_screen, is_music_playing
    for frame in (menu_frame, newgame_frame, options_frame, world_frame):
        if frame.winfo_ismapped():
            previous_screen = frame
            break

    menu_frame.pack_forget()
    newgame_frame.pack_forget()
    options_frame.pack_forget()
    world_frame.pack_forget()
    frame_to_show.pack(fill=tk.BOTH, expand=True)
    
    if frame_to_show in (menu_frame, newgame_frame, options_frame):
        if options_config["music_enabled"] and not is_music_playing and os.path.exists("main_menu_theme.wav"):
            try:
                pygame.mixer.music.load("main_menu_theme.wav")
                update_music_volume()
                pygame.mixer.music.play(-1)
                is_music_playing = True
            except Exception:
                pass
    elif frame_to_show == world_frame:
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        is_music_playing = False

# ==========================================
# 1. MAIN MENU SCREEN
# ==========================================
menu_bg_canvas = tk.Canvas(menu_frame, bg="#111111", highlightthickness=0)
menu_bg_canvas.pack(fill=tk.BOTH, expand=True)

center_x = SCREEN_WIDTH // 2
center_y = SCREEN_HEIGHT // 2

if bg_image:
    menu_bg_canvas.create_image(0, 0, image=bg_image, anchor="nw")
if tk_img:
    menu_bg_canvas.create_image(center_x, center_y-200, image=tk_img, anchor="center")

def render_settlement_button():
    BTN_WIDTH = 400
    BTN_HEIGHT = 250
    settlement_btn = tk.Canvas(
        menu_bg_canvas, 
        width=BTN_WIDTH, 
        height=BTN_HEIGHT, 
        bg="#1e251e", 
        highlightbackground="#4caf50", 
        highlightthickness=2, 
        cursor="hand2"
    )
    if settlement_image:
        settlement_btn.create_image(BTN_WIDTH // 2, BTN_HEIGHT // 2, image=settlement_image, anchor="center")
    if start_game_thingy:
        settlement_btn.create_image(BTN_WIDTH // 2, BTN_HEIGHT // 2, image=start_game_thingy, anchor="center")
    if not settlement_image and not start_game_thingy:
        settlement_btn.create_text(BTN_WIDTH // 2, BTN_HEIGHT // 2, text="START GAME", font=("Impact", 18), fill="white")
    
    settlement_btn.bind("<Button-1>", lambda e: show_screen(newgame_frame))
    menu_bg_canvas.create_window(960, 450, window=settlement_btn)

render_settlement_button()

btn_options = tk.Button(menu_frame, text="OPTIONS", command=lambda: show_screen(options_frame), 
                        bg="#222222", fg="white", font=("Arial", 12, "bold"), width=20, pady=6)
menu_bg_canvas.create_window(512, 470, window=btn_options)

def game_quit():
    try:
        pygame.mixer.music.stop()
    except Exception:
        pass
    root.destroy()

btn_quit = tk.Button(menu_frame, text="QUIT", command=game_quit, 
                     bg="#b71c1c", fg="white", font=("Arial", 12, "bold"), width=20, pady=6)
menu_bg_canvas.create_window(512, 530, window=btn_quit)

# ==========================================
# 2. GAME SETUP SCREEN
# ==========================================
ng_title = tk.Label(newgame_frame, text="SURVIVAL SETUP", font=("Impact", 28), bg="#111111", fg="#4caf50")
ng_title.pack(pady=15)

setup_notebook = ttk.Notebook(newgame_frame)
setup_notebook.pack(fill=tk.BOTH, expand=True, padx=60, pady=5)

tab_newgame = tk.Frame(setup_notebook, bg="#111111", padx=15, pady=15)
tab_continue = tk.Frame(setup_notebook, bg="#1b1b1b", padx=20, pady=20)

setup_notebook.add(tab_newgame, text="New Game")
setup_notebook.add(tab_continue, text="Continue Game")

world_type_frame = tk.Frame(tab_newgame, bg="#1b1b1b", padx=15, pady=8, highlightthickness=1, highlightbackground="#333333")
world_type_frame.pack(fill=tk.X, pady=5)

tk.Label(world_type_frame, text="WORLD TYPE:", font=("Arial", 11, "bold"), bg="#1b1b1b", fg="white").pack(side=tk.LEFT, padx=10)

world_type_var = tk.StringVar(value="Arena")
world_type_dropdown = ttk.Combobox(
    world_type_frame, 
    textvariable=world_type_var, 
    values=["Open World", "Arena", "Apocalypse"], 
    state="readonly"
)
world_type_dropdown.pack(side=tk.LEFT, padx=10)

dynamic_options_container = tk.Frame(tab_newgame, bg="#111111")
dynamic_options_container.pack(fill=tk.BOTH, expand=True, pady=5)

open_world_frame = tk.Frame(dynamic_options_container, bg="#111111")

preset_frame = tk.Frame(open_world_frame, bg="#1b1b1b", padx=15, pady=10, highlightthickness=1, highlightbackground="#333333")
preset_frame.pack(fill=tk.X, pady=5)

tk.Label(preset_frame, text="PRESET DIFFICULTY:", font=("Arial", 11, "bold"), bg="#1b1b1b", fg="white").pack(side=tk.LEFT, padx=10)

combo_var = tk.StringVar(value="Newbie")

custom_vars = {
    "zombie_abundance": tk.StringVar(value=game_settings["zombie_abundance"]),
    "animal_abundance": tk.StringVar(value=game_settings["animal_abundance"]),
    "loot_amount": tk.StringVar(value=game_settings["loot_amount"]),
    "day_speed": tk.StringVar(value=game_settings["day_speed"]),
    "trader_hours": tk.StringVar(value=game_settings["trader_hours"]),
    "crafting_cost": tk.StringVar(value=game_settings["crafting_cost"])
}

def apply_preset(event=None):
    choice = combo_var.get()
    if choice in difficulty_presets:
        preset_data = difficulty_presets[choice]
        for key, val in preset_data.items():
            custom_vars[key].set(val)
            game_settings[key] = val
        game_settings["preset"] = choice

preset_dropdown = ttk.Combobox(preset_frame, textvariable=combo_var, values=["Newbie", "Second Chance", "Experienced", "Know It All", "Veteran", "Custom"], state="readonly")
preset_dropdown.pack(side=tk.LEFT, padx=10)
preset_dropdown.bind("<<ComboboxSelected>>", apply_preset)

options_matrix = tk.Frame(open_world_frame, bg="#111111")
options_matrix.pack(pady=10)

options_schema = [
    ("Zombie Abundance", "zombie_abundance", ["Low", "Medium-Low", "Medium", "High", "Extreme"]),
    ("Animal Abundance", "animal_abundance", ["Very Low", "Low", "Medium", "High"]),
    ("Loot Amount", "loot_amount", ["Hardcore", "Scarce", "Balanced", "Normal", "Abundant"]),
    ("Day Speed", "day_speed", ["Slow", "Normal", "Fast", "Very Fast"]),
    ("Trader Hours", "trader_hours", ["Minimal", "Restricted", "Standard", "Extended"]),
    ("Crafting Cost", "crafting_cost", ["Low", "Normal", "High", "Very High"])
]

def on_option_changed(key):
    game_settings[key] = custom_vars[key].get()
    combo_var.set("Custom")
    game_settings["preset"] = "Custom"

for idx, (label_text, key, choices) in enumerate(options_schema):
    row = idx // 2
    col = idx % 2
    box = tk.Frame(options_matrix, bg="#1b1b1b", padx=15, pady=8, highlightbackground="#2e2e2e", highlightthickness=1)
    box.grid(row=row, column=col, padx=10, pady=6, sticky="ew")
    tk.Label(box, text=label_text, font=("Arial", 10, "bold"), bg="#1b1b1b", fg="#ff9800").pack(anchor="w")
    cb = ttk.Combobox(box, textvariable=custom_vars[key], values=choices, state="readonly", width=18)
    cb.pack(anchor="w", pady=4)
    cb.bind("<<ComboboxSelected>>", lambda e, k=key: on_option_changed(k))

arena_world_frame = tk.Frame(dynamic_options_container, bg="#111111")

wave_jumpstart = tk.IntVar(value=0)
arena_primary_var = tk.StringVar(value="pellet assault rifle")
arena_secondary_var = tk.StringVar(value="pellet revolver")
arena_melee_var = tk.StringVar(value="Knife")
arena_notice_var = tk.StringVar(value="high")

arena_settings_matrix = tk.Frame(arena_world_frame, bg="#111111")
arena_settings_matrix.pack(pady=20)

def update_equipment_options(event=None):
    global jumpstart_val
    jumpstart_val = wave_jumpstart.get()
    if jumpstart_val == 0:
        pri_list, sec_list, mel_list = primary_weapons_t1, secondary_weapons_t1, melee_weapons_t1
    elif jumpstart_val == 5:
        pri_list, sec_list, mel_list = primary_weapons_t2, secondary_weapons_t2, melee_weapons_t2
    elif jumpstart_val == 10:
        pri_list, sec_list, mel_list = primary_weapons_t3, secondary_weapons_t3, melee_weapons_t3
    else:
        pri_list, sec_list, mel_list = primary_weapons_t4, secondary_weapons_t4, melee_weapons_t4

    primary_cb['values'] = pri_list
    secondary_cb['values'] = sec_list
    melee_cb['values'] = mel_list

    if pri_list: arena_primary_var.set(pri_list[0])
    if sec_list: arena_secondary_var.set(sec_list[0])
    if mel_list: arena_melee_var.set(mel_list[0])

arena_wave_jumpstart_box = tk.Frame(arena_settings_matrix, bg="#1b1b1b", padx=20, pady=12, highlightbackground="#2e2e2e", highlightthickness=1)
arena_wave_jumpstart_box.grid(row=0, column=0, padx=15, pady=10, sticky="ew")
tk.Label(arena_wave_jumpstart_box, text="WAVE JUMPSTART \n(to skip weak weapons)", font=("Arial", 11, "bold"), bg="#1b1b1b", fg="#ff9800").pack(anchor="w")
wave_jump_cb = ttk.Combobox(arena_wave_jumpstart_box, textvariable=wave_jumpstart, values=[0, 5, 10, 20, 4], state="readonly", width=22)
wave_jump_cb.pack(anchor="w", pady=6)
wave_jump_cb.bind("<<ComboboxSelected>>", update_equipment_options)


arena_primary_box = tk.Frame(arena_settings_matrix, bg="#1b1b1b", padx=20, pady=12, highlightbackground="#2e2e2e", highlightthickness=1)
arena_primary_box.grid(row=1, column=0, padx=15, pady=10, sticky="ew")
tk.Label(arena_primary_box, text="PRIMARY WEAPON", font=("Arial", 11, "bold"), bg="#1b1b1b", fg="#ff9800").pack(anchor="w")
primary_cb = ttk.Combobox(arena_primary_box, textvariable=arena_primary_var, values=primary_weapons_t1, state="readonly", width=22)
primary_cb.pack(anchor="w", pady=6)

arena_secondary_box = tk.Frame(arena_settings_matrix, bg="#1b1b1b", padx=20, pady=12, highlightbackground="#2e2e2e", highlightthickness=1)
arena_secondary_box.grid(row=1, column=1, padx=15, pady=10, sticky="ew")
tk.Label(arena_secondary_box, text="SECONDARY WEAPON", font=("Arial", 11, "bold"), bg="#1b1b1b", fg="#ff9800").pack(anchor="w")
secondary_cb = ttk.Combobox(arena_secondary_box, textvariable=arena_secondary_var, values=secondary_weapons_t1, state="readonly", width=22)
secondary_cb.pack(anchor="w", pady=6)

arena_melee_box = tk.Frame(arena_settings_matrix, bg="#1b1b1b", padx=20, pady=12, highlightbackground="#2e2e2e", highlightthickness=1)
arena_melee_box.grid(row=1, column=2, padx=15, pady=10, sticky="ew")
tk.Label(arena_melee_box, text="MELEE WEAPON", font=("Arial", 11, "bold"), bg="#1b1b1b", fg="#ff9800").pack(anchor="w")
melee_cb = ttk.Combobox(arena_melee_box, textvariable=arena_melee_var, values=melee_weapons_t1, state="readonly", width=22)
melee_cb.pack(anchor="w", pady=6)

arena_notice_box = tk.Frame(arena_settings_matrix, bg="#1b1b1b", padx=20, pady=12, highlightbackground="#2e2e2e", highlightthickness=1)
arena_notice_box.grid(row=0, column=1, padx=15, pady=10, sticky="ew")
tk.Label(arena_notice_box, text="ZOMBIE NOTICE DISTANCE", font=("Arial", 11, "bold"), bg="#1b1b1b", fg="#ff9800").pack(anchor="w")
notice_cb = ttk.Combobox(arena_notice_box, textvariable=arena_notice_var, values=["low", "normal", "high"], state="readonly", width=22)
notice_cb.pack(anchor="w", pady=6)

def toggle_world_settings(event=None):
    selected_mode = world_type_var.get()
    game_settings["world_type"] = selected_mode
    if selected_mode == "Open World":
        arena_world_frame.pack_forget()
        open_world_frame.pack(fill=tk.BOTH, expand=True)
    else:
        open_world_frame.pack_forget()
        arena_world_frame.pack(fill=tk.BOTH, expand=True)

world_type_dropdown.bind("<<ComboboxSelected>>", toggle_world_settings)
toggle_world_settings()

def launch_world_engine():
    global game_running, is_paused, is_inventory_open, hotbar_items, inventory_items, notice_dist, arena_wave
    is_paused = False
    is_inventory_open = False
    reset_player_stats()
    show_screen(world_frame)
    
    if game_settings.get("world_type") != "Open world":
        dist_choice = arena_notice_var.get()
        if dist_choice == "low":
            notice_dist = 190
        elif dist_choice == "normal":
            notice_dist = 280
        else:
            notice_dist = 9999
        chosen_primary = arena_primary_var.get()
        chosen_secondary = arena_secondary_var.get()
        chosen_melee = arena_melee_var.get()
        hotbar_items = [chosen_primary, chosen_secondary, chosen_melee, "First Aid Bandage", "Ammo Pack", "airsoft pellets", "", "", "", ""]
        inventory_items = ["First Aid Bandage", "", "", "", "", "", "", "", "", "",
                       "", "", "", "", "", "", "", "", "", ""]
    else:
        notice_dist = 280
        hotbar_items = ["", "", "Knife", "", "", "", "", "", "", "", ""]
        inventory_items = ["Water Bottle", "First Aid Bandage", "Canned Food", "", "", "", "", "", "", "",
                       "", "", "", "", "", "", "", "", "", ""]
    
    if not game_running:
        game_running = True
        load_item_graphics()
        init_world_entities()
        main_game_loop()

btn_launch = tk.Button(tab_newgame, text="LAUNCH NEW GAME", command=launch_world_engine, bg="#2e7d32", fg="white", font=("Arial", 12, "bold"), padx=20, pady=5)
btn_launch.pack(pady=10)

def spawn_arena_boss(arena_wave, boss_type):
    side = random.choice(["top", "bottom", "left", "right"])
    if side == "top":
        zx, zy = random.randint(100, SCREEN_WIDTH - 100), 80
    elif side == "bottom":
        zx, zy = random.randint(100, SCREEN_WIDTH - 100), SCREEN_HEIGHT - 80
    elif side == "left":
        zx, zy = 80, random.randint(100, SCREEN_HEIGHT - 100)
    else:
        zx, zy = SCREEN_WIDTH - 80, random.randint(100, SCREEN_HEIGHT - 100)
        
    if boss_type == "normal":
        bosses.append({
            "x": zx, 
            "y": zy, 
            "hp": 100 + (arena_wave * 100), 
            "max_hp": 100 + (arena_wave * 100), 
            "speed": 2.8 + min(1.2, arena_wave * 0.5), 
            "last_attack_time": 0,
            "layer": 0
        })
    else:
        bosses.append({
            "x": zx, 
            "y": zy, 
            "hp": 200 + (arena_wave * 100), 
            "max_hp": 200 + (arena_wave * 100), 
            "speed": 2.1 + min(1.2, arena_wave * 0.5), 
            "last_attack_time": 0,
            "layer": 0
        })

def spawn_arena_zombie(arena_wave):
    side = random.choice(["top", "bottom", "left", "right"])
    if side == "top":
        zx, zy = random.randint(100, SCREEN_WIDTH - 100), 80
    elif side == "bottom":
        zx, zy = random.randint(100, SCREEN_WIDTH - 100), SCREEN_HEIGHT - 80
    elif side == "left":
        zx, zy = 80, random.randint(100, SCREEN_HEIGHT - 100)
    else:
        zx, zy = SCREEN_WIDTH - 80, random.randint(100, SCREEN_HEIGHT - 100)
        
    zombies.append({
        "x": zx, 
        "y": zy, 
        "hp": 40 + (arena_wave * 10), 
        "max_hp": 40 + (arena_wave * 10), 
        "speed": 1.4 + min(1.2, arena_wave * 0.5), 
        "last_attack_time": 0,
        "layer": 0
    })

def spawn_arena_wave(arena_wave):
    global next_boss
    if arena_wave % 10 == 0:
        spawn_arena_boss(arena_wave, "heavy")
        next_boss += 5
    elif arena_wave % 5 == 0:
        next_boss += 5
        spawn_arena_boss(arena_wave, "normal")
    else:
        z_count = arena_wave * 3
        spawn_arena_zombie(arena_wave)
        spawn_arena_zombie(arena_wave)
        spawn_arena_zombie(arena_wave)
        spawn_arena_zombie(arena_wave)
        for _ in range(z_count):
            delay = arena_wave * random.randint(100, 1000)
            root.after(delay, spawn_arena_zombie, arena_wave)

tk.Label(tab_continue, text="LOAD SAVED PROGRESS", font=("Impact", 20), bg="#1b1b1b", fg="#4caf50").pack(pady=10)

def save_game_state(filename="savegame.json"):
    save_data = {
        "player_stats": player_stats,
        "inventory_items": inventory_items,
        "hotbar_items": hotbar_items,
        "world_time_seconds": world_time_seconds,
        "day_count": day_count
    }
    with open(filename, "w") as f:
        json.dump(save_data, f, indent=4)
    messagebox.showinfo("Save Game", "Progress saved successfully!")

def load_save_file(filename="savegame.json"):
    global player_stats, inventory_items, hotbar_items, world_time_seconds, day_count
    try:
        with open(filename, "r") as f:
            save_data = json.load(f)
            player_stats.update(save_data.get("player_stats", {}))
            inventory_items[:] = save_data.get("inventory_items", inventory_items)
            hotbar_items[:] = save_data.get("hotbar_items", hotbar_items)
            world_time_seconds = save_data.get("world_time_seconds", 28800)
            day_count = save_data.get("day_count", 1)
        messagebox.showinfo("Load Game", "Save file loaded!")
    except FileNotFoundError:
        messagebox.showerror("Error", "No save file found.")

btn_file = tk.Button(tab_continue, text="Browse Save File (.json)", command=load_save_file, bg="#2e7d32", fg="white", font=("Arial", 11, "bold"), padx=15, pady=8)
btn_file.pack(pady=15)

tk.Label(tab_continue, text="— OR ENTER SAVE CODE —", font=("Arial", 10, "bold"), bg="#1b1b1b", fg="#888888").pack(pady=10)

code_entry = tk.Entry(tab_continue, font=("Consolas", 12), justify="center", width=30)
code_entry.pack(pady=5)

def load_save_code():
    code = code_entry.get().strip()
    if code:
        messagebox.showinfo("CODE ACCEPTED", f"Loaded save code: {code}\nLaunching world...")
        launch_world_engine()
    else:
        messagebox.showerror("ERROR", "Please enter a valid save code.")

btn_code = tk.Button(tab_continue, text="Load Save Code", command=load_save_code, bg="#1976d2", fg="white", font=("Arial", 10, "bold"), padx=15, pady=5)
btn_code.pack(pady=10)

btn_back_ng = tk.Button(newgame_frame, text="BACK TO MENU", command=lambda: show_screen(menu_frame), bg="#333333", fg="white", font=("Arial", 11), padx=15, pady=5)
btn_back_ng.pack(pady=10)

unlocked_loot = ["airsoft pellets", "Ammo Pack", "First Aid Bandage", "Water Bottle", "Canned Food"]

def generate_open_world():
    global world_grid, traders, player_x, player_y
    world_grid.clear()
    traders.clear()
    abundance_map = {
        "Low": 20, 
        "Medium-Low": 35, 
        "Medium": 50, 
        "High": 75, 
        "Extreme": 110
    }
    z_count = abundance_map.get(game_settings.get("zombie_abundance"), 30)
    loot_range_map = {
        "Hardcore": (0, 1),
        "Scarce": (1, 1),
        "Balanced": (1, 2),
        "Normal": (1, 3),
        "Abundant": (2, 3)
    }
    loot_min, loot_max = loot_range_map.get(game_settings.get("loot_amount"), (2, 3))
    biome_seeds = [
        {"type": "Pine Forest", "cx": random.randint(10, WORLD_TILES_X - 10), "cy": random.randint(10, WORLD_TILES_Y - 10)},
        {"type": "Desert", "cx": random.randint(10, WORLD_TILES_X - 10), "cy": random.randint(10, WORLD_TILES_Y - 10)},
        {"type": "Wasteland", "cx": random.randint(10, WORLD_TILES_X - 10), "cy": random.randint(10, WORLD_TILES_Y - 10)},
        {"type": "Burnt Forest", "cx": random.randint(10, WORLD_TILES_X - 10), "cy": random.randint(10, WORLD_TILES_Y - 10)},
        {"type": "Snow", "cx": random.randint(10, WORLD_TILES_X - 10), "cy": random.randint(10, WORLD_TILES_Y - 10)},
    ]
    for gx in range(WORLD_TILES_X):
        for gy in range(WORLD_TILES_Y):
            closest_biome = "Pine Forest"
            min_dist = 999999
            for seed in biome_seeds:
                d = math.hypot(gx - seed["cx"], gy - seed["cy"])
                if d < min_dist:
                    min_dist = d
                    closest_biome = seed["type"]       
            ground_color = BIOME_COLORS[closest_biome]
            world_grid[(gx, gy, 0)] = {"type": "ground", "color": ground_color, "blocking": False, "biome": closest_biome}
    poi_count = random.randint(15, 25)
    for _ in range(poi_count):
        px = random.randint(10, WORLD_TILES_X - 15)
        py = random.randint(10, WORLD_TILES_Y - 15)
        pw, ph = random.randint(4, 7), random.randint(4, 7)
        for bx in range(px, px + pw):
            for by in range(py, py + ph):
                if bx == px or bx == px + pw - 1 or by == py or by == py + ph - 1:
                    if not (bx == px + pw // 2 and by == py + ph - 1):
                        world_grid[(bx, by, 0)] = {"type": "wall", "color": "#37474f", "blocking": True, "biome": "Structure"}
                else:
                    world_grid[(bx, by, 0)] = {"type": "wood_floor", "color": "#4e342e", "blocking": False, "biome": "Structure"}
        loot_containers.append({
            "x": (px + pw // 2) * TILE_SIZE,
            "y": (py + ph // 2) * TILE_SIZE,
            "searched": False,
            "items": random.sample(
                unlocked_loot,
                random.randint(loot_min, loot_max)
            ),
            "layer": 0
        })
    trader_locations = [
        {"name": "Trader Tom", "x": 30 * TILE_SIZE, "y": 30 * TILE_SIZE},
        {"name": "Trader Rachel", "x": 120 * TILE_SIZE, "y": 120 * TILE_SIZE}
    ]
    for t in trader_locations:
        traders.append(t)
    abundance_map = {"Low": 20, "Medium-Low": 35, "Medium": 50, "High": 75, "Extreme": 110}
    z_count = abundance_map.get(game_settings.get("zombie_abundance"), 30)
    for _ in range(z_count):
        zx = random.randint(5, WORLD_TILES_X - 5) * TILE_SIZE
        zy = random.randint(5, WORLD_TILES_Y - 5) * TILE_SIZE
        zombies.append({"x": zx, "y": zy, "hp": 50, "max_hp": 50, "speed": 1.5, "layer": 0})
    player_x = WORLD_WIDTH_PX // 2
    player_y = WORLD_HEIGHT_PX // 2
def init_world_entities():
    global zombies, loot_containers, ground_items, bullets, hit_effects
    global arena_wave, arena_wave_timer, is_wave_in_progress, camera_x, camera_y
    global world_grid
    bosses.clear()
    zombies.clear()
    loot_containers.clear()
    ground_items.clear()
    bullets.clear()
    hit_effects.clear()
    world_grid.clear()
    if game_settings.get("world_type") == "Open World":
        generate_open_world()
    else:
        arena_wave = jumpstart_val
        next_boss = arena_wave + 5
        arena_wave_timer = 0
        camera_x = 0
        camera_y = 0
        arena_tiles_x = SCREEN_WIDTH // TILE_SIZE
        arena_tiles_y = SCREEN_HEIGHT // TILE_SIZE
        center_x = arena_tiles_x // 2
        center_y = arena_tiles_y // 2
        for gx in range(arena_tiles_x):
            for gy in range(arena_tiles_y):
                if gx == 0 or gx == arena_tiles_x - 1 or gy == 0 or gy == arena_tiles_y - 1:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#424242", 
                        "blocking": True
                    }
                elif gx == center_x - 3 and gy == center_y:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#464646", 
                        "blocking": True
                    }
                elif gx == center_x - 3 and gy == center_y - 1:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#464646", 
                        "blocking": True
                    }
                elif gx == center_x - 3 and gy == center_y - 2:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#464646", 
                        "blocking": True
                    }
                elif gx == center_x - 3 and gy == center_y - 3:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#464646", 
                        "blocking": True
                    }
                elif gx == center_x - 2 and gy == center_y - 3:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#464646", 
                        "blocking": True
                    }
                elif gx == center_x - 1 and gy == center_y - 3:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#464646", 
                        "blocking": True
                    }
                elif gx == center_x and gy == center_y - 3:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#464646", 
                        "blocking": True
                    }
                elif gx == center_x + 1 and gy == center_y - 3:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#9c5a3c", 
                        "blocking": False
                    }
                elif gx == center_x + 2 and gy == center_y - 3:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#9c5a3c", 
                        "blocking": False
                    }
                elif gx == center_x + 3 and gy == center_y - 3:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#464646", 
                        "blocking": True
                    }
                elif gx == center_x + 3 and gy == center_y - 2:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#464646", 
                        "blocking": True
                    }
                elif gx == center_x + 3 and gy == center_y - 1:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#464646", 
                        "blocking": True
                    }
                elif gx == center_x + 3 and gy == center_y + 2:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#464646", 
                        "blocking": True
                    }
                elif gx == center_x + 3 and gy == center_y + 3:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#464646", 
                        "blocking": True
                    }
                elif gx == center_x + 2 and gy == center_y + 3:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#464646", 
                        "blocking": True
                    }
                elif gx == center_x + 1 and gy == center_y + 3:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#464646", 
                        "blocking": True
                    }
                elif gx == center_x and gy == center_y + 3:
                    world_grid[(gx, gy, 0)] = {
                        "type": "wall", 
                        "color": "#464646", 
                        "blocking": True
                    }
                else:
                    world_grid[(gx, gy, 0)] = {
                        "type": "ground", 
                        "color": "#222222", 
                        "blocking": False
                    }

# ==========================================
# 3. OPTIONS MENU SCREEN
# ==========================================
opt_title = tk.Label(options_frame, text="GAME OPTIONS", font=("Impact", 28), bg="#111111", fg="#1976d2")
opt_title.pack(pady=20)
opt_notebook = ttk.Notebook(options_frame)
opt_notebook.pack(fill=tk.BOTH, expand=True, padx=80, pady=10)
tab_sound = tk.Frame(opt_notebook, bg="#1b1b1b", padx=20, pady=20)
tab_video = tk.Frame(opt_notebook, bg="#1b1b1b", padx=20, pady=20)
tab_gameplay = tk.Frame(opt_notebook, bg="#1b1b1b", padx=20, pady=20)
opt_notebook.add(tab_sound, text="Sound Options")
opt_notebook.add(tab_video, text="Video Options")
opt_notebook.add(tab_gameplay, text="Gameplay Settings")

# 1. Sound Settings
var_music_toggle = tk.BooleanVar(value=options_config["music_enabled"])
var_trader_censor = tk.BooleanVar(value=options_config["trader_censoring"])
def on_music_toggle_click():
    options_config["music_enabled"] = var_music_toggle.get()
    if not options_config["music_enabled"] and pygame.mixer.get_init():
        try:
            pygame.mixer.music.set_volume(0.0)
        except Exception:
            pass
    else:
        update_music_volume()
tk.Checkbutton(
    tab_sound, text="Music Toggle", variable=var_music_toggle, command=on_music_toggle_click, 
    bg="#1b1b1b", fg="white", selectcolor="#111111", activebackground="#1b1b1b", 
    activeforeground="white", font=("Arial", 11)
).pack(anchor="w", pady=5)
def create_slider(parent, label_text, default_val, command_callback=None):
    frame = tk.Frame(parent, bg="#1b1b1b")
    frame.pack(fill=tk.X, pady=8)
    tk.Label(frame, text=label_text, font=("Arial", 10), bg="#1b1b1b", fg="white").pack(anchor="w")
    slider = tk.Scale(
        frame, from_=0, to=100, orient=tk.HORIZONTAL, bg="#1b1b1b", 
        fg="white", highlightthickness=0, troughcolor="#333333", command=command_callback
    )
    slider.set(default_val)
    slider.pack(fill=tk.X)
    return slider
def on_music_slider_move(val):
    options_config["music_volume"] = int(val)
    update_music_volume()
slider_music = create_slider(tab_sound, "Music Volume", options_config["music_volume"], command_callback=on_music_slider_move)
slider_zombie = create_slider(tab_sound, "Zombie Volume", options_config["zombie_volume"])
slider_gun = create_slider(tab_sound, "Gun Volume", options_config["gun_volume"])
tk.Checkbutton(
    tab_sound, text="Trader Censoring (Family Friendly)", variable=var_trader_censor, 
    bg="#1b1b1b", fg="white", selectcolor="#111111", activebackground="#1b1b1b", 
    activeforeground="white", font=("Arial", 11)
).pack(anchor="w", pady=15)

# 2. Video Settings
var_blood_censor = tk.BooleanVar(value=options_config["blood_censoring"])
var_zombie_pack = tk.StringVar(value=options_config["zombie_image_pack"])
var_player_pack = tk.StringVar(value=options_config["player_image_pack"])
var_custom_player_path = tk.StringVar(value=options_config.get("custom_player_image", "No image selected"))
tk.Label(tab_video, text="ZOMBIE IMAGE STYLE:", font=("Arial", 10, "bold"), bg="#1b1b1b", fg="#ff9800").pack(anchor="w", pady=(5, 2))
z_combo = ttk.Combobox(
    tab_video, textvariable=var_zombie_pack, 
    values=["Classic Red", "Pixel Mutants", "Realistic Horde", "Disabled (Shapes Only)"], state="readonly"
)
z_combo.pack(anchor="w", pady=(0, 15))
tk.Label(tab_video, text="PLAYER CHARACTER IMAGE:", font=("Arial", 10, "bold"), bg="#1b1b1b", fg="#4caf50").pack(anchor="w", pady=(5, 2))
player_custom_frame = tk.Frame(tab_video, bg="#242424", padx=10, pady=10, highlightbackground="#333333", highlightthickness=1)
player_custom_frame.pack(fill=tk.X, pady=(0, 15))
preview_label = tk.Label(player_custom_frame, bg="#111111", fg="#888888")
if default_player_tk:
    preview_label.config(image=default_player_tk)
    preview_label.image = default_player_tk
else:
    preview_label.config(text="[ Preview ]", width=12, height=6)
preview_label.pack(side=tk.LEFT, padx=(0, 15))
def upload_custom_player_photo():
    global custom_player_tk
    file_path = filedialog.askopenfilename(
        title="Select Your Character Photo",
        filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp *.gif")]
    )
    if file_path:
        try:
            img = Image.open(file_path).resize((32, 32))
            custom_player_tk = ImageTk.PhotoImage(img)
            preview_img = ImageTk.PhotoImage(Image.open(file_path).resize((64, 64)))
            preview_label.config(image=preview_img, text="")
            preview_label.image = preview_img
            var_custom_player_path.set(file_path)
            options_config["custom_player_image"] = file_path
            messagebox.showinfo("PHOTO LOADED", "Your custom character photo was set successfully!")
        except Exception as e:
            messagebox.showerror("ERROR", f"Could not load image file:\n{e}")
btn_upload = tk.Button(
    player_custom_frame, text="Upload Custom Photo...", command=upload_custom_player_photo, 
    bg="#2e7d32", fg="white", font=("Arial", 9, "bold"), padx=10, pady=5
)
btn_upload.pack(anchor="w", pady=2)
lbl_path = tk.Label(
    player_custom_frame, textvariable=var_custom_player_path, font=("Arial", 8, "italic"), 
    bg="#242424", fg="#aaa", wraplength=350, justify="left"
)
lbl_path.pack(anchor="w", pady=2)
tk.Checkbutton(
    tab_video, text="Blood & Gore Censoring", variable=var_blood_censor, 
    bg="#1b1b1b", fg="white", selectcolor="#111111", activebackground="#1b1b1b", 
    activeforeground="white", font=("Arial", 11)
).pack(anchor="w", pady=10)

# 3. Gameplay Settings
var_time_format = tk.StringVar(value=options_config["time_format"])
var_temp_unit = tk.StringVar(value=options_config["temp_unit"])

# Time Format Selection UI
tk.Label(tab_gameplay, text="TIME FORMAT:", font=("Arial", 10, "bold"), bg="#1b1b1b", fg="#ff9800").pack(anchor="w", pady=(5, 2))
cb_time = ttk.Combobox(tab_gameplay, textvariable=var_time_format, values=["12-Hour", "24-Hour"], state="readonly", width=20)
cb_time.pack(anchor="w", pady=(0, 15))

# Temperature Unit Selection UI
tk.Label(tab_gameplay, text="TEMPERATURE UNIT:", font=("Arial", 10, "bold"), bg="#1b1b1b", fg="#4caf50").pack(anchor="w", pady=(5, 2))
cb_temp = ttk.Combobox(tab_gameplay, textvariable=var_temp_unit, values=["Fahrenheit", "Celsius"], state="readonly", width=20)
cb_temp.pack(anchor="w", pady=(0, 15))

# 4. Save Function Configuration
def save_options():
    options_config["music_enabled"] = var_music_toggle.get()
    options_config["music_volume"] = slider_music.get()
    options_config["zombie_volume"] = slider_zombie.get()
    options_config["gun_volume"] = slider_gun.get()
    options_config["trader_censoring"] = var_trader_censor.get()
    options_config["zombie_image_pack"] = var_zombie_pack.get()
    options_config["custom_player_image"] = var_custom_player_path.get()
    options_config["blood_censoring"] = var_blood_censor.get()
    options_config["time_format"] = var_time_format.get()
    options_config["temp_unit"] = var_temp_unit.get()
    update_music_volume()
    messagebox.showinfo("SETTINGS SAVED", "Your preferences have been updated!")
    if previous_screen and previous_screen != options_frame:
        show_screen(previous_screen)
    else:
        show_screen(menu_frame)
btn_save_opt = tk.Button(
    options_frame, text="SAVE & BACK", command=save_options, 
    bg="#1976d2", fg="white", font=("Arial", 11, "bold"), padx=20, pady=6
)
btn_save_opt.pack(pady=15)

# ==========================================
# 4. WORLD ENGINE & COMBAT/LOOTING FUNCTIONS
# ==========================================
def load_item_graphics():
    global icon_files
    icon_files = {
        "Pistol": "pistol_icon.png",
        "Knife": "knife_icon.png",
        "Water Bottle": "water_icon.png",
        "Canned Food": "canned_food_icon.png",
        "First Aid Bandage": "bandage_icon.png",
        "airsoft pellets": "pellet_bucket_icon.png",
        "Ammo Pack": "9mm_ammo_icon.png",
        "pump shotgun": "pump_shotgun_icon.png",
        "ak-47": "ak_icon.png",
        "hunting rifle": "hunting_rifle_icon.png",
        "Iron sledgehammer": "iron_sledgehammer_icon.png",
        "pellet assault rifle": "pellet_assault_rifle_icon.png",
        "tactical assault rifle": "tactical_assault_rifle_icon.png",
        "pellet shotgun": "pellet_shotgun_icon.png",
        "pellet revolver": "pellet_revolver_icon.png",
        "pellet rifle": "pellet_rifle_icon.png",
        "dragunov svdk": "dragunov_icon.png",
        "duel deagles & kriss vector": "duel_deagles_icon.png",
        "kriss vector & duel deagles": "kriss_vector_icon.png",
        ".44 magnum": "44_magnum_icon.png",
        "kel-tec ksg": "kel-tec_ksg_icon.png",
        "m249 lmg": "m249_lmg_icon.png",
        ".50 anzio": "anzio_icon.png",
        "stun baton": "stun_baton_icon.png",
        "auto shotgun": "auto_shotgun_icon.png"
    }
    for item_name, filename in icon_files.items():
        if filename and os.path.exists(filename):
            try:
                pil_img = Image.open(filename)
                pil_img.thumbnail((48, 24), Image.Resampling.LANCZOS)
                raw_item_pil_images[item_name] = pil_img
                hud_img = pil_img.copy()
                hud_img.thumbnail((24, 24), Image.Resampling.LANCZOS)
                item_icons[item_name] = ImageTk.PhotoImage(hud_img)
            except Exception as e:
                print(f"Could not load icon for {item_name}:", e)

def get_rotated_item_icon(item_name, angle_radians):
    if item_name not in raw_item_pil_images:
        return None
    
    pil_img = raw_item_pil_images[item_name]
    normalized_angle = angle_radians % (2 * math.pi)
    
    angle_deg = int(math.degrees(angle_radians)) % 360
    cache_key = (item_name, angle_deg)
    
    if cache_key in rotated_icons_cache:
        return rotated_icons_cache[cache_key]

    if math.pi / 2 < normalized_angle < 3 * math.pi / 2:
        pil_img = pil_img.transpose(Image.FLIP_TOP_BOTTOM)

    degrees = -math.degrees(angle_radians)
    rotated_pil = pil_img.rotate(degrees, resample=Image.BICUBIC, expand=True)
    tk_img_icon = ImageTk.PhotoImage(rotated_pil)
    
    rotated_icons_cache[cache_key] = tk_img_icon
    return tk_img_icon

def get_tile_at(pixel_x, pixel_y, layer):
    grid_x = int(pixel_x // TILE_SIZE)
    grid_y = int(pixel_y // TILE_SIZE)
    return world_grid.get((grid_x, grid_y, layer))

def is_tile_blocking(pixel_x, pixel_y, layer):
    tile = get_tile_at(pixel_x, pixel_y, layer)
    if tile:
        return tile.get("blocking", False)
    return False

def draw_bar(x, y, w, h, current, maximum, fill_color, bg_color="#222222", label=""):
    world_canvas.create_rectangle(x, y, x + w, y + h, fill=bg_color, outline="#444444")
    pct = max(0, min(1, current / maximum)) if maximum > 0 else 0
    if pct > 0:
        world_canvas.create_rectangle(x, y, x + (w * pct), y + h, fill=fill_color, outline="")
    if label:
        world_canvas.create_text(x + (w / 2), y + (h / 2), text=f"{label}: {int(current)}/{int(maximum)}", fill="white", font=("Arial", 8, "bold"))

def add_item_to_inventory(item_name):
    if game_settings.get("world_type") == "Apocalypse":
        if item_name not in ["airsoft pellets", "Ammo Pack"]:
            for i in range(len(inventory_items)):
                if inventory_items[i] == "":
                    inventory_items[i] = item_name
                    return True
        for i in range(len(hotbar_items)):
            if hotbar_items[i] == "":
                hotbar_items[i] = item_name
                return True
        return False
    else:
        for i in range(len(inventory_items)):
            if inventory_items[i] == "":
                inventory_items[i] = item_name
                return True
        for i in range(len(hotbar_items)):
            if hotbar_items[i] == "":
                hotbar_items[i] = item_name
                return True
        return False

def ask_custom_ammo():
    requested_ammo = simpledialog.askinteger(
        "Load M249 Ammo", 
        "How much ammo would you like to load into the M249? (1000 max)", 
        parent=root, 
        minvalue=1,
        maxvalue=1000
    )
    if requested_ammo is not None:
        player_stats["7.62_reserve_ammo"] += player_stats["m249_ammo_loaded"]
        last_requested_ammo = requested_ammo
        if requested_ammo < player_stats["7.62_reserve_ammo"] + 1:
            player_stats["7.62_reserve_ammo"] -= requested_ammo
            player_stats["m249_ammo_loaded"] = requested_ammo
        else:
            player_stats["m249_ammo_loaded"] = player_stats["7.62_reserve_ammo"]
            player_stats["7.62_reserve_ammo"] = 0
def trigger_reload():
    global is_reloading, reload_timer, busy, RELOAD_DURATION, cocked, icon_files
    if busy or is_reloading:
        return
    equipped_item = hotbar_items[player_stats["equipped_slot"]]
    if equipped_item == "Pistol":
        RELOAD_DURATION = 90
        needed_ammo = player_stats["max_pistol_ammo_loaded"] - player_stats["pistol_ammo_loaded"]
        if needed_ammo > 0 and player_stats["9mm_reserve_ammo"] > 0:
            if "pistol reload" in sounds: sounds["pistol reload"].play()
            is_reloading = True
            busy = True
            reload_timer = RELOAD_DURATION
    elif equipped_item == "pump shotgun":
        RELOAD_DURATION = 35
        if (player_stats["pump_shotgun_ammo_loaded"] < player_stats["max_shotgun_ammo_loaded"] 
                and player_stats["12g_reserve_ammo"] > 0):
            is_reloading = True
            busy = True
            reload_timer = RELOAD_DURATION
    elif equipped_item == "ak-47":
        RELOAD_DURATION = 90
        needed_ammo = player_stats["max_ak_ammo_loaded"] - player_stats["ak_ammo_loaded"]
        if needed_ammo > 0 and player_stats["7.62_reserve_ammo"] > 0:
            if "pistol reload" in sounds: sounds["pistol reload"].play()
            is_reloading = True
            busy = True
            reload_timer = RELOAD_DURATION
    elif equipped_item == "auto shotgun":
        RELOAD_DURATION = 90
        needed_ammo = player_stats["max_auto_shotgun_ammo_loaded"] - player_stats["auto_shotgun_ammo_loaded"]
        if needed_ammo > 0 and player_stats["12g_reserve_ammo"] > 0:
            if "pistol reload" in sounds: sounds["pistol reload"].play()
            is_reloading = True
            busy = True
            reload_timer = RELOAD_DURATION
    elif equipped_item == "dragunov svdk":
        RELOAD_DURATION = 90
        needed_ammo = player_stats["max_dragunov_ammo_loaded"] - player_stats["dragunov_ammo_loaded"]
        if needed_ammo > 0 and player_stats["7.62_reserve_ammo"] > 0:
            if "pistol reload" in sounds: sounds["pistol reload"].play()
            is_reloading = True
            busy = True
            reload_timer = RELOAD_DURATION
    elif equipped_item == "hunting rifle":
        RELOAD_DURATION = 35
        if (player_stats["hunting_rifle_ammo_loaded"] < player_stats["max_hunting_rifle_ammo_loaded"] 
                and player_stats["7.62_reserve_ammo"] > 0):
            if "bolt open" in sounds: sounds["bolt open"].play()
            cocked = False
            is_reloading = True
            busy = True
            reload_timer = RELOAD_DURATION
    elif equipped_item == ".50 anzio":
        RELOAD_DURATION = 35
        if (player_stats[".50_anzio_ammo_loaded"] < player_stats["max_.50_anzio_ammo_loaded"] 
                and player_stats[".50_vulcan_reserve_ammo"] > 0):
            is_reloading = True
            busy = True
            reload_timer = RELOAD_DURATION
    elif equipped_item == "pellet assault rifle":
        RELOAD_DURATION = 90
        needed_ammo = player_stats["max_pellet_assault_rifle_ammo_loaded"] - player_stats["pellet_assault_rifle_ammo_loaded"]
        if needed_ammo > 0 and player_stats["pellet_reserve_ammo"] > 0:
            if "pistol reload" in sounds: sounds["pistol reload"].play()
            is_reloading = True
            busy = True
            reload_timer = RELOAD_DURATION
    elif equipped_item == "tactical assault rifle":
        RELOAD_DURATION = 90
        needed_ammo = player_stats["max_tactical_assault_rifle_ammo_loaded"] - player_stats["tactical_assault_rifle_ammo_loaded"]
        if needed_ammo > 0 and player_stats["7.62_reserve_ammo"] > 0:
            if "pistol reload" in sounds: sounds["pistol reload"].play()
            is_reloading = True
            busy = True
            reload_timer = RELOAD_DURATION
    elif equipped_item == "kriss vector & duel deagles":
        RELOAD_DURATION = 90
        needed_ammo = player_stats["max_kriss_vector_ammo_loaded"] - player_stats["kriss_vector_ammo_loaded"]
        if needed_ammo > 0 and player_stats["9mm_reserve_ammo"] > 0:
            if "pistol reload" in sounds: sounds["pistol reload"].play()
            is_reloading = True
            busy = True
            reload_timer = RELOAD_DURATION
    elif equipped_item == "m249 lmg":
        if player_stats["7.62_reserve_ammo"] != 0:
            ask_custom_ammo()
    elif equipped_item == "duel deagles & kriss vector":
        RELOAD_DURATION = 90
        needed_ammo = player_stats["max_duel_deagles_ammo_loaded"] - player_stats["duel_deagles_ammo_loaded"]
        if needed_ammo > 0 and player_stats[".44_magnum_reserve_ammo"] > 0:
            if "pistol reload" in sounds: sounds["pistol reload"].play()
            is_reloading = True
            busy = True
            reload_timer = RELOAD_DURATION
    elif equipped_item == ".44 magnum":
        RELOAD_DURATION = 200
        needed_ammo = player_stats["max_.44_magnum_ammo_loaded"] - player_stats[".44_magnum_ammo_loaded"]
        if needed_ammo > 0 and player_stats[".44_magnum_reserve_ammo"] > 0:
            if "revolver reload" in sounds: sounds["revolver reload"].play()
            is_reloading = True
            busy = True
            reload_timer = RELOAD_DURATION
    elif equipped_item == "pellet rifle":
        RELOAD_DURATION = 180
        needed_ammo = player_stats["max_pellet_rifle_ammo_loaded"] - player_stats["pellet_rifle_ammo_loaded"]
        if needed_ammo > 0 and player_stats["pellet_reserve_ammo"] > 0:
            if "pellet rifle reload" in sounds: sounds["pellet rifle reload"].play()
            is_reloading = True 
            busy = True
            reload_timer = RELOAD_DURATION
    elif equipped_item == "pellet shotgun":
        RELOAD_DURATION = 90
        if not player_stats["pellet_shotgun_left_barrel_loaded"] or not player_stats["pellet_shotgun_right_barrel_loaded"]:
            if "pellet shotgun reload" in sounds: sounds["pellet shotgun reload"].play()
            is_reloading = True
            busy = True
            reload_timer = RELOAD_DURATION
    elif equipped_item == "pellet revolver":
        RELOAD_DURATION = 55
        if (player_stats["pellet_revolver_ammo_loaded"] < player_stats["max_pellet_revolver_ammo_loaded"] 
                and player_stats["pellet_reserve_ammo"] > 0):
            if "revolver open" in sounds: sounds["revolver open"].play()
            cocked = False
            is_reloading = True
            busy = True
            reload_timer = RELOAD_DURATION

def update_reload():
    global is_reloading, reload_timer, busy, cocked
    if is_reloading:
        reload_timer -= 1
        if reload_timer < 0:
            equipped_item = hotbar_items[player_stats["equipped_slot"]]
            if equipped_item == "pellet shotgun":
                icon_files["pellet shotgun"] = "pellet_shotgun_icon.png"
                player_stats["pellet_shotgun_left_barrel_loaded"] = True
                player_stats["pellet_shotgun_right_barrel_loaded"] = True
                is_reloading = False
                busy = False
                player_stats['pellet_reserve_ammo'] -= 10
            elif equipped_item == "Pistol":
                needed = player_stats["max_pistol_ammo_loaded"] - player_stats["pistol_ammo_loaded"]
                reload_amount = min(needed, player_stats["9mm_reserve_ammo"])
                player_stats["pistol_ammo_loaded"] += reload_amount
                player_stats["9mm_reserve_ammo"] -= reload_amount
                is_reloading = False
                busy = False
            elif equipped_item == "kriss vector & duel deagles":
                needed = player_stats["max_kriss_vector_ammo_loaded"] - player_stats["kriss_vector_ammo_loaded"]
                reload_amount = min(needed, player_stats["9mm_reserve_ammo"])
                player_stats["kriss_vector_ammo_loaded"] += reload_amount
                player_stats["9mm_reserve_ammo"] -= reload_amount
                is_reloading = False
                busy = False
            elif equipped_item == "duel deagles & kriss vector":
                needed = player_stats["max_duel_deagles_ammo_loaded"] - player_stats["duel_deagles_ammo_loaded"]
                reload_amount = min(needed, player_stats[".44_magnum_reserve_ammo"])
                player_stats["duel_deagles_ammo_loaded"] += reload_amount
                player_stats[".44_magnum_reserve_ammo"] -= reload_amount
                is_reloading = False
                busy = False
            elif equipped_item == ".44 magnum":
                needed = player_stats["max_.44_magnum_ammo_loaded"] - player_stats[".44_magnum_ammo_loaded"]
                reload_amount = min(needed, player_stats[".44_magnum_reserve_ammo"])
                player_stats[".44_magnum_ammo_loaded"] += reload_amount
                player_stats[".44_magnum_reserve_ammo"] -= reload_amount
                is_reloading = False
                busy = False
            elif equipped_item == "pump shotgun":
                player_stats["pump_shotgun_ammo_loaded"] += 1
                player_stats["12g_reserve_ammo"] -= 1
                if "shotgun tube reload" in sounds: sounds["shotgun tube reload"].play()
                can_reload_more = (
                    player_stats["pump_shotgun_ammo_loaded"] < player_stats["max_shotgun_ammo_loaded"] and
                    player_stats["12g_reserve_ammo"] > 0
                )
                if "r" in keys_pressed and can_reload_more:
                    reload_timer = 35
                else:
                    is_reloading = False
                    if not cocked:
                        busy = False
                        root.after(500, cock_shotgun)
                    else:
                        busy = False
            elif equipped_item == "ak-47":
                needed = player_stats["max_ak_ammo_loaded"] - player_stats["ak_ammo_loaded"]
                reload_amount = min(needed, player_stats["7.62_reserve_ammo"])
                player_stats["ak_ammo_loaded"] += reload_amount
                player_stats["7.62_reserve_ammo"] -= reload_amount
                is_reloading = False
                busy = False
            elif equipped_item == "auto shotgun":
                needed = player_stats["max_auto_shotgun_ammo_loaded"] - player_stats["auto_shotgun_ammo_loaded"]
                reload_amount = min(needed, player_stats["12g_reserve_ammo"])
                player_stats["auto_shotgun_ammo_loaded"] += reload_amount
                player_stats["12g_reserve_ammo"] -= reload_amount
                is_reloading = False
                busy = False
            elif equipped_item == "dragunov svdk":
                needed = player_stats["max_dragunov_ammo_loaded"] - player_stats["dragunov_ammo_loaded"]
                reload_amount = min(needed, player_stats["7.62_reserve_ammo"])
                player_stats["dragunov_ammo_loaded"] += reload_amount
                player_stats["7.62_reserve_ammo"] -= reload_amount
                is_reloading = False
                busy = False
            elif equipped_item == "pellet assault rifle":
                needed = player_stats["max_pellet_assault_rifle_ammo_loaded"] - player_stats["pellet_assault_rifle_ammo_loaded"]
                reload_amount = min(needed, player_stats["pellet_reserve_ammo"])
                player_stats["pellet_assault_rifle_ammo_loaded"] += reload_amount
                player_stats["pellet_reserve_ammo"] -= reload_amount
                is_reloading = False
                busy = False
            elif equipped_item == "tactical assault rifle":
                needed = player_stats["max_tactical_assault_rifle_ammo_loaded"] - player_stats["tactical_assault_rifle_ammo_loaded"]
                reload_amount = min(needed, player_stats["7.62_reserve_ammo"])
                player_stats["tactical_assault_rifle_ammo_loaded"] += reload_amount
                player_stats["7.62_reserve_ammo"] -= reload_amount
                is_reloading = False
                busy = False
            elif equipped_item == "pellet rifle":
                needed = player_stats["max_pellet_rifle_ammo_loaded"] - player_stats["pellet_rifle_ammo_loaded"]
                reload_amount = min(needed, player_stats["pellet_reserve_ammo"])
                player_stats["pellet_rifle_ammo_loaded"] += reload_amount
                player_stats["pellet_reserve_ammo"] -= reload_amount
                is_reloading = False
                busy = False
            elif equipped_item == ".50 anzio":
                needed = player_stats["max_.50_anzio_ammo_loaded"] - player_stats[".50_anzio_ammo_loaded"]
                reload_amount = min(needed, player_stats[".50_vulcan_reserve_ammo"])
                player_stats[".50_anzio_ammo_loaded"] += reload_amount
                player_stats[".50_vulcan_reserve_ammo"] -= reload_amount
                is_reloading = False
                busy = False
            elif equipped_item == "hunting rifle":
                player_stats["hunting_rifle_ammo_loaded"] += 1
                player_stats["7.62_reserve_ammo"] -= 1
                if "hunting rifle reload" in sounds: sounds["hunting rifle reload"].play()
                can_reload_more = (
                    player_stats["hunting_rifle_ammo_loaded"] < player_stats["max_hunting_rifle_ammo_loaded"] and
                    player_stats["7.62_reserve_ammo"] > 0
                )
                if "r" in keys_pressed and can_reload_more:
                    reload_timer = 35
                else:
                    is_reloading = False
                    root.after(650, finish_rifle_cock)
            elif equipped_item == "pellet revolver":
                player_stats["pellet_revolver_ammo_loaded"] += 1
                player_stats["pellet_reserve_ammo"] -= 1
                if "hunting rifle reload" in sounds: sounds["hunting rifle reload"].play()
                can_reload_more = (
                    player_stats["pellet_revolver_ammo_loaded"] < player_stats["max_pellet_revolver_ammo_loaded"] and
                    player_stats["pellet_reserve_ammo"] > 0
                )
                if "r" in keys_pressed and can_reload_more:
                    reload_timer = 35
                else:
                    is_reloading = False
                    root.after(650, close_revolver)

def get_weapon_choice(prompt, choices, title="UPGRADE WEAPON!"):
    layout = [
        [sg.Text(prompt)],
        [sg.Combo(choices, default_value=choices[0], key="-SELECTION-", readonly=True)],
        [sg.Button("Confirm")]
    ]
    window = sg.Window(title, layout, modal=True)
    event, values = window.read()
    window.close()

    is_paused = False
    if event == "Confirm":
        return values["-SELECTION-"]
    return None

def upgrade_weapon(arena_wave):
    global keys_pressed, is_paused
    is_paused = True
    player_stats["is_firing"] = False
    keys_pressed.clear
    if arena_wave == 5:
        new_primary = get_weapon_choice("What would you like to upgrade your primary to?", primary_weapons_t2)
        new_secondary = get_weapon_choice("What would you like to upgrade your secondary to?", secondary_weapons_t2)
        new_melee = get_weapon_choice("What would you like to upgrade your secondary to?", melee_weapons_t2)
        hotbar_items[0] = new_primary
        hotbar_items[1] = new_secondary
        hotbar_items[2] = new_melee
    elif arena_wave == 10:
        new_primary = get_weapon_choice("What would you like to upgrade your primary to?", primary_weapons_t3)
        new_secondary = get_weapon_choice("What would you like to upgrade your secondary to?", secondary_weapons_t3)
        new_melee = get_weapon_choice("What would you like to upgrade your secondary to?", melee_weapons_t3)
        hotbar_items[0] = new_primary
        hotbar_items[1] = new_secondary
        hotbar_items[2] = new_melee
    elif arena_wave == 20:
        new_primary = get_weapon_choice("What would you like to upgrade your primary to?", primary_weapons_t4)
        new_secondary = get_weapon_choice("What would you like to upgrade your secondary to?", secondary_weapons_t4)
        new_melee = get_weapon_choice("What would you like to upgrade your secondary to?", melee_weapons_t4)
        hotbar_items[0] = new_primary
        hotbar_items[1] = new_secondary
        hotbar_items[2] = new_melee
    is_paused = False

def update_combat_and_entities():
    global zombies, bullets, ground_items, hit_effects, is_music_playing, arena_wave, arena_wave_timer, is_wave_in_progress, noise, last_attack_time, zombie_has_attacked
    player_layer = player_stats["current_layer"]
    update_reload()
    if game_settings.get("world_type") == "Apocalypse":
        if len(zombies) == 0 and len(bosses) == 0 and is_wave_in_progress:
            is_wave_in_progress = False
            upgrade_weapon(arena_wave)
            root.after(5000, start_next_wave)
    if game_settings.get("world_type") == "Arena":
        if len(zombies) == 0 and len(bosses) == 0 and is_wave_in_progress:
            is_wave_in_progress = False
            upgrade_weapon(arena_wave)
    combat_active = False
    boss_fight = False
    for b in bullets[:]:
        b["x"] += b["vx"]
        b["y"] += b["vy"]
        b["life"] -= 1
        hit = False
        for z in zombies[:]:
            if z.get("layer", 0) == b["layer"] and math.hypot(b["x"] - z["x"], b["y"] - z["y"]) < 18:
                z["hp"] -= b["damage"]
                hit_effects.append({"x": b["x"], "y": b["y"], "timer": 5, "color": "#ffeb3b", "layer": b["layer"]})
                hit = True
                if z["hp"] < 0:
                    player_stats["exp"] += 15
                    if player_stats["exp"] > player_stats["max_exp"]:
                        player_stats["exp"] -= player_stats["max_exp"]
                        player_stats["max_health"] += 1
                        player_stats["max_exp"] += 50
                        player_stats["health"] += 1
                    if random.random() < 0.5:
                        if game_settings.get("world_type") == "Arena" or game_settings.get("world_type") == "Apocalypse":
                            loot = random.choice(["airsoft pellets", "Ammo Pack", "First Aid Bandage"])
                        else:
                            loot = random.choice(["Ammo Pack", "First Aid Bandage", "Canned Food", "Water Bottle"])
                        ground_items.append({"x": z["x"], "y": z["y"], "item": loot, "layer": z.get("layer", 0)})
                    zombies.remove(z)
                break
        for z in bosses[:]:
            if z.get("layer", 0) == b["layer"] and math.hypot(b["x"] - z["x"], b["y"] - z["y"]) < 36:
                z["hp"] -= b["damage"]
                hit_effects.append({"x": b["x"], "y": b["y"], "timer": 5, "color": "#ffeb3b", "layer": b["layer"]})
                hit = True
                if z["hp"] < 0:
                    player_stats["exp"] += 100
                    if player_stats["exp"] > player_stats["max_exp"]:
                        player_stats["exp"] -= player_stats["max_exp"]
                        player_stats["max_health"] += 1
                        player_stats["max_exp"] += 50
                        player_stats["health"] += 1
                    if random.random() < 0.5:
                        if game_settings.get("world_type") == "Arena" or game_settings.get("world_type") == "Apocalypse":
                            loot = random.choice(["airsoft pellets", "Ammo Pack", "First Aid Bandage"])
                        else:
                            loot = random.choice(["Ammo Pack", "First Aid Bandage", "Canned Food", "Water Bottle"])
                        ground_items.append({"x": z["x"], "y": z["y"], "item": loot, "layer": z.get("layer", 0)})
                    bosses.remove(z)
                break
        if hit or b["life"] < 0 or is_tile_blocking(b["x"], b["y"], b["layer"]):
            bullets.remove(b)
        
            

    for i, z in enumerate(zombies):
        if z.get("layer", 0) != player_layer:
            continue
            
        dist = math.hypot(player_x - z["x"], player_y - z["y"])
        if dist < (notice_dist + noise):  
            combat_active = True
            
            target_angle = math.atan2(player_y - z["y"], player_x - z["x"])
            move_x = math.cos(target_angle) * z["speed"]
            move_y = math.sin(target_angle) * z["speed"]
            
            sep_x, sep_y = 0.0, 0.0
            MIN_ZOMBIE_DIST = 24.0
            
            for j, other_z in enumerate(zombies):
                if i == j or other_z.get("layer", 0) != z.get("layer", 0):
                    continue
                
                dz_x = z["x"] - other_z["x"]
                dz_y = z["y"] - other_z["y"]
                z_dist = math.hypot(dz_x, dz_y)
                
                if 0 < z_dist < MIN_ZOMBIE_DIST:
                    push_factor = (MIN_ZOMBIE_DIST - z_dist) / MIN_ZOMBIE_DIST
                    sep_x += (dz_x / z_dist) * push_factor * z["speed"]
                    sep_y += (dz_y / z_dist) * push_factor * z["speed"]

            combined_x = move_x + sep_x
            combined_y = move_y + sep_y
            
            mag = math.hypot(combined_x, combined_y)
            if mag > 0:
                final_vx = (combined_x / mag) * z["speed"]
                final_vy = (combined_y / mag) * z["speed"]
            else:
                final_vx, final_vy = 0, 0

            nx = z["x"] + final_vx
            ny = z["y"] + final_vy
            
            if not is_tile_blocking(nx, ny, z.get("layer", 0)):
                z["x"] = nx
                z["y"] = ny
                dist = math.hypot(player_x - z["x"], player_y - z["y"])
                current_time = int(time.time() * 1000)
                
                if dist < 20:
                    if not zombie_has_attacked or current_time > z["last_attack_time"] + 3000:
                        if "zombie attack" in sounds: sounds["zombie attack"].play
                        zombie_has_attacked = True
                        z["last_attack_time"] = current_time
                        player_stats["health"] -= 10 + arena_wave
            else:
                if not is_tile_blocking(z["x"] + final_vx, z["y"], z.get("layer", 0)):
                    z["x"] += final_vx
                elif not is_tile_blocking(z["x"], z["y"] + final_vy, z.get("layer", 0)):
                    z["y"] += final_vy
                else:
                    for test_angle in [target_angle + math.pi/4, target_angle - math.pi/4]:
                        tx = z["x"] + math.cos(test_angle) * (z["speed"] + arena_wave)
                        ty = z["y"] + math.sin(test_angle) * (z["speed"] + arena_wave)
                        if not is_tile_blocking(tx, ty, z.get("layer", 0)):
                            z["x"] = tx
                            z["y"] = ty
                            break
    for i, z in enumerate(bosses):
        if z.get("layer", 0) != player_layer:
            continue
            
        dist = math.hypot(player_x - z["x"], player_y - z["y"])
        if dist < (notice_dist + noise):  
            boss_fight = True
            combat_active = False
            
            target_angle = math.atan2(player_y - z["y"], player_x - z["x"])
            move_x = math.cos(target_angle) * z["speed"]
            move_y = math.sin(target_angle) * z["speed"]
            
            sep_x, sep_y = 0.0, 0.0
            MIN_ZOMBIE_DIST = 24.0
            
            for j, other_z in enumerate(bosses):
                if i == j or other_z.get("layer", 0) != z.get("layer", 0):
                    continue
                
                dz_x = z["x"] - other_z["x"]
                dz_y = z["y"] - other_z["y"]
                z_dist = math.hypot(dz_x, dz_y)
                
                if 0 < z_dist < MIN_ZOMBIE_DIST:
                    push_factor = (MIN_ZOMBIE_DIST - z_dist) / MIN_ZOMBIE_DIST
                    sep_x += (dz_x / z_dist) * push_factor * z["speed"]
                    sep_y += (dz_y / z_dist) * push_factor * z["speed"]

            combined_x = move_x + sep_x
            combined_y = move_y + sep_y
            
            mag = math.hypot(combined_x, combined_y)
            if mag > 0:
                final_vx = (combined_x / mag) * z["speed"]
                final_vy = (combined_y / mag) * z["speed"]
            else:
                final_vx, final_vy = 0, 0

            nx = z["x"] + final_vx
            ny = z["y"] + final_vy
            
            if not is_tile_blocking(nx, ny, z.get("layer", 0)):
                z["x"] = nx
                z["y"] = ny
                dist = math.hypot(player_x - z["x"], player_y - z["y"])
                current_time = int(time.time() * 1000)
                
                if dist < 20:
                    if not zombie_has_attacked or current_time > z["last_attack_time"] + 3000:
                        if "zombie attack" in sounds: sounds["zombie attack"].play
                        zombie_has_attacked = True
                        z["last_attack_time"] = current_time
                        player_stats["health"] -= 20 + arena_wave
            else:
                if not is_tile_blocking(z["x"] + final_vx, z["y"], z.get("layer", 0)):
                    z["x"] += final_vx
                elif not is_tile_blocking(z["x"], z["y"] + final_vy, z.get("layer", 0)):
                    z["y"] += final_vy
                else:
                    for test_angle in [target_angle + math.pi/4, target_angle - math.pi/4]:
                        tx = z["x"] + math.cos(test_angle) * (z["speed"] + arena_wave)
                        ty = z["y"] + math.sin(test_angle) * (z["speed"] + arena_wave)
                        if not is_tile_blocking(tx, ty, z.get("layer", 0)):
                            z["x"] = tx
                            z["y"] = ty
                            break
    if combat_active:
        if not is_music_playing and os.path.exists("combat_music.wav"):
            try:
                pygame.mixer.music.load("combat_music.wav")
                update_music_volume()
                pygame.mixer.music.play(-1)
                is_music_playing = True
            except Exception:
                pass
    elif boss_fight:
        if not is_music_playing and os.path.exists("heavy_boss_music.wav"):
            try:
                pygame.mixer.music.load("heavy_boss_music.wav")
                update_music_volume()
                pygame.mixer.music.play(-1)
                is_music_playing = True
            except Exception:
                pass
    else:
        if is_music_playing:
            try:
                pygame.mixer.music.stop()
            except Exception:
                pass
            is_music_playing = False

    for gi in ground_items[:]:
        if gi.get("layer", 0) == player_layer and math.hypot(player_x - gi["x"], player_y - gi["y"]) < 25:
            if add_item_to_inventory(gi["item"]):
                ground_items.remove(gi)

    for fx in hit_effects[:]:
        fx["timer"] -= 1
        if fx["timer"] < 0:
            hit_effects.remove(fx)

def render_hud():

    if game_settings.get("world_type") == "Arena":
        if is_wave_in_progress:
            world_canvas.create_text(SCREEN_WIDTH // 2, 60, text=f"WAVE {arena_wave}", fill="#ff1744", font=("Impact", 24))
            world_canvas.create_text(SCREEN_WIDTH // 2, 88, text=f"ZOMBIES REMAINING: {len(zombies)}", fill="white", font=("Arial", 10, "bold"))
        else:
            if arena_wave != 0:
                world_canvas.create_text(SCREEN_WIDTH // 2, 55, text=f"WAVE {arena_wave} CLEARED! NEXT BOSS: WAVE {next_boss}", fill="#00e676", font=("Impact", 20))
            btn_x1, btn_y1 = (SCREEN_WIDTH // 2) - 90, 75
            btn_x2, btn_y2 = (SCREEN_WIDTH // 2) + 90, 110
            is_hovered = (btn_x1 < mouse_x < btn_x2 and btn_y1 < mouse_y < btn_y2)
            bg_col = "#388e3c" if is_hovered else "#2e7d32"
            world_canvas.create_rectangle(btn_x1, btn_y1, btn_x2, btn_y2, fill=bg_col, outline="white", width=2)
            world_canvas.create_text(SCREEN_WIDTH // 2, 92, text=f"START WAVE {arena_wave + 1}", fill="white", font=("Arial", 11, "bold"))
    elif game_settings.get("world_type") == "Apocalypse":
        if is_wave_in_progress:
            world_canvas.create_text(SCREEN_WIDTH // 2, 60, text=f"WAVE {arena_wave}", fill="#ff1744", font=("Impact", 24))
            world_canvas.create_text(SCREEN_WIDTH // 2, 88, text=f"ZOMBIES REMAINING: {len(zombies)}", fill="white", font=("Arial", 10, "bold"))
        else:
            if arena_wave != 0:
                world_canvas.create_text(SCREEN_WIDTH // 2, 55, text="MORE ZOMBIES APPROACHING!", fill="#00e676", font=("Impact", 20))
            else: world_canvas.create_text(SCREEN_WIDTH // 2, 55, text="ZOMBIES APPROACHING!", fill="#00e676", font=("Impact", 20))               
    else:
        top_hud_w, top_hud_h = 320, 32
        top_hud_x1 = (SCREEN_WIDTH // 2) - (top_hud_w // 2)
        top_hud_y1 = 10
        top_hud_x2 = top_hud_x1 + top_hud_w
        top_hud_y2 = top_hud_y1 + top_hud_h

        world_canvas.create_rectangle(top_hud_x1, top_hud_y1, top_hud_x2, top_hud_y2, fill="#181818", outline="#4caf50", width=2)

        # Calculate hours and minutes
        raw_hours = int(world_time_seconds // 3600) % 24
        minutes = int((world_time_seconds % 3600) // 60)

        # 12-Hour vs. 24-Hour logic
        if options_config["time_format"] == "12-Hour":
            period = "AM" if raw_hours < 12 else "PM"
            hours_12 = raw_hours % 12
            if hours_12 == 0:
                hours_12 = 12
            time_str = f"DAY {day_count} | {hours_12:02d}:{minutes:02d} {period}"
        else:
            time_str = f"DAY {day_count} | {raw_hours:02d}:{minutes:02d}"

        # Fahrenheit vs. Celsius conversion logic
        temp_f = player_stats['temperature']
        if options_config["temp_unit"] == "Celsius":
            temp_c = (temp_f - 32) * (5 / 9)
            temp_str = f"TEMP: {int(temp_c)}°C"
        else:
            temp_str = f"TEMP: {int(temp_f)}°F"

        world_canvas.create_text(top_hud_x1 + 80, top_hud_y1 + 16, text=time_str, fill="#ff9800", font=("Consolas", 10, "bold"))
        world_canvas.create_text(top_hud_x2 - 70, top_hud_y1 + 16, text=temp_str, fill="#2196f3", font=("Consolas", 10, "bold"))

    if urgent_effects:
        warning_text = " | ".join(urgent_effects)
        hud_center_x = SCREEN_WIDTH // 2
        warning_y = SCREEN_HEIGHT - 120
        world_canvas.create_rectangle(hud_center_x - 140, warning_y - 12, hud_center_x + 140, warning_y + 12, fill="#b71c1c", outline="#ff5252")
        world_canvas.create_text(hud_center_x, warning_y, text=warning_text, fill="white", font=("Arial", 10, "bold"))

    draw_bar(30, SCREEN_HEIGHT - 110, 200, 18, player_stats["health"], player_stats["max_health"], "#d32f2f", label="HEALTH")
    draw_bar(30, SCREEN_HEIGHT - 85, 200, 18, player_stats["stamina"], player_stats["max_stamina"], "#2e7d32", label="STAMINA")
    draw_bar(30, SCREEN_HEIGHT - 60, 200, 12, player_stats["exp"], player_stats["max_exp"], "#1976d2", label="EXP")
    slot_size = 48
    start_x = (SCREEN_WIDTH - (10 * (slot_size + 6))) // 2
    hotbar_y = SCREEN_HEIGHT - 85
    for i in range(10):
        x = start_x + (i * (slot_size + 6))
        is_equipped = (player_stats["equipped_slot"] == i)
        border_col = "#ff9800" if is_equipped else "#555555"
        border_thick = 3 if is_equipped else 1
        bg_col = "#2a2a2a" if is_equipped else "#1c1c1c"
        world_canvas.create_rectangle(x, hotbar_y, x + slot_size, hotbar_y + slot_size, fill=bg_col, outline=border_col, width=border_thick)
        world_canvas.create_text(x + 8, hotbar_y + 10, text=str((i + 1) % 10), fill="#888888", font=("Consolas", 8, "bold"))
        item = hotbar_items[i]
        if item:
            if item in item_icons:
                world_canvas.create_image(x + (slot_size // 2), hotbar_y + (slot_size // 2), image=item_icons[item])
            else:
                world_canvas.create_text(x + (slot_size // 2), hotbar_y + (slot_size // 2), text=item[:6], fill="white", font=("Arial", 7, "bold"))
    bars_y = hotbar_y + slot_size + 8
    bar_width = (10 * (slot_size + 6)) - 6
    if game_settings.get("world_type") == "Open world":
        draw_bar(start_x, bars_y, bar_width / 2 - 5, 12, player_stats["saturation"], 100, "#ff9800", label="SATURATION")
        draw_bar(start_x + (bar_width / 2) + 5, bars_y, bar_width / 2 - 5, 12, player_stats["hydration"], 100, "#0288d1", label="HYDRATION")
    
    equipped = hotbar_items[player_stats["equipped_slot"]]
    if equipped == "pump shotgun":
        ammo_str = f"PUMP SHOTGUN AMMO: {player_stats['pump_shotgun_ammo_loaded']} / {player_stats['12g_reserve_ammo']}"
    elif equipped == "auto shotgun":
        ammo_str = f"AUTO SHOTGUN AMMO: {player_stats['auto_shotgun_ammo_loaded']} / {player_stats['12g_reserve_ammo']}"
    elif equipped == "ak-47":
        ammo_str = f"AK-47 AMMO: {player_stats['ak_ammo_loaded']} / {player_stats['7.62_reserve_ammo']}"
    elif equipped == "dragunov svdk":
        ammo_str = f"DRAGUNOV AMMO: {player_stats['dragunov_ammo_loaded']} / {player_stats['7.62_reserve_ammo']}"
    elif equipped == "m249 lmg":
        ammo_str = f"M249 LMG AMMO: {player_stats['m249_ammo_loaded']} / {player_stats['7.62_reserve_ammo']}"
    elif equipped == "hunting rifle":
        ammo_str = f"HUNTING RIFLE AMMO: {player_stats['hunting_rifle_ammo_loaded']} / {player_stats['7.62_reserve_ammo']}"
    elif equipped == ".50 anzio":
        ammo_str = f".50 ANZIO AMMO: {player_stats['.50_anzio_ammo_loaded']} / {player_stats['.50_vulcan_reserve_ammo']}"
    elif equipped == "Pistol":
        ammo_str = f"PISTOL AMMO: {player_stats['pistol_ammo_loaded']} / {player_stats['9mm_reserve_ammo']}"
    elif equipped == "kriss vector & duel deagles":
        ammo_str = f"KRISS VECTOR AMMO: {player_stats['kriss_vector_ammo_loaded']} / {player_stats['9mm_reserve_ammo']}"
    elif equipped == "duel deagles & kriss vector":
        ammo_str = f"DUEL DEALGE AMMO: {player_stats['duel_deagles_ammo_loaded']} / {player_stats['.44_magnum_reserve_ammo']}"
    elif equipped == ".44 magnum":
        ammo_str = f".44 MAGNUM AMMO: {player_stats['.44_magnum_ammo_loaded']} / {player_stats['.44_magnum_reserve_ammo']}"
    elif equipped == "pellet assault rifle":
        ammo_str = f"PELLET ASSAULT RIFLE AMMO: {player_stats['pellet_assault_rifle_ammo_loaded']} / {player_stats['pellet_reserve_ammo']}"
    elif equipped == "pellet rifle":
        ammo_str = f"PELLET RIFLE AMMO: {player_stats['pellet_rifle_ammo_loaded']} / {player_stats['pellet_reserve_ammo']}"
    elif equipped == "pellet revolver":
        ammo_str = f"PELLET REVOLVER AMMO: {player_stats['pellet_revolver_ammo_loaded']} / {player_stats['pellet_reserve_ammo']}"
    elif equipped == "pellet shotgun":
        if player_stats["pellet_shotgun_left_barrel_loaded"]: left = "loaded"
        else: left = "not loaded"
        if player_stats["pellet_shotgun_right_barrel_loaded"]: right = "loaded"
        else: right = "not loaded"
        ammo_str = f"RIGHT: {right} LEFT: {left} / {player_stats['pellet_reserve_ammo']}"
    elif equipped == "tactical assault rifle":
        ammo_str = f"TACTICAL ASSAULT RIFLE AMMO: {player_stats['tactical_assault_rifle_ammo_loaded']} / {player_stats['7.62_reserve_ammo']}"
    else:
        ammo_str = ""
    string_length = len(ammo_str) * 2
    world_canvas.create_text(SCREEN_WIDTH - (string_length + 120), SCREEN_HEIGHT - 40, text=ammo_str, fill="#ffeb3b", font=("Impact", 16))
    if equipped == "pellet rifle":
        charge_str = f"PELLET RIFLE CHARGE: {player_stats['pellet_rifle_charge']} / {player_stats['max_pellet_rifle_charge']}"
    else:
        charge_str = ""
    world_canvas.create_text(SCREEN_WIDTH - (string_length + 120), SCREEN_HEIGHT - 65, text=charge_str, fill="#ffeb3b", font=("Impact", 16))
    if game_settings.get("world_type") == "Open world":
        world_canvas.create_text(SCREEN_WIDTH - 120, SCREEN_HEIGHT - 70, text=f"FLOOR: {player_stats['current_layer']}", fill="#00e676", font=("Impact", 16))

def render_game_world():
    global camera_x, camera_y, action_timer, active_action_type, search_timer, searching_container
    p_layer = player_stats["current_layer"]
    equipped_item = hotbar_items[player_stats["equipped_slot"]]
    if game_settings.get("world_type") != "Open world":
        if is_zoomed:
            world_mouse_x = mouse_x - (SCREEN_WIDTH // 2)
            world_mouse_y = mouse_y - (SCREEN_HEIGHT // 2)
            camera_x = world_mouse_x * 2
            camera_y = world_mouse_y * 2
        else:
            camera_x = 0
            camera_y = 0
    else:
        if is_zoomed:
            world_mouse_x = mouse_x + (player_x - (SCREEN_WIDTH // 2))
            world_mouse_y = mouse_y + (player_y - (SCREEN_HEIGHT // 2))
            target_cam_x = player_x + (world_mouse_x - player_x) * 0.6
            target_cam_y = player_y + (world_mouse_y - player_y) * 0.6
            camera_x = target_cam_x - (SCREEN_WIDTH // 2)
            camera_y = target_cam_y - (SCREEN_HEIGHT // 2)
        else:
            camera_x = player_x - (SCREEN_WIDTH // 2)
            camera_y = player_y - (SCREEN_HEIGHT // 2)
    min_tx = max(0, int(camera_x // TILE_SIZE))
    max_tx = min(WORLD_TILES_X, int((camera_x + SCREEN_WIDTH) // TILE_SIZE) + 2)
    min_ty = max(0, int(camera_y // TILE_SIZE))
    max_ty = min(WORLD_TILES_Y, int((camera_y + SCREEN_HEIGHT) // TILE_SIZE) + 2)
    
    for fx in hit_effects:
        if fx.get("layer", 0) == p_layer:
            if fx.get("type") == "lightning_chain":
                x1, y1 = fx["x1"] - camera_x, fx["y1"] - camera_y
                x2, y2 = fx["x2"] - camera_x, fx["y2"] - camera_y
                world_canvas.create_line(x1, y1, x2, y2, fill="#00e5ff", width=3)
            else:
                sx = fx["x"] - camera_x
                sy = fx["y"] - camera_y
                world_canvas.create_oval(sx-3, sy-3, sx+3, sy+3, fill=fx.get("color", "#ffeb3b"))
        
    for tx in range(min_tx, max_tx):
        for ty in range(min_ty, max_ty):
            tile = world_grid.get((tx, ty, p_layer))
            if tile:
                sx = (tx * TILE_SIZE) - camera_x
                sy = (ty * TILE_SIZE) - camera_y
                world_canvas.create_rectangle(sx, sy, sx + TILE_SIZE, sy + TILE_SIZE, fill=tile["color"], outline="#111111")

    for t in traders:
        sx = t["x"] - camera_x
        sy = t["y"] - camera_y
        if 0 < sx < SCREEN_WIDTH and 0 < sy < SCREEN_HEIGHT:
            world_canvas.create_rectangle(sx - 20, sy - 20, sx + 20, sy + 20, fill="#1565c0", outline="white", width=2)
            world_canvas.create_text(sx, sy - 28, text=t["name"], fill="#00e676", font=("Arial", 10, "bold"))

    for gi in ground_items:
        if gi.get("layer", 0) == p_layer:
            sx = gi["x"] - camera_x
            sy = gi["y"] - camera_y
            if 0 < sx < SCREEN_WIDTH and 0 < sy < SCREEN_HEIGHT:
                world_canvas.create_oval(sx - 7, sy - 7, sx + 7, sy + 7, fill="#32CD32", outline="#FFFFFF")
    
    for c in loot_containers:
        if c.get("layer", 0) == p_layer:
            sx = c["x"] - camera_x
            sy = c["y"] - camera_y
            if 0 < sx < SCREEN_WIDTH and 0 < sy < SCREEN_HEIGHT:
                world_canvas.create_rectangle(sx - 12, sy - 10, sx + 12, sy + 10, fill="#3e2723" if c["searched"] else "#8d6e63", outline="#d7ccc8")

    for z in zombies:
        if z.get("layer", 0) == p_layer:
            sx = z["x"] - camera_x
            sy = z["y"] - camera_y
            if 0 < sx < SCREEN_WIDTH and 0 < sy < SCREEN_HEIGHT:
                world_canvas.create_oval(sx - 14, sy - 14, sx + 14, sy + 14, fill="#2e7d32", outline="#a5d6a7")
                
    for z in bosses:
        if z.get("layer", 0) == p_layer:
            sx = z["x"] - camera_x
            sy = z["y"] - camera_y
            if 0 < sx < SCREEN_WIDTH and 0 < sy < SCREEN_HEIGHT:
                world_canvas.create_oval(sx - 28, sy - 28, sx + 28, sy + 28, fill="#2e7d32", outline="#a5d6a7")

    for b in bullets:
        if b.get("layer", 0) == p_layer:
            sx = b["x"] - camera_x
            sy = b["y"] - camera_y
            world_canvas.create_line(sx, sy, sx - b["vx"], sy - b["vy"], fill="#ffeb3b", width=3)

    screen_px = player_x - camera_x
    screen_py = player_y - camera_y
    
    # Calculate base aiming angle towards cursor
    world_mouse_x = mouse_x + camera_x
    world_mouse_y = mouse_y + camera_y
    dx = world_mouse_x - player_x
    dy = world_mouse_y - player_y
    aim_angle = math.atan2(dy, dx)
    render_angle = aim_angle
    equipped_item = hotbar_items[player_stats["equipped_slot"]]
    if equipped_item == ".44 magnum":
        render_angle += math.radians(player_stats.get("revolver_spin_angle", 0))
    if equipped_item:
        norm_ang = aim_angle % (2 * math.pi)
        offset_side = -0.3 if (math.pi / 2 < norm_ang < 3 * math.pi / 2) else 0.3
        hold_distance = 38 if equipped_item in ["ak-47", "pump shotgun", "hunting rifle", "pellet assault rifle", "pellet rifle", "tactical assault rifle", ".50 anzio", "dragunov svdk", "auto shotgun"] else 28
        item_x = screen_px + hold_distance * math.cos(aim_angle + offset_side)
        item_y = screen_py + hold_distance * math.sin(aim_angle + offset_side)
        rotated_tk = get_rotated_item_icon(equipped_item, render_angle)
        if rotated_tk:
            world_canvas.create_image(item_x, item_y, image=rotated_tk, anchor="center")
    else:
        line_len = 40
        end_x = screen_px + line_len * math.cos(aim_angle)
        end_y = screen_py + line_len * math.sin(aim_angle)
        world_canvas.create_line(screen_px, screen_py, end_x, end_y, fill="#ff9800", width=2)
    if action_timer > 0:
        if active_action_type == "Knife":
            stab_len = 50
            world_canvas.create_line(screen_px, screen_py, screen_px + stab_len * math.cos(aim_angle), screen_py + stab_len * math.sin(aim_angle), fill="#ff1744", width=5)
        elif active_action_type == "Iron sledgehammer":
            swing_len = 65 
            world_canvas.create_line(screen_px, screen_py, screen_px + swing_len * math.cos(aim_angle), screen_py + swing_len * math.sin(aim_angle), fill="#ff1744", width=5)
        elif active_action_type == "stun baton":
            swing_len = 65 
            world_canvas.create_line(screen_px, screen_py, screen_px + swing_len * math.cos(aim_angle), screen_py + swing_len * math.sin(aim_angle), fill="#ff1744", width=5)
        elif active_action_type in ["Pistol", "ak", "pump shotgun", "hunting rifle", "pellet assault rifle", "auto shotgun"]:
            world_canvas.create_oval(screen_px - 20, screen_py - 20, screen_px + 20, screen_py + 20, outline="#ffeb3b", width=1)
        elif active_action_type == "Punch":
            world_canvas.create_line(screen_px, screen_py, screen_px + 32 * math.cos(aim_angle), screen_py + 32 * math.sin(aim_angle), fill="#ff1744", width=5)
        action_timer -= 1
        if action_timer == 0:
            active_action_type = None
    if search_timer > 0:
        draw_bar(screen_px - 30, screen_py - 35, 60, 8, 30 - search_timer, 30, "#ff9800", label="")
        search_timer -= 1
        if search_timer == 0 and searching_container:
            searching_container["searched"] = True
            for item in searching_container.get("items", []):
                add_item_to_inventory(item)
            searching_container = None
    p_radius = 16
    if custom_player_tk:
        world_canvas.create_image(screen_px, screen_py, image=custom_player_tk)
    else:
        world_canvas.create_oval(screen_px - p_radius, screen_py - p_radius, screen_px + p_radius, screen_py + p_radius, fill="#4caf50", outline="white", width=2)

    curr_tile = get_tile_at(player_x, player_y, p_layer)
    if curr_tile and curr_tile.get("type") == "ladder":
        world_canvas.create_text(screen_px, screen_py - 28, text="Press 'F' to Use Ladder", fill="#00e676", font=("Arial", 9, "bold"))
    if is_reloading:
        draw_bar(screen_px - 30, screen_py - 30, 60, 6, RELOAD_DURATION - reload_timer, RELOAD_DURATION, "#00e676", label="")
        world_canvas.create_text(screen_px, screen_py - 40, text="RELOADING...", fill="#00e676", font=("Arial", 8, "bold"))
    equipped = hotbar_items[player_stats["equipped_slot"]]
    if equipped == "pellet rifle" and player_stats["pellet_rifle_charge"] > 0:
        screen_px = player_x - camera_x
        screen_py = player_y - camera_y
        draw_bar(
            screen_px - 25, screen_py - 45, 
            50, 6, 
            player_stats["pellet_rifle_charge"], 
            player_stats["max_pellet_rifle_charge"], 
            fill_color="#00e676", 
            label=""
        )
    
    if is_zoomed:
        root.config(cursor="none")
        cx, cy = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
        scope_radius = 280
        world_canvas.create_oval(cx - scope_radius, cy - scope_radius, cx + scope_radius, cy + scope_radius, outline="#000000", width=12)
        world_canvas.create_line(cx - scope_radius, cy, cx + scope_radius, cy, fill="#111111", width=2)
        world_canvas.create_line(cx, cy - scope_radius, cx, cy + scope_radius, fill="#111111", width=2)
    else:
        root.config(cursor="")
        render_hud()
# ==========================================
# 5. PAUSE MENU & INVENTORY OVERLAYS
# ==========================================
def is_item_allowed_in_slot(item, slot_index):
    secondary_weapons.append("duel deagles & kriss vector")
    if not item:
        return True
    if slot_index == 0:
        return item in primary_weapons
    elif slot_index == 1:
        return item in secondary_weapons
    elif slot_index ==2:
        return item in melee_weapons
    else:
        # Slots 3-9 only allow items that are NOT weapons
        return item not in primary_weapons and item not in secondary_weapons and item not in melee_weapons

def render_inventory_overlay():
    global slot_hitboxes
    slot_hitboxes.clear()
    world_canvas.create_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, fill="#000000")
    panel_x1, panel_y1 = 200, 100
    panel_x2, panel_y2 = 1080, 620
    world_canvas.create_rectangle(panel_x1, panel_y1, panel_x2, panel_y2, fill="#181818", outline="#4caf50", width=2)
    world_canvas.create_text(panel_x1 + 20, panel_y1 + 30, text="SURVIVOR BACKPACK", font=("Impact", 22), fill="#4caf50", anchor="w")
    
    slot_size = 56
    padding = 10
    start_x = panel_x1 + 40
    start_y = panel_y1 + 70

    # Draw 20 Inventory Slots
    for i in range(20):
        row = i // 5
        col = i % 5
        x = start_x + col * (slot_size + padding)
        y = start_y + row * (slot_size + padding)
        slot_type = "inventory"
        is_selected = (selected_inv_slot == (slot_type, i))
        border_col = "#4caf50" if is_selected else "#444444"
        border_w = 3 if is_selected else 1
        
        world_canvas.create_rectangle(x, y, x + slot_size, y + slot_size, fill="#252525", outline=border_col, width=border_w)
        slot_hitboxes.append((x, y, x + slot_size, y + slot_size, slot_type, i))
        
        item = inventory_items[i]
        if item:
            if item in item_icons:
                world_canvas.create_image(x + slot_size // 2, y + slot_size // 2, image=item_icons[item])
            else:
                world_canvas.create_text(x + slot_size // 2, y + slot_size // 2, text=item[:6], fill="white", font=("Arial", 8, "bold"))

    # Draw Hotbar Assignments (Primary [1], Secondary [2], Melee [3], Utility [4-0])
    hotbar_start_x = panel_x1 + 40
    hotbar_start_y = panel_y1 + 380
    world_canvas.create_text(hotbar_start_x, hotbar_start_y - 15, text="HOTBAR ASSIGNMENTS", font=("Arial", 11, "bold"), fill="#ff9800", anchor="w")
    
    slot_labels = ["PRI", "SEC", "MEL", "4", "5", "6", "7", "8", "9", "0"]

    for i in range(10):
        x = hotbar_start_x + i * (slot_size + 8)
        y = hotbar_start_y
        slot_type = "hotbar"
        is_selected = (selected_inv_slot == (slot_type, i))

        # Color-code slots by restriction type
        if i == 0:
            border_col = "#00e676" if is_selected else "#1b5e20" # Primary Green
        elif i == 1:
            border_col = "#29b6f6" if is_selected else "#01579b" # Secondary Blue
        elif i == 2:
            border_col = "#990030" if is_selected else "#ed1c24" # Melee Red
        else:
            border_col = "#ff9800" if is_selected else "#444444" # Utility Orange

        border_w = 3 if is_selected else 1

        world_canvas.create_rectangle(x, y, x + slot_size, y + slot_size, fill="#252525", outline=border_col, width=border_w)
        world_canvas.create_text(x + 6, y + 10, text=slot_labels[i], fill="#aaaaaa", font=("Consolas", 8, "bold"))
        slot_hitboxes.append((x, y, x + slot_size, y + slot_size, slot_type, i))

        item = hotbar_items[i]
        if item:
            if item in item_icons:
                world_canvas.create_image(x + slot_size // 2, y + slot_size // 2, image=item_icons[item])
            else:
                world_canvas.create_text(x + slot_size // 2, y + slot_size // 2, text=item[:6], fill="white", font=("Arial", 8, "bold"))

    # Item Inspector Panel
    info_x1 = panel_x1 + 400
    info_y1 = panel_y1 + 70
    world_canvas.create_rectangle(info_x1, info_y1, panel_x2 - 40, info_y1 + 280, fill="#111111", outline="#333333")
    world_canvas.create_text(info_x1 + 15, info_y1 + 20, text="ITEM INSPECTOR", font=("Arial", 11, "bold"), fill="#888888", anchor="w")

    if selected_inv_slot:
        stype, sidx = selected_inv_slot
        active_item = hotbar_items[sidx] if stype == "hotbar" else inventory_items[sidx]
        if active_item:
            world_canvas.create_text(info_x1 + 15, info_y1 + 55, text=active_item, font=("Arial", 16, "bold"), fill="white", anchor="w")
            desc = item_descriptions.get(active_item, "No description available.")
            world_canvas.create_text(info_x1 + 15, info_y1 + 95, text=desc, font=("Arial", 10), fill="#aaaaaa", anchor="nw", width=420)
        else:
            world_canvas.create_text(info_x1 + 15, info_y1 + 55, text="Empty Slot", font=("Arial", 14, "italic"), fill="#555555", anchor="w")
    else:
        world_canvas.create_text(info_x1 + 15, info_y1 + 55, text="Select an item to view details...", font=("Arial", 11, "italic"), fill="#555555", anchor="w")

    # Drop and Destroy buttons
    drop_x1, drop_y1 = panel_x2 - 180, panel_y2 - 70
    drop_x2, drop_y2 = panel_x2 - 100, panel_y2 - 20
    world_canvas.create_rectangle(drop_x1, drop_y1, drop_x2, drop_y2, fill="#3a2e1e", outline="#d97706", width=2)
    world_canvas.create_text((drop_x1 + drop_x2) // 2, (drop_y1 + drop_y2) // 2, text="DROP", fill="#f59e0b", font=("Helvetica", 11, "bold"))

    dest_x1, dest_y1 = panel_x2 - 90, panel_y2 - 70
    dest_x2, dest_y2 = panel_x2 - 10, panel_y2 - 20
    world_canvas.create_rectangle(dest_x1, dest_y1, dest_x2, dest_y2, fill="#3a1e1e", outline="#dc2626", width=2)
    world_canvas.create_text((dest_x1 + dest_x2) // 2, (dest_y1 + dest_y2) // 2, text="DESTROY", fill="#ef4444", font=("Helvetica", 11, "bold"))

def render_pause_menu():
    global pause_button_hitboxes
    pause_button_hitboxes.clear()

    world_canvas.create_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, fill="#000000")

    center_x = SCREEN_WIDTH // 2
    center_y = SCREEN_HEIGHT // 2

    world_canvas.create_rectangle(center_x - 180, center_y - 200, center_x + 180, center_y + 180, fill="#181818", outline="#b71c1c", width=2)
    world_canvas.create_text(center_x, center_y - 150, text="GAME PAUSED", font=("Impact", 26), fill="#b71c1c")

    def draw_pause_canvas_button(cy, text, action_tag):
        w, h = 240, 42
        x1, y1 = center_x - (w // 2), cy - (h // 2)
        x2, y2 = center_x + (w // 2), cy + (h // 2)

        is_hovered = (x1 < mouse_x < x2 and y1 < mouse_y < y2)
        bg_col = "#3a3a3a" if is_hovered else "#222222"
        border_col = "#b71c1c" if is_hovered else "#555555"

        world_canvas.create_rectangle(x1, y1, x2, y2, fill=bg_col, outline=border_col, width=2)
        world_canvas.create_text(center_x, cy, text=text, fill="white", font=("Arial", 11, "bold"))
        pause_button_hitboxes.append((x1, y1, x2, y2, action_tag))

    draw_pause_canvas_button(center_y - 70, "RESUME", "resume")
    draw_pause_canvas_button(center_y - 10, "OPTIONS", "options")
    draw_pause_canvas_button(center_y + 50, "SAVE GAME", "save")
    draw_pause_canvas_button(center_y + 110, "MAIN MENU", "main_menu")

def handle_pause_menu_click(cx, cy):
    for x1, y1, x2, y2, action in pause_button_hitboxes:
        if x1 < cx < x2 and y1 < cy < y2:
            if action == "resume":
                toggle_pause()
            elif action == "options":
                show_screen(options_frame)
            elif action == "save":
                save_game_state()
            elif action == "main_menu":
                exit_to_main_menu()
            return

selected_inv_slot = None

def handle_inventory_click(cx, cy):
    global selected_inv_slot, inventory_items, hotbar_items
    
    inv_x1, inv_y1 = 200, 100
    inv_x2, inv_y2 = 1080, 620
    
    # 1. Check Slot Clicks (Selecting / Swapping)
    for x1, y1, x2, y2, stype, sidx in slot_hitboxes:
        if x1 < cx < x2 and y1 < cy < y2:
            if selected_inv_slot is None:
                selected_inv_slot = (stype, sidx)
            else:
                prev_type, prev_idx = selected_inv_slot

                src_item = hotbar_items[prev_idx] if prev_type == "hotbar" else inventory_items[prev_idx]
                dest_item = hotbar_items[sidx] if stype == "hotbar" else inventory_items[sidx]
                
                # Check 1: Can src_item go into the destination slot?
                if stype == "hotbar" and not is_item_allowed_in_slot(src_item, sidx):
                    selected_inv_slot = None
                    return

                # Check 2: Can dest_item go into the source slot?
                if prev_type == "hotbar" and not is_item_allowed_in_slot(dest_item, prev_idx):
                    selected_inv_slot = None
                    return

                # Perform the swap if both validations pass
                if prev_type == "hotbar":
                    hotbar_items[prev_idx] = dest_item
                else:
                    inventory_items[prev_idx] = dest_item
                    
                if stype == "hotbar":
                    hotbar_items[sidx] = src_item
                else:
                    inventory_items[sidx] = src_item
                    
                selected_inv_slot = None
            return

    # Button Coordinates
    drop_x1, drop_y1, drop_x2, drop_y2 = inv_x2 - 180, inv_y2 - 70, inv_x2 - 100, inv_y2 - 20
    dest_x1, dest_y1, dest_x2, dest_y2 = inv_x2 - 90, inv_y2 - 70, inv_x2 - 10, inv_y2 - 20

    # 2. Check DROP Button Click
    if drop_x1 < cx < drop_x2 and drop_y1 < cy < drop_y2:
        if selected_inv_slot is not None:
            stype, sidx = selected_inv_slot
            target_list = hotbar_items if stype == "hotbar" else inventory_items
            item_to_drop = target_list[sidx]
            
            if item_to_drop:
                spawn_dropped_item_in_world(item_to_drop, player_x, player_y)
                target_list[sidx] = ""
                selected_inv_slot = None
        return

    # 3. Check DESTROY Button Click
    if dest_x1 < cx < dest_x2 and dest_y1 < cy < dest_y2:
        if selected_inv_slot is not None:
            stype, sidx = selected_inv_slot
            target_list = hotbar_items if stype == "hotbar" else inventory_items
            
            if target_list[sidx]:
                target_list[sidx] = ""
                selected_inv_slot = None
        return

def spawn_dropped_item_in_world(item, x, y):
    ground_items.append({"x": x + TILE_SIZE, "y": y, "item": item, "layer": player_stats["current_layer"]})

def toggle_pause(event=None):
    global is_paused, is_inventory_open
    if game_running and world_frame.winfo_ismapped():
        if is_inventory_open:
            is_inventory_open = False
        else:
            is_paused = not is_paused

def toggle_inventory(event=None):
    global is_inventory_open, selected_inv_slot
    if game_running and world_frame.winfo_ismapped() and not is_paused:
        is_inventory_open = not is_inventory_open
        selected_inv_slot = None

def exit_to_main_menu():
    global game_running, is_paused, is_inventory_open
    if options_config["music_enabled"] and os.path.exists("main_menu_theme.wav"):
        try:
            pygame.mixer.music.load("main_menu_theme.wav")
            update_music_volume()
            pygame.mixer.music.play(-1)
        except Exception:
            pass
    game_running = False
    is_paused = False
    is_inventory_open = False
    show_screen(menu_frame)

def reset_player_stats():
    global player_x, player_y, is_reloading, reload_timer, busy, cocked, keys_pressed
    global world_time_seconds, day_count
    player_x = 640
    player_y = 360
    is_reloading = False
    reload_timer = 0
    busy = False
    cocked = True
    keys_pressed.clear()
    
    world_time_seconds = 28800  # Reset to 8:00 AM
    day_count = 1

    player_stats["health"] = 100
    player_stats["max_health"] = 100
    player_stats["stamina"] = 100
    player_stats["max_stamina"] = 100
    player_stats["exp"] = 0
    player_stats["max_exp"] = 100
    player_stats["saturation"] = 100
    player_stats["hydration"] = 100
    player_stats["temperature"] = 70
    player_stats["equipped_slot"] = 0
    player_stats["pistol_ammo_loaded"] = 12
    player_stats["9mm_reserve_ammo"] = 36
    player_stats["ak_ammo_loaded"] = 30
    player_stats["7.62_reserve_ammo"] = 90
    player_stats["pump_shotgun_ammo_loaded"] = 8
    player_stats["12g_reserve_ammo"] = 24
    player_stats["hunting_rifle_ammo_loaded"] = 5
    player_stats["current_layer"] = 0
    player_stats["is_firing"] = False

def use_ladder():
    p_layer = player_stats["current_layer"]
    curr_tile = get_tile_at(player_x, player_y, p_layer)
    if curr_tile and curr_tile.get("type") == "ladder":
        tile_above = get_tile_at(player_x, player_y, p_layer + 1)
        if tile_above and tile_above.get("type") == "ladder":
            player_stats["current_layer"] += 1
            return
        
        tile_below = get_tile_at(player_x, player_y, p_layer - 1)
        if tile_below and tile_below.get("type") == "ladder":
            player_stats["current_layer"] -= 1
            return

def update_player_movement():
    if turret_mode:
        return
    global player_x, player_y
    dx, dy = 0, 0
    p_layer = player_stats["current_layer"]

    if "w" in keys_pressed or "up" in keys_pressed:
        dy -= 1
    if "s" in keys_pressed or "down" in keys_pressed:
        dy += 1
    if "a" in keys_pressed or "left" in keys_pressed:
        dx -= 1
    if "d" in keys_pressed or "right" in keys_pressed:
        dx += 1

    if dx != 0 or dy != 0:
        is_sprinting = "shift_l" in keys_pressed or "shift_r" in keys_pressed
        if is_sprinting and player_stats["stamina"] > 0:
            stamina_drain = 0.35
            speed_mult = 1.6
        else:
            stamina_drain = -0.01
            speed_mult = 1.0

        if player_stats["stamina"] > 0:
            player_stats["stamina"] = max(0, player_stats["stamina"] - stamina_drain)
            current_speed = base_player_speed * speed_mult
        else:
            current_speed = base_player_speed * 0.5
            if "EXHAUSTED!" not in urgent_effects:
                urgent_effects.append("EXHAUSTED!")

        if dx != 0 and dy != 0:
            dx *= 0.7071
            dy *= 0.7071

        dx *= current_speed
        dy *= current_speed

        p_radius = 14
        
        if game_settings.get("world_type") != "Open world":
            max_x_bound = SCREEN_WIDTH - 20
            max_y_bound = SCREEN_HEIGHT - 20
        else:
            max_x_bound = WORLD_WIDTH_PX - 20
            max_y_bound = WORLD_HEIGHT_PX - 20

        new_x = player_x + dx
        if dx > 0 and not is_tile_blocking(new_x + p_radius, player_y, p_layer):
            player_x = max(20, min(max_x_bound, new_x))
        elif dx < 0 and not is_tile_blocking(new_x - p_radius, player_y, p_layer):
            player_x = max(20, min(max_x_bound, new_x))

        new_y = player_y + dy
        if dy > 0 and not is_tile_blocking(player_x, new_y + p_radius, p_layer):
            player_y = max(20, min(max_y_bound, new_y))
        elif dy < 0 and not is_tile_blocking(player_x, new_y - p_radius, p_layer):
            player_y = max(20, min(max_y_bound, new_y))

def interact_container():
    global search_timer, searching_container
    if search_timer > 0:
        return
    p_layer = player_stats["current_layer"]
    for c in loot_containers:
        if c.get("layer", 0) == p_layer and not c["searched"] and math.hypot(player_x - c["x"], player_y - c["y"]) < 40:
            searching_container = c
            search_timer = 30  
            break

def on_key_down(event):
    key = event.keysym.lower()
    keys_pressed.add(key)
    if is_reloading or busy:
        return
    if key in ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"]:
        idx = 9 if key == "0" else int(key) - 1
        player_stats["equipped_slot"] = idx
    elif key == "e":
        interact_container()
    elif key == "f":
        use_ladder()
    elif key == "r":
        trigger_reload()

def on_key_up(event):
    keys_pressed.discard(event.keysym.lower())

def on_mouse_move(event):
    global mouse_x, mouse_y
    mouse_x = event.x
    mouse_y = event.y

def cock_shotgun():
    global cocked, busy
    if busy or is_reloading:
        return
    busy = True
    if "pump action cock" in sounds: sounds["pump action cock"].play()
    cocked = True
    root.after(400, clear_busy)

def cock_rifle():
    global cocked, busy
    if busy or is_reloading or cocked:
        return
    busy = True
    if hotbar_items[player_stats["equipped_slot"]] == "hunting rifle":
        if "bolt action" in sounds: sounds["bolt action"].play()
        cocked = True
        root.after(500, clear_busy)
    if hotbar_items[player_stats["equipped_slot"]] == ".50 anzio":
        if "long bolt action" in sounds: sounds["long bolt action"].play()
        cocked = True
        root.after(1000, clear_busy)
def finish_rifle_cock():
    global cocked, busy
    if "bolt close" in sounds: sounds["bolt close"].play()
    cocked = True
    root.after(400, clear_busy)

def close_revolver():
    global cocked, busy
    if "revolver close" in sounds: sounds["revolver close"].play()
    cocked = True
    root.after(400, clear_busy)

def clear_busy():
    global busy
    busy = False

def check_auto_fire():
    current_time = int(time.time() * 1000)
    if player_stats["is_firing"] and not is_reloading and not busy:
        if hotbar_items[player_stats["equipped_slot"]] == "ak-47":
            if current_time - player_stats["last_shot_time"] > player_stats["ak_fire_delay"]:
                if player_stats["ak_ammo_loaded"] > 0:
                    use_equipped_item()
                    player_stats["last_shot_time"] = current_time
                else:
                    trigger_reload()
        elif hotbar_items[player_stats["equipped_slot"]] == "pellet assault rifle":
            if current_time - player_stats["last_shot_time"] > player_stats["ak_fire_delay"]:
                if player_stats["pellet_assault_rifle_ammo_loaded"] > 0:
                    use_equipped_item()
                    player_stats["last_shot_time"] = current_time
                else:
                    trigger_reload()
        elif hotbar_items[player_stats["equipped_slot"]] == "pellet revolver":
            if current_time - player_stats["last_shot_time"] > player_stats["ak_fire_delay"]:
                if player_stats["pellet_revolver_ammo_loaded"] > 0:
                    use_equipped_item()
                    player_stats["last_shot_time"] = current_time
                else:
                    trigger_reload()
        elif hotbar_items[player_stats["equipped_slot"]] == "tactical assault rifle":
            if current_time - player_stats["last_shot_time"] > player_stats["ak_fire_delay"]:
                if player_stats["tactical_assault_rifle_ammo_loaded"] > 0:
                    use_equipped_item()
                    player_stats["last_shot_time"] = current_time
                else:
                    trigger_reload()
        elif hotbar_items[player_stats["equipped_slot"]] == "kriss vector & duel deagles":
            if current_time - player_stats["last_shot_time"] > 100:
                if player_stats["kriss_vector_ammo_loaded"] > 0:
                    use_equipped_item()
                    player_stats["last_shot_time"] = current_time
                else:
                    if player_stats["duel_deagles_ammo_loaded"] > 0:
                        hotbar_items[player_stats["equipped_slot"]] = "duel deagles & kriss vector"
                        if "weapon swap" in sounds: sounds["weapon swap"].play()
                    trigger_reload()
        elif hotbar_items[player_stats["equipped_slot"]] == "duel deagles & kriss vector":
            if current_time - player_stats["last_shot_time"] > 300:
                if player_stats["duel_deagles_ammo_loaded"] > 0:
                    use_equipped_item()
                    player_stats["last_shot_time"] = current_time
                else:
                    if player_stats["kriss_vector_ammo_loaded"] > 0:
                        hotbar_items[player_stats["equipped_slot"]] = "kriss vector & duel deagles"
                        if "weapon swap" in sounds: sounds["weapon swap"].play()
                    trigger_reload()
        elif hotbar_items[player_stats["equipped_slot"]] == "m249 lmg":
            if current_time - player_stats["last_shot_time"] > 150:
                if player_stats["m249_ammo_loaded"] > 0:
                    use_equipped_item()
                    player_stats["last_shot_time"] = current_time
                else:
                    trigger_reload()

def reset_noise():
    global noise
    noise = 0

def use_equipped_item():
    global active_action_type, action_timer, cocked, noise, is_reloading
    slot = player_stats["equipped_slot"]
    item = hotbar_items[slot]
    p_layer = player_stats["current_layer"]
    
    world_mouse_x = mouse_x + camera_x
    world_mouse_y = mouse_y + camera_y
    ang = math.atan2(world_mouse_y - player_y, world_mouse_x - player_x)
    if not is_reloading:
        if item == "pump shotgun":
            if player_stats["pump_shotgun_ammo_loaded"] > 0 and cocked:
                if "shotgun shot" in sounds: sounds["shotgun shot"].play()
                if noise < 500:
                    noise = 500
                    root.after(5000, reset_noise)
                cocked = False
                player_stats["pump_shotgun_ammo_loaded"] -= 1
                active_action_type = "pump shotgun"
                action_timer = 8
                SPREAD_ANGLE = 0.25
                PELLET_SPEED = 12
                for pellets in range(12):
                    spread_offset = random.uniform(-SPREAD_ANGLE / 2, SPREAD_ANGLE / 2)
                    pellet_ang = ang + spread_offset
                    bullets.append({
                        "x": player_x, 
                        "y": player_y, 
                        "vx": math.cos(pellet_ang) * PELLET_SPEED, 
                        "vy": math.sin(pellet_ang) * PELLET_SPEED, 
                        "life": 20, 
                        "damage": 10, 
                        "layer": p_layer
                    })
            elif player_stats["pump_shotgun_ammo_loaded"] > 0 and not cocked:
                if "empty shot" in sounds: sounds["empty shot"].play()
                root.after(500, cock_shotgun)
            else:
                if "empty shot" in sounds: sounds["empty shot"].play()
                cocked = False
                trigger_reload()
        elif item == "auto shotgun":
            if player_stats["auto_shotgun_ammo_loaded"] > 0:
                if "shotgun shot" in sounds: sounds["shotgun shot"].play()
                noise += 500
                root.after(5000, reset_noise)
                player_stats["auto_shotgun_ammo_loaded"] -= 1
                active_action_type = "auto shotgun"
                action_timer = 8
                SPREAD_ANGLE = 0.25
                PELLET_SPEED = 12
                for pellets in range(12):
                    spread_offset = random.uniform(-SPREAD_ANGLE / 2, SPREAD_ANGLE / 2)
                    pellet_ang = ang + spread_offset
                    bullets.append({
                        "x": player_x, 
                        "y": player_y, 
                        "vx": math.cos(pellet_ang) * PELLET_SPEED, 
                        "vy": math.sin(pellet_ang) * PELLET_SPEED, 
                        "life": 20, 
                        "damage": 10, 
                        "layer": p_layer
                    })
            else:
                if "empty shot" in sounds: sounds["empty shot"].play()
                trigger_reload()
        elif item == "Pistol":
            if player_stats["pistol_ammo_loaded"] > 0:
                if "pistol shot" in sounds: sounds["pistol shot"].play()
                if noise < 250:
                    noise = 250
                    root.after(2500, reset_noise)
                player_stats["pistol_ammo_loaded"] -= 1
                active_action_type = "Pistol"
                action_timer = 8
                bullets.append({"x": player_x, "y": player_y, "vx": math.cos(ang) * 12, "vy": math.sin(ang) * 12, "life": 40, "damage": 25, "layer": p_layer})
            else:
                if "empty shot" in sounds: sounds["empty shot"].play()
                trigger_reload()
        elif item == "ak-47":
            if player_stats["ak_ammo_loaded"] > 0:
                if "pistol shot" in sounds: sounds["pistol shot"].play()
                if noise < 400:
                    noise = 400
                    root.after(4000, reset_noise)
                player_stats["ak_ammo_loaded"] -= 1
                active_action_type = "ak"
                action_timer = 8
                bullets.append({"x": player_x, "y": player_y, "vx": math.cos(ang) * 12, "vy": math.sin(ang) * 12, "life": 40, "damage": 20, "layer": p_layer})
            else:
                if "empty shot" in sounds: sounds["empty shot"].play()
                trigger_reload()
        elif item == "kriss vector & duel deagles":
            if player_stats["kriss_vector_ammo_loaded"] > 0:
                if "pistol shot" in sounds: sounds["pistol shot"].play()
                if noise < 250:
                    noise = 250
                    root.after(2500, reset_noise)
                player_stats["kriss_vector_ammo_loaded"] -= 1
                active_action_type = "kriss vector"
                action_timer = 8
                bullets.append({"x": player_x, "y": player_y, "vx": math.cos(ang) * 12, "vy": math.sin(ang) * 12, "life": 40, "damage": 15, "layer": p_layer})
            else:
                if "empty shot" in sounds: sounds["empty shot"].play()
                if player_stats["duel_deagles_ammo_loaded"] > 0:
                    hotbar_items[player_stats["equipped_slot"]] = "duel deagles & kriss vector"
                    if "weapon swap" in sounds: sounds["weapon swap"].play()
                else:
                    trigger_reload()
        elif item == "dragunov svdk":
            if player_stats["dragunov_ammo_loaded"] > 0:
                if is_zoomed:
                    if "hunting rifle shot" in sounds: sounds["hunting rifle shot"].play()
                    if noise < 250:
                        noise = 250
                        root.after(2500, reset_noise)
                    player_stats["dragunov_ammo_loaded"] -= 1
                    active_action_type = "dragunov"
                    action_timer = 8
                    bullets.append({"x": player_x, "y": player_y, "vx": math.cos(ang) * 12, "vy": math.sin(ang) * 12, "life": 100, "damage": 1000, "layer": p_layer})
                else:
                    if "hunting rifle shot" in sounds: sounds["hunting rifle shot"].play()
                    if noise < 250:
                        noise = 250
                        root.after(2500, reset_noise)
                    player_stats["dragunov_ammo_loaded"] -= 1
                    active_action_type = "dragunov"
                    action_timer = 8
                    SPREAD_ANGLE = 0.25
                    spread_offset = random.uniform(-SPREAD_ANGLE / 2, SPREAD_ANGLE / 2)
                    shot_ang = ang + spread_offset
                    bullets.append({
                        "x": player_x, 
                        "y": player_y, 
                        "vx": math.cos(shot_ang) * 16, 
                        "vy": math.sin(shot_ang) * 16, 
                        "life": 50, 
                        "damage": 50, 
                        "layer": p_layer
                    })
            else:
                if "empty shot" in sounds: sounds["empty shot"].play()
                trigger_reload()
        elif item == "m249 lmg":
            if player_stats["m249_ammo_loaded"] > 0:
                if turret_mode:
                    if "pistol shot" in sounds: sounds["pistol shot"].play()
                    if noise < 250:
                        noise = 250
                        root.after(2500, reset_noise)
                    player_stats["m249_ammo_loaded"] -= 1
                    active_action_type = "m249 lmg"
                    action_timer = 8
                    bullets.append({"x": player_x, "y": player_y, "vx": math.cos(ang) * 12, "vy": math.sin(ang) * 12, "life": 60, "damage": 20, "layer": p_layer})
                else:
                    if "pistol shot" in sounds: sounds["pistol shot"].play()
                    if noise < 250:
                        noise = 250
                        root.after(2500, reset_noise)
                    player_stats["m249_ammo_loaded"] -= 1
                    active_action_type = "m249 lmg"
                    action_timer = 8
                    SPREAD_ANGLE = 0.25
                    spread_offset = random.uniform(-SPREAD_ANGLE / 2, SPREAD_ANGLE / 2)
                    shot_ang = ang + spread_offset
                    bullets.append({
                        "x": player_x, 
                        "y": player_y, 
                        "vx": math.cos(shot_ang) * 16, 
                        "vy": math.sin(shot_ang) * 16, 
                        "life": 40, 
                        "damage": 20, 
                        "layer": p_layer
                    })
            else:
                if "empty shot" in sounds: sounds["empty shot"].play()
                trigger_reload()
        elif item == "duel deagles & kriss vector":
            if player_stats["duel_deagles_ammo_loaded"] > 0:
                if "pistol shot" in sounds: sounds["pistol shot"].play()
                if noise < 250:
                    noise = 250
                    root.after(2500, reset_noise)
                player_stats["duel_deagles_ammo_loaded"] -= 1
                active_action_type = "duel deagles"
                action_timer = 8
                bullets.append({"x": player_x, "y": player_y, "vx": math.cos(ang) * 12, "vy": math.sin(ang) * 12, "life": 50, "damage": 40, "layer": p_layer})
            else:
                if "empty shot" in sounds: sounds["empty shot"].play()
                if player_stats["kriss_vector_ammo_loaded"] > 0:
                    hotbar_items[player_stats["equipped_slot"]] = "kriss vector & duel deagles"
                    if "weapon swap" in sounds: sounds["weapon swap"].play()
                else:
                    trigger_reload()
        elif item == ".44 magnum":
            if player_stats[".44_magnum_ammo_loaded"] > 0:
                if "pistol shot" in sounds: sounds["pistol shot"].play()
                if noise < 250:
                    noise = 250
                    root.after(2500, reset_noise)
                player_stats[".44_magnum_ammo_loaded"] -= 1
                active_action_type = ".44 magnum"
                action_timer = 8
                bullets.append({"x": player_x, "y": player_y, "vx": math.cos(ang) * 12, "vy": math.sin(ang) * 12, "life": 50, "damage": 40, "layer": p_layer})
            else:
                if "empty shot" in sounds: sounds["empty shot"].play()
                trigger_reload()
        elif item == "pellet assault rifle":
            if player_stats["pellet_assault_rifle_ammo_loaded"] > 0:
                if "pellet assault rifle fire" in sounds: sounds["pellet assault rifle fire"].play()
                player_stats["pellet_assault_rifle_ammo_loaded"] -= 1
                active_action_type = "pellet assault rifle"
                action_timer = 8
                bullets.append({"x": player_x, "y": player_y, "vx": math.cos(ang) * 12, "vy": math.sin(ang) * 12, "life": 40, "damage": 10, "layer": p_layer})
            else:
                if "empty shot" in sounds: sounds["empty shot"].play()
                trigger_reload()
        elif item == "tactical assault rifle":
            if player_stats["tactical_assault_rifle_ammo_loaded"] > 0:
                if "pistol shot" in sounds: sounds["pistol shot"].play()
                player_stats["tactical_assault_rifle_ammo_loaded"] -= 1
                active_action_type = "tactical assault rifle"
                action_timer = 8
                bullets.append({"x": player_x, "y": player_y, "vx": math.cos(ang) * 12, "vy": math.sin(ang) * 12, "life": 40, "damage": 10, "layer": p_layer})
            else:
                if "empty shot" in sounds: sounds["empty shot"].play()
                trigger_reload()
        elif item == "pellet rifle":
            if player_stats["pellet_rifle_ammo_loaded"] > 0:
                if player_stats["pellet_rifle_charge"] > 50:
                    if "hunting rifle shot" in sounds: sounds["hunting rifle shot"].play()
                elif player_stats["pellet_rifle_charge"] > 20:
                    if "pistol shot" in sounds: sounds["pistol shot"].play()
                else:
                    if "pellet assault rifle fire" in sounds: sounds["pellet assault rifle fire"].play()
                if noise < player_stats["pellet_rifle_charge"] * 5:
                    noise = player_stats["pellet_rifle_charge"] * 5
                    root.after(100, reset_noise)
                base_damage = 5
                charge_pct = player_stats["pellet_rifle_charge"] / player_stats["max_pellet_rifle_charge"]
                damage_multiplier = 1.0 + (1.5 * charge_pct)
                final_damage = base_damage * damage_multiplier
                bullets.append({
                    "x": player_x, 
                    "y": player_y, 
                    "vx": math.cos(ang) * 16,
                    "vy": math.sin(ang) * 16, 
                    "life": 20 + (20 * damage_multiplier), 
                    "damage": final_damage, 
                    "layer": p_layer
                })
                player_stats["pellet_rifle_charge"] = 0.0
                player_stats["pellet_rifle_ammo_loaded"] -= 1
                active_action_type = "pellet rifle"
                action_timer = 8
            else:
                if "empty shot" in sounds: sounds["empty shot"].play()
                trigger_reload()
        elif item == "pellet shotgun":
            if player_stats["pellet_shotgun_left_barrel_loaded"]:
                if "shotgun shot" in sounds: sounds["shotgun shot"].play()
                player_stats["pellet_shotgun_left_barrel_loaded"] = False
                active_action_type = "pellet shotgun"
                action_timer = 8
                SPREAD_ANGLE = 0.25
                PELLET_SPEED = 12
                for pellets in range(5):
                    spread_offset = random.uniform(-SPREAD_ANGLE / 2, SPREAD_ANGLE / 2)
                    pellet_ang = ang + spread_offset
                    bullets.append({
                        "x": player_x, 
                        "y": player_y, 
                        "vx": math.cos(pellet_ang) * PELLET_SPEED, 
                        "vy": math.sin(pellet_ang) * PELLET_SPEED, 
                        "life": 20, 
                        "damage": 7, 
                        "layer": p_layer
                    })
        elif item == "pellet revolver":
            if player_stats["pellet_revolver_ammo_loaded"] > 0:
                if "pistol shot" in sounds: sounds["pistol shot"].play()
                if noise < 150:
                    noise = 150
                    root.after(1500, reset_noise)
                player_stats["pellet_revolver_ammo_loaded"] -= 1
                active_action_type = "pellet revolver"
                action_timer = 8
                bullets.append({"x": player_x, "y": player_y, "vx": math.cos(ang) * 12, "vy": math.sin(ang) * 12, "life": 40, "damage": 15, "layer": p_layer})
            else:
                if "empty shot" in sounds: sounds["empty shot"].play()
                trigger_reload()
        elif item == "hunting rifle":
            if player_stats["hunting_rifle_ammo_loaded"] > 0 and cocked:
                if "hunting rifle shot" in sounds: sounds["hunting rifle shot"].play()
                if noise < 600:
                    noise = 600
                    root.after(6000, reset_noise)
                cocked = False
                player_stats["hunting_rifle_ammo_loaded"] -= 1
                active_action_type = "hunting rifle"
                action_timer = 8
                bullets.append({"x": player_x, "y": player_y, "vx": math.cos(ang) * 12, "vy": math.sin(ang) * 12, "life": 100, "damage": 1000, "layer": p_layer})
            elif player_stats["hunting_rifle_ammo_loaded"] > 0 and not cocked:
                if "empty shot" in sounds: sounds["empty shot"].play()
                root.after(500, cock_rifle)
            else:
                if "empty shot" in sounds: sounds["empty shot"].play()
                trigger_reload()
        elif item == ".50 anzio":
            if player_stats[".50_anzio_ammo_loaded"] > 0 and cocked:
                if "hunting rifle shot" in sounds: sounds["hunting rifle shot"].play()
                if noise < 6000:
                    noise = 6000
                    root.after(60000, reset_noise)
                cocked = False
                player_stats[".50_anzio_ammo_loaded"] -= 1
                active_action_type = "hunting rifle"
                action_timer = 8
                for i in range(5):
                    bullets.append({"x": player_x, "y": player_y, "vx": math.cos(ang) * 12, "vy": math.sin(ang) * 12, "life": 100, "damage": 1000, "layer": p_layer})
            elif player_stats[".50_anzio_ammo_loaded"] > 0 and not cocked:
                if "empty shot" in sounds: sounds["empty shot"].play()
                root.after(500, cock_rifle)
            else:
                if "empty shot" in sounds: sounds["empty shot"].play()
                trigger_reload()
        elif item == "Knife":
            active_action_type = "Knife"
            action_timer = 10
            for z in zombies[:]:
                if z.get("layer", 0) == p_layer and math.hypot(player_x - z["x"], player_y - z["y"]) < 60:
                    z_ang = math.atan2(z["y"] - player_y, z["x"] - player_x)
                    angle_diff = (ang - z_ang + math.pi) % (2 * math.pi) - math.pi
                    if abs(angle_diff) < 1:
                        z["hp"] -= 35
                        hit_effects.append({"x": z["x"], "y": z["y"], "timer": 5, "color": "#d32f2f", "layer": p_layer})
                        if z["hp"] < 0:
                            player_stats["exp"] += 15
                            if player_stats["exp"] > player_stats["max_exp"]:
                                player_stats["exp"] -= player_stats["max_exp"]
                                player_stats["max_health"] += 1
                                player_stats["health"] = player_stats["max_health"]
                            
                            if random.random() < 0.6:
                                if game_settings.get("world_type") != "Open world":
                                    loot = random.choice(["airsoft pellets", "Ammo Pack", "First Aid Bandage"])
                                else:
                                    loot = random.choice(["Ammo Pack", "First Aid Bandage", "Canned Food", "Water Bottle"])
                                ground_items.append({"x": z["x"], "y": z["y"], "item": loot, "layer": z.get("layer", 0)})
                            zombies.remove(z)
        elif item == "Iron sledgehammer":
            active_action_type = "Iron sledgehammer"
            action_timer = 20
            for z in zombies[:]:
                if z.get("layer", 0) == p_layer and math.hypot(player_x - z["x"], player_y - z["y"]) < 60:
                    z_ang = math.atan2(z["y"] - player_y, z["x"] - player_x)
                    angle_diff = (ang - z_ang + math.pi) % (2 * math.pi) - math.pi
                    if abs(angle_diff) < 3:
                        z["hp"] -= 50
                        hit_effects.append({"x": z["x"], "y": z["y"], "timer": 5, "color": "#d32f2f", "layer": p_layer})
                        if z["hp"] < 0:
                            player_stats["exp"] += 15
                            if player_stats["exp"] > player_stats["max_exp"]:
                                player_stats["exp"] -= player_stats["max_exp"]
                                player_stats["max_health"] += 1
                                player_stats["health"] = player_stats["max_health"]
                            
                            if random.random() < 0.6:
                                if game_settings.get("world_type") != "Open world":
                                    loot = random.choice(["airsoft pellets", "Ammo Pack", "First Aid Bandage"])
                                else:
                                    loot = random.choice(["Ammo Pack", "First Aid Bandage", "Canned Food", "Water Bottle"])
                                ground_items.append({"x": z["x"], "y": z["y"], "item": loot, "layer": z.get("layer", 0)})
                            zombies.remove(z)
        elif item == "Water Bottle":
            if player_stats["hydration"] < 100:
                player_stats["hydration"] = min(100, player_stats["hydration"] + 35)
                active_action_type = "Water Bottle"
                action_timer = 12
                hotbar_items[slot] = ""
        elif item == "Canned Food": #food teir 2
            if player_stats["saturation"] < 100:
                mult = 0.5 if player_stats["hydration"] < 20 else 1.0
                food_gain = 40 * mult
                player_stats["saturation"] = min(100, player_stats["saturation"] + food_gain)
                active_action_type = "Canned Food"
                action_timer = 12
                hotbar_items[slot] = ""
        elif item == "scrap cloth": #medical teir 1
            if player_stats["health"] < player_stats["max_health"]:
                player_stats["health"] = min(player_stats["max_health"], player_stats["health"] + 10)
                active_action_type = "First Aid Bandage"
                action_timer = 15
                hotbar_items[slot] = ""
        elif item == "First Aid Bandage": #medical teir 2
            if player_stats["health"] < player_stats["max_health"]:
                player_stats["health"] = min(player_stats["max_health"], player_stats["health"] + 25)
                active_action_type = "First Aid Bandage"
                action_timer = 15
                hotbar_items[slot] = ""
        elif item == "sewing kit": #medical teir 3
            if player_stats["health"] < player_stats["max_health"]:
                player_stats["health"] = min(player_stats["max_health"], player_stats["health"] + 50)
                active_action_type = "First Aid Bandage"
                action_timer = 15
                hotbar_items[slot] = ""
        elif item == "First Aid Kit": #medical teir 4
            if player_stats["health"] < player_stats["max_health"]:
                player_stats["health"] = min(player_stats["max_health"], player_stats["health"] + 100)
                active_action_type = "First Aid Bandage"
                action_timer = 15
                hotbar_items[slot] = ""
        elif item == "airsoft pellets": #ammo teir 1
            player_stats["pellet_reserve_ammo"] += 30
            hotbar_items[slot] = ""
        elif item == "Ammo Pack": #ammo teir 2
            player_stats["9mm_reserve_ammo"] += 20
            player_stats["12g_reserve_ammo"] += 10
            player_stats["7.62_reserve_ammo"] += 25
            player_stats["pellet_reserve_ammo"] += 15
            player_stats[".44_magnum_reserve_ammo"] += 15
            player_stats[".50_vulcan_reserve_ammo"] += random.randint(0, 1)
            hotbar_items[slot] = ""
        elif item == "Hunters sachel": #ammo teir 3
            player_stats["9mm_reserve_ammo"] += 40
            player_stats["12g_reserve_ammo"] += 20
            player_stats["7.62_reserve_ammo"] += 50
            player_stats["pellet_reserve_ammo"] += 20
            player_stats[".44_magnum_reserve_ammo"] += 30
            hotbar_items[slot] = ""
        elif item == "military ammunitions box": #ammo teir 4
            player_stats["9mm_reserve_ammo"] += 200
            player_stats["12g_reserve_ammo"] += 75
            player_stats["12g_reserve_ammo_slugs"] += 30
            player_stats["7.62_reserve_ammo"] += 100
            player_stats[".44_magnum_reserve_ammo"] += 50
            player_stats[".50_vulcan_reserve_ammo"] += 5
            hotbar_items[slot] = ""
        else:
            active_action_type = "Punch"
            action_timer = 6

def on_mouse_scroll(event):
    global turret_mode, is_zoomed
    turret_mode = False
    is_zoomed = False
    if not game_running or not world_frame.winfo_ismapped():
        return
    current_slot = player_stats["equipped_slot"]
    if event.delta > 0 or getattr(event, 'num', None) == 4:
        player_stats["equipped_slot"] = (current_slot - 1) % 10
    elif event.delta < 0 or getattr(event, 'num', None) == 5:
        player_stats["equipped_slot"] = (current_slot + 1) % 10

def update_revolver_spin():
    if player_stats.get("revolver_spin_timer", 0) > 0:
        player_stats["revolver_spin_timer"] -= 1
        player_stats["revolver_spin_angle"] += 24.0
    else:
        player_stats["revolver_spin_angle"] = 0.0

def do_revolver_trickshot():
    global noise, busy, active_action_type, action_timer
    p_layer = player_stats["current_layer"]
    busy = False
    layer_zombies = [z for z in zombies if z.get("layer", 0) == p_layer]
    if layer_zombies:
        closest_zombie = min(
            layer_zombies,
            key=lambda z: (z["x"] - player_x) ** 2 + (z["y"] - player_y) ** 2
        )
        target_angle = math.atan2(closest_zombie["y"] - player_y, closest_zombie["x"] - player_x)
        if "pistol shot" in sounds: 
            sounds["pistol shot"].play()
        if noise < 250:
            noise = 250
            root.after(2500, reset_noise)
        player_stats[".44_magnum_ammo_loaded"] -= 1
        active_action_type = ".44 magnum"
        action_timer = 8
        bullets.append({
            "x": player_x, 
            "y": player_y, 
            "vx": math.cos(target_angle) * 12, 
            "vy": math.sin(target_angle) * 12, 
            "life": 50, 
            "damage": random.randint(10, 40), 
            "layer": p_layer
        })

def hold_right_click(event):
    global active_action_type, action_timer, cocked, noise, is_charging, turret_mode, is_zoomed, busy, auto_shotgun_mode
    
    slot = player_stats["equipped_slot"]
    item = hotbar_items[slot]
    p_layer = player_stats["current_layer"]
    
    world_mouse_x = mouse_x + camera_x
    world_mouse_y = mouse_y + camera_y
    ang = math.atan2(world_mouse_y - player_y, world_mouse_x - player_x)
    
    if game_running and world_frame.winfo_ismapped():
        if busy or is_reloading:
            return
        equipped_item = hotbar_items[player_stats["equipped_slot"]]
        if equipped_item in ["hunting rifle", ".50 anzio", "dragunov svdk"] and cocked:
            is_zoomed = True
        elif equipped_item == "pump shotgun":
            cock_shotgun()
        elif equipped_item == "auto shotgun":
            auto_shotgun_mode = (auto_shotgun_mode % 2) + 1
            if "weapon swap" in sounds:
                sounds["weapon swap"].play()
        elif equipped_item == "ak-47":
            player_stats["is_firing"] = True
            use_equipped_item()
            player_stats["last_shot_time"] = int(time.time() * 1000)
        elif equipped_item == "pellet assault rifle":
            player_stats["is_firing"] = True
            use_equipped_item()
            player_stats["last_shot_time"] = int(time.time() * 1000)
        elif equipped_item == "tactical assault rifle":
            player_stats["is_firing"] = True
            use_equipped_item()
            player_stats["last_shot_time"] = int(time.time() * 1000)
        elif equipped_item == "pellet rifle":
            is_charging = True
        elif equipped_item == "pellet revolver":
            player_stats["is_firing"] = True
            use_equipped_item()
            player_stats["last_shot_time"] = int(time.time() * 1000)
        elif item == "pellet shotgun":
            if player_stats["pellet_shotgun_right_barrel_loaded"]:
                if "shotgun shot" in sounds: sounds["shotgun shot"].play()
                player_stats["pellet_shotgun_right_barrel_loaded"] = False
                active_action_type = "pellet shotgun"
                action_timer = 8
                SPREAD_ANGLE = 0.25
                PELLET_SPEED = 12
                for pellets in range(5):
                    spread_offset = random.uniform(-SPREAD_ANGLE / 2, SPREAD_ANGLE / 2)
                    pellet_ang = ang + spread_offset
                    bullets.append({
                        "x": player_x, 
                        "y": player_y, 
                        "vx": math.cos(pellet_ang) * PELLET_SPEED, 
                        "vy": math.sin(pellet_ang) * PELLET_SPEED, 
                        "life": 20, 
                        "damage": 7, 
                        "layer": p_layer
                    })
        elif item == "kriss vector & duel deagles":
            hotbar_items[player_stats["equipped_slot"]] = "duel deagles & kriss vector"
            if "weapon swap" in sounds: sounds["weapon swap"].play()
        elif item == "duel deagles & kriss vector":
            if "weapon swap" in sounds: sounds["weapon swap"].play()
            hotbar_items[player_stats["equipped_slot"]] = "kriss vector & duel deagles"
        elif item == "m249 lmg":
            if "turret mode toggle" in sounds: sounds["turret mode toggle"].play()
            if turret_mode:
                turret_mode = False
            else:
                turret_mode = True
        elif item == ".44 magnum":
            if player_stats[".44_magnum_ammo_loaded"] > 0 and not busy:
                busy = True
                player_stats["revolver_spin_timer"] = 15
                root.after(200, do_revolver_trickshot)
            else:
                if "empty shot" in sounds: sounds["empty shot"].play()
                trigger_reload()

def release_right_click(event):
    global is_charging, is_zoomed
    equipped = hotbar_items[player_stats["equipped_slot"]]
    if equipped == "pellet rifle" and is_charging:
        is_charging = False
    is_zoomed = False
    if equipped in ["hunting rifle", ".50 anzio"]:
        cock_rifle()
    player_stats["is_firing"] = False

def update_weapon_charging():
    global is_charging
    equipped = hotbar_items[player_stats["equipped_slot"]]
    if equipped == "pellet rifle" and is_charging:
        current = player_stats["pellet_rifle_charge"]
        max_c = player_stats["max_pellet_rifle_charge"]
        player_stats["pellet_rifle_charge"] = min(max_c, current + 1.5)
    elif equipped != "pellet rifle":
        player_stats["pellet_rifle_charge"] = 0.0
        is_charging = False

def execute_stun_baton_attack():
    global player_x, player_y, zombies, hit_effects, sounds
    
    player_layer = player_stats["current_layer"]
    
    # 1. Find primary target (closest zombie within swing range)
    primary_target = None
    min_dist = BATON_MELEE_RANGE
    
    for z in zombies:
        if z.get("layer", 0) == player_layer:
            d = math.hypot(z["x"] - player_x, z["y"] - player_y)
            if d < min_dist:
                min_dist = d
                primary_target = z

    if not primary_target:
        return # No zombie hit

    # 2. Apply Direct Hit Damage
    primary_target["hp"] -= BATON_SWING_DAMAGE
    hit_effects.append({
        "x": primary_target["x"], "y": primary_target["y"], 
        "timer": 4, "color": "#00e5ff", "layer": player_layer
    })
    if "stun baton shock" in sounds:
        sounds["stun baton shock"].play()
    shocked_zombies = [primary_target]
    current_node = primary_target
    for _ in range(MAX_CHAINS - 1):
        next_target = None
        closest_chain_dist = CHAIN_RADIUS
        for z in zombies:
            if z.get("layer", 0) == player_layer and z not in shocked_zombies:
                cdist = math.hypot(z["x"] - current_node["x"], z["y"] - current_node["y"])
                if cdist < closest_chain_dist:
                    closest_chain_dist = cdist
                    next_target = z
        if next_target:
            next_target["hp"] -= CHAIN_DAMAGE
            hit_effects.append({
                "type": "lightning_chain",
                "x1": current_node["x"], "y1": current_node["y"],
                "x2": next_target["x"], "y2": next_target["y"],
                "timer": 6, "layer": player_layer
            })
            shocked_zombies.append(next_target)
            current_node = next_target
        else:
            break

    for z in shocked_zombies:
        if z["hp"] <= 0:
            player_stats["exp"] += 20
            if player_stats["exp"] >= player_stats["max_exp"]:
                player_stats["exp"] -= player_stats["max_exp"]
                player_stats["max_health"] += 1
                player_stats["health"] += 1
            if z in zombies:
                zombies.remove(z)

def start_firing(event):
    equipped = hotbar_items[player_stats["equipped_slot"]]
    if game_running and world_frame.winfo_ismapped():
        if is_paused:
            handle_pause_menu_click(event.x, event.y)
            return
        elif is_inventory_open:
            handle_inventory_click(event.x, event.y)
            return
        if game_settings.get("world_type") == "Arena" and not is_wave_in_progress:
            btn_x1, btn_y1 = (SCREEN_WIDTH // 2) - 90, 75
            btn_x2, btn_y2 = (SCREEN_WIDTH // 2) + 90, 110
            if btn_x1 < event.x < btn_x2 and btn_y1 < event.y < btn_y2:
                start_next_wave()
                return
        if equipped == "stun baton":
            execute_stun_baton_attack()
        elif equipped == "kriss vector & duel deagles":
            player_stats["is_firing"] = True
            use_equipped_item()
            player_stats["last_shot_time"] = int(time.time() * 1000)            
        elif equipped == "duel deagles & kriss vector":
            player_stats["is_firing"] = True
            use_equipped_item()
            player_stats["last_shot_time"] = int(time.time() * 1000)            
        elif equipped == "m249 lmg":
            player_stats["is_firing"] = True
            use_equipped_item()
            player_stats["last_shot_time"] = int(time.time() * 1000)            
        elif equipped == "tactical assault rifle":
            use_equipped_item()
            root.after(100, use_equipped_item)
            root.after(200, use_equipped_item)
        elif equipped == "auto shotgun" and auto_shotgun_mode == 2:
            use_equipped_item()
            root.after(200, use_equipped_item)
        else:
            use_equipped_item()

def stop_firing(event):
    player_stats["is_firing"] = False


def update_survival_stats():
    global urgent_effects, game_running, world_time_seconds, day_count
    urgent_effects.clear()
    
    day_speed_mult = {
        "Slow": 0.15,
        "Normal": 0.25,
        "Fast": 0.50,
        "Very Fast": 1.00
    }.get(game_settings.get("day_speed"), 0.25)

    world_time_seconds += day_speed_mult
    if world_time_seconds > 86400:
        world_time_seconds = 0
        day_count += 1 
    hours = world_time_seconds / 3600.0
    player_stats["temperature"] = 63 + 15 * math.sin((hours - 8) * math.pi / 12)
    if game_settings.get("world_type") == "Open world":
        player_stats["hydration"] = max(0, player_stats["hydration"] - 0.0012)
        player_stats["saturation"] = max(0, player_stats["saturation"] - 0.0003)
    temp_diff = abs(player_stats["temperature"] - 70)
    if temp_diff > 10:
        player_stats["hydration"] = max(0, player_stats["hydration"] - (temp_diff * 0.0003))
    hunger_pct = player_stats["saturation"] / 100.0
    if hunger_pct < 0.5:
        stamina_cap_factor = 0.2 + (hunger_pct / 0.5) * 0.8
        max_stamina_allowed = player_stats["max_stamina"] * stamina_cap_factor
    else:
        max_stamina_allowed = player_stats["max_stamina"]
    if player_stats["stamina"] > max_stamina_allowed:
        player_stats["stamina"] = max_stamina_allowed
    if hunger_pct > 0.6 and player_stats["health"] < player_stats["max_health"]:
        player_stats["health"] = min(player_stats["max_health"], player_stats["health"] + 0.01)
    if not turret_mode: is_moving = any(k in keys_pressed for k in ["w", "a", "s", "d", "up", "down", "left", "right"])
    else: is_moving = any(k in keys_pressed for k in ["w", "a", "s", "d", "up", "down", "left", "right"])
    if not is_moving:
        thirst_pct = player_stats["hydration"] / 100.0
        regen_mult = max(0.2, thirst_pct / 0.5) if thirst_pct < 0.5 else 1.0
        stamina_regen_rate = 0.7 * regen_mult
        if player_stats["stamina"] < max_stamina_allowed:
            player_stats["stamina"] = min(max_stamina_allowed, player_stats["stamina"] + stamina_regen_rate)
    if player_stats["saturation"] == 0:
        player_stats["health"] = max(0, player_stats["health"] - 0.02)
        urgent_effects.append("STARVING!")
    if player_stats["hydration"] < 0:
        player_stats["health"] = max(0, player_stats["health"] - 0.04)
        urgent_effects.append("DEHYDRATED!")
    elif player_stats["hydration"] < 25:
        urgent_effects.append("VERY THIRSTY!")
    if player_stats["saturation"] < 25 and "STARVING!" not in urgent_effects:
        urgent_effects.append("VERY HUNGRY!")
    if player_stats["health"] < 0:
        game_running = False
        player_stats["is_firing"] = False
        if options_config["music_enabled"] and os.path.exists("main_menu_theme.wav"):
            try:
                pygame.mixer.music.load("main_menu_theme.wav")
                update_music_volume()
                pygame.mixer.music.play(-1)
            except Exception:
                pass
        reset_player_stats()
        if game_settings["world_type"] != "Open world":
            arena_score = arena_wave - jumpstart_val
            messagebox.showinfo("YOU DIED", f"you survived {arena_score - 1} waves!")
        else:
            messagebox.showinfo("YOU DIED", f"you survived {day_count} days!")
        exit_to_main_menu()

def start_next_wave():
    global arena_wave, is_wave_in_progress
    if not is_wave_in_progress and len(zombies) == 0:
        arena_wave += 1
        spawn_arena_wave(arena_wave)
        is_wave_in_progress = True

root.bind("<ButtonPress-1>", start_firing)
root.bind("<ButtonRelease-1>", stop_firing)
root.bind("<MouseWheel>", on_mouse_scroll)
root.bind("<Button-4>", on_mouse_scroll)
root.bind("<Button-5>", on_mouse_scroll)
root.bind("<KeyPress>", on_key_down)
root.bind("<KeyRelease>", on_key_up)
root.bind("<Motion>", on_mouse_move)
root.bind("<ButtonPress-3>", hold_right_click)
root.bind("<ButtonRelease-3>", release_right_click)

root.bind("<Escape>", toggle_pause)
root.bind("<Tab>", toggle_inventory)
root.bind("i", toggle_inventory)
root.bind("I", toggle_inventory)

def main_game_loop():
    if game_running and root.winfo_exists():
        if world_frame.winfo_ismapped():
            world_canvas.delete("all")
            
            if not is_paused and not is_inventory_open:
                update_weapon_charging()
                update_survival_stats()
                update_player_movement()
                update_combat_and_entities()
                check_auto_fire()
                update_revolver_spin()

            render_game_world()
            render_hud()

            if is_inventory_open:
                render_inventory_overlay()
            elif is_paused:
                render_pause_menu()
        root.after(16, main_game_loop)

show_screen(menu_frame)
root.mainloop()
