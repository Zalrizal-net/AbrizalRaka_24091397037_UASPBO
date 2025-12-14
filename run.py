import tkinter as tk
from tkinter import ttk, messagebox
from abc import ABC, abstractmethod
import random
import json
import os
from datetime import datetime

# ABSTRACT CLASS (Abstraction)
class GameBase(ABC):
    """Base class untuk game dengan konsep Abstraction dan Encapsulation"""
    def __init__(self, max_attempts):
        self._secret_number = None  # Encapsulation: private attribute
        self._attempts_left = max_attempts
        self._max_attempts = max_attempts
        self._score = 100
        self._clue_used = False
        self._clue_available = True
        self.generate_number()
    
    @abstractmethod
    def generate_number(self):
        pass
    
    @abstractmethod
    def give_clue(self):
        pass
    
    @abstractmethod
    def get_range_text(self):
        pass
    
    # Encapsulation: Getter methods
    def get_secret_number(self):
        return self._secret_number
    
    def get_attempts_left(self):
        return self._attempts_left
    
    def get_score(self):
        return self._score
    
    def is_clue_available(self):
        return self._clue_available and not self._clue_used
    
    def check_guess(self, guess):
        """Concrete method untuk mengecek tebakan"""
        if self._attempts_left <= 0:
            return "no_attempts"
        
        self._attempts_left -= 1
        
        if guess == self._secret_number:
            self._calculate_final_score()
            return "correct"
        elif guess > self._secret_number:
            # Cek apakah ini adalah percobaan terakhir
            if self._attempts_left == 0:
                self._score = 0  
                return "no_attempts"
            return "too_high"
        else:
            # Cek apakah ini adalah percobaan terakhir
            if self._attempts_left == 0:
                self._score = 0  
                return "no_attempts"
            return "too_low"
    
    def use_clue(self):
        """Menggunakan clue"""
        if self._clue_available and not self._clue_used:
            self._clue_used = True
            self._score -= 20  # Penalti untuk menggunakan clue
            return self.give_clue()
        return None
    
    def _calculate_final_score(self):
        """Menghitung skor akhir"""
        attempts_used = self._max_attempts - self._attempts_left
        self._score = max(0, self._score - (attempts_used * 5))
    
    def get_game_status(self):
        """Mengembalikan status game"""
        return {
            'score': self._score,
            'attempts_left': self._attempts_left,
            'clue_used': self._clue_used
        }

# (Inheritance & Polymorphism)
class EasyGame(GameBase):
    def __init__(self):
        super().__init__(max_attempts=3)
    
    def generate_number(self):
        self._secret_number = random.randint(1, 50)
    
    def give_clue(self):
        first_digit = int(str(self._secret_number)[0])
        return f"🎯 CLUE: Digit PERTAMA adalah: {first_digit}"
    
    def get_range_text(self):
        return "1-50"

class HardGame(GameBase):
    def __init__(self):
        super().__init__(max_attempts=3)
    
    def generate_number(self):
        self._secret_number = random.randint(1, 100)
    
    def give_clue(self):
        last_digit = self._secret_number % 10
        return f"🎯 CLUE: Digit TERAKHIR adalah: {last_digit}"
    
    def get_range_text(self):
        """Polymorphism: Range text untuk Hard"""
        return "1-100"


#  Encapsulation
class Leaderboard:
    def __init__(self, filename="leaderboard.json"):
        self._filename = filename  
        self._scores = self._load_scores()
    
    def _load_scores(self):
        """Load scores dari file - Private method"""
        if os.path.exists(self._filename):
            try:
                with open(self._filename, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_score(self, player_name, score, level):
    
        new_entry = {
            'name': player_name,
            'score': score,
            'level': level,
            'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self._scores.append(new_entry)
        # Urutkan berdasarkan score tertinggi
        self._scores.sort(key=lambda x: x['score'], reverse=True)
        # Simpan hanya 10 terbaik
        self._scores = self._scores[:10]
        
        # Save ke file
        with open(self._filename, 'w') as f:
            json.dump(self._scores, f, indent=2)
    
    def get_top_scores(self, limit=5):
        """Mendapatkan top scores"""
        return self._scores[:limit]


# MAIN APPLICATION GUI
class NumberGuessingGame:
    """Main application class"""
    def __init__(self, root):
        self.root = root
        self.root.title("🎮 Game Tebak Angka dengan Clue")
        self.root.geometry("1080x720")
        self.root.configure(bg='#2c3e50')
        # Game state
        self.current_game = None
        self.leaderboard = Leaderboard()
        self.player_name = ""
        self.current_level = "" 
        # Setup GUI
        self.setup_styles()
        self.create_main_menu()
    
    def setup_styles(self):
        """Setup style untuk aplikasi"""
        self.style = ttk.Style()
        self.style.configure('Primary.TButton',
                           font=('Arial', 12, 'bold'),
                           padding=10)
        self.style.configure('Success.TButton',
                           font=('Arial', 12, 'bold'),
                           padding=10)
        self.style.configure('Danger.TButton',
                           font=('Arial', 12, 'bold'),
                           padding=10)
    
    def clear_window(self):
        """Clear semua widget dari window"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def create_main_menu(self):
        """Membuat menu utama"""
        self.clear_window()
        
        # Reset ukuran window ke ukuran normal
        self.root.geometry("1080x720")
        
        # Title
        title_frame = tk.Frame(self.root, bg='#2c3e50')
        title_frame.pack(pady=30)
        
        tk.Label(title_frame, 
                text="🎮 TEBAK ANGKA", 
                font=('Arial', 32, 'bold'),
                bg='#2c3e50',
                fg='#1abc9c').pack()
        
        tk.Label(title_frame,
                text="Dengan Fitur Clue 1 Digit",
                font=('Arial', 16),
                bg='#2c3e50',
                fg='#bdc3c7').pack(pady=10)
        
        # Player name input
        input_frame = tk.Frame(self.root, bg='#2c3e50')
        input_frame.pack(pady=20)
        
        tk.Label(input_frame,
                text="Masukkan Nama Anda:",
                font=('Arial', 14),
                bg='#2c3e50',
                fg='#ecf0f1').pack()
        
        self.name_entry = tk.Entry(input_frame,
                                 font=('Arial', 14),
                                 width=30,
                                 justify='center')
        self.name_entry.pack(pady=10)
        self.name_entry.insert(0, "Player")
        
        # Level selection
        level_frame = tk.Frame(self.root, bg='#2c3e50')
        level_frame.pack(pady=20)
        
        tk.Label(level_frame,
                text="Pilih Level Kesulitan:",
                font=('Arial', 14, 'bold'),
                bg='#2c3e50',
                fg='#ecf0f1').pack(pady=10)
        
        button_frame = tk.Frame(level_frame, bg='#2c3e50')
        button_frame.pack()
        
        # Easy button
        easy_btn = ttk.Button(button_frame,
                            text="🎮 EASY\n(1-50, 3 kesempatan)",
                            style='Success.TButton',
                            command=lambda: self.start_game('easy'),
                            width=25)
        easy_btn.pack(side=tk.LEFT, padx=10, pady=10)
        
        # Hard button
        hard_btn = ttk.Button(button_frame,
                            text="🔥 HARD\n(1-100, 3 kesempatan)",
                            style='Danger.TButton',
                            command=lambda: self.start_game('hard'),
                            width=25)
        hard_btn.pack(side=tk.LEFT, padx=10, pady=10)
        
        # Leaderboard
        self.show_leaderboard()
    
    def show_leaderboard(self):
        """Menampilkan leaderboard"""
        leaderboard_frame = tk.Frame(self.root, bg='#34495e', relief=tk.RAISED, bd=2)
        leaderboard_frame.pack(pady=30, padx=50, fill=tk.BOTH)
        
        tk.Label(leaderboard_frame,
                text="🏆 TOP 5 SCORES",
                font=('Arial', 16, 'bold'),
                bg='#34495e',
                fg='#f1c40f').pack(pady=10)
        
        scores = self.leaderboard.get_top_scores(5)
        
        if not scores:
            tk.Label(leaderboard_frame,
                    text="Belum ada scores",
                    font=('Arial', 12),
                    bg='#34495e',
                    fg='#bdc3c7').pack(pady=10)
        else:
            for i, score in enumerate(scores, 1):
                score_text = f"{i}. {score['name']} - {score['score']} pts ({score['level']})"
                tk.Label(leaderboard_frame,
                        text=score_text,
                        font=('Arial', 12),
                        bg='#34495e',
                        fg='#ecf0f1').pack(pady=2)
    
    def start_game(self, level):
        if hasattr(self, 'name_entry') and self.name_entry.winfo_exists():
            self.player_name = self.name_entry.get() or "Player"
        elif not self.player_name:
            self.player_name = "Player"
            
        self.current_level = level
        
        # Polymorphism: Membuat game berdasarkan level
        if level == 'easy':
            self.current_game = EasyGame()  # Inheritance
        else:
            self.current_game = HardGame()  # Inheritance
        
        self.create_game_ui()
    
    def create_game_ui(self):
        self.clear_window()
        
        # Header
        header_frame = tk.Frame(self.root, bg='#2c3e50')
        header_frame.pack(fill=tk.X, pady=20)
        
        tk.Label(header_frame,
                text=f"Player: {self.player_name}",
                font=('Arial', 14, 'bold'),
                bg='#2c3e50',
                fg='#3498db').pack(side=tk.LEFT, padx=20)
        
        # Polymorphism: get_range_text() berbeda untuk setiap class
        level_text = f"{self.current_level.upper()} ({self.current_game.get_range_text()})"
        tk.Label(header_frame,
                text=f"Level: {level_text}",
                font=('Arial', 14, 'bold'),
                bg='#2c3e50',
                fg='#e74c3c').pack(side=tk.RIGHT, padx=20)
        
        # Game info
        info_frame = tk.Frame(self.root, bg='#34495e', relief=tk.RAISED, bd=2)
        info_frame.pack(pady=10, padx=50, fill=tk.X)
        
        self.score_label = tk.Label(info_frame,
                                   text=f"Skor: {self.current_game.get_score()}",
                                   font=('Arial', 14, 'bold'),
                                   bg='#34495e',
                                   fg='#2ecc71')
        self.score_label.pack(side=tk.LEFT, padx=20, pady=10)
        
        self.attempts_label = tk.Label(info_frame,
                                      text=f"Sisa Percobaan: {self.current_game.get_attempts_left()}",
                                      font=('Arial', 14, 'bold'),
                                      bg='#34495e',
                                      fg='#e74c3c')
        self.attempts_label.pack(side=tk.RIGHT, padx=20, pady=10)
        
        # Input frame
        input_frame = tk.Frame(self.root, bg='#2c3e50')
        input_frame.pack(pady=30)
        
        tk.Label(input_frame,
                text="Masukkan tebakan Anda",
                font=('Arial', 16),
                bg='#2c3e50',
                fg='#ecf0f1').pack(pady=10)
        
        self.guess_entry = tk.Entry(input_frame,
                                  font=('Arial', 24, 'bold'),
                                  width=10,
                                  justify='center')
        self.guess_entry.pack(pady=10)
        self.guess_entry.focus()
        
        # Bind Enter key
        self.guess_entry.bind('<Return>', lambda e: self.submit_guess())
        
        # Buttons
        button_frame = tk.Frame(self.root, bg='#2c3e50')
        button_frame.pack(pady=20)
        
        guess_btn = ttk.Button(button_frame,
                             text="🎯 TEBAK",
                             style='Primary.TButton',
                             command=self.submit_guess)
        guess_btn.pack(side=tk.LEFT, padx=10)
        
        self.clue_btn = ttk.Button(button_frame,
                                 text="💡 Minta CLUE (-20 pts)",
                                 style='Success.TButton',
                                 command=self.use_clue)
        self.clue_btn.pack(side=tk.LEFT, padx=10)
        
        quit_btn = ttk.Button(button_frame,
                            text="🏠 Menu Utama",
                            style='Danger.TButton',
                            command=self.create_main_menu)
        quit_btn.pack(side=tk.LEFT, padx=10)
        
        # Feedback area
        self.feedback_frame = tk.Frame(self.root, bg='#2c3e50')
        self.feedback_frame.pack(pady=20, padx=50, fill=tk.BOTH)
        
        self.feedback_label = tk.Label(self.feedback_frame,
                                      text="Mulai menebak!",
                                      font=('Arial', 14),
                                      bg='#2c3e50',
                                      fg='#bdc3c7')
        self.feedback_label.pack()
        
        # Update clue button state
        self.update_clue_button()
    
    def update_clue_button(self):
        """Update state clue button"""
        if self.current_game and self.current_game.is_clue_available():
            self.clue_btn.config(state=tk.NORMAL)
        else:
            self.clue_btn.config(state=tk.DISABLED)
    
    def submit_guess(self):
        """Submit tebakan"""
        try:
            guess = int(self.guess_entry.get())
            
            # Validasi range berdasarkan game type (Polymorphism)
            range_parts = self.current_game.get_range_text().split('-')
            min_range = int(range_parts[0])
            max_range = int(range_parts[1])
            
            if guess < min_range or guess > max_range:
                messagebox.showwarning("Warning", 
                                    f"Masukkan angka antara {min_range} dan {max_range}!")
                return
            
            # Cek tebakan
            result = self.current_game.check_guess(guess)
            
            # Update UI berdasarkan hasil
            self.update_game_ui(result, guess)
            
        except ValueError:
            messagebox.showerror("Error", "Masukkan angka yang valid!")
    
    def update_game_ui(self, result, guess):
        """Update UI setelah tebakan"""
        # Update labels
        status = self.current_game.get_game_status()
        self.score_label.config(text=f"Skor: {status['score']}")
        self.attempts_label.config(text=f"Sisa Percobaan: {status['attempts_left']}")
        
        # Clear entry
        self.guess_entry.delete(0, tk.END)
        
        # Berikan feedback
        if result == "correct":
            self.feedback_label.config(
                text=f"🎉 BENAR! Angka {guess} adalah jawaban yang tepat!",
                fg='#2ecc71',
                font=('Arial', 16, 'bold')
            )
            # Tampilkan menu menang
            self.root.after(1000, lambda: self.show_game_over(win=True))
        
        elif result == "no_attempts":
            self.feedback_label.config(
                text=f"😢 Kesempatan Habis! Angka yang benar adalah {self.current_game.get_secret_number()}",
                fg='#e74c3c',
                font=('Arial', 16, 'bold')
            )
            # Tampilkan menu kalah
            self.root.after(1500, lambda: self.show_game_over(win=False))
        
        elif result == "too_high":
            self.feedback_label.config(
                text=f"📈 {guess} terlalu TINGGI! Coba angka lebih kecil.",
                fg='#e74c3c'
            )
        
        elif result == "too_low":
            self.feedback_label.config(
                text=f"📉 {guess} terlalu RENDAH! Coba angka lebih besar.",
                fg='#3498db'
            )
        
        # Update clue button hanya jika game belum selesai
        if result not in ["correct", "no_attempts"]:
            self.update_clue_button()
    
    def use_clue(self):
        if self.current_game and self.current_game.is_clue_available():
            clue = self.current_game.use_clue()  
            if clue:
                self.feedback_label.config(
                    text=clue,
                    fg='#f1c40f'
                )
                # Update score display
                status = self.current_game.get_game_status()
                self.score_label.config(text=f"Skor: {status['score']}")
                self.update_clue_button()
    
    def show_game_over(self, win=True):
        """Menampilkan game over screen dengan menu jelas"""
        self.clear_window()
        
        # Ubah ukuran window untuk game over
        self.root.geometry("800x600")
        
        # Main container
        container = tk.Frame(self.root, bg='#2c3e50')
        container.pack(expand=True, fill=tk.BOTH)
        
        if win:
            # MENANG
            tk.Label(container,
                    text="🎉 🎊 🎈",
                    font=('Arial', 48),
                    bg='#2c3e50',
                    fg='#f1c40f').pack(pady=20)
            
            tk.Label(container,
                    text="SELAMAT!",
                    font=('Arial', 36, 'bold'),
                    bg='#2c3e50',
                    fg='#2ecc71').pack(pady=10)
            
            tk.Label(container,
                    text="ANDA MENANG!",
                    font=('Arial', 28, 'bold'),
                    bg='#2c3e50',
                    fg='#2ecc71').pack(pady=5)
        else:
            # KALAH
            tk.Label(container,
                    text="💀 GAME OVER 💀",
                    font=('Arial', 36, 'bold'),
                    bg='#2c3e50',
                    fg='#e74c3c').pack(pady=30)
            
            tk.Label(container,
                    text="Kesempatan Habis!",
                    font=('Arial', 24),
                    bg='#2c3e50',
                    fg='#e74c3c').pack(pady=10)
        
        # Score info
        final_score = self.current_game.get_score()
        
        score_frame = tk.Frame(container, bg='#34495e', relief=tk.RAISED, bd=3)
        score_frame.pack(pady=30, padx=100, fill=tk.X)
        
        tk.Label(score_frame,
                text=f"Skor Akhir: {final_score}",
                font=('Arial', 24, 'bold'),
                bg='#34495e',
                fg='#3498db').pack(pady=15)
        
        tk.Label(score_frame,
                text=f"Angka Rahasia: {self.current_game.get_secret_number()}",
                font=('Arial', 20),
                bg='#34495e',
                fg='#9b59b6').pack(pady=10)
        
        # Save to leaderboard
        level_name = "Easy" if isinstance(self.current_game, EasyGame) else "Hard"
        self.leaderboard.save_score(self.player_name, final_score, level_name)
        
        # Menu buttons
        tk.Label(container,
                text="Apa yang ingin Anda lakukan?",
                font=('Arial', 18),
                bg='#2c3e50',
                fg='#ecf0f1').pack(pady=30)
        
        button_frame = tk.Frame(container, bg='#2c3e50')
        button_frame.pack(pady=20)
        
        # Button MAIN LAGI - Fix: Simpan level dalam variabel lokal
        current_level = self.current_level
        play_again_btn = tk.Button(button_frame,
                                   text="🔄 MAIN LAGI",
                                   font=('Arial', 16, 'bold'),
                                   bg='#27ae60',
                                   fg='white',
                                   activebackground='#2ecc71',
                                   activeforeground='white',
                                   command=lambda lvl=current_level: self.start_game(lvl),
                                   width=15,
                                   height=2,
                                   relief=tk.RAISED,
                                   bd=3,
                                   cursor='hand2')
        play_again_btn.pack(side=tk.LEFT, padx=15)
        
        # Button MENU UTAMA
        menu_btn = tk.Button(button_frame,
                            text="🏠 MENU UTAMA",
                            font=('Arial', 16, 'bold'),
                            bg='#3498db',
                            fg='white',
                            activebackground='#5dade2',
                            activeforeground='white',
                            command=self.create_main_menu,
                            width=15,
                            height=2,
                            relief=tk.RAISED,
                            bd=3,
                            cursor='hand2')
        menu_btn.pack(side=tk.LEFT, padx=15)
        
        # Button LEADERBOARD
        leaderboard_btn = tk.Button(button_frame,
                                    text="🏆 LEADERBOARD",
                                    font=('Arial', 16, 'bold'),
                                    bg='#f39c12',
                                    fg='white',
                                    activebackground='#f1c40f',
                                    activeforeground='white',
                                    command=self.show_leaderboard_popup,
                                    width=15,
                                    height=2,
                                    relief=tk.RAISED,
                                    bd=3,
                                    cursor='hand2')
        leaderboard_btn.pack(side=tk.LEFT, padx=15)

    def show_leaderboard_popup(self):
        """Menampilkan leaderboard di popup window"""
        popup = tk.Toplevel(self.root)
        popup.title("🏆 Leaderboard")
        popup.geometry("500x500")
        popup.configure(bg='#2c3e50')
        popup.transient(self.root)
        popup.grab_set()
        
        tk.Label(popup,
                text="🏆 TOP 10 SCORES 🏆",
                font=('Arial', 22, 'bold'),
                bg='#2c3e50',
                fg='#f1c40f').pack(pady=20)
        
        scores = self.leaderboard.get_top_scores(10)
        
        if not scores:
            tk.Label(popup,
                    text="Belum ada scores",
                    font=('Arial', 14),
                    bg='#2c3e50',
                    fg='#bdc3c7').pack(pady=20)
        else:
            # Scrollable frame
            canvas = tk.Canvas(popup, bg='#2c3e50', highlightthickness=0)
            scrollbar = tk.Scrollbar(popup, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg='#2c3e50')
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            for i, score in enumerate(scores, 1):
                score_frame = tk.Frame(scrollable_frame, bg='#34495e', relief=tk.RAISED, bd=2)
                score_frame.pack(fill=tk.X, padx=30, pady=5)
                
                # Medal untuk 3 teratas
                if i == 1:
                    medal = "🥇"
                    color = "#FFD700"
                elif i == 2:
                    medal = "🥈"
                    color = "#C0C0C0"
                elif i == 3:
                    medal = "🥉"
                    color = "#CD7F32"
                else:
                    medal = f"{i}."
                    color = "#ecf0f1"
                
                tk.Label(score_frame,
                        text=f"{medal}",
                        font=('Arial', 16, 'bold'),
                        bg='#34495e',
                        fg=color,
                        width=3).pack(side=tk.LEFT, padx=5, pady=10)
                
                tk.Label(score_frame,
                        text=f"{score['name']}",
                        font=('Arial', 14, 'bold'),
                        bg='#34495e',
                        fg='#ecf0f1',
                        width=15,
                        anchor='w').pack(side=tk.LEFT, padx=5)
                
                tk.Label(score_frame,
                        text=f"{score['score']} pts",
                        font=('Arial', 14, 'bold'),
                        bg='#34495e',
                        fg='#2ecc71',
                        width=10).pack(side=tk.LEFT, padx=5)
                
                tk.Label(score_frame,
                        text=f"({score['level']})",
                        font=('Arial', 12),
                        bg='#34495e',
                        fg='#3498db').pack(side=tk.LEFT, padx=5)
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
        
        # Close button
        tk.Button(popup,
                text="Tutup",
                font=('Arial', 12, 'bold'),
                bg='#e74c3c',
                fg='white',
                command=popup.destroy,
                width=15,
                cursor='hand2').pack(pady=20)

# MAIN EXECUTION
if __name__ == "__main__":
    root = tk.Tk()
    app = NumberGuessingGame(root)
    root.mainloop()