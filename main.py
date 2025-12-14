import pygame
import sys
import json
import math
import cv2
import random

# ==================== CLASS DEFINITIONS ====================

class Player:
    
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 7
        self.size = 5
        self.color = (255, 0, 0)  # Merah
        self.visited = []  # Nama fakultas yang sudah dikunjungi
        self.original_image = pygame.image.load('roket.png')
        self.original_image = pygame.transform.scale(self.original_image, 
                                                    (self.size, self.size))
        self.image = self.original_image.copy()
        self.direction = 0  # Derajat saat ini
        self.target_direction = 0  # Arah target yang ingin dicapai
        self.rotation_speed = 8  # Kecepatan rotasi (derajat per frame)
        self.rect = self.image.get_rect(center=(x, y))
    
    def move(self, dx, dy):
        self.x += dx * self.speed
        self.y += dy * self.speed
        
        # Tentukan target direction berdasarkan gerakan
        if dx != 0 or dy != 0:
            # Hitung sudut berdasarkan arah gerakan
            angle = math.degrees(math.atan2(dy, dx))
            # Konversi ke sistem koordinat yang sesuai (0 derajat = atas)
            self.target_direction = -angle + 90
            
            # Normalisasi sudut ke range -180 sampai 180
            while self.target_direction > 180:
                self.target_direction -= 360
            while self.target_direction < -180:
                self.target_direction += 360
        
        # Smooth rotation menuju target direction
        self.smooth_rotate()
        
        # Update rect position
        self.rect = self.image.get_rect(center=(self.x, self.y))
    
    def smooth_rotate(self):
        # Hitung perbedaan sudut
        diff = self.target_direction - self.direction
        
        # Normalisasi diff ke range -180 sampai 180 (jalur terpendek)
        while diff > 180:
            diff -= 360
        while diff < -180:
            diff += 360
        
        # Rotasi bertahap menuju target
        if abs(diff) < self.rotation_speed:
            # Jika sudah dekat, langsung ke target
            self.direction = self.target_direction
        else:
            # Rotasi bertahap
            if diff > 0:
                self.direction += self.rotation_speed
            else:
                self.direction -= self.rotation_speed
        
        # Normalisasi direction
        while self.direction > 180:
            self.direction -= 360
        while self.direction < -180:
            self.direction += 360
        
        # Update gambar dengan rotasi baru
        self.image = pygame.transform.rotate(self.original_image, self.direction)
    
    def draw(self, screen, player_image=None):
        if player_image:
            # Rotasi dulu sebelum digambar
            rotated_image = pygame.transform.rotate(player_image, self.direction)
            rotated_rect = rotated_image.get_rect(center=(self.x, self.y))
            screen.blit(rotated_image, rotated_rect)
        else:
            # Gambar default (segitiga)
            points = [
                (self.x, self.y - self.size//2),
                (self.x - self.size//2, self.y + self.size//2),
                (self.x + self.size//2, self.y + self.size//2)
            ]
            pygame.draw.polygon(screen, self.color, points)
            pygame.draw.polygon(screen, (255, 255, 255), points, 2)


class Checkpoint:
    def __init__(self, name, x, y, prodi):
        self.name = name
        self.x = x
        self.y = y
        self.start_x = x  # Posisi awal
        self.start_y = y  # Posisi awal
        self.prodi = prodi
        self.radius = 40
        self.is_visited = False
        self.color = (255, 215, 0)  # Gold untuk planet
        self.glow_radius = 40
        self.glow_speed = 0.5
        self.rotation_angle = 0  # Untuk rotasi planet
        # Gerakan acak
        self.speed_x = random.uniform(-1, 1)
        self.speed_y = random.uniform(-1, 1)
        self.max_distance = 50  # Jarak maksimal dari posisi awal
        
        # Animasi hilang
        self.is_disappearing = False
        self.disappear_alpha = 255  # Alpha untuk fade out
        self.disappear_scale = 1.0  # Scale untuk shrink effect
        self.is_gone = False  # Flag sudah hilang sempurna
    
    def update(self):
        # Jika sedang hilang, animasikan
        if self.is_disappearing:
            self.disappear_alpha -= 15  # Fade out speed
            self.disappear_scale -= 0.05  # Shrink speed
            
            if self.disappear_alpha <= 0:
                self.disappear_alpha = 0
                self.is_gone = True
            if self.disappear_scale <= 0:
                self.disappear_scale = 0
            
        self.x += self.speed_x
        self.y += self.speed_y
        
        # Hitung jarak dari posisi awal
        distance = math.sqrt((self.x - self.start_x)**2 + (self.y - self.start_y)**2)
        
        # Jika terlalu jauh, balik arah ke posisi awal
        if distance > self.max_distance:
            self.speed_x = -self.speed_x
            self.speed_y = -self.speed_y
        
        # Random perubahan arah sesekali
        if random.randint(0, 100) < 2:  # 2% chance setiap frame
            self.speed_x += random.uniform(-0.3, 0.3)
            self.speed_y += random.uniform(-0.3, 0.3)
            
            # Batasi kecepatan maksimal
            max_speed = 1.5
            if abs(self.speed_x) > max_speed:
                self.speed_x = max_speed if self.speed_x > 0 else -max_speed
            if abs(self.speed_y) > max_speed:
                self.speed_y = max_speed if self.speed_y > 0 else -max_speed
    
    def check_collision(self, player_x, player_y):
        if self.is_gone:
            return False
        distance = math.sqrt((player_x - self.x)**2 + (player_y - self.y)**2)
        return distance < self.radius
    
    def visit(self):
        """Tandai checkpoint sebagai dikunjungi dan mulai animasi hilang"""
        self.is_visited = True
        self.is_disappearing = True
        self.color = (100, 100, 255)  # Biru setelah dikunjungi
    
    def draw(self, screen):
        # Jangan gambar jika sudah hilang
        if self.is_gone:
            return
        
        # Animasi glow pulsing
        self.glow_radius += self.glow_speed
        if self.glow_radius > 50 or self.glow_radius < 35:
            self.glow_speed *= -1
        
        # Update rotasi untuk animasi
        self.rotation_angle += 2
        
        # Terapkan scale pada radius
        scaled_radius = int(self.radius * self.disappear_scale)
        scaled_glow = int(self.glow_radius * self.disappear_scale)
        
        if scaled_radius <= 0 or scaled_glow <= 0:
            return
        
        # Gambar glow effect (lingkaran transparan) dengan alpha
        glow_surface = pygame.Surface((scaled_glow*2, scaled_glow*2), pygame.SRCALPHA)
        glow_alpha = int(30 * (self.disappear_alpha / 255))
        pygame.draw.circle(glow_surface, (*self.color, glow_alpha), 
                          (scaled_glow, scaled_glow), scaled_glow)
        screen.blit(glow_surface, (int(self.x) - scaled_glow, int(self.y) - scaled_glow))
        
        # Gambar planet utama dengan alpha
        planet_surface = pygame.Surface((scaled_radius*2, scaled_radius*2), pygame.SRCALPHA)
        color_with_alpha = (*self.color, self.disappear_alpha)
        pygame.draw.circle(planet_surface, color_with_alpha, 
                          (scaled_radius, scaled_radius), scaled_radius)
        screen.blit(planet_surface, (int(self.x) - scaled_radius, int(self.y) - scaled_radius))
        
        # Gambar gradasi untuk efek 3D dengan alpha
        for i in range(5):
            alpha = int((255 - (i * 40)) * (self.disappear_alpha / 255))
            inner_radius = int((scaled_radius - (i * 3)) * self.disappear_scale)
            if inner_radius > 0:
                color_with_alpha = (*self.color, alpha)
                inner_surface = pygame.Surface((inner_radius*2, inner_radius*2), pygame.SRCALPHA)
                pygame.draw.circle(inner_surface, color_with_alpha, 
                                 (inner_radius, inner_radius), inner_radius)
                screen.blit(inner_surface, (int(self.x) - inner_radius, int(self.y) - inner_radius))
        
        # Gambar pattern rotasi di planet dengan alpha
        pattern_surface = pygame.Surface((scaled_radius*2, scaled_radius*2), pygame.SRCALPHA)
        for i in range(3):
            angle = self.rotation_angle + (i * 60)
            start_x = scaled_radius + math.cos(math.radians(angle)) * scaled_radius * 0.8
            start_y = scaled_radius + math.sin(math.radians(angle)) * scaled_radius * 0.8
            end_x = scaled_radius + math.cos(math.radians(angle + 180)) * scaled_radius * 0.8
            end_y = scaled_radius + math.sin(math.radians(angle + 180)) * scaled_radius * 0.8
            pattern_alpha = int(100 * (self.disappear_alpha / 255))
            pygame.draw.line(pattern_surface, (*self.color, pattern_alpha), 
                           (start_x, start_y), (end_x, end_y), 2)
        screen.blit(pattern_surface, (int(self.x) - scaled_radius, int(self.y) - scaled_radius))


class VideoBackground:
    def __init__(self, video_path, screen_size):
        self.cap = cv2.VideoCapture(video_path)
        self.screen_size = screen_size
        self.current_frame = None
        
        if not self.cap.isOpened():
            print(f"Warning: Video {video_path} tidak bisa dibuka")
            self.cap = None
    
    def get_frame(self):
        if self.cap is None:
            return None
            
        ret, frame = self.cap.read()
        if not ret:
            # Loop video dari awal
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.cap.read()
        
        if ret:
            # Konversi dari BGR (OpenCV) ke RGB (Pygame)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            # Resize ke ukuran screen
            frame = cv2.resize(frame, self.screen_size)
            # Rotate 90 derajat karena OpenCV dan Pygame punya orientasi berbeda
            frame = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
            self.current_frame = frame
            return frame
        return None
    
    def close(self):
        if self.cap:
            self.cap.release()


class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()  # Initialize mixer untuk audio
        
        # Load background music
        try:
            pygame.mixer.music.load('soundku.mp3')  # atau .wav, .ogg
            pygame.mixer.music.set_volume(0.5)  # Volume 50%
            pygame.mixer.music.play(-1)  # Loop forever (-1)
        except:
            print("Warning: soundku tidak ditemukan")

        try:
            self.player_image = pygame.image.load('roket.png')
            self.player_image = pygame.transform.scale(self.player_image, (65, 65))
        except:
            self.player_image = None 
        
        # Load data dari JSON
        with open('data.json', 'r') as f:
            self.data = json.load(f)
        
        # Setup window
        self.width, self.height = self.data['window_size']
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("NesaExplorer - Tur Virtual UNESA")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 32)
        
        # Load start screen VIDEO (bukan image)
        try:
            self.start_video = VideoBackground('start.mp4', (self.width, self.height))
            print("Start video loaded successfully")
        except:
            print("Warning: start.mp4 tidak ditemukan")
            self.start_video = None
        
        # Load video background untuk gameplay
        try:
            self.video_bg = VideoBackground('latar.mp4', (self.width, self.height))
        except:
            print("Warning: latar.mp4 tidak ditemukan")
            self.video_bg = None
        
        # Inisialisasi player
        start_x, start_y = self.data['player_start']
        self.player = Player(start_x, start_y)

        self.checkpoints = []
        for fakultas in self.data['fakultas']:
            checkpoint = Checkpoint(
                fakultas['nama'],
                fakultas['x'],
                fakultas['y'],
                fakultas['program_studi']
            )
            self.checkpoints.append(checkpoint)
        
        # Game state
        self.game_state = "start"  # start, playing, showing_info, game_over, input_prodi
        self.current_info = None
        self.final_score = 0
        self.input_prodi1 = ""
        self.input_prodi2 = ""
        self.message = ""
        
        # Kumpulkan semua prodi untuk validasi
        self.all_prodi = []
        for cp in self.checkpoints:
            self.all_prodi.extend(cp.prodi)
        
        # Bintang latar belakang (jika video tidak ada)
        self.stars = []
        for _ in range(100):
            x = math.floor(random.random() * self.width)
            y = math.floor(random.random() * self.height)
            size = math.floor(random.random() * 3) + 1
            self.stars.append({'x': x, 'y': y, 'size': size})
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if self.video_bg:
                    self.video_bg.close()
                if self.start_video:
                    self.start_video.close()
                return False
            
            if event.type == pygame.KEYDOWN:
                if self.game_state == "start":
                    if event.key == pygame.K_SPACE:
                        self.game_state = "playing"
                
                elif self.game_state == "playing":
                    if event.key == pygame.K_ESCAPE:
                        if self.video_bg:
                            self.video_bg.close()
                        if self.start_video:
                            self.start_video.close()
                        return False
                
                elif self.game_state == "showing_info":
                    if event.key == pygame.K_SPACE:
                        # Cek apakah semua checkpoint sudah dikunjungi
                        if all(cp.is_visited for cp in self.checkpoints):
                            self.game_state = "game_over"
                        else:
                            self.game_state = "playing"
                
                elif self.game_state == "game_over":
                    if event.key == pygame.K_SPACE:
                        self.game_state = "input_prodi"
                
                elif self.game_state == "input_prodi":
                    if event.key == pygame.K_RETURN:
                        # Validasi input
                        self.validate_input()
                    elif event.key == pygame.K_BACKSPACE:
                        if self.input_prodi2:
                            self.input_prodi2 = self.input_prodi2[:-1]
                        elif self.input_prodi1:
                            self.input_prodi1 = self.input_prodi1[:-1]
                    else:
                        # Tambah karakter ke input
                        char = event.unicode
                        if char.isprintable():
                            if len(self.input_prodi1.split(',')) < 2:
                                self.input_prodi1 += char
                            else:
                                self.input_prodi2 += char
                
                elif self.game_state == "final_score":
                    if event.key == pygame.K_SPACE:
                        # Main lagi - reset game
                        self.reset_game()
                    elif event.key == pygame.K_ESCAPE:
                        # Tutup game
                        if self.video_bg:
                            self.video_bg.close()
                        if self.start_video:
                            self.start_video.close()
                        return False
        
        return True
    
    def validate_input(self):
        # Pisahkan input pertama jika ada koma
        inputs = []
        if ',' in self.input_prodi1:
            parts = self.input_prodi1.split(',')
            inputs.append(parts[0].strip())
            inputs.append(parts[1].strip() if len(parts) > 1 else self.input_prodi2.strip())
        else:
            inputs.append(self.input_prodi1.strip())
            inputs.append(self.input_prodi2.strip())
        
        # Validasi
        correct_count = 0
        for inp in inputs:
            if inp in self.all_prodi:
                correct_count += 1
        
        self.final_score = (len(self.player.visited) * 100) + (correct_count * 50)
        
        if correct_count == 2:
            self.message = f"Benar semua! Skor akhir: {self.final_score}"
        elif correct_count == 1:
            self.message = f"Satu benar, satu salah. Skor akhir: {self.final_score}"
        else:
            self.message = f"Keduanya salah. Skor akhir: {self.final_score}"
        
        self.game_state = "final_score"
    
    def reset_game(self):
        """Reset game untuk main lagi"""
        # Reset player
        start_x, start_y = self.data['player_start']
        self.player = Player(start_x, start_y)
        
        # Reset checkpoints
        self.checkpoints = []
        for fakultas in self.data['fakultas']:
            checkpoint = Checkpoint(
                fakultas['nama'],
                fakultas['x'],
                fakultas['y'],
                fakultas['program_studi']
            )
            self.checkpoints.append(checkpoint)
        
        # Reset game state
        self.game_state = "start"
        self.current_info = None
        self.final_score = 0
        self.input_prodi1 = ""
        self.input_prodi2 = ""
        self.message = ""
    
    def update(self):
        if self.game_state == "playing":
            # Update posisi checkpoint (planet bergerak acak dan animasi hilang)
            for checkpoint in self.checkpoints:
                checkpoint.update()
            
            # Handle movement
            keys = pygame.key.get_pressed()
            dx = keys[pygame.K_d] - keys[pygame.K_a]
            dy = keys[pygame.K_s] - keys[pygame.K_w]
            self.player.move(dx, dy)
            
            # Boundary check
            self.player.x = max(0, min(self.width, self.player.x))
            self.player.y = max(0, min(self.height, self.player.y))
            
            # Check collision dengan checkpoint
            for checkpoint in self.checkpoints:
                if not checkpoint.is_visited and checkpoint.check_collision(self.player.x, self.player.y):
                    checkpoint.visit()
                    self.player.visited.append(checkpoint.name)
                    self.current_info = {
                        'fakultas': checkpoint.name,
                        'prodi': checkpoint.prodi
                    }
                    self.game_state = "showing_info"
                    break
    
    def draw(self):
        # Start screen dengan VIDEO
        if self.game_state == "start":
            self.draw_start_screen()
            return
        
        # Background
        if self.video_bg:
            # Gambar video background
            frame = self.video_bg.get_frame()
            if frame:
                self.screen.blit(frame, (0, 0))
            else:
                self.draw_space_background()
        else:
            self.draw_space_background()
        
        # Draw checkpoints (hanya yang belum hilang)
        for checkpoint in self.checkpoints:
            if not checkpoint.is_gone:
                checkpoint.draw(self.screen)
        
        # Draw player
        self.player.draw(self.screen, self.player_image)
        
        # Draw HUD
        visited_count = len(self.player.visited)
        total_count = len(self.checkpoints)
        hud_text = f"Fakultas dikunjungi: {visited_count}/{total_count}"
        # Shadow untuk HUD
        shadow_surface = self.font.render(hud_text, True, (0, 0, 0))
        self.screen.blit(shadow_surface, (12, 12))
        # HUD utama
        text_surface = self.font.render(hud_text, True, (255, 255, 255))
        self.screen.blit(text_surface, (10, 10))
        
        # Draw instruksi
        if self.game_state == "playing":
            inst_font = pygame.font.Font(None, 24)
            shadow_inst = inst_font.render("WASD: Gerak | ESC: Keluar", True, (0, 0, 0))
            self.screen.blit(shadow_inst, (12, self.height - 28))
            inst_text = inst_font.render("WASD: Gerak | ESC: Keluar", True, (200, 200, 200))
            self.screen.blit(inst_text, (10, self.height - 30))
        
        # Draw info panel jika sedang menunjukkan info
        if self.game_state == "showing_info" and self.current_info:
            self.draw_info_panel()
        
        # Draw game over screen
        elif self.game_state == "game_over":
            self.draw_game_over_screen()
        
        # Draw input screen
        elif self.game_state == "input_prodi":
            self.draw_input_screen()
        
        # Draw final score
        elif self.game_state == "final_score":
            self.draw_final_score()
    
    def draw_start_screen(self):
        """Gambar halaman start dengan VIDEO"""
        if self.start_video:
            # Ambil frame dari video start
            frame = self.start_video.get_frame()
            if frame:
                self.screen.blit(frame, (0, 0))
            else:
                # Fallback ke background default
                self.draw_space_background()
        else:
            # Background default jika video tidak ada
            self.draw_space_background()
        
        # Overlay gelap semi-transparan
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        self.screen.blit(overlay, (0, 0))
        
        # Instruksi dengan animasi berkedip
        inst_font = pygame.font.Font(None, 48)
        # Buat efek berkedip
        alpha = abs(math.sin(pygame.time.get_ticks() * 0.003)) * 255
        inst_surface = pygame.Surface((500, 60), pygame.SRCALPHA)
        inst_text = inst_font.render("Tekan SPACE untuk mulai", True, (255, 255, 0, int(alpha)))
        inst_surface.blit(inst_text, (0, 0))
        self.screen.blit(inst_surface, (self.width//2 - 200, self.height - 150))
    
    def draw_space_background(self):
        """Gambar background luar angkasa dengan bintang"""
        self.screen.fill((10, 10, 30))  # Biru sangat gelap
        
        # Gambar bintang
        for star in self.stars:
            # Buat bintang berkelip
            brightness = 150 + int(math.sin(pygame.time.get_ticks() * 0.001 + star['x']) * 100)
            color = (brightness, brightness, brightness)
            pygame.draw.circle(self.screen, color, (star['x'], star['y']), star['size'])
    
    def draw_info_panel(self):
        # Hitung tinggi panel berdasarkan jumlah prodi
        num_prodi = len(self.current_info['prodi'])
        panel_height = 200 + (num_prodi * 35)  # Tinggi dinamis
        panel_width = 650
        panel_x = (self.width - panel_width) // 2  # Center horizontal
        panel_y = 80
        
        # Panel semi-transparan dengan scrolling jika terlalu banyak
        max_height = self.height - 160
        if panel_height > max_height:
            panel_height = max_height
        
        overlay = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 50, 230))
        self.screen.blit(overlay, (panel_x, panel_y))
        
        # Border dengan glow
        pygame.draw.rect(self.screen, (150, 150, 255), 
                        (panel_x, panel_y, panel_width, panel_height), 4)
        pygame.draw.rect(self.screen, (100, 100, 200), 
                        (panel_x-2, panel_y-2, panel_width+4, panel_height+4), 2)
        
        # Judul
        title_font = pygame.font.Font(None, 44)
        title_text = self.current_info['fakultas']
        title = title_font.render(title_text, True, (255, 255, 0))
        title_x = panel_x + (panel_width - title.get_width()) // 2
        self.screen.blit(title, (title_x, panel_y + 20))
        
        # Garis pemisah
        pygame.draw.line(self.screen, (150, 150, 255), 
                        (panel_x + 20, panel_y + 70),
                        (panel_x + panel_width - 20, panel_y + 70), 2)
        
        # Daftar prodi
        prodi_font = pygame.font.Font(None, 26)
        y = panel_y + 90
        
        header = prodi_font.render("Program Studi:", True, (200, 255, 200))
        self.screen.blit(header, (panel_x + 30, y))
        y += 40
        
        # Tampilkan prodi dengan scrollable area
        max_y = panel_y + panel_height - 60
        for i, prodi in enumerate(self.current_info['prodi']):
            if y + 30 > max_y:
                # Tampilkan indikator "..." jika ada lebih banyak
                more_text = prodi_font.render("...", True, (200, 200, 200))
                self.screen.blit(more_text, (panel_x + 50, y))
                break
            
            # Buat text dengan word wrap jika terlalu panjang
            max_width = panel_width - 100
            if prodi_font.size(prodi)[0] > max_width:
                # Potong text dan tambah "..."
                while prodi_font.size(prodi + "...")[0] > max_width and len(prodi) > 0:
                    prodi = prodi[:-1]
                prodi += "..."
            
            text = prodi_font.render(f"• {prodi}", True, (255, 255, 255))
            self.screen.blit(text, (panel_x + 50, y))
            y += 30
        
        # Instruksi di bawah
        inst_font = pygame.font.Font(None, 28)
        inst = inst_font.render("Tekan SPACE untuk melanjutkan", True, (255, 255, 0))
        inst_x = panel_x + (panel_width - inst.get_width()) // 2
        self.screen.blit(inst, (inst_x, panel_y + panel_height - 35))
    
    def draw_game_over_screen(self):
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        font_big = pygame.font.Font(None, 64)
        font_med = pygame.font.Font(None, 36)
        
        congrats = font_big.render("SELAMAT!", True, (255, 255, 0))
        self.screen.blit(congrats, (self.width//2 - 120, 150))
        
        message = font_med.render("Anda telah mengunjungi semua fakultas", True, (255, 255, 255))
        self.screen.blit(message, (self.width//2 - 220, 250))
        
        inst = font_med.render("Tekan SPACE untuk memasukkan nama prodi", True, (200, 255, 200))
        self.screen.blit(inst, (self.width//2 - 250, 350))
    
    def draw_input_screen(self):
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        font_big = pygame.font.Font(None, 48)
        font_med = pygame.font.Font(None, 36)
        
        title = font_big.render("INPUT NAMA PRODI", True, (255, 255, 0))
        self.screen.blit(title, (self.width//2 - 150, 100))
        
        inst = font_med.render("Masukkan 2 nama prodi yang ada di UNESA:", True, (255, 255, 255))
        self.screen.blit(inst, (self.width//2 - 250, 180))
        
        # Input box 1
        pygame.draw.rect(self.screen, (255, 255, 255), (150, 250, 500, 40), 2)
        input1_text = font_med.render(f"1. {self.input_prodi1}", True, (255, 255, 255))
        self.screen.blit(input1_text, (160, 255))
        
        # Input box 2
        pygame.draw.rect(self.screen, (255, 255, 255), (150, 320, 500, 40), 2)
        input2_text = font_med.render(f"2. {self.input_prodi2}", True, (255, 255, 255))
        self.screen.blit(input2_text, (160, 325))
        
        # Instruksi
        inst2 = font_med.render("Pisahkan dengan koma atau isi kedua kotak", True, (200, 200, 255))
        self.screen.blit(inst2, (self.width//2 - 220, 400))
        
        enter_inst = font_med.render("Tekan ENTER untuk submit", True, (255, 255, 0))
        self.screen.blit(enter_inst, (self.width//2 - 150, 480))
    
    def draw_final_score(self):
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        font_big = pygame.font.Font(None, 64)
        font_med = pygame.font.Font(None, 36)
        font_small = pygame.font.Font(None, 28)
        
        title = font_big.render("SKOR AKHIR", True, (255, 255, 0))
        self.screen.blit(title, (self.width//2 - 130, 150))
        
        score_text = font_med.render(f"Skor: {self.final_score}", True, (255, 255, 255))
        self.screen.blit(score_text, (self.width//2 - 80, 250))
        
        message_text = font_med.render(self.message, True, (200, 255, 200))
        self.screen.blit(message_text, (self.width//2 - 200, 320))
        
        # Instruksi dengan kotak
        box_y = 420
        box_height = 80
        box_width = 400
        box_x = self.width//2 - box_width//2
        
        # Kotak semi-transparan
        box_surface = pygame.Surface((box_width, box_height), pygame.SRCALPHA)
        box_surface.fill((50, 50, 100, 150))
        self.screen.blit(box_surface, (box_x, box_y))
        pygame.draw.rect(self.screen, (150, 150, 255), (box_x, box_y, box_width, box_height), 2)
        
        # Teks instruksi
        inst1 = font_small.render("SPACE - Main Lagi", True, (255, 255, 100))
        inst2 = font_small.render("ESC - Keluar", True, (255, 100, 100))
        
        self.screen.blit(inst1, (self.width//2 - 80, box_y + 20))
        self.screen.blit(inst2, (self.width//2 - 60, box_y + 50))
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()


# ==================== RUN GAME ====================

if __name__ == "__main__":
    game = Game()
    game.run()