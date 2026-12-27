import pygame, math, random, array, socket, threading, time, json, zlib, inspect
pygame.mixer.pre_init(22050, -16, 1, 512); pygame.init()
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN); SW, SH = screen.get_size(); clock = pygame.time.Clock()
BLACK, BLOOD, CRIMSON, B_RED, D_RED, RUST, WHITE, GRAY = (6,3,4), (115,8,12), (165,16,20), (225,28,34), (72,5,8), (95,28,22), (220,212,212), (55,48,50)
def _verify_integrity():
    try: return zlib.adler32((inspect.getsource(shoot) + inspect.getsource(apply_res_slider)).encode("utf-8")) != 0
    except Exception: return True
CLOTH_COLORS = (("ЗЕЛЕНЫЙ",(45,150,55)),("СИНИЙ",(40,85,200)),("ЖЕЛТЫЙ",(225,200,40)),("КРАСНЫЙ",(200,35,40)),("ФИОЛЕТОВЫЙ",(135,45,185)),("ЧЕРНЫЙ",(25,25,30)),("БЕЛЫЙ",(230,230,235)),("ОРАНЖЕВЫЙ",(225,115,30)),("ГОЛУБОЙ",(60,190,230)),("РОЗОВЫЙ",(225,105,165)),("КОРИЧНЕВЫЙ",(115,70,40)),("СЕРЫЙ",(120,125,130)),("ЛАЙМ",(145,225,45)),("БИРЮЗОВЫЙ",(35,175,160)),("БОРДОВЫЙ",(110,18,28)),("ЗОЛОТОЙ",(215,170,45)),("ХАКИ",(105,110,65)))
HATS = ("ПРИЧЕСКА", "КАСКА", "КЛОУН", "ПРОТИВОГАЗ", "НОВОГОДНЯЯ", "ЧЕРНАЯ ШАПКА")
SKY_COLORS = (("КРОВАВЫЙ",(38,8,10)),("ГОЛУБОЙ",(65,145,225)),("ЧЕРНЫЙ",(8,8,12)),("ФИОЛЕТОВЫЙ",(65,25,105)),("ЗАКАТ",(165,65,35)),("НОЧНОЙ СИНИЙ",(15,25,65)),("ТОКСИЧНЫЙ",(35,95,30)),("БАГРОВЫЙ",(110,12,18)),("ПЕПЕЛЬНЫЙ",(85,85,92)),("ИЗУМРУДНЫЙ",(20,85,65)),("ЯНТАРНЫЙ",(155,105,25)),("ИНДИГО",(35,20,85)),("МАЛИНОВЫЙ",(135,20,65)),("БИРЮЗОВЫЙ",(25,115,125)),("ОХРА",(125,85,40)),("СТАЛЬНОЙ",(55,70,85)),("СУМРАК",(28,22,42)),("АЛЫЙ",(185,22,28)))
vol_music, vol_sfx, music_speed, sky_idx, swap_btns, extra_fire_btn = 0.60, 0.85, 1.0, 0, False, False
player_nick, shirt_idx, pants_idx, hat_idx = "PLAYER_" + str(random.randint(100, 999)), 3, 5, 0
def gen_snd(dur, fn):
    try:
        r = 22050; n = int(r * dur); buf = array.array("h", (0 for _ in range(n))); lp = 0.0
        for i in range(n): lp += 0.55 * (fn(i, i/r, n, r) - lp); buf[i] = max(-32767, min(32767, int(lp)))
        return pygame.mixer.Sound(buffer=buf)
    except Exception: return None
def vocal(t, f0, fe, fm1, fm2, rasp):
    f = f0 + (fe - f0)*(t**0.7) + math.sin(t*38)*18; g = math.tanh(math.sin(2*math.pi*f*t)*3.0)
    fm = math.sin(2*math.pi*fm1*t)*0.45 + math.sin(2*math.pi*fm2*t)*0.30; gr = random.uniform(-1.0,1.0)*rasp*(0.5+0.5*math.sin(t*55))
    return math.tanh((g*0.65 + fm + gr)*2.2)
def _shot_wave(i, t, n, r):
    crack = math.tanh(random.uniform(-1.0, 1.0) * 4.5) * math.exp(-t * 38.0) if t < 0.06 else 0.0
    boom = math.sin(2 * math.pi * (145 * math.exp(-t * 18.0) + 42) * t) * math.exp(-t * 9.5) * 1.1
    return math.tanh((crack * 1.2 + boom + random.uniform(-0.85, 0.85) * math.exp(-t * 6.2) * (0.7 + 0.3 * math.sin(t * 90)) * 0.85) * 2.4) * 31500
SND_SHOT = gen_snd(0.65, _shot_wave)
SND_RELOAD = gen_snd(0.35, lambda i,t,n,r: (math.sin(2*math.pi*(480 if t<0.12 else 740)*t)*0.5 + random.uniform(-0.4,0.4)*math.exp(-t*25))*20000)
SND_EMPTY = gen_snd(0.12, lambda i,t,n,r: (math.sin(2*math.pi*950*t)*0.6)*math.exp(-t*35)*18000)
SND_DIE = gen_snd(0.65, lambda i,t,n,r: (math.tanh((((i*(95-t*55)/r)%1.0)*2-1)*2.5)*(0.6+0.4*math.sin(2*math.pi*22*t))+random.uniform(-0.25,0.25))*math.exp(-t*3.4)*23000)
SND_BUY = gen_snd(0.25, lambda i,t,n,r: (math.sin(2*math.pi*(520 if t<0.1 else 780)*t)*0.7)*math.exp(-t*8)*22000)
SCREAMS = {"shyguy":gen_snd(0.85,lambda i,t,n,r:vocal(t,420,690,950,2100,0.45)*min(1.0,t*16)*math.exp(-t*2.0)*25000),"brute":gen_snd(0.80,lambda i,t,n,r:vocal(t,90,62,480,1150,0.55)*min(1.0,t*12)*math.exp(-t*2.2)*27000),"stalker":gen_snd(0.70,lambda i,t,n,r:vocal(t,680,390,1450,2800,0.60)*min(1.0,t*22)*math.exp(-t*2.7)*23000),"crawler":gen_snd(0.60,lambda i,t,n,r:vocal(t,920,1250,1900,3200,0.70)*min(1.0,t*30)*math.exp(-t*3.2)*22000),"skull":gen_snd(0.75,lambda i,t,n,r:vocal(t,550,280,1100,2400,0.80)*min(1.0,t*18)*math.exp(-t*2.4)*24000),"bio":gen_snd(0.85,lambda i,t,n,r:vocal(t,140,190,620,1300,0.75)*min(1.0,t*14)*math.exp(-t*2.0)*26000),"warden":gen_snd(0.80,lambda i,t,n,r:vocal(t,115,85,400,980,0.40)*min(1.0,t*15)*math.exp(-t*2.1)*27000)}
BGM = None
def rebuild_bgm():
    global BGM
    try:
        if BGM: BGM.stop()
        r = 22050; bt = 0.22 / max(0.4, min(5.0, music_speed))
        p1 = ((82.41,0.5),(82.41,0.5),(164.81,0.5),(82.41,0.5),(82.41,0.5),(146.83,0.5),(82.41,0.5),(82.41,0.5),(130.81,0.5),(82.41,0.5),(82.41,0.5),(116.54,0.5),(82.41,0.5),(82.41,0.5),(123.47,0.5),(130.81,0.5))
        p2 = ((82.41,0.5),(82.41,0.5),(164.81,0.5),(82.41,0.5),(82.41,0.5),(146.83,0.5),(82.41,0.5),(82.41,0.5),(130.81,0.5),(82.41,0.5),(82.41,0.5),(116.54,2.5))
        p3 = ((110.0,0.5),(110.0,0.5),(220.0,0.5),(110.0,0.5),(110.0,0.5),(196.0,0.5),(110.0,0.5),(110.0,0.5),(174.61,0.5),(110.0,0.5),(110.0,0.5),(155.56,0.5),(110.0,0.5),(110.0,0.5),(164.81,0.5),(174.61,0.5))
        p4 = ((123.47,0.5),(123.47,0.5),(185.0,0.5),(116.54,0.5),(116.54,0.5),(174.61,0.5),(98.0,1.0),(87.31,1.0),(82.41,3.0))
        p5 = ((146.83,0.5),(146.83,0.5),(293.66,0.5),(146.83,0.5),(130.81,0.5),(261.63,0.5),(116.54,0.5),(233.08,0.5),(98.0,1.0),(82.41,2.0))
        riff = p1 + p2 + p3 + p4 + p5; tot = int(sum(d*bt for _,d in riff)*r); buf = array.array("h", (0 for _ in range(tot))); pos = 0
        for idx, (f, d) in enumerate(riff):
            ns = int(d*bt*r); palm = (d<=0.5 and f<135)
            for i in range(ns):
                if pos >= tot: break
                t = i/r; env = math.exp(-t*(6.5 if palm else 2.0))
                gtr = math.tanh((math.sin(2*math.pi*f*t)+math.sin(3*math.pi*f*t)*0.7+math.sin(4*math.pi*f*t)*0.5+math.sin(6*math.pi*f*t)*0.25)*(4.5 if palm else 3.4))*env
                bass = math.sin(2*math.pi*(f*0.5)*t)*math.exp(-t*2.8)*0.60
                drm = (math.sin(2*math.pi*(115*math.exp(-t*30))*t)*math.exp(-t*20)*0.85 if idx%2==0 and t<0.13 else 0.0) + ((random.uniform(-0.85,0.85)+math.sin(2*math.pi*180*t)*0.3)*math.exp(-t*22)*0.75 if idx%4==2 and t<0.16 else 0.0)
                buf[pos] = max(-32767, min(32767, int((gtr*0.44+bass*0.30+drm*0.42)*15500))); pos += 1
        BGM = pygame.mixer.Sound(buffer=buf); BGM.set_volume(vol_music); BGM.play(-1)
    except Exception: pass
def apply_volumes():
    if BGM: BGM.set_volume(vol_music)
    for s in (SND_SHOT, SND_RELOAD, SND_EMPTY, SND_DIE, SND_BUY) + tuple(SCREAMS.values()):
        if s: s.set_volume(vol_sfx)
rebuild_bgm(); apply_volumes()
NET_HOST, NET_PORT, NET_TOPIC_SRV, NET_TOPIC_ROOM = "broker.emqx.io", 1883, "retro_doom_v9/servers", "retro_doom_v9/room/"
class GlobalNet:
    def __init__(self):
        self.sock, self.connected, self.lock, self.servers, self.peers = None, False, threading.Lock(), {}, {}
        self.my_id, self.is_host, self.room_id, self.srv_name, self.srv_desc, self.srv_mode, self.srv_traffic, self.active = f"u{random.randint(10000,99999)}", False, "", "Сервер Бойцов", "Выживание против монстров!", "FFA", 15, False
    def _enc_len(self, x):
        out = bytearray()
        while True:
            b = x % 128; x //= 128
            if x > 0: b |= 128
            out.append(b)
            if x == 0: break
        return bytes(out)
    def _mqtt_str(self, s): b = s.encode("utf-8", "ignore"); return len(b).to_bytes(2, "big") + b
    def _pub(self, topic, payload):
        if not self.connected or not self.sock: return
        try:
            vh = self._mqtt_str(topic) + payload.encode("utf-8", "ignore")
            with self.lock: self.sock.sendall(b"\x30" + self._enc_len(len(vh)) + vh)
        except Exception: self.connected = False
    def _sub(self, topic):
        if not self.connected or not self.sock: return
        try:
            vh = b"\x00\x01" + self._mqtt_str(topic) + b"\x00"
            with self.lock: self.sock.sendall(b"\x82" + self._enc_len(len(vh)) + vh)
        except Exception: self.connected = False
    def ensure_thread(self):
        if not self.active: self.active = True; threading.Thread(target=self._loop, daemon=True).start()
    def _loop(self):
        last_hb, buf = 0.0, bytearray()
        while self.active:
            if not self.connected:
                try:
                    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM); s.settimeout(4.0); s.connect((NET_HOST, NET_PORT)); s.settimeout(0.2)
                    vh = self._mqtt_str("MQTT") + b"\x04\x02\x00\x3c" + self._mqtt_str(self.my_id); s.sendall(b"\x10" + self._enc_len(len(vh)) + vh)
                    self.sock, self.connected = s, True; self._sub(NET_TOPIC_SRV)
                    if self.room_id: self._sub(NET_TOPIC_ROOM + self.room_id)
                except Exception: time.sleep(2.0); continue
            try:
                data = self.sock.recv(2048)
                if not data: self.connected = False; continue
                buf.extend(data)
                while len(buf) >= 2:
                    ptype, mult, val, idx = buf[0] >> 4, 1, 0, 1
                    while idx < len(buf):
                        b = buf[idx]; val += (b & 127) * mult; mult *= 128; idx += 1
                        if not (b & 128): break
                    else: break
                    if len(buf) < idx + val: break
                    body = bytes(buf[idx:idx+val]); del buf[:idx+val]
                    if ptype == 3 and len(body) >= 2:
                        tlen = int.from_bytes(body[:2], "big"); self._handle_msg(body[2:2+tlen].decode("utf-8", "ignore"), body[2+tlen:].decode("utf-8", "ignore"))
            except socket.timeout: pass
            except Exception: self.connected = False
            now = time.time()
            if self.connected and now - last_hb > 1.8:
                last_hb = now
                if self.is_host and self.room_id: self._pub(NET_TOPIC_SRV, json.dumps({"id":self.room_id,"name":self.srv_name[:30],"desc":self.srv_desc[:150],"mode":self.srv_mode,"tr":self.srv_traffic,"ts":now}))
                for k in list(self.servers.keys()):
                    if now - self.servers[k].get("ts", 0) > 8.0: del self.servers[k]
                for k in list(self.peers.keys()):
                    if now - self.peers[k].get("ts", 0) > 5.0: del self.peers[k]
    def _handle_msg(self, topic, msg):
        try:
            d = json.loads(msg)
            if topic == NET_TOPIC_SRV: d["ts"] = time.time(); self.servers[d["id"]] = d
            elif topic.startswith(NET_TOPIC_ROOM):
                pid = d.get("pid")
                if pid and pid != self.my_id:
                    if d.get("hit") == self.my_id:
                        global hp, hurt_f
                        if self.srv_mode == "FFA": hp = max(0.0, hp - d.get("dmg", 25)); hurt_f = 10
                    else: d["ts"] = time.time(); self.peers[pid] = d
        except Exception: pass
    def join_room(self, rid, mode="FFA"):
        self.room_id, self.srv_mode = rid, mode; self.peers.clear(); self.ensure_thread()
        if self.connected: self._sub(NET_TOPIC_ROOM + rid)
    def send_state(self, x, y, ang, nick, sh, pn, ht, hit_pid=None, dmg=0):
        if not self.room_id or not self.connected: return
        pkt = {"pid":self.my_id,"x":round(x,2),"y":round(y,2),"a":round(ang,2),"n":nick,"sh":sh,"pn":pn,"ht":ht}
        if hit_pid: pkt["hit"], pkt["dmg"] = hit_pid, dmg
        self._pub(NET_TOPIC_ROOM + self.room_id, json.dumps(pkt))
NET = GlobalNet()
TS = 64; random.seed(42); TEX_SURF = {k: pygame.Surface((TS, TS)) for k in (1,2,3,4,5,6)}
for y in range(TS):
    for x in range(TS):
        n = random.randint(-12, 12); c = max(18, min(125, 74 + n - (24 if y%32==0 or (x+(y//32)*16)%32==0 else 0)))
        if abs(x - y) < 2 and 10 < x < 50: c = 18
        TEX_SURF[1].set_at((x, y), (c, c-2, c-4))
        r, g, b = 92+n, 45+n//2, 32+n//2
        if x in (1,62) or y in (1,62): r, g, b = 38, 22, 18
        if x in (5,58) and y in (5,58): r, g, b = 140, 135, 130
        if (x*7+y)%23 == 0: r, g, b = 65, 28, 18
        TEX_SURF[2].set_at((x, y), (max(10,r), max(8,g), max(8,b)))
        st = max(20, min(115, 65 + n - (20 if y%16==0 or (x+(y//16)*8)%16==0 else 0))); moss = (y > 36 and random.random() < 0.65) or ((x*3+y*5)%19 < 4)
        TEX_SURF[3].set_at((x, y), (int(st*0.55), min(130, int(st*1.15)+22), int(st*0.5)) if moss else (st-4, st, st-6))
        plank = x // 16; wd = max(22, min(120, 78 + n - (35 if x%16==0 else 0) + (plank%2)*8)); broken = (plank == 1 and 24 < y < 44) or (plank == 3 and 10 < y < 28)
        TEX_SURF[4].set_at((x, y), (14, 10, 10) if broken else (wd, int(wd*0.68), int(wd*0.42)))
        if y%16 == 0 or (x + (y//16)*16)%32 == 0: mc = max(25, min(85, 52 + n//2)); TEX_SURF[5].set_at((x, y), (mc, mc-2, mc-4))
        else: br_c = max(30, min(135, 96 + n + ((x//32 + y//16)%2)*10)); TEX_SURF[5].set_at((x, y), (br_c, int(br_c*0.46), int(br_c*0.36)))
        tc = max(18, min(110, 52 + n - (18 if x%32==0 or y%32==0 else 0)))
        TEX_SURF[6].set_at((x, y), (220, 35, 35) if (x in (14,15) and y in (16,17)) else (tc-4, tc, tc+10))
TEX_COLS = {k: [[None]*TS for _ in range(8)] for k in (1,2,3,4,5,6)}
for k in (1,2,3,4,5,6):
    for sh_lvl in range(8):
        bright = int(35 + (sh_lvl / 7.0) * 220); dark_s = TEX_SURF[k].copy(); dark_s.fill((bright, bright, bright), special_flags=pygame.BLEND_RGB_MULT)
        for tx in range(TS): TEX_COLS[k][sh_lvl][tx] = dark_s.subsurface((tx, 0, 1, TS)).copy()
MENU_BG_LOW = pygame.Surface((240, 150))
for ty in range(0, 150, TS):
    for tx in range(0, 240, TS): MENU_BG_LOW.blit(TEX_SURF[5], (tx, ty))
for _ in range(16):
    bx, by = random.randint(12, 228), random.randint(12, 138); pygame.draw.circle(MENU_BG_LOW, (14, 12, 12), (bx, by), random.randint(1, 2)); pygame.draw.circle(MENU_BG_LOW, (36, 32, 30), (bx, by), 3, 1)
for _ in range(7):
    sx, sy = random.randint(20, 220), random.randint(20, 130); pygame.draw.circle(MENU_BG_LOW, (125, 10, 14), (sx, sy), random.randint(3, 6))
    for _ in range(5): pygame.draw.rect(MENU_BG_LOW, (110, 8, 12), (sx + random.randint(-7, 7), sy + random.randint(-6, 8), random.randint(1, 3), random.randint(1, 4)))
MENU_BG_LOW.fill((150, 140, 140), special_flags=pygame.BLEND_RGB_MULT)
SKULL_LOAD = pygame.Surface((96, 96), pygame.SRCALPHA)
pygame.draw.circle(SKULL_LOAD, (215, 205, 195), (48, 40), 28); pygame.draw.rect(SKULL_LOAD, (205, 195, 185), (34, 54, 28, 22)); pygame.draw.circle(SKULL_LOAD, BLACK, (37, 40), 7); pygame.draw.circle(SKULL_LOAD, BLACK, (59, 40), 7)
pygame.draw.circle(SKULL_LOAD, B_RED, (37, 40), 2); pygame.draw.circle(SKULL_LOAD, B_RED, (59, 40), 2); pygame.draw.polygon(SKULL_LOAD, BLACK, ((48, 46), (44, 54), (52, 54)))
for tx in range(36, 62, 5): pygame.draw.line(SKULL_LOAD, BLACK, (tx, 62), (tx, 74), 2)
for _ in range(14): bx, by = random.randint(22, 74), random.randint(18, 76); pygame.draw.circle(SKULL_LOAD, BLOOD, (bx, by), random.randint(2, 5)); pygame.draw.line(SKULL_LOAD, CRIMSON, (bx, by), (bx, by + random.randint(8, 22)), 2)
random.seed()
RAW_BIG = ("222222222222222222222222","200000100000000000300002","201100100333044400305502","201000000003040000000502","200001110000000044400002","200001000066600040000002","233000002000000000055002","200002002001010000050002","200302000001000066000002","200300005500000060004402","200000000000220000000002","222044400000220003330222","200040000660000003000002","201000000600005000001002","201110033300005005501102","200000000000444005000002","200660010100000000003302","200600010000022205000002","200000000055020005044002","203301110050000000040002","200001000000066600000002","200000002200000000220002","200000000000000000000002","222222222222222222222222")
MAP = tuple(tuple(int(c) for c in r) for r in RAW_BIG); MH, MW = len(MAP), len(MAP[0])
FREE_CELLS = [(r+0.5, c+0.5) for r in range(1, MH-1) for c in range(1, MW-1) if MAP[r][c]==0 and math.hypot(r-1.0, c-1.0)>3.2]
DIFFS = ({"name":"ЛЕГКО","dmg":25,"regen":0.5}, {"name":"СРЕДНЕ","dmg":37,"regen":20.0/60.0}, {"name":"СЛОЖНО","dmg":50,"regen":10.0/60.0})
WEAPONS = {"pistol":{"name":"ПИСТОЛЕТ","dmg":34,"cd":8,"mag":11,"price":0},"ak47":{"name":"AK-47","dmg":52,"cd":4,"mag":30,"price":450},"shotgun":{"name":"ДРОБОВИК","dmg":999,"cd":14,"mag":8,"price":800}}
MON_KINDS = ("shyguy","brute","stalker","crawler","skull","bio","warden")
diff_idx, sens_mult, traffic_count, coins, res_slider, target_pixels = 1, 1.0, 18, 0, 0.52, 144000
bought_weap, cur_weap, ammo_in_mag, reload_timer = "pistol", "pistol", 11, 0.0
ui_state, prev_state, selected_srv_id, loading_until, pending_room, active_input = "menu", "menu", None, 0.0, None, None
W, H = 480, 300; canvas = pygame.Surface((W, H)); bg_cache = hurt_ov = None
px, py, p_angle, hp, kills, shoot_t, hurt_f, walk_bob = 1.5, 1.5, 0.0, 100.0, 0, 0, 0, 0.0
enemies, parts, puddles = [], [], []
def rebuild_bg_cache():
    global bg_cache; bg_cache = pygame.Surface((W, H)); sr, sg, sb = SKY_COLORS[sky_idx][1]
    for y in range(H // 2):
        sd = max(0.15, 1.0 - ((H//2 - y) / max(1, H//2)) * 0.85)
        pygame.draw.line(bg_cache, (int(sr*sd), int(sg*sd), int(sb*sd)), (0, y), (W, y))
        pygame.draw.line(bg_cache, (int(42*sd), int(22*sd), int(20*sd)), (0, H-1-y), (W, H-1-y))
def apply_res_slider(val):
    global res_slider, target_pixels, W, H, canvas, hurt_ov
    res_slider = max(0.0, min(1.0, val)); target_pixels = int(10 ** (2.0 + res_slider * 6.0)); eff_px = min(576000, max(100, target_pixels))
    H = max(8, int(math.sqrt(eff_px / 1.6))); W = max(13, int(H * 1.6)); canvas = pygame.Surface((W, H)); rebuild_bg_cache()
    hurt_ov = pygame.Surface((W, H), pygame.SRCALPHA); hurt_ov.fill((175, 0, 0, 110))
apply_res_slider(0.52)
def fmt_px(n): return f"{n/1000000:.1f} МЛН ПИКС" if n >= 1000000 else (f"{n//1000}K ПИКС" if n >= 1000 else f"{n} ПИКС")
def can_move(nx, ny, m=0.22):
    for ox in (-m, m):
        for oy in (-m, m):
            ix, iy = int(nx+ox), int(ny+oy)
            if ix<0 or iy<0 or ix>=MH or iy>=MW or MAP[ix][iy]!=0: return False
    return True
def sync_traffic():
    alive = [e for e in enemies if e["hp"] > 0]
    while len(alive) < traffic_count:
        ex, ey = random.choice(FREE_CELLS); k = random.choice(MON_KINDS); hm = 130 if k in ("brute","warden") else (95 if k in ("shyguy","bio") else 70)
        e = {"x":ex,"y":ey,"k":k,"hp":hm,"fl":0.0,"dis":0.0,"w":[],"ang":False,"an":random.uniform(0,6.28),"cd":0.0}; enemies.append(e); alive.append(e)
    while len(alive) > traffic_count: enemies.remove(alive.pop())
def start_new_game(room_id="", mode="FFA", tr_ov=None):
    global px, py, p_angle, hp, kills, cur_weap, bought_weap, ammo_in_mag, reload_timer, traffic_count, ui_state
    px, py, p_angle, hp, kills = 1.5, 1.5, 0.0, 100.0, 0; cur_weap = bought_weap; bought_weap = "pistol"; ammo_in_mag = WEAPONS[cur_weap]["mag"]; reload_timer = 0.0
    if tr_ov is not None: traffic_count = tr_ov
    parts.clear(); puddles.clear(); enemies.clear(); sync_traffic()
    if room_id: NET.join_room(room_id, mode)
    else: NET.room_id = ""; NET.is_host = False
    ui_state = "game"
MON_SPRITES = {}
def _build_monster_sprites():
    for k in MON_KINDS:
        for st in (0, 1):
            s = pygame.Surface((96, 128), pygame.SRCALPHA)
            if k == "shyguy":
                sk, sh, bl = (232,222,224), (155,142,146), (155,12,16); pygame.draw.rect(s, sh, (32,74-st*4,11,52)); pygame.draw.rect(s, sk, (53,74+st*4,11,52)); pygame.draw.ellipse(s, sk, (30,32,36,48))
                for ry in range(38,66,6): pygame.draw.line(s, sh, (34,ry), (62,ry), 2)
                pygame.draw.rect(s, sk, (18,34+st*6,10,66)); pygame.draw.rect(s, sk, (68,34-st*6,10,66)); pygame.draw.rect(s, bl, (18,86+st*6,10,14)); pygame.draw.rect(s, bl, (68,86-st*6,10,14))
                pygame.draw.ellipse(s, sk, (34,4,28,30)); pygame.draw.circle(s, BLACK, (41,15), 4); pygame.draw.circle(s, BLACK, (55,15), 4); pygame.draw.ellipse(s, BLACK, (42,21,12,13))
            elif k in ("brute", "warden"):
                c1 = (155,42,38) if k=="brute" else (58,66,78); c2 = (102,22,22) if k=="brute" else (34,40,48); ey = (255,200,35) if k=="brute" else (235,40,45)
                pygame.draw.rect(s, c2, (22,84-st*3,20,44)); pygame.draw.rect(s, c2, (54,84+st*3,20,44)); pygame.draw.rect(s, c1, (16,32,64,56), border_radius=6); pygame.draw.rect(s, c2, (22,38,22,18)); pygame.draw.rect(s, c2, (52,38,22,18))
                pygame.draw.rect(s, c1, (4,34,12,52)); pygame.draw.rect(s, (115,120,130), (80,34,14,56)); pygame.draw.rect(s, c1, (30,8,36,26), border_radius=4); pygame.draw.rect(s, ey, (36,16,7,5)); pygame.draw.rect(s, ey, (53,16,7,5))
            elif k in ("stalker", "crawler"):
                cb = (48,38,52) if k=="stalker" else (92,66,46); ce = (255,35,45) if k=="stalker" else (140,255,60); oy = 36 if k=="crawler" else 0; pygame.draw.ellipse(s, cb, (16,22+oy,64,62))
                for lx in (8,20,68,80): pygame.draw.line(s, cb, (48,52+oy), (lx,118-st*4), 6)
                for ex, ey in ((36,38+oy),(56,38+oy),(41,46+oy),(51,46+oy)): pygame.draw.circle(s, ce, (ex,ey), 3)
            elif k == "skull": pygame.draw.circle(s, (235,75,20), (48,56+st*3), 36); pygame.draw.circle(s, (215,198,175), (48,58+st*3), 24); pygame.draw.circle(s, BLACK, (39,56+st*3), 6); pygame.draw.circle(s, BLACK, (57,56+st*3), 6)
            else: pygame.draw.rect(s, (62,28,32), (26,82-st*3,16,46)); pygame.draw.rect(s, (62,28,32), (54,82+st*3,16,46)); pygame.draw.ellipse(s, (88,42,46), (20,24,56,66)); pygame.draw.circle(s, (195,24,30), (48,52), 14)
            MON_SPRITES[(k, st)] = s
_build_monster_sprites()
def draw_m(e, sx, yt, sw, sh, sd):
    if sw < 2 or sh < 4: return
    base = MON_SPRITES[(e["k"], 1 if math.sin(e["an"]) > 0 else 0)]
    if e["dis"] > 0: sk = int(sh * e["dis"]); yt += sk; sh = max(2, sh - sk)
    spr = pygame.transform.scale(base, (max(2, int(sw)), max(2, int(sh))))
    if e["fl"] > 0: spr = spr.copy(); spr.fill((255,160,160), special_flags=pygame.BLEND_RGB_ADD)
    elif sd < 0.92: br = max(35, int(sd*255)); spr = spr.copy(); spr.fill((br,br,br), special_flags=pygame.BLEND_RGB_MULT)
    x0 = int(sx - sw // 2); canvas.blit(spr, (x0, int(yt))); hsz = max(1, int(sw // 14))
    for w in e["w"]:
        hx, hy = x0 + int(sw * w["rx"]), int(yt) + int(sh * w["ry"]); dl = min(max(2, int(sh * w["dr"])), max(2, int(yt) + int(sh) - hy))
        pygame.draw.rect(canvas, (int(175*sd),int(12*sd),int(16*sd)), (hx, hy, max(1,hsz//2), dl)); pygame.draw.rect(canvas, (int(20*sd),int(3*sd),int(5*sd)), (hx-hsz//3, hy-hsz//3, hsz, hsz))
def draw_peer_player(p, sx, yt, sw, sh, sd):
    if sw < 3 or sh < 6: return
    x0 = int(sx - sw // 2); cx = int(sx); sh_c = tuple(max(15, int(c*sd)) for c in CLOTH_COLORS[p.get("sh",3)%len(CLOTH_COLORS)][1]); pn_c = tuple(max(15, int(c*sd)) for c in CLOTH_COLORS[p.get("pn",5)%len(CLOTH_COLORS)][1]); sk_c = (int(215*sd), int(175*sd), int(145*sd))
    pygame.draw.rect(canvas, pn_c, (x0+int(sw*0.24), yt+int(sh*0.56), max(1,int(sw*0.22)), int(sh*0.44))); pygame.draw.rect(canvas, pn_c, (x0+int(sw*0.54), yt+int(sh*0.56), max(1,int(sw*0.22)), int(sh*0.44))); pygame.draw.rect(canvas, sh_c, (x0+int(sw*0.20), yt+int(sh*0.24), max(2,int(sw*0.60)), int(sh*0.34)))
    hw, hh = max(2, int(sw*0.34)), int(sh*0.18); pygame.draw.rect(canvas, sk_c, (cx-hw//2, yt+int(sh*0.06), hw, hh)); ht = p.get("ht", 0)
    if ht == 1: pygame.draw.rect(canvas, (235,195,25), (cx-int(hw*0.65), yt+int(sh*0.02), int(hw*1.3), max(2,hh//2)))
    elif ht == 2: pygame.draw.polygon(canvas, (220,35,165), ((cx-hw//2,yt+int(sh*0.07)),(cx+hw//2,yt+int(sh*0.07)),(cx,yt-int(sh*0.05))))
    elif ht == 3: pygame.draw.rect(canvas, (55,65,55), (cx-hw//2, yt+int(sh*0.06), hw, hh))
    elif ht == 4: pygame.draw.polygon(canvas, (215,25,30), ((cx-hw//2,yt+int(sh*0.07)),(cx+hw//2,yt+int(sh*0.07)),(cx+hw//4,yt-int(sh*0.05))))
    elif ht == 5: pygame.draw.rect(canvas, (18,18,22), (cx-int(hw*0.55), yt+int(sh*0.02), int(hw*1.1), max(2,hh//2)))
    if H >= 60: nt = pygame.font.SysFont(None, max(10, int(sh*0.14))).render(str(p.get("n","PLAYER")), True, WHITE); canvas.blit(nt, nt.get_rect(center=(cx, max(4, yt-int(sh*0.08)))))
def render_doom():
    canvas.blit(bg_cache, (0, 0)); fov = math.pi / 3; ray_step = max(1, W // 320); z_buf = [20.0] * W
    for x in range(0, W, ray_step):
        ra = (p_angle - fov/2) + (x / W) * fov; rdx, rdy = math.cos(ra), math.sin(ra); mx_i, my_i = int(px), int(py)
        ddx = abs(1.0 / rdx) if abs(rdx) > 1e-6 else 1e9; ddy = abs(1.0 / rdy) if abs(rdy) > 1e-6 else 1e9
        sx_i, sdx = (-1, (px - mx_i)*ddx) if rdx < 0 else (1, (mx_i + 1.0 - px)*ddx); sy_i, sdy = (-1, (py - my_i)*ddy) if rdy < 0 else (1, (my_i + 1.0 - py)*ddy); hit = side = 0
        for _ in range(28):
            if sdx < sdy: sdx += ddx; mx_i += sx_i; side = 0
            else: sdy += ddy; my_i += sy_i; side = 1
            if 0 <= mx_i < MH and 0 <= my_i < MW:
                if MAP[mx_i][my_i] > 0: hit = MAP[mx_i][my_i]; break
            else: break
        if hit > 0:
            perp = (sdx - ddx) if side == 0 else (sdy - ddy); cd = max(0.1, perp * math.cos(ra - p_angle))
            for k in range(x, min(W, x + ray_step)): z_buf[k] = cd
            wx_u = (py + perp * rdy) if side == 0 else (px + perp * rdx); wx_u -= math.floor(wx_u); tx = int(wx_u * TS) % TS; wh = max(1, int(H / cd)); y0 = H // 2 - wh // 2
            sh_lvl = int(max(0.0, min(1.0, (1.0 - cd / 14.5) * (0.72 if side == 1 else 1.0))) * 7); canvas.blit(pygame.transform.scale(TEX_COLS[hit][sh_lvl][tx], (ray_step, wh)), (x, y0))
    for pd in puddles:
        dx, dy = pd["x"]-px, pd["y"]-py; dist = math.hypot(dx, dy)
        if 0.25 < dist < 12.0:
            ang = (math.atan2(dy,dx)-p_angle+math.pi)%(2*math.pi)-math.pi
            if abs(ang) < fov*0.75:
                sx = int((0.5+ang/fov)*W)
                if 0<=sx<W and dist<z_buf[sx]: pw = max(2, int((pd["r"]*W)/dist)); pygame.draw.ellipse(canvas, BLOOD, (sx-pw//2, int(H//2+(H*0.48)/dist)-pw//8, pw, max(1,pw//4)))
    ents = [(math.hypot(e["x"]-px, e["y"]-py), "m", e) for e in enemies if e["hp"] > 0 or e["dis"] < 0.85]
    if NET.room_id: ents += [(math.hypot(p["x"]-px, p["y"]-py), "p", p) for p in list(NET.peers.values())]
    ents.sort(key=lambda item: item[0], reverse=True)
    for dist, kind, obj in ents:
        if 0.25 < dist <= 15.0:
            ang = (math.atan2(obj["y"]-py, obj["x"]-px)-p_angle+math.pi)%(2*math.pi)-math.pi
            if abs(ang) < fov*0.75:
                sx = int((0.5+ang/fov)*W)
                if 0 <= sx < W and dist < z_buf[sx]:
                    sd = max(0.15, 1.0 - dist/13.5)
                    if kind == "m": hm = 1.05 if obj["k"]=="shyguy" else (0.95 if obj["k"] in ("brute","warden") else 0.78); wm = 0.52 if obj["k"]=="shyguy" else (0.78 if obj["k"] in ("brute","warden") else 0.68); sh = min(H, int(H/dist*hm)); draw_m(obj, sx, H//2+int(H/dist*0.12)-sh//2, int(sh*wm), sh, sd)
                    else: sh = min(H, int(H/dist*0.95)); draw_peer_player(obj, sx, H//2+int(H/dist*0.12)-sh//2, int(sh*0.55), sh, sd)
    for pt in parts:
        dist = math.hypot(pt["x"]-px, pt["y"]-py); ang = (math.atan2(pt["y"]-py, pt["x"]-px)-p_angle+math.pi)%(2*math.pi)-math.pi
        if abs(ang)<fov*0.75 and dist>0.2:
            sx = int((0.5+ang/fov)*W)
            if 0<=sx<W and dist<z_buf[sx]: ps = max(1, int((pt["sz"]*W)/dist)); pygame.draw.rect(canvas, pt["col"], (sx, int(H//2+pt["z"]*(H/dist)), ps, ps))
def start_reload():
    global reload_timer
    if reload_timer <= 0.0 and ammo_in_mag < WEAPONS[cur_weap]["mag"]: reload_timer = 3.0; (SND_RELOAD and SND_RELOAD.play())
def shoot():
    global shoot_t, kills, coins, ammo_in_mag
    w_info = WEAPONS[cur_weap]
    if shoot_t > 0 or reload_timer > 0.0: return
    if ammo_in_mag <= 0: (SND_EMPTY and SND_EMPTY.play()); start_reload(); return
    ammo_in_mag -= 1; shoot_t = w_info["cd"]; (SND_SHOT and SND_SHOT.play())
    if ammo_in_mag == 0: start_reload()
    if NET.room_id and NET.srv_mode == "FFA":
        best_pd, hit_pid = 11.5, None
        for pid, p in list(NET.peers.items()):
            dist = math.hypot(p["x"]-px, p["y"]-py); ang = (math.atan2(p["y"]-py, p["x"]-px)-p_angle+math.pi)%(2*math.pi)-math.pi
            if abs(ang) < 0.20 and dist < best_pd: best_pd, hit_pid = dist, pid
        if hit_pid: NET.send_state(px, py, p_angle, player_nick, shirt_idx, pants_idx, hat_idx, hit_pid=hit_pid, dmg=min(100, w_info["dmg"]))
    be, bd, ba = None, 11.5, 0.0
    for e in enemies:
        if e["hp"]>0:
            dist = math.hypot(e["x"]-px, e["y"]-py); ang = (math.atan2(e["y"]-py, e["x"]-px)-p_angle+math.pi)%(2*math.pi)-math.pi
            if abs(ang)<0.22 and dist<bd: be, bd, ba = e, dist, ang
    if be:
        be["hp"] -= (999 if cur_weap == "shotgun" else max(18, int(w_info["dmg"] - bd*1.5))); be["fl"] = 0.15; be["w"].append({"rx":max(0.30,min(0.70,0.5-ba*1.4+random.uniform(-0.06,0.06))),"ry":random.uniform(0.28,0.65),"dr":0.03})
        for _ in range(24): parts.append({"x":be["x"]+random.uniform(-0.14,0.14),"y":be["y"]+random.uniform(-0.14,0.14),"z":random.uniform(-0.22,0.15),"vx":random.uniform(-0.035,0.035),"vy":random.uniform(-0.035,0.035),"vz":random.uniform(-0.015,0.025),"sz":random.uniform(0.008,0.022),"col":random.choice((BLOOD,CRIMSON,B_RED,D_RED)),"life":random.uniform(0.35,0.65)})
        puddles.append({"x":be["x"]+random.uniform(-0.25,0.25),"y":be["y"]+random.uniform(-0.25,0.25),"r":random.uniform(0.25,0.55)})
        if len(puddles) > 60: puddles.pop(0)
        if be["hp"]>0: be["ang"] = True; (SCREAMS.get(be["k"]) and SCREAMS[be["k"]].play())
        else: kills += 1; coins += 10; (SND_DIE and SND_DIE.play())
def draw_retro_btn(surf, rect, fill_c, border_c):
    pygame.draw.rect(surf, BLACK, rect.move(4, 4)); pygame.draw.rect(surf, fill_c, rect); pygame.draw.rect(surf, border_c, rect, 3)
    for cx, cy in ((rect.left,rect.top),(rect.right-4,rect.top),(rect.left,rect.bottom-4),(rect.right-4,rect.bottom-4)): pygame.draw.rect(surf, BLACK, (cx, cy, 4, 4))
def get_ui_rects(sw, sh):
    bw = int(sw * 0.20); r_nick = pygame.Rect(sw//2 - int(sw*0.22), int(sh*0.24), int(sw*0.44), int(sh*0.09))
    r_diff = (pygame.Rect(sw//2-int(bw*1.6), int(sh*0.42), bw, int(sh*0.10)), pygame.Rect(sw//2-bw//2, int(sh*0.42), bw, int(sh*0.10)), pygame.Rect(sw//2+int(bw*0.6), int(sh*0.42), bw, int(sh*0.10)))
    r_play = pygame.Rect(sw//2 - int(sw*0.18), int(sh*0.55), int(sw*0.36), int(sh*0.12)); r_shop = pygame.Rect(sw//2 - int(sw*0.42), int(sh*0.71), int(sw*0.19), int(sh*0.11)); r_ward = pygame.Rect(sw//2 - int(sw*0.21), int(sh*0.71), int(sw*0.19), int(sh*0.11)); r_mult = pygame.Rect(sw//2 + int(sw*0.02), int(sh*0.71), int(sw*0.19), int(sh*0.11)); r_sett = pygame.Rect(sw//2 + int(sw*0.23), int(sh*0.71), int(sw*0.19), int(sh*0.11)); r_back = pygame.Rect(sw//2 - int(sw*0.18), int(sh*0.84), int(sw*0.36), int(sh*0.11)); r_top_r = pygame.Rect(sw - int(sh*0.16), 0, int(sh*0.16), int(sh*0.16))
    return r_nick, r_diff, r_play, r_shop, r_ward, r_mult, r_sett, r_back, r_top_r
def main():
    global SW, SH, ui_state, prev_state, diff_idx, sens_mult, traffic_count, coins, bought_weap, p_angle, shoot_t, hurt_f, hp, px, py, walk_bob, reload_timer, ammo_in_mag, vol_music, vol_sfx, music_speed, sky_idx, swap_btns, extra_fire_btn, player_nick, shirt_idx, pants_idx, hat_idx, selected_srv_id, loading_until, pending_room, active_input
    if not _verify_integrity(): return
    jid = cid = None; lcx = 0.0; drag_type = None; has_t, run = False, True; menu_bg_cached = None; cached_dim = (0, 0); last_net_send = 0.0
    while run:
        dt = clock.tick(60)/1000.0; cur_w, cur_h = screen.get_size()
        if cur_w != SW or cur_h != SH: SW, SH = cur_w, cur_h; jid = cid = None
        if cached_dim != (SW, SH): menu_bg_cached = pygame.transform.scale(MENU_BG_LOW, (SW, SH)); cached_dim = (SW, SH)
        jr = int(SH*0.17); br = int(SH*0.12)
        if not swap_btns: jcx, jcy, bfx, bfy, bf2x, bf2y = jr+int(SH*0.07), SH-jr-int(SH*0.06), SW-br-int(SH*0.07), SH-br-int(SH*0.06), SW-br-int(SH*0.07), int(SH*0.36)
        else: bfx, bfy, jcx, jcy, bf2x, bf2y = br+int(SH*0.07), SH-br-int(SH*0.06), SW-jr-int(SH*0.07), SH-jr-int(SH*0.06), br+int(SH*0.07), int(SH*0.36)
        if jid is None: jkx, jky = float(jcx), float(jcy)
        r_reload_hud = pygame.Rect(SW//2 - int(SW*0.09), int(SH*0.76), int(SW*0.18), int(SH*0.10))
        r_nick, r_diff, r_play, r_shop, r_ward, r_mult, r_sett, r_back, r_top_r = get_ui_rects(SW, SH); ft, fb, fs = pygame.font.SysFont(None, max(18, int(SH*0.088))), pygame.font.SysFont(None, max(15, int(SH*0.048))), pygame.font.SysFont(None, max(13, int(SH*0.034)))
        if shoot_t > 0: shoot_t -= 1
        if hurt_f > 0: hurt_f -= 1
        if reload_timer > 0.0:
            reload_timer -= dt
            if reload_timer <= 0.0: reload_timer = 0.0; ammo_in_mag = WEAPONS[cur_weap]["mag"]
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: run = False
            elif ev.type == pygame.KEYDOWN and active_input:
                if ev.key == pygame.K_RETURN: pygame.key.stop_text_input(); active_input = None
                elif ev.key == pygame.K_BACKSPACE:
                    if active_input == "nick": player_nick = player_nick[:-1]
                    elif active_input == "srv_name": NET.srv_name = NET.srv_name[:-1]
                    elif active_input == "srv_desc": NET.srv_desc = NET.srv_desc[:-1]
            elif ev.type == pygame.TEXTINPUT and active_input:
                if active_input == "nick" and len(player_nick) < 16: player_nick += ev.text
                elif active_input == "srv_name" and len(NET.srv_name) < 30: NET.srv_name += ev.text
                elif active_input == "srv_desc" and len(NET.srv_desc) < 150: NET.srv_desc += ev.text
            elif ev.type in (pygame.FINGERDOWN, pygame.MOUSEBUTTONDOWN):
                if ev.type == pygame.FINGERDOWN: has_t = True; mx, my, fid = ev.x*SW, ev.y*SH, ev.finger_id
                elif not has_t: mx, my = ev.pos; fid = "m"
                else: continue
                if ui_state == "menu":
                    if r_top_r.inflate(20, 20).collidepoint(mx, my): run = False
                    elif r_nick.inflate(12, 12).collidepoint(mx, my): active_input = "nick"; pygame.key.start_text_input()
                    else:
                        if active_input: pygame.key.stop_text_input(); active_input = None
                        for i, r in enumerate(r_diff):
                            if r.inflate(12, 12).collidepoint(mx, my): diff_idx = i
                        if r_play.inflate(12, 12).collidepoint(mx, my): start_new_game()
                        elif r_shop.inflate(12, 12).collidepoint(mx, my): ui_state = "shop"
                        elif r_ward.inflate(12, 12).collidepoint(mx, my): ui_state = "wardrobe"
                        elif r_mult.inflate(12, 12).collidepoint(mx, my): NET.ensure_thread(); ui_state = "multi"
                        elif r_sett.inflate(12, 12).collidepoint(mx, my): prev_state = "menu"; ui_state = "settings"
                elif ui_state == "shop":
                    r_ak, r_sg = pygame.Rect(SW//2-int(SW*0.32), int(SH*0.32), int(SW*0.29), int(SH*0.38)), pygame.Rect(SW//2+int(SW*0.03), int(SH*0.32), int(SW*0.29), int(SH*0.38))
                    if r_ak.inflate(14,14).collidepoint(mx,my) and coins>=450 and bought_weap!="ak47": coins-=450; bought_weap="ak47"; (SND_BUY and SND_BUY.play())
                    elif r_sg.inflate(14,14).collidepoint(mx,my) and coins>=800 and bought_weap!="shotgun": coins-=800; bought_weap="shotgun"; (SND_BUY and SND_BUY.play())
                    elif r_back.inflate(18,18).collidepoint(mx,my): ui_state = "menu"
                elif ui_state == "wardrobe":
                    if pygame.Rect(SW//2-int(SW*0.36), int(SH*0.26), int(SW*0.30), int(SH*0.12)).collidepoint(mx, my): shirt_idx = (shirt_idx+1)%len(CLOTH_COLORS)
                    elif pygame.Rect(SW//2-int(SW*0.36), int(SH*0.43), int(SW*0.30), int(SH*0.12)).collidepoint(mx, my): pants_idx = (pants_idx+1)%len(CLOTH_COLORS)
                    elif pygame.Rect(SW//2-int(SW*0.36), int(SH*0.60), int(SW*0.30), int(SH*0.12)).collidepoint(mx, my): hat_idx = (hat_idx+1)%len(HATS)
                    elif r_back.inflate(18,18).collidepoint(mx,my): ui_state = "menu"
                elif ui_state == "multi":
                    r_host, r_mb = pygame.Rect(SW-int(SW*0.26), int(SH*0.84), int(SW*0.23), int(SH*0.11)), pygame.Rect(int(SW*0.03), int(SH*0.84), int(SW*0.20), int(SH*0.11))
                    if r_mb.inflate(16,16).collidepoint(mx,my): ui_state = "menu"
                    elif r_host.inflate(16,16).collidepoint(mx,my): ui_state = "host_setup"
                    else:
                        for idx, sv in enumerate(list(NET.servers.values())[:6]):
                            if pygame.Rect(int(SW*0.04), int(SH*(0.18+idx*0.10)), int(SW*0.44), int(SH*0.085)).collidepoint(mx,my): selected_srv_id = sv["id"]
                        if selected_srv_id and selected_srv_id in NET.servers and pygame.Rect(int(SW*0.56), int(SH*0.66), int(SW*0.36), int(SH*0.12)).inflate(14,14).collidepoint(mx,my):
                            sv = NET.servers[selected_srv_id]; pending_room = (sv["id"], sv["mode"], sv["tr"]); loading_until = time.time()+1.8; ui_state = "loading"
                elif ui_state == "host_setup":
                    r_sn, r_sd = pygame.Rect(SW//2-int(SW*0.32), int(SH*0.20), int(SW*0.64), int(SH*0.09)), pygame.Rect(SW//2-int(SW*0.32), int(SH*0.35), int(SW*0.64), int(SH*0.12))
                    r_md, r_tr, r_go = pygame.Rect(SW//2-int(SW*0.32), int(SH*0.52), int(SW*0.30), int(SH*0.10)), pygame.Rect(SW//2+int(SW*0.02), int(SH*0.52), int(SW*0.30), int(SH*0.10)), pygame.Rect(SW//2-int(SW*0.18), int(SH*0.68), int(SW*0.36), int(SH*0.11))
                    if r_sn.collidepoint(mx,my): active_input = "srv_name"; pygame.key.start_text_input()
                    elif r_sd.collidepoint(mx,my): active_input = "srv_desc"; pygame.key.start_text_input()
                    else:
                        if active_input: pygame.key.stop_text_input(); active_input = None
                        if r_md.collidepoint(mx,my): NET.srv_mode = "COOP" if NET.srv_mode=="FFA" else "FFA"
                        elif r_tr.collidepoint(mx,my): NET.srv_traffic = 5 if NET.srv_traffic>=50 else NET.srv_traffic+5
                        elif r_go.inflate(14,14).collidepoint(mx,my): NET.is_host = True; pending_room = (f"rm_{random.randint(10000,99999)}", NET.srv_mode, NET.srv_traffic); loading_until = time.time()+1.8; ui_state = "loading"
                        elif r_back.inflate(16,16).collidepoint(mx,my): ui_state = "multi"
                elif ui_state == "settings":
                    if pygame.Rect(int(SW*0.05), int(SH*0.18), int(SW*0.42), int(SH*0.08)).collidepoint(mx,my): sens_mult = 0.4 if sens_mult>=2.6 else round(sens_mult+0.2,1)
                    elif pygame.Rect(int(SW*0.05), int(SH*0.28), int(SW*0.42), int(SH*0.08)).collidepoint(mx,my): traffic_count = 5 if traffic_count>=100 else traffic_count+10
                    elif pygame.Rect(int(SW*0.05), int(SH*0.38), int(SW*0.42), int(SH*0.08)).collidepoint(mx,my): sky_idx = (sky_idx+1)%len(SKY_COLORS); rebuild_bg_cache()
                    elif pygame.Rect(int(SW*0.05), int(SH*0.48), int(SW*0.42), int(SH*0.08)).collidepoint(mx,my): swap_btns = not swap_btns
                    elif pygame.Rect(int(SW*0.05), int(SH*0.58), int(SW*0.42), int(SH*0.08)).collidepoint(mx,my): extra_fire_btn = not extra_fire_btn
                    elif r_back.inflate(18,18).collidepoint(mx,my):
                        if prev_state == "pause": sync_traffic()
                        ui_state = prev_state
                    else:
                        for st_k, sr in (("res",pygame.Rect(int(SW*0.53),int(SH*0.21),int(SW*0.41),int(SH*0.07))),("spd",pygame.Rect(int(SW*0.53),int(SH*0.35),int(SW*0.41),int(SH*0.07))),("vm",pygame.Rect(int(SW*0.53),int(SH*0.49),int(SW*0.41),int(SH*0.07))),("vs",pygame.Rect(int(SW*0.53),int(SH*0.63),int(SW*0.41),int(SH*0.07)))):
                            if sr.inflate(14,16).collidepoint(mx,my):
                                drag_type = (st_k, sr); rt = max(0.0, min(1.0, (mx-sr.left)/max(1,sr.width)))
                                if st_k=="res": apply_res_slider(rt)
                                elif st_k=="spd": music_speed = round(0.5+rt*4.5,1); rebuild_bgm()
                                elif st_k=="vm": vol_music = round(rt,2); apply_volumes()
                                elif st_k=="vs": vol_sfx = round(rt,2); apply_volumes()
                elif ui_state == "pause":
                    pw, ph = int(SW*0.38), int(SH*0.13)
                    if pygame.Rect(SW//2-pw//2, int(SH*0.28), pw, ph).inflate(16,16).collidepoint(mx,my): ui_state = "game"
                    elif pygame.Rect(SW//2-pw//2, int(SH*0.45), pw, ph).inflate(16,16).collidepoint(mx,my): prev_state = "pause"; ui_state = "settings"
                    elif pygame.Rect(SW//2-pw//2, int(SH*0.62), pw, ph).inflate(16,16).collidepoint(mx,my): NET.is_host = False; NET.room_id = ""; ui_state = "menu"
                elif ui_state == "game":
                    if r_top_r.inflate(24,24).collidepoint(mx,my): ui_state = "pause"; jid = cid = None
                    elif r_reload_hud.inflate(16,16).collidepoint(mx,my): start_reload()
                    elif math.hypot(mx-bfx, my-bfy) < br+25 or (extra_fire_btn and math.hypot(mx-bf2x, my-bf2y) < br+25): shoot()
                    elif ((not swap_btns and mx < SW*0.45) or (swap_btns and mx > SW*0.55)) and jid is None:
                        jid = fid; dx, dy = mx-jcx, my-jcy; d = math.hypot(dx, dy)
                        if d > jr: dx, dy = dx/d*jr, dy/d*jr
                        jkx, jky = jcx+dx, jcy+dy
                    elif cid is None: cid, lcx = fid, mx
            elif ev.type in (pygame.FINGERMOTION, pygame.MOUSEMOTION):
                if ev.type == pygame.FINGERMOTION: mx, my, fid, rdx = ev.x*SW, ev.y*SH, ev.finger_id, ev.dx
                elif not has_t: mx, my = ev.pos; fid, rdx = "m", None
                else: continue
                if ui_state == "settings" and drag_type:
                    st_k, sr = drag_type; rt = max(0.0, min(1.0, (mx-sr.left)/max(1,sr.width)))
                    if st_k=="res": apply_res_slider(rt)
                    elif st_k=="spd": music_speed = round(0.5+rt*4.5,1); rebuild_bgm()
                    elif st_k=="vm": vol_music = round(rt,2); apply_volumes()
                    elif st_k=="vs": vol_sfx = round(rt,2); apply_volumes()
                elif ui_state == "game":
                    if fid == jid:
                        dx, dy = mx-jcx, my-jcy; d = math.hypot(dx, dy)
                        if d > jr: dx, dy = dx/d*jr, dy/d*jr
                        jkx, jky = jcx+dx, jcy+dy
                    elif fid == cid: p_angle += ((rdx*3.8) if (rdx is not None and abs(rdx)>0) else ((mx-lcx)*0.006)) * sens_mult; lcx = mx
            elif ev.type in (pygame.FINGERUP, pygame.MOUSEBUTTONUP):
                drag_type = None; fid = ev.finger_id if ev.type == pygame.FINGERUP else "m"
                if fid == jid: jid, jkx, jky = None, float(jcx), float(jcy)
                elif fid == cid: cid = None
        if ui_state in ("menu","shop","wardrobe","multi","host_setup","settings","pause"): screen.blit(menu_bg_cached, (0, 0))
        if ui_state == "loading":
            screen.fill(BLACK); sk_b = pygame.transform.scale(SKULL_LOAD, (int(SH*0.42), int(SH*0.42)))
            screen.blit(sk_b, sk_b.get_rect(center=(SW//2, int(SH*0.42)))); screen.blit(ft.render("ЗАГРУЗКА..", True, B_RED), ft.render("ЗАГРУЗКА..", True, B_RED).get_rect(center=(SW//2, int(SH*0.76))))
            pygame.display.flip()
            if time.time() >= loading_until and pending_room: rid, md, tr = pending_room; pending_room = None; start_new_game(rid, md, tr)
            continue
        if ui_state == "menu":
            screen.blit(ft.render("RETRO DOOM", True, BLACK), ft.render("RETRO DOOM", True, BLACK).get_rect(center=(SW//2+4, int(SH*0.10)+4)))
            screen.blit(ft.render("RETRO DOOM", True, B_RED), ft.render("RETRO DOOM", True, B_RED).get_rect(center=(SW//2, int(SH*0.10))))
            draw_retro_btn(screen, r_nick, D_RED, WHITE if active_input=="nick" else CRIMSON)
            screen.blit(fb.render(f"НИК: {player_nick}" + ("_" if active_input=="nick" else ""), True, WHITE), fb.render(f"НИК: {player_nick}" + ("_" if active_input=="nick" else ""), True, WHITE).get_rect(center=r_nick.center))
            dc = DIFFS[diff_idx]; inf = fs.render(f"КОИНЫ: {coins} | Урон: {dc['dmg']} | Реген: {int(dc['regen']*60)}/м | {WEAPONS[bought_weap]['name']}", True, WHITE); screen.blit(inf, inf.get_rect(center=(SW//2, int(SH*0.37))))
            for i, r in enumerate(r_diff): draw_retro_btn(screen, r, CRIMSON if i==diff_idx else D_RED, B_RED if i==diff_idx else RUST); screen.blit(fb.render(DIFFS[i]["name"], True, WHITE), fb.render(DIFFS[i]["name"], True, WHITE).get_rect(center=r.center))
            draw_retro_btn(screen, r_play, B_RED, WHITE); screen.blit(ft.render("ИГРАТЬ", True, WHITE), ft.render("ИГРАТЬ", True, WHITE).get_rect(center=r_play.center))
            for r, txt in ((r_shop,"МАГАЗИН"),(r_ward,"ГАРДЕРОБ"),(r_mult,"СЕТЬ (ОНЛАЙН)"),(r_sett,"НАСТРОЙКИ")): draw_retro_btn(screen, r, BLOOD, CRIMSON); screen.blit(fs.render(txt, True, WHITE), fs.render(txt, True, WHITE).get_rect(center=r.center))
            bx = r_top_r.inflate(-24,-24); draw_retro_btn(screen, bx, CRIMSON, WHITE); pygame.draw.line(screen, WHITE, (bx.left+10,bx.top+10), (bx.right-10,bx.bottom-10), 3); pygame.draw.line(screen, WHITE, (bx.right-10,bx.top+10), (bx.left+10,bx.bottom-10), 3); pygame.display.flip(); continue
        if ui_state == "shop":
            screen.blit(ft.render(f"АРСЕНАЛ (КОИНЫ: {coins})", True, B_RED), ft.render(f"АРСЕНАЛ (КОИНЫ: {coins})", True, B_RED).get_rect(center=(SW//2, int(SH*0.12))))
            for wk, box in (("ak47", pygame.Rect(SW//2-int(SW*0.32),int(SH*0.32),int(SW*0.29),int(SH*0.38))), ("shotgun", pygame.Rect(SW//2+int(SW*0.03),int(SH*0.32),int(SW*0.29),int(SH*0.38)))):
                w = WEAPONS[wk]; owned = (bought_weap == wk); draw_retro_btn(screen, box, CRIMSON if owned else D_RED, WHITE if owned else B_RED)
                screen.blit(fb.render(w["name"], True, WHITE), (box.left+16, box.top+14)); screen.blit(fs.render(f"Патроны: {w['mag']} | {'ВАНШОТ' if wk=='shotgun' else str(w['dmg'])+' HP'}", True, WHITE), (box.left+16, box.top+int(box.height*0.42)))
                screen.blit(fb.render("ВЗЯТО В БОЙ" if owned else f"{w['price']} КОИНОВ", True, WHITE), (box.left+16, box.top+int(box.height*0.68)))
            draw_retro_btn(screen, r_back, BLOOD, B_RED); screen.blit(fb.render("НАЗАД", True, WHITE), fb.render("НАЗАД", True, WHITE).get_rect(center=r_back.center)); pygame.display.flip(); continue
        if ui_state == "wardrobe":
            screen.blit(ft.render("ГАРДЕРОБ БОЙЦА", True, B_RED), ft.render("ГАРДЕРОБ БОЙЦА", True, B_RED).get_rect(center=(SW//2, int(SH*0.12))))
            for ry, lbl in ((int(SH*0.26),f"ФУТБОЛКА: {CLOTH_COLORS[shirt_idx][0]}"),(int(SH*0.43),f"ШТАНЫ: {CLOTH_COLORS[pants_idx][0]}"),(int(SH*0.60),f"ГОЛОВА: {HATS[hat_idx]}")):
                rb = pygame.Rect(SW//2-int(SW*0.36), ry, int(SW*0.30), int(SH*0.12)); draw_retro_btn(screen, rb, BLOOD, B_RED); screen.blit(fs.render(lbl, True, WHITE), fs.render(lbl, True, WHITE).get_rect(center=rb.center))
            pv = pygame.Rect(SW//2+int(SW*0.06), int(SH*0.24), int(SW*0.28), int(SH*0.52)); draw_retro_btn(screen, pv, D_RED, CRIMSON); cx, top = pv.centerx, pv.top+28; pygame.draw.rect(screen, (215,175,145), (cx-18, top, 36, 32))
            if hat_idx==1: pygame.draw.rect(screen, (235,195,25), (cx-22, top-6, 44, 14))
            elif hat_idx==2: pygame.draw.polygon(screen, (220,35,165), ((cx-18,top),(cx+18,top),(cx,top-22)))
            elif hat_idx==3: pygame.draw.rect(screen, (55,65,55), (cx-18, top, 36, 32))
            elif hat_idx==4: pygame.draw.polygon(screen, (215,25,30), ((cx-18,top),(cx+18,top),(cx+10,top-22)))
            elif hat_idx==5: pygame.draw.rect(screen, (18,18,22), (cx-20, top-6, 40, 14))
            pygame.draw.rect(screen, CLOTH_COLORS[shirt_idx][1], (cx-26, top+34, 52, 54)); pygame.draw.rect(screen, CLOTH_COLORS[pants_idx][1], (cx-22, top+90, 19, 56)); pygame.draw.rect(screen, CLOTH_COLORS[pants_idx][1], (cx+3, top+90, 19, 56))
            draw_retro_btn(screen, r_back, BLOOD, B_RED); screen.blit(fb.render("ГОТОВО", True, WHITE), fb.render("ГОТОВО", True, WHITE).get_rect(center=r_back.center)); pygame.display.flip(); continue
        if ui_state == "multi":
            screen.blit(fb.render("ОНЛАЙН (МИРОВАЯ СЕТЬ)" if NET.connected else "ПОДКЛЮЧЕНИЕ К СЕРВЕРАМ...", True, B_RED), (int(SW*0.04), int(SH*0.07)))
            for idx, sv in enumerate(list(NET.servers.values())[:6]):
                ir = pygame.Rect(int(SW*0.04), int(SH*(0.18+idx*0.10)), int(SW*0.44), int(SH*0.085)); draw_retro_btn(screen, ir, CRIMSON if sv["id"]==selected_srv_id else D_RED, WHITE if sv["id"]==selected_srv_id else B_RED); screen.blit(fs.render(f"{sv['name']} [{sv['mode']}]", True, WHITE), (ir.left+10, ir.centery-10))
            db = pygame.Rect(int(SW*0.52), int(SH*0.18), int(SW*0.44), int(SH*0.62)); draw_retro_btn(screen, db, D_RED, CRIMSON)
            if selected_srv_id and selected_srv_id in NET.servers:
                sv = NET.servers[selected_srv_id]; screen.blit(fb.render(sv["name"], True, B_RED), (db.left+14, db.top+14)); screen.blit(fs.render(f"Режим: {sv['mode']} | Монстров: {sv['tr']}", True, WHITE), (db.left+14, db.top+54))
                for li in range(0, len(sv.get("desc","")), 34): screen.blit(fs.render(sv["desc"][li:li+34], True, WHITE), (db.left+14, db.top+88+(li//34)*22))
                rj = pygame.Rect(int(SW*0.56), int(SH*0.66), int(SW*0.36), int(SH*0.12)); draw_retro_btn(screen, rj, B_RED, WHITE); screen.blit(fb.render("ИГРАТЬ", True, WHITE), fb.render("ИГРАТЬ", True, WHITE).get_rect(center=rj.center))
            rmb, rhb = pygame.Rect(int(SW*0.03), int(SH*0.84), int(SW*0.20), int(SH*0.11)), pygame.Rect(SW-int(SW*0.26), int(SH*0.84), int(SW*0.23), int(SH*0.11)); draw_retro_btn(screen, rmb, BLOOD, B_RED); screen.blit(fb.render("НАЗАД", True, WHITE), fb.render("НАЗАД", True, WHITE).get_rect(center=rmb.center)); draw_retro_btn(screen, rhb, B_RED, WHITE); screen.blit(fb.render("HOST SERVER", True, WHITE), fb.render("HOST SERVER", True, WHITE).get_rect(center=rhb.center)); pygame.display.flip(); continue
        if ui_state == "host_setup":
            r_sn, r_sd = pygame.Rect(SW//2-int(SW*0.32), int(SH*0.20), int(SW*0.64), int(SH*0.09)), pygame.Rect(SW//2-int(SW*0.32), int(SH*0.35), int(SW*0.64), int(SH*0.12))
            r_md, r_tr, r_go = pygame.Rect(SW//2-int(SW*0.32), int(SH*0.52), int(SW*0.30), int(SH*0.10)), pygame.Rect(SW//2+int(SW*0.02), int(SH*0.52), int(SW*0.30), int(SH*0.10)), pygame.Rect(SW//2-int(SW*0.18), int(SH*0.68), int(SW*0.36), int(SH*0.11))
            draw_retro_btn(screen, r_sn, D_RED, WHITE if active_input=="srv_name" else B_RED); screen.blit(fs.render(f"Название (30): {NET.srv_name}", True, WHITE), (r_sn.left+10, r_sn.centery-10)); draw_retro_btn(screen, r_sd, D_RED, WHITE if active_input=="srv_desc" else B_RED); screen.blit(fs.render(f"Описание (150): {NET.srv_desc[:40]}", True, WHITE), (r_sd.left+10, r_sd.centery-10))
            draw_retro_btn(screen, r_md, BLOOD, B_RED); screen.blit(fs.render("ВСЕ ПРОТИВ ВСЕХ" if NET.srv_mode=="FFA" else "КОМАНДНЫЙ БОЙ", True, WHITE), fs.render("ВСЕ ПРОТИВ ВСЕХ" if NET.srv_mode=="FFA" else "КОМАНДНЫЙ БОЙ", True, WHITE).get_rect(center=r_md.center)); draw_retro_btn(screen, r_tr, BLOOD, B_RED); screen.blit(fs.render(f"МОНСТРОВ: {NET.srv_traffic}", True, WHITE), fs.render(f"МОНСТРОВ: {NET.srv_traffic}", True, WHITE).get_rect(center=r_tr.center)); draw_retro_btn(screen, r_go, B_RED, WHITE); screen.blit(fb.render("ЗАПУСТИТЬ", True, WHITE), fb.render("ЗАПУСТИТЬ", True, WHITE).get_rect(center=r_go.center)); draw_retro_btn(screen, r_back, BLOOD, B_RED); screen.blit(fb.render("ОТМЕНА", True, WHITE), fb.render("ОТМЕНА", True, WHITE).get_rect(center=r_back.center)); pygame.display.flip(); continue
        if ui_state == "settings":
            for rb, txt in ((pygame.Rect(int(SW*0.05),int(SH*0.18),int(SW*0.42),int(SH*0.08)),f"СЕНСА: {sens_mult}x"),(pygame.Rect(int(SW*0.05),int(SH*0.28),int(SW*0.42),int(SH*0.08)),f"ТРАФИК: {traffic_count}"),(pygame.Rect(int(SW*0.05),int(SH*0.38),int(SW*0.42),int(SH*0.08)),f"НЕБО: {SKY_COLORS[sky_idx][0]}"),(pygame.Rect(int(SW*0.05),int(SH*0.48),int(SW*0.42),int(SH*0.08)),f"КНОПКИ: {'ЛЕВША' if swap_btns else 'ПРАВША'}"),(pygame.Rect(int(SW*0.05),int(SH*0.58),int(SW*0.42),int(SH*0.08)),f"2-Я ОГОНЬ: {'ВКЛ' if extra_fire_btn else 'ВЫКЛ'}")): draw_retro_btn(screen, rb, BLOOD, B_RED); screen.blit(fs.render(txt, True, WHITE), fs.render(txt, True, WHITE).get_rect(center=rb.center))
            for sr, val, lbl in ((pygame.Rect(int(SW*0.53),int(SH*0.21),int(SW*0.41),int(SH*0.07)),res_slider,f"ПИКСЕЛИ: {fmt_px(target_pixels)}"),(pygame.Rect(int(SW*0.53),int(SH*0.35),int(SW*0.41),int(SH*0.07)),(music_speed-0.5)/4.5,f"СКОРОСТЬ: {music_speed}x"),(pygame.Rect(int(SW*0.53),int(SH*0.49),int(SW*0.41),int(SH*0.07)),vol_music,f"МУЗЫКА: {int(vol_music*100)}%"),(pygame.Rect(int(SW*0.53),int(SH*0.63),int(SW*0.41),int(SH*0.07)),vol_sfx,f"ВЫСТРЕЛЫ: {int(vol_sfx*100)}%")):
                screen.blit(fs.render(lbl, True, WHITE), (sr.left, sr.top-22)); draw_retro_btn(screen, sr, D_RED, CRIMSON); fw = int(sr.width*max(0.0,min(1.0,val)))
                if fw>2: pygame.draw.rect(screen, B_RED, (sr.left, sr.top, fw, sr.height))
                pygame.draw.rect(screen, WHITE, (sr.left+fw-8, sr.top-4, 16, sr.height+8))
            draw_retro_btn(screen, r_back, BLOOD, B_RED); screen.blit(fb.render("ПРИМЕНИТЬ", True, WHITE), fb.render("ПРИМЕНИТЬ", True, WHITE).get_rect(center=r_back.center)); pygame.display.flip(); continue
        if ui_state == "pause":
            pw, ph = int(SW*0.38), int(SH*0.13)
            for ry, txt in ((int(SH*0.28),"ПРОДОЛЖИТЬ"),(int(SH*0.45),"НАСТРОЙКИ"),(int(SH*0.62),"В МЕНЮ")): rb = pygame.Rect(SW//2-pw//2, ry, pw, ph); draw_retro_btn(screen, rb, BLOOD, B_RED); screen.blit(fb.render(txt, True, WHITE), fb.render(txt, True, WHITE).get_rect(center=rb.center))
            pygame.display.flip(); continue
        dc = DIFFS[diff_idx]
        if 0 < hp < 100: hp = min(100.0, hp + dc["regen"]*dt)
        if jid is not None and hp > 0:
            jx, jy = (jkx-jcx)/jr, (jky-jcy)/jr; fwd, stf = -jy*0.06, jx*0.045; vx, vy = math.cos(p_angle)*fwd+math.cos(p_angle+math.pi/2)*stf, math.sin(p_angle)*fwd+math.sin(p_angle+math.pi/2)*stf
            if can_move(px+vx, py): px += vx
            if can_move(px, py+vy): py += vy
            if math.hypot(vx, vy) > 0.004: walk_bob += 0.22
        if NET.room_id and time.time() - last_net_send > 0.12: last_net_send = time.time(); NET.send_state(px, py, p_angle, player_nick, shirt_idx, pants_idx, hat_idx)
        for e in enemies:
            for w in e["w"]:
                if w["dr"] < 0.42: w["dr"] += dt*0.16
            if e["hp"] > 0:
                if e["fl"] > 0: e["fl"] -= dt
                if e["cd"] > 0: e["cd"] -= dt
                dx, dy = px-e["x"], py-e["y"]; dist = math.hypot(dx, dy)
                if not e["ang"] and dist < 3.4: e["ang"] = True; (SCREAMS.get(e["k"]) and SCREAMS[e["k"]].play())
                se = 0.068 if (e["k"]=="shyguy" and e["ang"]) else (0.042 if e["k"] in ("stalker","crawler") else 0.022); aspd = 18.0 if (e["k"]=="shyguy" and e["ang"]) else 9.0
                if 0.65 < dist < 9.5:
                    e["an"] += dt*aspd; nx, ny = e["x"]+(dx/dist)*se, e["y"]+(dy/dist)*se
                    if can_move(nx, e["y"], 0.2): e["x"] = nx
                    if can_move(e["x"], ny, 0.2): e["y"] = ny
                elif dist <= 0.65 and hp > 0:
                    e["an"] += dt*aspd
                    if e["cd"] <= 0: hp = max(0.0, hp-dc["dmg"]); hurt_f = 10; e["cd"] = 1.1
            elif e["dis"] < 0.85: e["dis"] = min(0.85, e["dis"]+dt*1.4)
        for pt in parts[:]:
            pt["x"] += pt["vx"]; pt["y"] += pt["vy"]; pt["z"] += pt["vz"]; pt["vz"] += 0.003; pt["life"] -= dt
            if pt["life"] <= 0: parts.remove(pt)
        if hp <= 0:
            if NET.room_id: px, py, hp = 1.5, 1.5, 100.0
            else: ui_state = "menu"; jid = cid = None
        render_doom(); gx, gy = W//2+int(math.cos(walk_bob)*(W*0.015)), H-int(H*0.28)+int(abs(math.sin(walk_bob))*(H*0.02))-(int(H*0.04) if shoot_t>2 else 0)
        if shoot_t > 2: pygame.draw.circle(canvas, (255,140,20), (gx,gy-4), max(3, int(W*0.05)))
        gw = max(3, int(W*0.04))
        if cur_weap == "shotgun": pygame.draw.rect(canvas, (45,42,46), (gx-gw, gy, gw*2, int(H*0.18))); pygame.draw.rect(canvas, (90,32,22), (gx-int(gw*1.2), gy+int(H*0.14), int(gw*2.4), int(H*0.15)))
        elif cur_weap == "ak47": pygame.draw.rect(canvas, (28,25,28), (gx-gw//2, gy-int(H*0.04), gw, int(H*0.22))); pygame.draw.rect(canvas, (115,45,25), (gx-int(gw*0.7), gy+int(H*0.10), int(gw*1.4), int(H*0.18)))
        else: pygame.draw.rect(canvas, (55,50,55), (gx-gw//2, gy+int(H*0.04), gw, int(H*0.16)))
        pygame.draw.rect(canvas, B_RED, (W//2-1, H//2-1, 3, 3)); pw = max(10, int(W*0.06)); pygame.draw.rect(canvas, D_RED, (W-pw-3, 3, pw, pw)); pygame.draw.rect(canvas, B_RED, (W-pw-3, 3, pw, pw), 1); bw2 = max(2, pw//5); pygame.draw.rect(canvas, WHITE, (W-pw-3+pw//4, 3+pw//4, bw2, pw//2)); pygame.draw.rect(canvas, WHITE, (W-pw-3+pw-pw//4-bw2, 3+pw//4, bw2, pw//2))
        bh = max(12, int(H*0.10)); pygame.draw.rect(canvas, BLACK, (0, H-bh, W, bh)); pygame.draw.line(canvas, CRIMSON, (0, H-bh), (W, H-bh), 1); fh = pygame.font.SysFont(None, max(11, int(bh*0.8))); astr = f"ПЕРЕЗАРЯДКА {reload_timer:.1f}с" if reload_timer > 0 else f"{WEAPONS[cur_weap]['name']} {ammo_in_mag}/{WEAPONS[cur_weap]['mag']}"
        canvas.blit(fh.render(f"HP {int(hp)}%", True, B_RED if hp<30 else WHITE), (int(W*0.02), H-bh+2)); canvas.blit(fh.render(f"{astr} | COINS: {coins}", True, WHITE), (int(W*0.24), H-bh+2)); canvas.blit(fh.render(f"KILLS {kills}", True, B_RED), (int(W*0.82), H-bh+2))
        if hurt_f > 0: canvas.blit(hurt_ov, (0, 0))
        screen.blit(pygame.transform.scale(canvas, (SW, SH)), (0, 0)); pygame.draw.circle(screen, CRIMSON, (jcx,jcy), jr, 3); pygame.draw.circle(screen, B_RED, (int(jkx),int(jky)), int(jr*0.42))
        for fx, fy in ((bfx, bfy),) + (((bf2x, bf2y),) if extra_fire_btn else ()): pygame.draw.circle(screen, BLACK, (fx,fy), br); pygame.draw.circle(screen, B_RED, (fx,fy), br, 3); bw, b_h = int(br*0.42), int(br*0.85); pygame.draw.rect(screen, CRIMSON, (fx-bw//2, fy-b_h//6, bw, int(b_h*0.65)), border_radius=2); pygame.draw.polygon(screen, B_RED, ((fx-bw//2,fy-b_h//6),(fx+bw//2,fy-b_h//6),(fx,fy-int(b_h*0.65))))
        draw_retro_btn(screen, r_reload_hud, D_RED, B_RED); screen.blit(fs.render("RELOAD", True, WHITE), fs.render("RELOAD", True, WHITE).get_rect(center=r_reload_hud.center)); pygame.display.flip()
    pygame.quit()
main()
