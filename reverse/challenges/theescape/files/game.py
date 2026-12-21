"""TheEscape. Drive with arrows or WASD, tap Space to boost, R to restart."""
import math
import random
from pathlib import Path
import pygame as pg
from Crypto.Cipher import AES

W, H = 384, 270
CREAM = '#fff0bc'
DARK = '#191928'
GOLD = '#ffc465'
MINT = '#98dbbc'

WALL_AT = 3400
EXIT_AT = WALL_AT + 120
CAR_Y = 174
TILE = 14
CAR_WIDTH, CAR_LENGTH = 22, 38

# Distance at which the getaway car passes each vehicle, and its lane.
TRAFFIC = (
    (205, 0), (375, -1), (555, 1), (705, 0), (895, -1), (895, 1),
    (1055, 0), (1220, 1), (1220, 0), (1395, -1), (1550, 1), (1710, 0), (1710, -1),
    (1875, 1), (2020, -1), (2180, 1), (2180, 0), (2340, -1), (2495, 0), (2495, -1),
    (2660, 1), (2820, -1), (2820, 1), (2975, 0), (3140, -1), (3140, 0),
)
MERGE_FROM = {1055: -1, 1550: 0, 2975: 1}
MERGE_LEAD = 80
BOOST_CHARGES = 2
BOOST_SECONDS = 1.25
RAM_WARNING = .85


# Mileposts in outbound driving order. The radio transmits four bytes at each one.
CAMERAS = (
    (440, "DINER", "f3a9734c"),
    (1180, "ARCADE", "4f539024"),
    (1970, "MOTEL", "2ddc4d70"),
    (2770, "DOCKS", "e7480790"),
)
NONCE = bytes.fromhex("09d18e85ac819bb7d61b59ea")
MESSAGE = bytes.fromhex("22597ff779f847e7e3124e86de59f41242a5569b09ccebb970ead9a6885b2dc4a2a171cbb3edbb")
MAC = bytes.fromhex("ff41814158f595d082bb91be17d81616")


def road_center(world):
    return 192 + int(13*math.sin(world/205) + 6*math.sin(world/87))


def load_dock():
    rows = Path(__file__).with_name('dock.map').read_text().splitlines()
    if len(rows) != 5 or any(len(row) != 12 or set(row) - set('#.') for row in rows):
        raise ValueError("dock.map must contain five rows of twelve # or . tiles")
    blocks = []
    for row_index, row in enumerate(rows):
        world = WALL_AT + (2 - row_index) * TILE
        left_edge = road_center(world) - len(row)*TILE//2
        for col, cell in enumerate(row):
            if cell == '#':
                blocks.append(pg.Rect(left_edge + col*TILE, world - TILE//2, TILE, TILE))
    return blocks


def receive(packet, milepost, channel):
    fragment = bytearray()
    for byte in bytes.fromhex(packet):
        value = byte ^ channel
        fragment.append(value)
        channel = (value + milepost) & 255
    return fragment, channel


class Chase:
    def __init__(self, play_effect=lambda name: None):
        self.play_effect = play_effect
        self.distance = 0.0
        self.speed = 158.0
        self.blocks = load_dock()
        self.steer = 0.0
        self.offset = 0.0
        self.cop_offset = 0.0
        self.cop_gap = 76.0
        self.lane_anchor = 0.0
        self.lane_time = 0.0
        self.ram_target = None
        self.ram_time = 0.0
        self.ram_hits = 0
        self.boosts = BOOST_CHARGES
        self.boost_time = 0.0
        self.hit_message = ''
        self.grace = 0.0
        self.time = 0.0
        self.camera = 0
        self.radio_key = bytearray()
        self.channel = 0x6d
        self.state = 'driving'
        self.flag = ''

    def traffic_position(self, encounter, lane):
        # Slower traffic moves in the same direction as the player.
        world = encounter + (self.distance - encounter)*.30
        # These three solo cars merge before we overtake them.
        if encounter in MERGE_FROM:
            progress = max(0.0, min(1.0, (self.distance-encounter+MERGE_LEAD)/MERGE_LEAD))
            blend = progress*progress*(3-2*progress)
            origin = MERGE_FROM[encounter]
            lane = origin + (lane-origin)*blend
        return road_center(world) + 46*lane, CAR_Y + self.distance-world

    def turn_signal(self, encounter, lane):
        if encounter in MERGE_FROM and -245 <= self.distance-encounter < 0:
            return 1 if lane > MERGE_FROM[encounter] else -1
        return 0

    def boost(self):
        if self.state != 'driving' or self.boosts == 0 or self.boost_time > 0:
            return
        self.boosts -= 1
        self.boost_time = BOOST_SECONDS
        self.play_effect('boost')
        self.ram_target = None
        self.lane_time = 0

    def cop_x(self):
        return road_center(self.distance-self.cop_gap) + self.cop_offset

    def pursue(self, dt, cruise):
        # Commit to one column before ramming. The driver can dodge after the warning.
        if abs(self.offset-self.lane_anchor) >= 24:
            self.lane_anchor = self.offset
            self.lane_time = 0
        if self.boost_time > 0:
            self.cop_gap = min(83, self.cop_gap+30*dt)
        elif self.ram_target is None:
            self.lane_time += dt
            closing = 3.0 + .035*max(0, cruise+65-self.speed)
            self.cop_gap = max(34, self.cop_gap-closing*dt)
            if self.lane_time >= 2.4:
                self.ram_target = self.offset
                self.ram_time = 0

        aim = self.offset if self.ram_target is None else self.ram_target
        self.cop_offset += (aim-self.cop_offset)*min(1, 2.6*dt)
        if self.ram_target is not None:
            self.ram_time += dt
            if self.ram_time >= RAM_WARNING:
                self.cop_gap = max(28, self.cop_gap-54*dt)

        aligned = abs(self.cop_x() - (road_center(self.distance)+self.offset)) < 19
        ram_winding_up = self.ram_target is not None and self.ram_time < RAM_WARNING
        if self.cop_gap <= 36 and aligned and not ram_winding_up and self.boost_time == 0:
            self.play_effect('impact')
            if self.ram_target is None or self.ram_hits:
                self.state = 'busted'
                return
            self.ram_hits += 1
            self.speed *= .65
            self.grace = 1.45
            self.hit_message = 'Rear-ended!'
            self.cop_gap = 57
        elif self.ram_target is not None and self.cop_gap <= 28:
            self.cop_gap = 65  # the cruiser overshot the lane
        else:
            return
        self.ram_target = None
        self.lane_anchor = self.offset
        self.lane_time = 0

    def update(self, dt, turn, throttle):
        self.time += dt
        if self.state != 'driving':
            return
        cruise = 170 + 5*self.camera
        target = cruise + (65 if throttle > 0 else -75 if throttle < 0 else 0)
        if self.boost_time > 0:
            target = cruise + 145
        acceleration = 5 if self.boost_time > 0 else 1.9
        self.speed += (target-self.speed)*min(1, acceleration*dt)
        last_offset, last_distance = self.offset, self.distance
        self.steer += (turn*195-self.steer)*min(1, 13*dt)
        self.offset = max(-60, min(60, self.offset+self.steer*dt))
        self.grace = max(0, self.grace-dt)
        self.distance += self.speed*dt

        while self.camera < len(CAMERAS) and self.distance >= CAMERAS[self.camera][0]:
            mile, _, packet = CAMERAS[self.camera]
            fragment, self.channel = receive(packet, mile, self.channel)
            self.radio_key.extend(fragment)
            self.camera += 1

        body = pg.Rect(0, 0, CAR_WIDTH, CAR_LENGTH)
        body.center = round(road_center(self.distance) + self.offset), round(self.distance)
        if body.collidelist(self.blocks) != -1:
            self.distance, self.offset = last_distance, last_offset
            self.speed = 0
            self.state = 'roadblock'
            self.play_effect('impact')
            return
        if self.distance >= EXIT_AT:
            cipher = AES.new(bytes(self.radio_key), AES.MODE_GCM, nonce=NONCE)
            self.flag = cipher.decrypt_and_verify(MESSAGE, MAC).decode()
            self.state = 'escaped'
            self.play_effect('pickup')
            print(self.flag, flush=True)
            return

        if self.grace == 0:
            car_x = road_center(self.distance) + self.offset
            for encounter, lane in TRAFFIC:
                tx, ty = self.traffic_position(encounter, lane)
                if abs(CAR_Y-ty) < 31 and abs(car_x-tx) < 20:
                    self.speed *= .53
                    self.cop_gap = max(35, self.cop_gap-10)
                    self.hit_message = 'Scraped!'
                    self.play_effect('skid')
                    self.grace = 1.45
                    break
        self.pursue(dt, cruise)
        self.boost_time = max(0, self.boost_time-dt)


def box(s, c, x, y, w, h):
    pg.draw.rect(s, c, (round(x), round(y), w, h))


def text(s, font, msg, x, y, color=CREAM):
    s.blit(font.render(msg, True, color), (x,y))


def vehicle(body, light, shade, cruiser=False):
    s = pg.Surface((26,42),pg.SRCALPHA)
    for x in (2,21):
        for y in (9,28):
            box(s, '#151624', x,y,3,7)
    outline = [(5,3),(8,1),(18,1),(21,3),(23,12),(23,33),(20,39),(6,39),(3,33),(3,12)]
    pg.draw.polygon(s, '#181826', outline)
    panel = [(6,4),(9,2),(17,2),(20,4),(21,12),(21,33),(19,37),(7,37),(5,33),(5,12)]
    pg.draw.polygon(s, body, panel)
    box(s, light, 7,4,12,2)
    box(s, shade, 5,14,2,18)
    box(s, light, 19,14,2,18)
    glass = '#293445'
    pg.draw.polygon(s, glass, [(7,12),(19,12),(18,17),(8,17)])
    pg.draw.line(s, '#7db6bc', (7,12),(18,12))
    box(s, '#697c88', 9,13,3,2)
    box(s, glass, 8,27,10,5)
    box(s, '#607686', 8,27,10,1)
    box(s, '#262433', 6,36,14,2)
    for x in (6,17):
        box(s,'#fff2b2',x,3,3,2)
        box(s,'#fc7364',x,33,3,2)
    if cruiser:
        box(s, '#c8c6bd',6,18,14,8)
        box(s,DARK,6,19,14,4)
    else:
        box(s, shade,8,19,1,5)
        box(s, light,9,7,1,4)
    return s


def rooftop(kind, side, small):
    rng = random.Random(140+kind*8+side)
    base = pg.Surface((87,109))
    base.fill('#393441')
    palettes = [('#685461','#8e7075','#403945'),('#51566a','#797d88','#393a4b'),
                ('#6f594e','#a17e65','#493b3a'),('#415762','#71818a','#323e48')]
    roof,cap,sh = palettes[kind]
    box(base, '#272736',0,6,87,100)
    box(base, sh,3,2,80,95)
    box(base, roof,6,5,74,87)
    box(base, cap,3,2,81,3)
    box(base, cap,4,4,2,88)
    for _ in range(32):
        x,y=rng.randrange(6,75),rng.randrange(8,86)
        box(base, sh,x,y,rng.choice((1,2,4)),1)
    # Vents and ducting on the roof, windows and awnings on the street face.
    for x,y in ((12,15),(44,59)):
        box(base, sh,x+3,y+4,22,16)
        box(base, cap,x,y,22,15)
        box(base, '#393842',x+2,y+2,18,11)
        for a in range(4):
            box(base, '#787785',x+4,y+3+a*2,14,1)
    box(base, cap,30,30,3,24)
    box(base, cap,30,51,23,3)
    box(base, sh,0,93,84,11)
    for x in range(7,81,13):
        box(base,DARK,x,96,8,6)
        box(base,('#ffd089','#9cc5c4','#ec9b7e','#b4a3be')[kind],x+1,97,5,3)
    msg=('DINER','ARCADE','MOTEL','DOCK 4')[kind]
    sign=small.render(msg,True,('#fff1ac','#b9e9d8','#ffd1b9','#cae3eb')[kind])
    bx=5 if side else 77-sign.get_width()
    box(base,'#252431',bx-3,36,sign.get_width()+6,14)
    box(base,('#aa5b5c','#4e8683','#ad6554','#4f788f')[kind],bx-2,37,sign.get_width()+4,12)
    base.blit(sign,(bx,38))
    return base


class City:
    def __init__(self, scale):
        fonts = Path(__file__).with_name('fonts')
        self.scale = scale
        self.small = pg.font.Font(fonts / 'LiberationSans-Bold.ttf', 10)
        self.label = pg.font.Font(fonts / 'LiberationSans-Regular.ttf', 12*scale)
        self.title = pg.font.Font(fonts / 'LiberationSans-Bold.ttf', 16*scale)
        self.roofs=[[rooftop(i,side,self.small) for i in range(4)] for side in range(2)]
        self.player=vehicle('#d76a3c','#ffc182','#984a39')
        # Two cream racing stripes distinguish the getaway car from traffic.
        for x in (10,14):
            for y,h in ((3,8),(18,8),(32,3)):
                box(self.player,'#ffd89a',x,y,2,h)
        self.police=vehicle('#343a51','#797f95','#272b3c',True)
        self.cars=[vehicle(*p) for p in [
            ('#7d9e94','#add5bc','#56736e'),('#9b83a5','#c5a7bd','#665972'),
            ('#8799ac','#b9c7ce','#566777'),('#ae8664','#e5be8a','#765c4f')]]

    def draw(self,s,g,center,traffic,car_y,wall):
        s.fill('#45404b')
        for side in (0,1):
            for k in range(-1,4):
                block=int(g.distance//112)+k
                y=round(car_y+g.distance-block*112)-110
                s.blit(self.roofs[side][(block+side*2)%4],(0 if not side else W-87,y))
        for y in range(H):
            world=g.distance+car_y-y
            x=center(world)
            box(s,'#89828a',x-96,y,192,1)
            box(s,'#322f40',x-82,y,164,1)
            box(s,'#393747',x-77,y,154,1)
            dash=int(world)%52
            if dash<21:
                for lane in (-23,23):
                    box(s,'#b4aa9e',x+lane-1,y,2,1)
            curb='#e4bf97' if (int(world)//16)%2 else '#ac6966'
            for sign in (-1,1):
                box(s,curb,x+sign*81-2,y,4,1)
                box(s,'#c7a66f',x+sign*73,y,1,1)
                if int(world)%24==0: box(s,'#676371',x+sign*90-5,y,10,1)
        # Light poles and manholes scroll with the blocks, in world coordinates.
        for k in range(-1,4):
            world=(int(g.distance//118)+k)*118
            y=round(car_y+g.distance-world); x=center(world)
            # Alternate using the world index so the same lamp stays on its sidewalk.
            sign = -1 if world//118%2 else 1
            px=x+sign*90
            box(s,'#343442',px-2,y,5,4)
            pg.draw.line(s,'#4d4953',(px,y),(px,y-18),2)
            pg.draw.line(s,'#9d9291',(px,y-18),(px-sign*9,y-21),2)
            box(s,'#ffdf9c',px-sign*9-3,y-22,7,3)
            pg.draw.ellipse(s,'#302e3d',(x+sign*55,y+25,10,6))
        for mile, name, _ in CAMERAS:
            y = round(car_y + g.distance - mile)
            if -15 < y < H:
                x = center(mile) + 84
                box(s, DARK, x, y-5, 17, 11)
                box(s, '#8cd9c9' if g.distance >= mile else '#cca06a', x+2, y-3, 4, 3)
                box(s, '#beb9b1', x+7, y-1, 7, 2)
                text(s, self.small, name, x+1, y+6)
        for i,(encounter,lane) in enumerate(traffic):
            x,y=g.traffic_position(encounter,lane)
            if -24<y<H+24:
                car = self.cars[i%4]
                signal = g.turn_signal(encounter, lane)
                if signal:
                    car = car.copy()
                    lamp_x = 2 if signal < 0 else 19
                    lit = int(g.time*6) % 2 == 0
                    for lamp_y in (4,33):
                        box(car, '#c86c21' if lit else '#91522d', lamp_x,lamp_y,5,3)
                        if lit:
                            box(car,'#ffe879',lamp_x+1,lamp_y,3,2)
                self.blit_car(s,car,x,y)
        for block in g.blocks:
            top = round(car_y + g.distance - block.bottom)
            if -block.height <= top <= H:
                left, width = block.left, block.width
                box(s, '#cba588', left, top, width, block.height)
                for course in range(3):
                    y = top + 2 + course*4
                    seam = 6 if course % 2 else 0
                    box(s, '#a25d54', left, y, width-1, 3)
                    if seam:
                        box(s, '#cba588', left+seam, y, 1, 3)
                box(s, '#edcda5', left, top, width, 2)
        wall_y = round(car_y + g.distance - wall)
        if -24 < wall_y < H:
            # The sign and lamp stand on the pavement beside the editable tiles.
            x = center(wall) - 95
            box(s, DARK, x, wall_y-8, 3, 11)
            box(s, '#ffad69' if int(g.time*4)%2 else '#ae7054', x-2, wall_y-11, 7, 4)
            label = self.small.render('DOCK GATE', True, GOLD, DARK)
            s.blit(label, (x+2-label.get_width(), wall_y-4))

        cop_y = car_y + g.cop_gap
        cop_x = g.cop_x()
        cop=self.police.copy()
        flash=int(g.time*7)%2
        box(cop,'#ff706d' if flash else '#9d424b',7,19,5,3)
        box(cop,'#5794be' if flash else '#86dafa',14,19,5,3)
        self.blit_car(s,cop,cop_x,cop_y)
        if g.grace<=0 or int(g.time*16)%2 or g.state!='driving':
            tilt=-g.steer/195*8 if g.state=='driving' else 0
            spec=pg.transform.rotate(self.player,tilt)
            x = round(center(g.distance)+g.offset)
            if g.boost_time > 0 and g.state == 'driving':
                for nozzle in (-6,6):
                    tail = car_y+26+int(g.time*30)%4
                    pg.draw.polygon(s, '#61c9ef', [(x+nozzle-2,car_y+17),
                                                    (x+nozzle+2,car_y+17), (x+nozzle,tail)])
                    box(s, '#e1ffff', x+nozzle-1,car_y+18,2,5)
            self.blit_car(s,spec,x,car_y)

    def draw_hud(self, screen, g, finish, audio_label=''):
        # Render type after enlarging the artwork so curves stay sharp.
        k = self.scale
        def panel(color, x, y, w, h):
            box(screen, color, x*k, y*k, w*k, h*k)

        def label(words, x, y, color=CREAM, font=None):
            text(screen, font or self.label, words, x*k, y*k, color)

        panel(DARK, 0, 0, W, 25)
        label('TheEscape', 7, 3, GOLD, self.title)
        label('Exit', 123, 5)
        panel('#555060', 148, 11, 95, 4)
        for mile, _, _ in CAMERAS:
            panel('#b2acb8', 148+round(95*mile/finish), 8, 2, 9)
        panel(MINT, 148, 11, max(1,round(95*min(1,g.distance/finish))), 4)
        label('Heat', 279, 5)
        heat = min(1, max(0, (84-g.cop_gap)/48))
        for n in range(5):
            panel('#f58b73' if heat*5>n else '#514553', 315+n*12, 8, 9, 8)
        panel(DARK, 0, H-20, W, 20)
        label('A/D Steer   W/S Gas/Brake', 7, H-17)
        label(f'Space Boost ×{g.boosts}', 157, H-17, MINT if g.boosts or g.boost_time else '#aea6af')
        label(audio_label, 244, H-17)
        speed = f'{round(g.speed*.74)} km/h'
        text(screen, self.label, speed, screen.get_width()-8*k-self.label.size(speed)[0], (H-17)*k, GOLD)

        if g.state == 'roadblock':
            self.banner(screen, 'Dead end', 'The exit is beyond the dock wall.   R to retry')
        elif g.state == 'busted':
            self.banner(screen, 'Busted', 'Press R to try again.')
        elif g.state == 'escaped':
            self.banner(screen, 'Dock 4 · Crew pickup', g.flag)
        elif g.distance < 200:
            self.banner(screen, 'Crew radio', 'Rookie, bring the coupe to Dock 4.')
        elif g.ram_target is not None:
            self.banner(screen, 'Ram incoming!', 'Change lane or boost.' if g.boosts else 'Change lane!')
        elif g.grace > 1 and g.hit_message:
            self.banner(screen, g.hit_message, 'Keep moving.')
        elif g.cop_gap < 45 and g.boost_time == 0:
            self.banner(screen, 'On your bumper!', 'Boost for distance.' if g.boosts else 'Break out of its lane.')

    def banner(self, screen, headline, detail):
        k = self.scale
        width = max(self.title.size(headline)[0], self.label.size(detail)[0]) + 20*k
        x = (screen.get_width()-width)//2
        box(screen, DARK, x, 34*k, width, 43*k)
        box(screen, GOLD, x, 34*k, 3*k, 43*k)
        text(screen, self.title, headline, x+10*k, 37*k, GOLD)
        text(screen, self.label, detail, x+10*k, 58*k)

    @staticmethod
    def blit_car(s,car,x,y):
        rect=car.get_rect(center=(round(x),round(y)))
        pg.draw.ellipse(s,'#302d3a',(rect.x+2,rect.y+5,rect.w,rect.h-6))
        s.blit(car,rect)


class ChaseAudio:
    def __init__(self):
        self.available = False
        self.muted = False
        self.running = False
        try:
            pg.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
        except pg.error:
            return
        self.available = True
        folder = Path(__file__).with_name('sounds')
        self.clips = {p.stem: pg.mixer.Sound(str(p)) for p in folder.glob('*.wav')}
        # Reserve the first three channels so a one-shot never cuts off a loop.
        pg.mixer.set_reserved(3)
        self.loops = [(pg.mixer.Channel(i), self.clips[name])
                      for i, name in enumerate(('idle', 'revs', 'siren'))]

    def play(self, name):
        if self.available and not self.muted:
            self.clips[name].play()

    def reset(self):
        if self.available:
            pg.mixer.stop()
        self.running = False

    def toggle(self):
        self.muted = not self.muted
        self.reset()

    def update(self, game):
        if not self.available or self.muted:
            return
        if game.state != 'driving':
            if self.running:
                for channel, _ in self.loops:
                    channel.fadeout(160)
                self.running = False
            return
        revs = min(1, max(0, (game.speed-75)/235))
        proximity = min(1, max(0, (84-game.cop_gap)/48))
        levels = (.30*(1-revs), .34*revs, .05+.32*proximity)
        for (channel, clip), level in zip(self.loops, levels):
            if not self.running:
                channel.play(clip, loops=-1, fade_ms=80)
            channel.set_volume(level)
        self.running = True

    @property
    def label(self):
        if not self.available:
            return 'No audio'
        return 'M Unmute' if self.muted else 'M Mute'


def main():
    pg.display.init()
    pg.font.init()
    info = pg.display.Info()
    scale = max(1, min(3, info.current_w//W, (info.current_h-70)//H))
    screen = pg.display.set_mode((W*scale, H*scale))
    pg.display.set_caption('TheEscape')
    canvas = pg.Surface((W,H))
    art = City(scale)
    audio = ChaseAudio()
    game = Chase(audio.play)
    clock = pg.time.Clock()
    running = True
    while running:
        dt = min(clock.tick(60)/1000, .05)
        for event in pg.event.get():
            if event.type == pg.QUIT or event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
                running = False
            if event.type == pg.KEYDOWN and event.key == pg.K_r:
                audio.reset()
                game = Chase(audio.play)
            if event.type == pg.KEYDOWN and event.key == pg.K_m:
                audio.toggle()
            if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
                game.boost()
        keys = pg.key.get_pressed()
        steer = int(keys[pg.K_RIGHT] or keys[pg.K_d]) - int(keys[pg.K_LEFT] or keys[pg.K_a])
        throttle = int(keys[pg.K_UP] or keys[pg.K_w]) - int(keys[pg.K_DOWN] or keys[pg.K_s])
        game.update(dt, steer, throttle)
        audio.update(game)
        art.draw(canvas, game, road_center, TRAFFIC, CAR_Y, WALL_AT)
        pg.transform.scale(canvas, screen.get_size(), screen)
        art.draw_hud(screen, game, EXIT_AT, audio.label)
        pg.display.flip()
    pg.quit()


if __name__ == '__main__':
    main()
