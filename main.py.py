import tkinter as tk
from tkinter import messagebox
from pathlib import Path
import threading
import random
import json
import re
import time
import math
import wave
import struct
from queue import Queue, Empty
import urllib.parse
import urllib.request
from io import BytesIO
from tkinter import font as tkfont


import chess
import chess.engine

try:
    import winsound
except ImportError:
    winsound = None

try:
    import websocket
except ImportError:
    websocket = None

try:
    import pygame
except ImportError:
    pygame = None



# ============================================================
# SETTINGS
# ============================================================

WINDOW_WIDTH = 1600
WINDOW_HEIGHT = 900
BOARD_SIZE = 544
SQUARE_SIZE = BOARD_SIZE // 8

BG = "#E8DFC8"
PANEL = "#F4EBDD"
PANEL_LIGHT = "#EADFCA"
PANEL_DARK = "#DCCEB2"
BORDER = "#CCBE9F"
ACCENT = "#6E8E50"
ACCENT_HOVER = "#819E62"
ORANGE = "#BD884A"
TEXT = "#3D352A"
MUTED = "#817663"
LIGHT = "#EEEED2"
DARK = "#769656"

PIECES = {
    chess.KING: "\u265a",
    chess.QUEEN: "\u265b",
    chess.ROOK: "\u265c",
    chess.BISHOP: "\u265d",
    chess.KNIGHT: "\u265e",
    chess.PAWN: "\u265f",
}

PIECE_VALUES = {
    chess.PAWN: 1,
    chess.KNIGHT: 3,
    chess.BISHOP: 3,
    chess.ROOK: 5,
    chess.QUEEN: 9,
    chess.KING: 100,
}

# Normal Stockfish difficulty levels.
DIFFICULTIES = {
    # BEGINNER is handled separately: it deliberately plays random legal moves.
    # The other levels scale engine strength and thinking time progressively.
    "BEGINNER": {"skill": 0, "elo": 1320, "limit": True, "time": 0.05},
    "EASY": {"skill": 0, "elo": 1320, "limit": True, "time": 0.12},
    "MEDIUM": {"skill": 7, "elo": 1600, "limit": True, "time": 0.35},
    "HARD": {"skill": 15, "elo": 2200, "limit": True, "time": 0.90},
    "EXPERT": {"skill": 20, "elo": None, "limit": False, "time": 2.50},
}



BOARD_THEMES = {
    "Classic Green": ("#EEEED2", "#769656"),
    "Ocean Blue": ("#E2EAF2", "#6386A8"),
    "Forest": ("#E5EBD7", "#627F58"),
    "Walnut": ("#EAD7B5", "#986B46"),
    "Midnight": ("#AAB5C2", "#52677F"),
}

PROFILE_AVATARS = ["♘", "♕", "♔", "♖", "🐺", "🦊", "🐉", "⚡", "🦅", "🦁", "🐯", "🦈", "🦂", "🦉", "🐲", "👑", "🔥", "🌙", "☄️", "🛡️", "🧠", "🦇", "🐻", "🦝", "🐸", "🐙", "🦄", "🐧", "🦖", "💎"]
BOT_NAME_PREFIXES = [
    "Knight", "Velvet", "Misty", "Queen", "Silent", "Castle", "Pixel",
    "Rapid", "Shadow", "Royal", "Crimson", "Golden", "Frost", "Storm",
    "Midnight", "Silver", "Neon", "Clever", "Phantom", "Thunder",
    "Emerald", "Blazing", "Swift", "Iron", "Cosmic", "Lucky",
]
BOT_NAME_SUFFIXES = [
    "Fox", "Rook", "Bishop", "Blitz", "Knight", "King", "Pawn", "Raven",
    "Ace", "Wolf", "Falcon", "Tiger", "Dragon", "Viper", "Check",
    "Mate", "Hunter", "Gambit", "Castle", "Comet", "Spark", "Storm",
    "Shadow", "Fury", "Legend", "Tactician",
]
BOT_NAMES = [f"{a}{b}" for a in BOT_NAME_PREFIXES for b in BOT_NAME_SUFFIXES]


COACH_LESSONS = {
    "Piece Movement": "THE SIX CHESS PIECES\n\n"
        "PAWN  •  Moves one square forward (two from its starting square). "
        "It captures one square diagonally. A pawn reaching the last rank promotes, usually to a queen.\n\n"
        "ROOK  •  Moves any number of squares horizontally or vertically.\n\n"
        "BISHOP  •  Moves diagonally any number of squares. It stays on the same square colour.\n\n"
        "KNIGHT  •  Moves in an L-shape: two squares in one direction, then one sideways. "
        "It is the only piece that can jump over other pieces.\n\n"
        "QUEEN  •  Combines the rook and bishop: straight or diagonal.\n\n"
        "KING  •  Moves one square in any direction. Keep it safe!",
    "Piece Values": "APPROXIMATE PIECE VALUES\n\n"
        "PAWN  =  1 point\nKNIGHT  =  3 points\nBISHOP  =  3 points\n"
        "ROOK  =  5 points\nQUEEN  =  9 points\nKING  =  priceless\n\n"
        "These are helpful estimates, not fixed prices. A knight can be stronger than a bishop in a closed position, "
        "and a passed pawn can become extremely dangerous.",
    "Opening Principles": "HOW TO PLAY THE OPENING\n\n"
        "1. FIGHT FOR THE CENTRE. Squares e4, d4, e5 and d5 are especially important.\n\n"
        "2. DEVELOP YOUR MINOR PIECES. Bring your knights and bishops into the game.\n\n"
        "3. CASTLE EARLY WHEN IT IS SAFE. This usually protects your king and activates a rook.\n\n"
        "4. DO NOT MOVE THE SAME PIECE OVER AND OVER without a good reason.\n\n"
        "5. Avoid bringing your queen out too early, because your opponent can gain time by attacking it.\n\n"
        "A strong opening gives your pieces useful squares; it does not mean memorising twenty moves.",
    "Italian Game": "OPENING: THE ITALIAN GAME\n\n"
        "1. e4 e5\n2. Nf3 Nc6\n3. Bc4 Bc5\n\n"
        "WHITE develops the king's knight and bishop, aiming at the centre and the f7-square.\n"
        "BLACK develops naturally too.\n\n"
        "IDEAS: develop quickly, castle, and fight for the centre. Do not attack before your pieces are ready.",
    "Ruy Lopez": "OPENING: THE RUY LOPEZ\n\n"
        "1. e4 e5\n2. Nf3 Nc6\n3. Bb5\n\n"
        "White's bishop puts pressure on the knight that helps defend e5.\n\n"
        "IDEAS: develop pieces, castle, and build pressure in the centre. Black has several sound ways to respond.",
    "Queen's Gambit": "OPENING: THE QUEEN'S GAMBIT\n\n"
        "1. d4 d5\n2. c4\n\n"
        "White offers the c-pawn to challenge Black's central pawn on d5. It is not a forced sacrifice: White wants central control and active pieces.\n\n"
        "IDEAS: develop, protect the king, and do not grab pawns if it leaves your pieces undeveloped.",
    "Tactics": "FOUR IMPORTANT TACTICS\n\n"
        "FORK  •  One piece attacks two or more enemy pieces at the same time. Knights are famous for forks.\n\n"
        "PIN  •  A piece cannot safely move because doing so would expose a more valuable piece or the king.\n\n"
        "SKEWER  •  Attack a valuable piece so it moves, exposing a piece behind it.\n\n"
        "DISCOVERED ATTACK  •  Move one piece to reveal an attack from a piece behind it.\n\n"
        "Before every move, ask: what is being attacked, and what will be left undefended?",
    "Castling & Special Moves": "SPECIAL CHESS RULES\n\n"
        "CASTLING  •  The king moves two squares toward a rook; that rook moves to the square next to the king. "
        "You cannot castle out of check, through check, or into check. The king and rook must not have moved before, and the path must be clear.\n\n"
        "EN PASSANT  •  A pawn can sometimes capture an enemy pawn that just moved two squares, as though it had moved one. This capture is only available immediately on the next move.\n\n"
        "PROMOTION  •  A pawn reaching the last rank must become a queen, rook, bishop or knight.",
    "Checkmate & Draws": "CHECK, CHECKMATE AND DRAW\n\n"
        "CHECK  •  Your king is under attack. You must get out of check.\n\n"
        "CHECKMATE  •  Your king is in check and no legal move can save it. The game ends immediately.\n\n"
        "STALEMATE  •  The player to move is not in check but has no legal moves. The result is a draw.\n\n"
        "OTHER DRAWS  •  A game can also be drawn by agreement, threefold repetition, the fifty-move rule, or insufficient mating material.\n\n"
        "A king is never actually captured in standard chess.",
}


class RoundedButton(tk.Canvas):
    """A clean rounded button drawn on a Canvas, with a normal Tk button API."""

    sound_callback = None

    def __init__(self, master, text="", command=None, font=("Segoe UI", 9, "bold"),
                 bg=ACCENT, fg=TEXT, activebackground=None, activeforeground=None,
                 padx=14, pady=9, anchor="center", state="normal", cursor="hand2",
                 radius=11, **kwargs):
        parent_bg = kwargs.pop("background", None)
        if parent_bg is None:
            try:
                parent_bg = master.cget("bg")
            except Exception:
                parent_bg = BG
        self._text = str(text)
        self._command = command
        self._font_spec = font
        self._font = tkfont.Font(master=master, font=font)
        self._face = bg
        self._foreground = fg
        self._active_face = activebackground or bg
        self._active_foreground = activeforeground or fg
        self._padx = max(4, int(padx))
        self._pady = max(4, int(pady))
        self._anchor = anchor
        self._state = state
        self._cursor = cursor
        self._radius = max(5, int(radius))
        self._hovered = False
        self._pressed = False
        self._border = kwargs.pop("bordercolor", BORDER)
        self._shadow = kwargs.pop("shadow", True)
        requested_width = max(44, self._font.measure(self._text) + self._padx * 2 + 8)
        requested_height = max(28, self._font.metrics("linespace") + self._pady * 2 + 2)
        super().__init__(
            master, width=requested_width, height=requested_height,
            bg=parent_bg, bd=0, highlightthickness=0, relief="flat",
            cursor=cursor if state != "disabled" else "arrow",
        )
        self.bind("<Configure>", self._redraw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self._redraw()

    def _rounded_points(self, x1, y1, x2, y2, radius):
        radius = max(3, min(radius, (x2 - x1) / 2, (y2 - y1) / 2))
        points = []
        corners = [
            (x1 + radius, y1 + radius, 180, 270),
            (x2 - radius, y1 + radius, 270, 360),
            (x2 - radius, y2 - radius, 0, 90),
            (x1 + radius, y2 - radius, 90, 180),
        ]
        for cx, cy, start, end in corners:
            for step in range(7):
                angle = (start + (end - start) * step / 6) * 3.141592653589793 / 180
                points.extend((cx + radius * __import__("math").cos(angle),
                               cy + radius * __import__("math").sin(angle)))
        return points

    def _redraw(self, _event=None):
        if not self.winfo_exists():
            return
        self.delete("all")
        width = max(20, self.winfo_width())
        height = max(20, self.winfo_height())
        inset = 2
        fill = self._face
        text_color = self._foreground
        if self._state == "disabled":
            fill = "#E1D8C6"
            text_color = "#A69A83"
        elif self._pressed:
            fill = self._active_face
        elif self._hovered:
            fill = self._active_face
            text_color = self._active_foreground

        if self._shadow and self._state != "disabled":
            shadow_points = self._rounded_points(inset, inset + 2, width - inset, height - 1, self._radius)
            self.create_polygon(shadow_points, smooth=True, splinesteps=16,
                                fill="#C9BDA6", outline="")
        points = self._rounded_points(inset, inset, width - inset, height - 3, self._radius)
        self.create_polygon(points, smooth=True, splinesteps=16,
                            fill=fill, outline=self._border, width=1)

        if self._anchor in ("w", "nw", "sw"):
            x, anchor = inset + self._padx, "w"
        elif self._anchor in ("e", "ne", "se"):
            x, anchor = width - inset - self._padx, "e"
        else:
            x, anchor = width / 2, "center"
        self.create_text(
            x, height / 2 - 1, text=self._text, fill=text_color,
            font=self._font, anchor=anchor,
        )
        try:
            super().configure(cursor=self._cursor if self._state != "disabled" else "arrow")
        except tk.TclError:
            pass

    def _on_enter(self, _event=None):
        self._hovered = True
        self._redraw()

    def _on_leave(self, _event=None):
        self._hovered = False
        self._pressed = False
        self._redraw()

    def _on_press(self, event):
        if self._state == "disabled":
            return "break"
        self._pressed = True
        self._redraw()

    def _on_release(self, event):
        was_pressed = self._pressed
        self._pressed = False
        self._redraw()
        if was_pressed and self._state != "disabled":
            if 0 <= event.x <= self.winfo_width() and 0 <= event.y <= self.winfo_height():
                # All buttons share the same non-blocking audio mixer. A single
                # central player prevents dozens of tiny Beep threads fighting each other.
                try:
                    callback = RoundedButton.sound_callback
                    if callable(callback):
                        callback("click")
                except Exception:
                    pass
                if callable(self._command):
                    self._command()
        return "break"

    def config(self, cnf=None, **kwargs):
        if isinstance(cnf, dict):
            kwargs = {**cnf, **kwargs}
        if not kwargs:
            return {
                "text": self._text, "bg": self._face, "fg": self._foreground,
                "state": self._state, "command": self._command,
            }
        canvas_options = {}
        for key, value in kwargs.items():
            if key == "text":
                self._text = str(value)
            elif key == "command":
                self._command = value
            elif key == "bg":
                self._face = value
            elif key == "fg":
                self._foreground = value
            elif key == "activebackground":
                self._active_face = value
            elif key == "activeforeground":
                self._active_foreground = value
            elif key == "font":
                self._font_spec = value
                self._font = tkfont.Font(master=self, font=value)
            elif key == "state":
                self._state = value
            elif key == "cursor":
                self._cursor = value
            elif key == "padx":
                self._padx = max(4, int(value))
            elif key == "pady":
                self._pady = max(4, int(value))
            elif key == "anchor":
                self._anchor = value
            elif key == "radius":
                self._radius = max(5, int(value))
            elif key == "bordercolor":
                self._border = value
            elif key == "shadow":
                self._shadow = bool(value)
            elif key in ("bd", "borderwidth", "relief", "highlightthickness", "highlightbackground",
                         "highlightcolor", "activeborderwidth", "default", "overrelief"):
                continue
            else:
                canvas_options[key] = value
        if self._state == "disabled":
            canvas_options["cursor"] = "arrow"
        elif "cursor" not in canvas_options:
            canvas_options["cursor"] = self._cursor
        if canvas_options:
            super().configure(**canvas_options)
        needed_width = max(44, self._font.measure(self._text) + self._padx * 2 + 8)
        needed_height = max(28, self._font.metrics("linespace") + self._pady * 2 + 2)
        super().configure(width=needed_width, height=needed_height)
        self._redraw()

    configure = config



class ChessAssistant:
    def __init__(self, root):
        self.root = root
        self.root.title("Chess Assistant")
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        self.board = chess.Board()
        self.selected = None
        self.last_move = None
        self.last_move_rating = None
        self.board_flipped = False
        self._rating_request_id = 0
        self._drag_origin = None
        self._drag_start_xy = None
        self._drag_moved = False
        self._drag_piece_id = None
        self.arrow_source = None  # legacy single-arrow compatibility
        self.arrow_moves = []
        self.arrow_annotations = []  # (source square, legal moves) pairs
        self.analysis_moves = []
        self.analysis_position = None

        self.mode = "assistant"
        self.sound_enabled = True
        self._sound_last_talk = 0.0
        self._sound_last_played = {}
        self._sound_cache = {}
        self._sound_channels = {}
        self._sound_paths = {}
        self._talk_sound_active = False
        self._talk_sound_name = None
        self._sound_backend = "none"
        self._init_sound_system()
        RoundedButton.sound_callback = self.play_sound
        self._ai_result_queue = Queue()
        self._ai_poll_job = None
        self.timer_choice = tk.StringVar(value="5 minutes")
        self.clock_remaining = {chess.WHITE: 300.0, chess.BLACK: 300.0}
        self.clock_last_tick = None
        self.clock_job = None
        self.clock_started = False
        self.online_ws = None
        self.online_thread = None
        self.online_connected = False
        self.online_searching = False
        self.online_match_id = None
        self.online_server_url = tk.StringVar(value="ws://127.0.0.1:8765")
        self._mode_initialized = False
        # A separate in-memory session is kept for each opponent mode.
        # Switching to Assistant or Coach will not wipe a live match.
        self.match_sessions = {}
        self.player_color = chess.WHITE
        self.difficulty = tk.StringVar(value="MEDIUM")
        self.coach_topic = tk.StringVar(value="Piece Movement")
        self.coach_stage = 0
        self.coach_stages = [
            (chess.PAWN, "e2e4", "PAWN POWER", "Pawns move forward and capture diagonally. On its first move, a pawn may advance two squares. Move the pawn from e2 to e4."),
            (chess.KNIGHT, "b1c3", "THE KNIGHT'S L", "Knights jump in an L-shape: two squares in one direction, then one sideways. Move the knight from b1 to c3."),
            (chess.BISHOP, "c1g5", "DIAGONAL RUNNER", "Bishops slide diagonally and stay on the same colour. Move the bishop from c1 to g5 along the open diagonal."),
            (chess.ROOK, "a1a4", "THE OPEN FILE", "Rooks travel any distance horizontally or vertically. Move the rook straight up from a1 to a4."),
            (chess.QUEEN, "d1h5", "QUEEN OF THE BOARD", "The queen combines rook and bishop movement. Move the queen diagonally from d1 to h5."),
            (chess.KING, "e4e5", "KEEP YOUR KING SAFE", "The king moves one square in any direction. Move the king safely from e4 to e5."),
        ]
        # Every puzzle has a complete FEN and a single intended legal move.
        # The boards use normal chess positions; no arbitrary piece placement mid-game.
        self.coach_puzzles = [
            ("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", "e2e4", "CONTROL THE CENTRE", "A central pawn move controls important squares and opens lines for your bishop and queen. Play e4."),
            ("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", "g1f3", "DEVELOP A KNIGHT", "Develop a minor piece toward the centre. The knight on f3 influences e5 and d4. Play Nf3."),
            ("rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2", "f1c4", "DEVELOP WITH TEMPO", "The bishop develops to an active diagonal and eyes the f7-square. Play Bc4."),
            ("r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4", "e1g1", "CASTLE TO SAFETY", "Your king and rook have clear paths and neither has moved. Castle kingside: the king goes to g1 and rook to f1."),
            ("4k3/8/8/1N1q4/8/8/8/K7 w - - 0 1", "b5c7", "KNIGHT FORK", "A fork attacks two targets at once. From c7 the knight checks the king on e8 and attacks the queen on d5. Find Nc7+."),
            ("3qk2r/8/5n2/8/8/8/8/2B1K3 w - - 0 1", "c1g5", "SPOT THE PIN", "The bishop's diagonal runs through f6 toward the queen on d8. Play Bg5 to pin the knight to the queen."),
            ("7k/8/8/8/8/8/4r3/4R2K w - - 0 1", "e1e2", "WIN THE EXPOSED ROOK", "The black rook on e2 is undefended. Capture it with your rook. Check that the capture is legal before moving."),
            ("4k3/8/8/5N2/8/8/8/K7 w - - 0 1", "f5g7", "GIVE CHECK", "A knight gives check by attacking the king in an L-shape. Move the knight from f5 to g7 to check the king on e8."),
            ("r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4", "h5f7", "MATE IN ONE", "The queen can capture f7 with check. The bishop on c4 protects the queen, and Black has no safe reply. Find Qxf7#."),
            ("k7/4P3/2K5/8/8/8/8/8 w - - 0 1", "e7e8q", "PROMOTE THE PAWN", "A pawn reaching the last rank must promote. Choose a queen for the strongest piece. Play e8=Q."),
            ("4k3/8/8/8/8/8/8/4K3 w - - 0 1", "e1e2", "KING ACTIVITY", "In king-and-pawn endgames, the king is a fighting piece. Step toward the centre with Ke2."),
            ("8/8/8/8/8/8/4P3/4K2k w - - 0 1", "e1d2", "SUPPORT YOUR PASSED PAWN", "Bring your king closer to support the pawn. The king should help the pawn advance safely."),
            ("4k3/8/8/8/8/8/8/R3K3 w Q - 0 1", "e1c1", "LONG CASTLING", "When the queenside path is clear and castling rights remain, the king castles to c1 and the rook moves to d1."),
            ("4k3/8/8/8/8/8/8/4K2R w K - 0 1", "e1g1", "SHORT CASTLING", "Practise the other castling direction. The king moves two squares toward the h1-rook."),
        ]
        self._coach_typing_after = None
        self._coach_star_after = None
        self._coach_star_items = []
        self._coach_star_particles = []
        self._coach_talking = False
        self._coach_celebrate_after = None
        self.coach_chat_bubbles = []

        self.achievements_path = Path(__file__).with_name("chess_achievements.json")
        self.achievements_data = self.load_achievements()
        self.achievement_window = None
        self.profile_path = Path(__file__).with_name("chess_profile.json")
        self.profile = self.load_profile()
        self.board_theme = "Classic Green"
        self.board_light, self.board_dark = BOARD_THEMES[self.board_theme]
        self.opponent_profile = None
        self.rating_updated = False
        self.difficulty_locked = False
        self._gpt_turn_count = 0
        self._gpt_last_cheat_turn = -999
        self._gpt_last_cheated = False

        self.busy = False
        self.bot_thinking = False
        self.closing = False
        self.engine = None
        self.engine_lock = threading.RLock()

        # Kept for custom win states; GPT cannot capture a king.
        self.custom_winner = None
        self.force_draw_reason = None

        self.game_over_window = None
        self.game_over_screen_shown = False

        self.check_king_items = []
        self.check_animation_job = None
        self.check_animation_step = 0

        # The board itself is 544px, matching the reference layout. Coordinates
        # are drawn inside the board margin instead of creating a huge empty canvas.
        self.board_x = 10
        self.board_y = 10
        self.square_size = SQUARE_SIZE
        self.engine_error = None

        # Stockfish is optional: the UI and Assistant mode still work with the
        # built-in local evaluator when stockfish.exe is not installed.
        self.start_engine()

        self.create_interface()
        self.set_mode("assistant")
        if self.engine is None:
            self.write_output(
                "ASSISTANT MODE  ·  LOCAL ANALYSIS\n\n"
                "Stockfish was not detected, so the built-in evaluator is active. "
                "You can still explore positions and analyse the top candidate moves.\n\n"
                "For stronger engine analysis, place stockfish.exe beside this Python file."
            )
        self.draw_board()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    # ========================================================
    # SOUND EFFECTS
    # ========================================================

    def _synthesize_sound_file(self, name, duration, components):
        """Create a small polished WAV effect using deterministic synthesis."""
        sample_rate = 44100
        frame_count = max(1, int(sample_rate * duration))
        left = [0.0] * frame_count
        right = [0.0] * frame_count
        rng = random.Random(5100 + sum(ord(ch) for ch in name))

        for start, length, f0, f1, amplitude, shape, pan in components:
            first = max(0, int(start * sample_rate))
            last = min(frame_count, int((start + length) * sample_rate))
            if last <= first:
                continue
            attack = max(0.003, min(0.025, length * 0.16))
            release = max(0.018, min(0.12, length * 0.42))
            span = max(1, last - first)
            pan = max(-1.0, min(1.0, pan))
            gain_l = math.sqrt((1.0 - pan) * 0.5)
            gain_r = math.sqrt((1.0 + pan) * 0.5)
            phase = 0.0
            for i in range(first, last):
                t = (i - first) / sample_rate
                progress = min(1.0, t / max(0.001, length))
                freq = f0 + (f1 - f0) * progress
                phase += 2.0 * math.pi * max(1.0, freq) / sample_rate
                if shape == "triangle":
                    sample = (2.0 / math.pi) * math.asin(math.sin(phase))
                elif shape == "soft_saw":
                    raw = (phase / (2.0 * math.pi)) % 1.0
                    sample = 2.0 * raw - 1.0
                    sample = math.tanh(sample * 1.5)
                elif shape == "noise":
                    sample = rng.uniform(-1.0, 1.0)
                elif shape == "voice":
                    # Rounded, formant-like synthetic syllable; deliberately not a beep.
                    sample = (
                        0.48 * math.sin(phase)
                        + 0.28 * math.sin(phase * 3.8 + 0.2)
                        + 0.16 * math.sin(phase * 7.1 + 0.5)
                        + 0.08 * math.sin(phase * 11.6 + 0.9)
                    )
                    syllable = 0.55 + 0.45 * math.sin(2.0 * math.pi * 5.2 * t) ** 2
                    sample *= syllable
                else:
                    sample = math.sin(phase)
                fade_in = min(1.0, t / attack)
                fade_out = min(1.0, max(0.0, (length - t) / release))
                envelope = fade_in * fade_out * math.exp(-2.2 * t / max(0.05, length))
                value = sample * amplitude * envelope
                left[i] += value * gain_l
                right[i] += value * gain_r

        peak = max(
            max((abs(value) for value in left), default=0.0),
            max((abs(value) for value in right), default=0.0),
        )
        if peak > 0.82:
            normalization = 0.82 / peak
            left = [value * normalization for value in left]
            right = [value * normalization for value in right]

        path = self._sound_dir / f"{name}.wav"
        with wave.open(str(path), "wb") as wav_file:
            wav_file.setnchannels(2)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            frames = bytearray()
            for l_value, r_value in zip(left, right):
                l_int = int(max(-1.0, min(1.0, l_value)) * 32767)
                r_int = int(max(-1.0, min(1.0, r_value)) * 32767)
                frames.extend(struct.pack("<hh", l_int, r_int))
            wav_file.writeframes(frames)
        return path

    def _init_sound_system(self):
        """Load a compact sound pack; audio playback never blocks the Tk event loop."""
        self._sound_dir = Path.home() / ".chess_assistant" / "sounds_v2"
        try:
            self._sound_dir.mkdir(parents=True, exist_ok=True)
        except OSError:
            self._sound_dir = Path(__file__).resolve().parent / "sounds_v2"
            self._sound_dir.mkdir(parents=True, exist_ok=True)

        # Short, separately routed layers keep effects and character chatter clean.
        recipes = {
            # Soft wooden UI sounds with short, rounded transients.
            "click": (0.105, [(0.000, .072, 1180, 720, .19, "sine", -.10),
                              (0.006, .088, 390, 235, .15, "triangle", .10)]),
            "move": (0.165, [(0.000, .138, 430, 175, .25, "triangle", -.08),
                             (0.018, .112, 760, 510, .105, "sine", .13),
                             (.018, .060, 245, 180, .07, "sine", -.16)]),
            "capture": (0.255, [(0.000, .205, 155, 78, .30, "triangle", -.08),
                                (.012, .165, 680, 420, .145, "sine", .15),
                                (.028, .120, 940, 620, .075, "sine", -.16)]),
            "switch": (0.310, [(0.000, .250, 280, 760, .14, "sine", -.18),
                               (.035, .245, 540, 920, .09, "triangle", .18),
                               (.000, .160, 0, 0, .018, "noise", 0.0)]),
            # Separate voiced textures so the three characters sound distinct.
            "talk_coach": (1.120, [
                (.035, .20, 178, 196, .17, "voice", -.10),
                (.250, .17, 194, 172, .16, "voice", .08),
                (.455, .19, 183, 208, .17, "voice", -.05),
                (.690, .17, 201, 180, .15, "voice", .10),
                (.895, .18, 184, 196, .16, "voice", -.08),
            ]),
            "talk_gpt": (1.080, [
                (.025, .18, 132, 156, .15, "voice", -.08),
                (.225, .18, 150, 128, .14, "voice", .10),
                (.445, .17, 140, 174, .145, "voice", -.05),
                (.655, .18, 158, 136, .14, "voice", .08),
                (.865, .17, 144, 158, .145, "voice", -.08),
            ]),
            "talk_queen": (1.250, [
                (.035, .23, 112, 124, .18, "voice", -.10),
                (.285, .20, 126, 108, .165, "voice", .08),
                (.520, .22, 118, 138, .175, "voice", -.05),
                (.775, .20, 132, 112, .16, "voice", .10),
                (1.005, .20, 116, 128, .17, "voice", -.08),
            ]),
            # A brief, soft voiced gasp for Queen Nyx's playful click reaction.
            "queen_react": (0.720, [
                (.000, .585, 365, 285, .145, "voice", -.05),
                (.020, .530, 735, 560, .040, "sine", .08),
                (.000, .610, 0, 0, .012, "noise", 0.0),
            ]),
            "promotion": (0.680, [(0.00, .24, 523, 523, .15, "sine", -.15),
                                  (.13, .25, 659, 659, .14, "sine", .10),
                                  (.27, .27, 784, 784, .14, "sine", -.08),
                                  (.42, .24, 1047, 1047, .125, "sine", .12),
                                  (.43, .22, 1568, 1318, .035, "sine", 0.0)]),
            "win": (1.120, [(0.00, .30, 523, 523, .15, "sine", -.14),
                             (.17, .32, 659, 659, .14, "sine", .14),
                             (.35, .36, 784, 784, .135, "sine", -.10),
                             (.55, .52, 1047, 1047, .13, "sine", .10),
                             (.58, .44, 1318, 1318, .035, "sine", 0.0)]),
            "lose": (0.920, [(0.00, .37, 392, 330, .15, "triangle", -.12),
                              (.25, .39, 294, 247, .15, "triangle", .12),
                              (.52, .35, 196, 165, .14, "sine", 0.0),
                              (.02, .72, 82, 58, .065, "sine", 0.0)]),
            "stage": (0.850, [(0.00, .24, 659, 659, .13, "sine", -.16),
                               (.18, .28, 784, 784, .13, "sine", .15),
                               (.37, .42, 1175, 1175, .13, "sine", -.05),
                               (.40, .36, 1568, 1568, .035, "sine", .15)]),
            "check": (0.285, [(0.00, .12, 740, 590, .13, "triangle", -.12),
                               (.13, .14, 620, 480, .12, "triangle", .12),
                               (.00, .24, 110, 78, .055, "sine", 0.0)]),
            "queen": (0.980, [(0.00, .62, 92, 68, .18, "triangle", 0.0),
                               (.12, .42, 330, 440, .10, "sine", -.14),
                               (.28, .52, 660, 784, .10, "sine", .14),
                               (.46, .42, 988, 880, .055, "sine", 0.0)]),
        }
        for name, (duration, components) in recipes.items():
            try:
                path = self._sound_dir / f"{name}.wav"
                if not path.exists() or path.stat().st_size < 1000:
                    path = self._synthesize_sound_file(name, duration, components)
                self._sound_paths[name] = path
            except Exception:
                continue

        if pygame is not None:
            try:
                if not pygame.mixer.get_init():
                    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
                pygame.mixer.set_num_channels(16)
                channel_ids = {
                    "click": 0, "move": 1, "capture": 2, "switch": 3,
                    "talk_coach": 4, "talk_gpt": 5, "talk_queen": 6,
                    "promotion": 7, "win": 8, "lose": 9,
                    "stage": 10, "check": 11, "queen": 12,
                    "queen_react": 13,
                }
                for name, path in self._sound_paths.items():
                    self._sound_cache[name] = pygame.mixer.Sound(str(path))
                    self._sound_channels[name] = pygame.mixer.Channel(channel_ids[name])
                self._sound_backend = "pygame"
                return
            except Exception:
                self._sound_cache.clear()
                self._sound_channels.clear()

        if winsound is not None:
            self._sound_backend = "winsound"

    def play_sound(self, sound="click", loop=False):
        """Play short, normalized effects asynchronously with per-effect channels."""
        if not getattr(self, "sound_enabled", True) or getattr(self, "closing", False):
            return
        path = self._sound_paths.get(sound)
        if path is None:
            return
        now = time.monotonic()
        cooldown = 0.035 if sound == "click" else 0.055
        if not loop and now - self._sound_last_played.get(sound, 0.0) < cooldown:
            return
        self._sound_last_played[sound] = now
        try:
            if self._sound_backend == "pygame":
                channel = self._sound_channels.get(sound)
                sample = self._sound_cache.get(sound)
                if channel is None or sample is None:
                    return
                if sound.startswith("talk_"):
                    previous_name = self._talk_sound_name
                    if self._talk_sound_active and previous_name == sound and channel.get_busy():
                        return
                    if previous_name and previous_name != sound:
                        old_channel = self._sound_channels.get(previous_name)
                        if old_channel is not None:
                            old_channel.fadeout(70)
                    channel.play(sample, loops=-1 if loop else 0, fade_ms=90)
                    channel.set_volume(0.46 if sound == "talk_queen" else 0.40)
                    self._talk_sound_active = bool(loop)
                    self._talk_sound_name = sound if loop else None
                else:
                    # A dedicated channel prevents UI effects from chopping dialogue
                    # or each other. Restarting only the same effect keeps clicks crisp.
                    channel.fadeout(18)
                    channel.play(sample, fade_ms=8)
                    volume = {
                        "click": 0.42, "move": 0.62, "capture": 0.65,
                        "switch": 0.55, "promotion": 0.62, "win": 0.66,
                        "lose": 0.60, "stage": 0.62, "check": 0.58,
                        "queen": 0.58, "queen_react": 0.48,
                    }.get(sound, 0.55)
                    channel.set_volume(volume)
            elif self._sound_backend == "winsound":
                # pygame is the recommended backend for simultaneous layered effects.
                # This fallback remains asynchronous and never blocks the UI thread.
                flags = winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT
                if loop and sound.startswith("talk_"):
                    flags |= winsound.SND_LOOP
                    self._talk_sound_active = True
                    self._talk_sound_name = sound
                winsound.PlaySound(str(path), flags)
        except Exception:
            pass

    def start_talking_sound(self, sound="talk_coach"):
        if not self._talk_sound_active or self._talk_sound_name != sound:
            self.play_sound(sound, loop=True)

    def stop_talking_sound(self):
        if not self._talk_sound_active:
            return
        self._talk_sound_active = False
        sound_name = self._talk_sound_name
        self._talk_sound_name = None
        try:
            if self._sound_backend == "pygame":
                channel = self._sound_channels.get(sound_name or "talk_coach")
                if channel is not None:
                    channel.fadeout(180)
            elif self._sound_backend == "winsound":
                winsound.PlaySound(None, 0)
        except Exception:
            pass

    def set_sound_enabled(self):
        self.sound_enabled = bool(self.sound_toggle.get())
        if not self.sound_enabled:
            self.stop_talking_sound()
            if self._sound_backend == "pygame":
                for channel in self._sound_channels.values():
                    try:
                        channel.fadeout(60)
                    except Exception:
                        pass
            elif self._sound_backend == "winsound":
                try:
                    winsound.PlaySound(None, 0)
                except Exception:
                    pass

    def _sound_talking_tick(self):
        # Legacy hook retained for older dialogue code.
        if getattr(self, "_gpt_talk_after", None):
            self.start_talking_sound("talk_gpt")
        elif getattr(self, "_queen_talk_after", None):
            self.start_talking_sound("talk_queen")
        elif self._coach_talking:
            self.start_talking_sound("talk_coach")

    # ========================================================
    # ACHIEVEMENTS
    # ========================================================

    ACHIEVEMENTS = [
        ("first_move", "First Steps", "Make your first move.", "♟"),
        ("ten_moves", "Getting Started", "Make 10 moves in games.", "➜"),
        ("capture", "Tactical Touch", "Capture an opponent's piece.", "⚔"),
        ("castle", "King's Bodyguard", "Castle for the first time.", "♜"),
        ("check", "Check!", "Give check to your opponent.", "!"),
        ("promotion", "The Upgrade", "Promote a pawn.", "♕"),
        ("en_passant", "Now You See Me", "Capture en passant.", "✦"),
        ("coach_5", "Dedicated Student", "Complete 5 coach stages.", "🎓"),
        ("bot_win", "Engine Tamer", "Win a game against the Bot.", "♞"),
        ("gpt_win", "Chaos Conqueror", "Win a game against GPT.", "✧"),
        # Additional milestones, including veteran-tier challenges
        ("moves_25", "Warming Up", "Make 25 moves.", "♟"),
        ("moves_50", "Board Regular", "Make 50 moves.", "♟"),
        ("moves_100", "Centurion", "Make 100 moves.", "💯"),
        ("moves_250", "Chess Marathon", "Make 250 moves.", "🏃"),
        ("moves_500", "Dedicated Player", "Make 500 moves.", "🏆"),
        ("captures_3", "Taking Chances", "Capture 3 pieces.", "⚔"),
        ("captures_5", "Material Advantage", "Capture 5 pieces.", "⚔"),
        ("captures_10", "Collector", "Capture 10 pieces.", "♜"),
        ("captures_20", "Tactical Hunter", "Capture 20 pieces.", "🎯"),
        ("captures_50", "Capture Master", "Capture 50 pieces.", "👑"),
        ("checks_3", "Persistent Pressure", "Give check 3 times.", "!"),
        ("checks_5", "Royal Threat", "Give check 5 times.", "!"),
        ("checks_10", "Check Specialist", "Give check 10 times.", "♛"),
        ("checks_25", "King's Nightmare", "Give check 25 times.", "👑"),
        ("castles_2", "Double Shelter", "Castle twice.", "🏰"),
        ("castles_5", "Castle Expert", "Castle 5 times.", "🏰"),
        ("pawn_moves_10", "Pawn Parade", "Move pawns 10 times.", "♟"),
        ("pawn_moves_25", "Pawn Commander", "Move pawns 25 times.", "♟"),
        ("pawn_moves_50", "Pawn Army", "Move pawns 50 times.", "♟"),
        ("knight_moves_10", "Knight Rider", "Move knights 10 times.", "♞"),
        ("knight_moves_25", "Knight Tactician", "Move knights 25 times.", "♞"),
        ("bishop_moves_10", "Diagonal Artist", "Move bishops 10 times.", "♝"),
        ("bishop_moves_25", "Bishop Master", "Move bishops 25 times.", "♝"),
        ("rook_moves_10", "File Controller", "Move rooks 10 times.", "♜"),
        ("rook_moves_25", "Rook Master", "Move rooks 25 times.", "♜"),
        ("queen_moves_5", "Queen's Debut", "Move your queen 5 times.", "♛"),
        ("queen_moves_15", "Queen Commander", "Move your queen 15 times.", "♛"),
        ("king_moves_10", "King on the Move", "Move your king 10 times.", "♚"),
        ("king_moves_25", "King's Journey", "Move your king 25 times.", "♚"),
        ("promotions_2", "Promotion Pair", "Promote pawns twice.", "♕"),
        ("promotions_5", "Promotion Master", "Promote pawns 5 times.", "♕"),
        ("coach_1", "First Lesson", "Complete your first coach stage.", "🎓"),
        ("coach_10", "Fast Learner", "Complete 10 coach stages.", "🎓"),
        ("coach_15", "Chess Scholar", "Complete 15 coach stages.", "📚"),
        ("coach_20", "Grand Graduate", "Complete 20 coach stages.", "🎓"),
        ("wins_2", "Winning Habit", "Win 2 games.", "🏅"),
        ("wins_5", "Winner's Circle", "Win 5 games.", "🏅"),
        ("wins_10", "Champion", "Win 10 games.", "🏆"),
        ("games_5", "Getting Competitive", "Finish 5 games.", "♟"),
        ("games_10", "Regular Competitor", "Finish 10 games.", "♟"),
        ("games_25", "Tournament Player", "Finish 25 games.", "🏆"),
        ("games_50", "Chess Veteran", "Finish 50 games.", "🏆"),
        ("draws_1", "A Fair Fight", "Finish a game in a draw.", "🤝"),
        ("draws_5", "Peacekeeper", "Draw 5 games.", "🤝"),
        ("accurate_5", "Precision", "Play 5 great or excellent moves.", "✨"),
        ("accurate_20", "Sharp Calculator", "Play 20 great or excellent moves.", "✨"),
        ("en_passant_2", "Passing Trick", "Capture en passant twice.", "✦"),
        ("long_games_10", "Endurance", "Play 10 games with at least 30 moves.", "⏳"),
        ("games_bot_3", "Bot Challenger", "Play 3 games against the Bot.", "🤖"),
        ("games_gpt_3", "GPT Challenger", "Play 3 games against GPT.", "✧"),
        ("moves_1000", "Thousand-Move Veteran", "Make 1,000 moves.", "♟"),
        ("moves_2500", "Board Eternal", "Make 2,500 moves.", "♟"),
        ("captures_100", "Grand Tactician", "Capture 100 enemy pieces.", "⚔"),
        ("captures_250", "Material Reaper", "Capture 250 enemy pieces.", "☠"),
        ("checks_50", "Royal Oppressor", "Give check 50 times.", "♛"),
        ("checks_100", "King's Nemesis", "Give check 100 times.", "👑"),
        ("castles_10", "Fortress Architect", "Castle 10 times.", "🏰"),
        ("castles_25", "Castle Dynasty", "Castle 25 times.", "🏰"),
        ("promotions_10", "Pawn Ascendant", "Promote 10 pawns.", "♕"),
        ("promotions_20", "Crown Collector", "Promote 20 pawns.", "♕"),
        ("knight_moves_100", "Knight Grandmaster", "Move knights 100 times.", "♞"),
        ("bishop_moves_100", "Diagonal Overlord", "Move bishops 100 times.", "♝"),
        ("rook_moves_100", "Rook Commander", "Move rooks 100 times.", "♜"),
        ("queen_moves_100", "Queen's Dominion", "Move your queen 100 times.", "♛"),
        ("king_moves_100", "King's Pilgrim", "Move your king 100 times.", "♚"),
        ("wins_25", "Elite Competitor", "Win 25 games.", "🏆"),
        ("wins_50", "Chess Legend", "Win 50 games.", "👑"),
        ("games_100", "Century Club", "Finish 100 games.", "🏅"),
        ("games_250", "Tournament Fixture", "Finish 250 games.", "🏆"),
        ("draws_25", "Master of Balance", "Draw 25 games.", "🤝"),
        ("accurate_50", "Precision Machine", "Play 50 great or excellent moves.", "✨"),
        ("accurate_100", "Flawless Calculator", "Play 100 great or excellent moves.", "💎"),
        ("en_passant_10", "Phantom Capture", "Capture en passant 10 times.", "✦"),
        ("games_bot_25", "Engine Specialist", "Play 25 games against the Bot.", "🤖"),
        ("games_bot_50", "Stockfish Rival", "Play 50 games against the Bot.", "♞"),
        ("games_gpt_25", "Chaos Survivor", "Play 25 games against GPT.", "✧"),
        ("games_gpt_50", "GPT Nemesis", "Play 50 games against GPT.", "☠"),
    ]

    def load_achievements(self):
        defaults = {"unlocked": [], "moves": 0, "coach_stages": 0,
                    "stats": {"captures": 0, "checks": 0, "castles": 0,
                              "pawn_moves": 0, "knight_moves": 0, "bishop_moves": 0,
                              "rook_moves": 0, "queen_moves": 0, "king_moves": 0,
                              "promotions": 0, "wins": 0, "games": 0, "draws": 0,
                              "accurate": 0, "en_passant": 0, "long_games": 0,
                              "bot_games": 0, "gpt_games": 0, "piece_types": []}}
        try:
            if self.achievements_path.exists():
                loaded = json.loads(self.achievements_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    defaults.update(loaded)
        except Exception:
            pass
        return defaults

    def save_achievements(self):
        try:
            self.achievements_path.write_text(
                json.dumps(self.achievements_data, indent=2), encoding="utf-8"
            )
        except Exception:
            pass

    def evaluate_progress_achievements(self):
        stats = self.achievements_data.setdefault("stats", {})
        checks = {
            "moves_25": ("moves", 25), "moves_50": ("moves", 50),
            "moves_100": ("moves", 100), "moves_250": ("moves", 250),
            "moves_500": ("moves", 500),
            "captures_3": ("captures", 3), "captures_5": ("captures", 5),
            "captures_10": ("captures", 10), "captures_20": ("captures", 20),
            "captures_50": ("captures", 50),
            "checks_3": ("checks", 3), "checks_5": ("checks", 5),
            "checks_10": ("checks", 10), "checks_25": ("checks", 25),
            "castles_2": ("castles", 2), "castles_5": ("castles", 5),
            "pawn_moves_10": ("pawn_moves", 10), "pawn_moves_25": ("pawn_moves", 25),
            "pawn_moves_50": ("pawn_moves", 50),
            "knight_moves_10": ("knight_moves", 10), "knight_moves_25": ("knight_moves", 25),
            "bishop_moves_10": ("bishop_moves", 10), "bishop_moves_25": ("bishop_moves", 25),
            "rook_moves_10": ("rook_moves", 10), "rook_moves_25": ("rook_moves", 25),
            "queen_moves_5": ("queen_moves", 5), "queen_moves_15": ("queen_moves", 15),
            "king_moves_10": ("king_moves", 10), "king_moves_25": ("king_moves", 25),
            "promotions_2": ("promotions", 2), "promotions_5": ("promotions", 5),
            "coach_1": ("coach_stages", 1), "coach_10": ("coach_stages", 10),
            "coach_15": ("coach_stages", 15), "coach_20": ("coach_stages", 20),
            "wins_2": ("wins", 2), "wins_5": ("wins", 5), "wins_10": ("wins", 10),
            "games_5": ("games", 5), "games_10": ("games", 10),
            "games_25": ("games", 25), "games_50": ("games", 50),
            "draws_1": ("draws", 1), "draws_5": ("draws", 5),
            "accurate_5": ("accurate", 5), "accurate_20": ("accurate", 20),
            "en_passant_2": ("en_passant", 2),
            "long_games_10": ("long_games", 10),
            "games_bot_3": ("bot_games", 3), "games_gpt_3": ("gpt_games", 3),
            "moves_1000": ("moves", 1000), "moves_2500": ("moves", 2500),
            "captures_100": ("captures", 100), "captures_250": ("captures", 250),
            "checks_50": ("checks", 50), "checks_100": ("checks", 100),
            "castles_10": ("castles", 10), "castles_25": ("castles", 25),
            "promotions_10": ("promotions", 10), "promotions_20": ("promotions", 20),
            "knight_moves_100": ("knight_moves", 100),
            "bishop_moves_100": ("bishop_moves", 100),
            "rook_moves_100": ("rook_moves", 100),
            "queen_moves_100": ("queen_moves", 100),
            "king_moves_100": ("king_moves", 100),
            "wins_25": ("wins", 25), "wins_50": ("wins", 50),
            "games_100": ("games", 100), "games_250": ("games", 250),
            "draws_25": ("draws", 25),
            "accurate_50": ("accurate", 50), "accurate_100": ("accurate", 100),
            "en_passant_10": ("en_passant", 10),
            "games_bot_25": ("bot_games", 25), "games_bot_50": ("bot_games", 50),
            "games_gpt_25": ("gpt_games", 25), "games_gpt_50": ("gpt_games", 50),
            "ten_moves": ("moves", 10),
        }
        for key, (stat, target) in checks.items():
            current = self.achievements_data.get("coach_stages", 0) if stat == "coach_stages" else stats.get(stat, 0)
            if int(current or 0) >= target:
                self.unlock_achievement(key)
    def unlock_achievement(self, key):
        if key in self.achievements_data["unlocked"]:
            return
        self.achievements_data["unlocked"].append(key)
        self.save_achievements()
        title = next((item[1] for item in self.ACHIEVEMENTS if item[0] == key), "Achievement")
        if hasattr(self, "write_output"):
            self.write_output(f"ACHIEVEMENT UNLOCKED  ·  {title.upper()}\n\n{next((item[2] for item in self.ACHIEVEMENTS if item[0] == key), '')}")
        if getattr(self, "achievement_window", None) is not None and self.achievement_window.winfo_exists():
            self.refresh_achievement_slide()

    def register_player_move_achievement(self, move, moving_piece, captured_piece=None, was_en_passant=False, was_castling=False):
        data = self.achievements_data
        stats = data.setdefault("stats", {})
        data["moves"] = int(data.get("moves", 0)) + 1
        self.unlock_achievement("first_move")
        if captured_piece is not None or was_en_passant:
            stats["captures"] = int(stats.get("captures", 0)) + 1
            self.unlock_achievement("capture")
        if was_castling:
            stats["castles"] = int(stats.get("castles", 0)) + 1
            self.unlock_achievement("castle")
        if moving_piece.piece_type == chess.PAWN:
            stats["pawn_moves"] = int(stats.get("pawn_moves", 0)) + 1
            if move.promotion:
                stats["promotions"] = int(stats.get("promotions", 0)) + 1
                self.unlock_achievement("promotion")
        piece_stat = {chess.KNIGHT: "knight_moves", chess.BISHOP: "bishop_moves",
                      chess.ROOK: "rook_moves", chess.QUEEN: "queen_moves",
                      chess.KING: "king_moves"}.get(moving_piece.piece_type)
        if piece_stat:
            stats[piece_stat] = int(stats.get(piece_stat, 0)) + 1
        used = stats.setdefault("piece_types", [])
        if moving_piece.piece_type not in used:
            used.append(moving_piece.piece_type)
        if was_en_passant:
            stats["en_passant"] = int(stats.get("en_passant", 0)) + 1
            self.unlock_achievement("en_passant")
        if self.board.is_check():
            stats["checks"] = int(stats.get("checks", 0)) + 1
            self.unlock_achievement("check")
        self.evaluate_progress_achievements()
        self.save_achievements()

    def open_achievement_slide(self):
        if self.achievement_window is not None and self.achievement_window.winfo_exists():
            self.achievement_window.lift()
            self.refresh_achievement_slide()
            return

        win = tk.Toplevel(self.root)
        self.achievement_window = win
        win.title("Achievements")
        win.geometry("650x700")
        win.minsize(520, 480)
        win.configure(bg=BG)
        win.transient(self.root)
        self.root.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - 650) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 700) // 2
        win.geometry(f"650x700+{x}+{y}")

        top = tk.Frame(win, bg=PANEL_LIGHT, height=104)
        top.pack(fill="x")
        top.pack_propagate(False)
        tk.Label(top, text="🏆  ACHIEVEMENTS", font=("Segoe UI", 21, "bold"),
                 bg=PANEL_LIGHT, fg=TEXT).pack(anchor="w", padx=25, pady=(17, 1))
        tk.Label(top, text="LONG-TERM CHALLENGES", font=("Segoe UI", 8, "bold"),
                 bg=PANEL_LIGHT, fg=ACCENT).pack(anchor="w", padx=29)

        progress_area = tk.Frame(win, bg=BG)
        progress_area.pack(fill="x", padx=24, pady=(15, 11))
        self.achievement_summary = tk.Label(
            progress_area, text="", font=("Segoe UI", 10, "bold"),
            bg=BG, fg=TEXT, anchor="w")
        self.achievement_summary.pack(fill="x", pady=(0, 7))
        self.achievement_progress = tk.Canvas(
            progress_area, height=9, bg=PANEL_DARK, highlightthickness=0, bd=0)
        self.achievement_progress.pack(fill="x")

        # Scrollable achievement catalogue.
        list_shell = tk.Frame(win, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        list_shell.pack(fill="both", expand=True, padx=20, pady=(0, 13))
        self.achievement_canvas = tk.Canvas(
            list_shell, bg=PANEL, highlightthickness=0, bd=0)
        self.achievement_scrollbar = tk.Scrollbar(
            list_shell, orient="vertical", command=self.achievement_canvas.yview,
            bg=PANEL_LIGHT, troughcolor=PANEL, activebackground=ACCENT,
            relief="flat", bd=0, width=9)
        self.achievement_canvas.configure(yscrollcommand=self.achievement_scrollbar.set)
        self.achievement_scrollbar.pack(side="right", fill="y")
        self.achievement_canvas.pack(side="left", fill="both", expand=True)
        self.achievement_list = tk.Frame(self.achievement_canvas, bg=PANEL)
        self.achievement_window_item = self.achievement_canvas.create_window(
            (0, 0), window=self.achievement_list, anchor="nw")
        self.achievement_list.bind("<Configure>", lambda _e: self.achievement_canvas.configure(
            scrollregion=self.achievement_canvas.bbox("all")))
        self.achievement_canvas.bind("<Configure>", lambda e: self.achievement_canvas.itemconfigure(
            self.achievement_window_item, width=e.width))

        def wheel(event):
            if getattr(event, "delta", 0):
                self.achievement_canvas.yview_scroll(int(-event.delta / 120), "units")
            elif getattr(event, "num", None) == 4:
                self.achievement_canvas.yview_scroll(-3, "units")
            elif getattr(event, "num", None) == 5:
                self.achievement_canvas.yview_scroll(3, "units")
            return "break"

        self.achievement_canvas.bind("<MouseWheel>", wheel)
        self.achievement_list.bind("<MouseWheel>", wheel)
        self.achievement_canvas.bind("<Button-4>", wheel)
        self.achievement_canvas.bind("<Button-5>", wheel)
        self.achievement_list.bind("<Button-4>", wheel)
        self.achievement_list.bind("<Button-5>", wheel)
        # Mouse-wheel events are also routed from labels/cards inside the list.
        self._achievement_wheel_binding = self.root.bind_all("<MouseWheel>", wheel, add="+")

        footer = tk.Frame(win, bg=BG)
        footer.pack(fill="x", padx=22, pady=(0, 17))
        RoundedButton(footer, text="CLOSE", command=win.destroy,
                  font=("Segoe UI", 9, "bold"), bg=ACCENT, fg="#FFFFFF",
                  activebackground=ACCENT_HOVER, relief="flat", bd=0,
                  padx=22, pady=9, cursor="hand2").pack(side="right")
        def close_achievements():
            try:
                if getattr(self, "_achievement_wheel_binding", None):
                    self.root.unbind_all("<MouseWheel>")
                    self._achievement_wheel_binding = None
            except tk.TclError:
                pass
            win.destroy()

        win.protocol("WM_DELETE_WINDOW", close_achievements)
        win.bind("<Escape>", lambda _e: close_achievements())
        self.refresh_achievement_slide()

    def refresh_achievement_slide(self):
        if not hasattr(self, "achievement_list") or not self.achievement_list.winfo_exists():
            return
        for child in self.achievement_list.winfo_children():
            child.destroy()
        unlocked = set(self.achievements_data.get("unlocked", []))
        count = len(unlocked)
        total = len(self.ACHIEVEMENTS)
        percent = round(100 * count / total) if total else 0
        self.achievement_summary.config(
            text=f"{count} / {total} UNLOCKED     ·     {percent}% COMPLETE")
        self.achievement_progress.delete("all")
        self.achievement_progress.update_idletasks()
        width = max(1, self.achievement_progress.winfo_width())
        self.achievement_progress.create_rectangle(0, 0, width, 9, fill=BORDER, outline="")
        self.achievement_progress.create_rectangle(0, 0, width * percent / 100, 9,
                                                   fill=ACCENT, outline="")
        for index, (key, title, description, icon) in enumerate(self.ACHIEVEMENTS, 1):
            done = key in unlocked
            card_bg = PANEL_LIGHT if done else PANEL
            card = tk.Frame(self.achievement_list, bg=card_bg,
                            highlightbackground=ACCENT if done else BORDER,
                            highlightthickness=1)
            card.pack(fill="x", padx=10, pady=(9 if index == 1 else 4, 3))
            tk.Label(card, text=icon if done else "🔒", font=("Segoe UI Symbol", 21),
                     bg=card_bg, fg=ACCENT if done else MUTED, width=3).pack(
                         side="left", padx=(9, 4), pady=9)
            details = tk.Frame(card, bg=card_bg)
            details.pack(side="left", fill="x", expand=True, pady=9)
            tk.Label(details, text=title.upper(), font=("Segoe UI", 9, "bold"),
                     bg=card_bg, fg=TEXT if done else MUTED).pack(anchor="w")
            tk.Label(details, text=description, font=("Segoe UI", 8),
                     bg=card_bg, fg=MUTED,
                     wraplength=360, justify="left").pack(anchor="w", pady=(2, 0))
            tk.Label(card, text="✓ EARNED" if done else "LOCKED",
                     font=("Segoe UI", 7, "bold"), bg=card_bg,
                     fg=ACCENT if done else MUTED).pack(side="right", padx=13)

    # ========================================================
    # PLAYER DATA + PERSISTENCE
    # ========================================================

    def load_profile(self):
        defaults = {
            "name": "Player",
            "elo": 200,
            "avatar": "♘",
            "board_theme": "Classic Green",
        }
        try:
            if self.profile_path.exists():
                loaded = json.loads(self.profile_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    defaults["name"] = str(loaded.get("name", defaults["name"]))[:20] or "Player"
                    # Existing earned ratings are preserved. Older profiles are reset once to 200.
                    if loaded.get("rating_system_version") == 2:
                        defaults["elo"] = max(100, min(3000, int(loaded.get("elo", 200))))
                    else:
                        defaults["elo"] = 200
                    if loaded.get("avatar") in PROFILE_AVATARS:
                        defaults["avatar"] = loaded["avatar"]
                    if loaded.get("board_theme") in BOARD_THEMES:
                        defaults["board_theme"] = loaded["board_theme"]
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            pass
        defaults["rating_system_version"] = 2
        return defaults

    def save_profile(self):
        try:
            self.profile_path.write_text(
                json.dumps(self.profile, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
            return True
        except OSError as error:
            messagebox.showwarning(
                "Profile not saved",
                f"Could not save your profile file:\n{error}",
            )
            return False

    def open_profile_editor(self):
        if self.busy:
            return

        window = tk.Toplevel(self.root)
        window.title("Player Settings")
        window.geometry("430x505")
        window.configure(bg=BG)
        window.resizable(False, False)
        window.transient(self.root)
        window.grab_set()

        tk.Frame(window, bg=ACCENT, height=5).pack(fill="x")
        tk.Label(
            window, text="PLAYER SETTINGS",
            font=("Segoe UI", 16, "bold"), bg=BG, fg="#302A22",
        ).pack(anchor="w", padx=25, pady=(20, 4))
        tk.Label(
            window,
            text="Your rating is saved locally and updated after Bot matches.",
            font=("Segoe UI", 8), bg=BG, fg="#667B8F",
        ).pack(anchor="w", padx=25, pady=(0, 18))

        name_var = tk.StringVar(value=self.profile["name"])
        avatar_var = tk.StringVar(value=self.profile["avatar"])
        theme_var = tk.StringVar(value=self.profile["board_theme"])

        form = tk.Frame(window, bg=PANEL)
        form.pack(fill="both", expand=True, padx=22, pady=(0, 18))

        def label(text):
            tk.Label(
                form, text=text, font=("Segoe UI", 9, "bold"),
                bg=PANEL, fg=TEXT,
            ).pack(anchor="w", padx=17, pady=(13, 5))

        label("PLAYER NAME")
        name_entry = tk.Entry(
            form, textvariable=name_var, bg=PANEL_DARK, fg=TEXT,
            insertbackground=TEXT, relief="flat", font=("Segoe UI", 10),
        )
        name_entry.pack(fill="x", padx=17, ipady=8)

        label("YOUR ELO")
        tk.Label(
            form, text=f"{self.profile['elo']}  •  Changes only after PLAY VS BOT games",
            font=("Segoe UI", 9, "bold"), bg=PANEL_DARK, fg=ACCENT,
            padx=10, pady=10, anchor="w",
        ).pack(fill="x", padx=17)

        label("PROFILE ICON")
        avatar_menu = self.make_rounded_option_menu(
            form, avatar_var, PROFILE_AVATARS,
            font=("Segoe UI Emoji", 12), bg=PANEL_DARK,
        )
        avatar_menu.pack(fill="x", padx=17)

        label("CHESSBOARD THEME")
        theme_menu = self.make_rounded_option_menu(
            form, theme_var, tuple(BOARD_THEMES.keys()),
            font=("Segoe UI", 9, "bold"), bg=PANEL_DARK,
        )
        theme_menu.pack(fill="x", padx=17)

        def save_and_close():
            name = name_var.get().strip()
            if not name:
                messagebox.showwarning("Invalid name", "Enter a profile name.", parent=window)
                return
            if len(name) > 20:
                messagebox.showwarning("Name too long", "Use 20 characters or fewer.", parent=window)
                return

            self.profile = {
                "name": name,
                "elo": int(self.profile["elo"]),
                "rating_system_version": 2,
                "avatar": avatar_var.get(),
                "board_theme": theme_var.get(),
            }
            theme_changed = self.board_theme != theme_var.get()
            self.board_theme = theme_var.get()
            self.board_light, self.board_dark = BOARD_THEMES[self.board_theme]
            if theme_changed:
                self.play_sound("switch")
            self.save_profile()
            self.refresh_match_profiles()
            self.draw_board()
            window.destroy()

        RoundedButton(
            window, text="SAVE", command=save_and_close,
            font=("Segoe UI", 9, "bold"), bg=ACCENT, fg="#FFFFFF",
            activebackground=ACCENT_HOVER, relief="flat", bd=0,
            cursor="hand2", pady=11,
        ).pack(fill="x", padx=22, pady=(0, 20))
        name_entry.focus_set()

    def create_opponent_profile(self, mode):
        if mode == "gpt":
            self.opponent_profile = {
                "name": "GPT", "avatar": "✳", "elo": 999,
            }
        elif mode == "black_queen":
            self.opponent_profile = {
                "name": "Queen Nyx (21+)", "avatar": "♛", "elo": 2400,
            }
        elif mode == "bot":
            center = int(self.profile["elo"])
            low = max(100, center - 125)
            high = min(3000, center + 125)
            self.opponent_profile = {
                "name": random.choice(BOT_NAMES),
                "avatar": random.choice(PROFILE_AVATARS),
                "elo": random.randint(low, high),
            }
        elif mode == "coach":
            self.opponent_profile = {
                "name": "Chess Coach", "avatar": "🎓", "elo": "LESSONS",
            }
        else:
            self.opponent_profile = {
                "name": "Stockfish", "avatar": "♞", "elo": "ANALYSIS",
            }

    def draw_gpt_logo_character(self, canvas=None, scale=1.0):
        """Draw a compact sci-fi chess robot with a clear ChatGPT-style chest emblem."""
        c = canvas or getattr(self, "gpt_mascot", None)
        if c is None:
            return
        c.delete("all")
        try:
            width = int(float(c.cget("width")))
            height = int(float(c.cget("height")))
        except (TypeError, ValueError, tk.TclError):
            width = height = 190
        unit = min(width, height) / 190.0
        cx, cy = width / 2.0, height / 2.0

        def xy(x, y):
            return cx + (x - 95) * unit, cy + (y - 95) * unit

        def oval(x1, y1, x2, y2, **kw):
            return c.create_oval(*xy(x1, y1), *xy(x2, y2), **kw)

        def poly(points, **kw):
            coords = [v for point in points for v in xy(*point)]
            return c.create_polygon(*coords, **kw)

        def line(points, **kw):
            coords = [v for point in points for v in xy(*point)]
            return c.create_line(*coords, smooth=True, splinesteps=18,
                                 capstyle=tk.ROUND, joinstyle=tk.ROUND, **kw)

        # Reactor halo and shoulder silhouette.
        oval(5, 5, 185, 185, fill="#071521", outline="#42E8D0",
             width=max(1, 3 * unit), tags=("gpt_mascot", "aura"))
        oval(13, 13, 177, 177, fill="#10283A", outline="#28556B",
             width=max(1, 2 * unit), tags="gpt_mascot")
        poly([(39,119),(20,143),(25,164),(54,153),(67,137),
              (123,137),(136,153),(165,164),(170,143),(151,119)],
             fill="#18384B", outline="#4BCFBE", width=max(1,2*unit),
             tags="gpt_mascot")
        # Mechanical torso and chest plate.
        poly([(55,111),(135,111),(151,169),(128,181),(62,181),(39,169)],
             fill="#203F54", outline="#72E6D5", width=max(1,2.4*unit),
             tags="gpt_mascot")
        poly([(67,119),(123,119),(133,164),(95,174),(57,164)],
             fill="#DCEBEA", outline="#8BF3E2", width=max(1,2*unit),
             tags="gpt_mascot")
        # Neck joints and shoulder lights.
        poly([(79,105),(111,105),(117,127),(73,127)],
             fill="#284D60", outline="#5BDACB", width=max(1,1.5*unit),
             tags="gpt_mascot")
        for x in (31,159):
            oval(x-8,133,x+8,149,fill="#0B1C2A",outline="#53E8D2",
                 width=max(1,2*unit),tags="gpt_mascot")
            oval(x-3,138,x+3,144,fill="#69FFE8",outline="",tags="gpt_mascot")
        # Head armor and visor.
        poly([(49,37),(62,20),(95,14),(128,20),(141,37),
              (145,83),(133,111),(112,124),(78,124),(57,111),(45,83)],
             fill="#B9D2D7", outline="#7DF0E0", width=max(1,3*unit),
             tags="gpt_mascot")
        poly([(52,43),(66,28),(95,23),(124,28),(138,43),
              (135,82),(123,101),(95,109),(67,101),(55,82)],
             fill="#102434", outline="#3B7180", width=max(1,2*unit),
             tags="gpt_mascot")
        # Visor eyes and brow plates.
        poly([(61,57),(84,62),(82,70),(60,68)],
             fill="#263F50", outline="#E64C65", width=max(1,1.3*unit),
             tags="gpt_face")
        poly([(106,62),(129,57),(130,68),(108,70)],
             fill="#263F50", outline="#E64C65", width=max(1,1.3*unit),
             tags="gpt_face")
        oval(67,63,80,74,fill="#FF4966",outline="#FFB1BA",width=max(1,unit),tags="gpt_face")
        oval(110,63,123,74,fill="#FF4966",outline="#FFB1BA",width=max(1,unit),tags="gpt_face")
        oval(71,66,76,71,fill="#FFFFFF",outline="",tags="gpt_face")
        oval(114,66,119,71,fill="#FFFFFF",outline="",tags="gpt_face")
        # Mouth grille and small antenna.
        for yy in (88,94,100):
            line([(82,yy),(108,yy)],fill="#6E9BA5",width=max(1,1.5*unit),tags="gpt_face")
        line([(95,15),(95,8)],fill="#74F6E3",width=max(2,2*unit),tags="gpt_mascot")
        oval(89,2,101,14,fill="#FF536D",outline="#FFD0D6",width=max(1,unit),tags="gpt_mascot")
        # ChatGPT-inspired interlocking knot emblem, clearly placed on the chest.
        teal = "#087F70"
        ribbons = [
            [(95,132),(104,134),(110,141),(110,149),(104,155),(95,159),(86,155),(80,149),(80,141),(86,134),(95,132)],
            [(110,142),(119,146),(122,154),(117,162),(109,165),(100,160),(95,159)],
            [(122,157),(122,165),(116,171),(107,173),(99,168),(95,160)],
            [(110,169),(105,176),(96,179),(87,176),(82,169),(86,162),(95,160)],
            [(82,169),(73,165),(69,157),(73,149),(81,146),(90,151),(95,160)],
            [(70,155),(69,147),(74,139),(82,136),(90,142),(95,150),(95,160)]
        ]
        for pts in ribbons:
            line(pts, fill=teal, width=max(2,3.8*unit), tags="gpt_logo")
        # Tiny illuminated panel accents.
        for x in (67,123):
            oval(x-3,115,x+3,121,fill="#58E8D4",outline="",tags="gpt_mascot")

    def draw_black_queen_character(self):
        """Draw Queen Nyx as a detailed, anime-style Canvas portrait."""
        c = self.black_queen_canvas
        c.delete("all")
        c.configure(bg="#F7F6F5")

        # Tall, pale portrait with the receding black-and-white chess floor.
        c.create_rectangle(0, 0, 250, 300, fill="#F7F6F5", outline="")
        c.create_rectangle(0, 0, 250, 224, fill="#FBFAF9", outline="")
        for row in range(4):
            y1 = 221 + row * 21
            y2 = y1 + 21
            for col in range(10):
                x1 = col * 25
                x2 = x1 + 25
                shade = "#17161A" if (row + col) % 2 == 0 else "#FDFCFB"
                c.create_polygon(x1, y1, x2, y1, x2, y2, x1, y2,
                                 fill=shade, outline="")
        # Soft vignette strips keep the character visually centred.
        c.create_rectangle(0, 0, 7, 300, fill="#EEECEA", outline="")
        c.create_rectangle(243, 0, 250, 300, fill="#EEECEA", outline="")

        hair = "#08080B"
        hair_edge = "#24212A"
        hair_light = "#39343F"
        skin = "#E3D4D8"
        skin_shadow = "#BDAAB3"
        dress = "#09090D"

        # Large flowing hair mass behind her shoulders. Curled ends frame the gown.
        c.create_oval(31, 45, 222, 298, fill=hair, outline=hair_edge, width=2,
                      tags=("queen_hair_sway", "queen_hair"))
        c.create_polygon(
            79, 72, 48, 91, 28, 132, 22, 185, 35, 229, 20, 267,
            43, 291, 67, 270, 61, 235, 78, 201, 69, 160, 88, 123,
            fill=hair, outline=hair_edge, width=2, smooth=True,
            tags=("queen_hair_sway", "queen_hair")
        )
        c.create_polygon(
            166, 68, 202, 92, 224, 135, 231, 183, 214, 224, 236, 262,
            211, 294, 187, 267, 195, 234, 176, 199, 186, 160, 165, 122,
            fill=hair, outline=hair_edge, width=2, smooth=True,
            tags=("queen_hair_sway", "queen_hair")
        )

        # Long S-shaped locks. Their tags allow a very small, smooth idle sway.
        locks = [
            ([67, 94, 34, 128, 50, 159, 28, 198, 50, 236, 35, 270], 10),
            ([83, 87, 60, 124, 75, 157, 55, 193, 72, 231, 61, 265], 8),
            ([174, 87, 209, 119, 190, 153, 217, 189, 195, 226, 218, 267], 10),
            ([158, 108, 187, 137, 170, 170, 193, 205, 176, 236, 192, 266], 8),
            ([47, 171, 27, 194, 43, 216, 27, 243, 47, 268], 6),
            ([204, 167, 229, 193, 210, 218, 232, 244, 211, 272], 6),
        ]
        for points, width in locks:
            c.create_line(*points, fill=hair, width=width, smooth=True,
                          splinesteps=30, capstyle=tk.ROUND,
                          tags=("queen_hair_sway", "queen_hair"))
            c.create_line(*points, fill=hair_light, width=1.2, smooth=True,
                          splinesteps=30, tags=("queen_hair_sway", "queen_hair"))

        # Neck, shoulders and velvet silhouette, all fully clothed.
        c.create_polygon(104, 143, 148, 143, 157, 184, 126, 207,
                         94, 184, fill=skin, outline=skin_shadow, width=1,
                         smooth=True)
        c.create_oval(45, 169, 105, 229, fill=skin, outline=skin_shadow, width=1)
        c.create_oval(148, 169, 208, 229, fill=skin, outline=skin_shadow, width=1)
        # Adult character body base, hidden under the velvet dress until the
        # capture-reaction outfit unlocks. The alternate outfit remains fully covered.
        c.create_polygon(
            55, 181, 77, 178, 101, 187, 125, 196, 149, 187, 173, 178,
            195, 181, 208, 220, 199, 264, 181, 292, 125, 299,
            69, 292, 51, 264, 42, 220,
            fill=skin, outline=skin_shadow, width=1, smooth=True,
            state="hidden", tags=("queen_bikini_body", "queen_cape_motion")
        )
        # Keep the abdomen clean and simple: only a small, natural navel mark.
        c.create_oval(121, 246, 129, 254, fill="#B9858E", outline="#D6A4A7",
                      width=1, state="hidden", tags=("queen_bikini_body", "queen_navel"))
        c.create_polygon(
            56, 184, 76, 169, 98, 177, 125, 193, 153, 177, 175, 169,
            197, 185, 224, 300, 24, 300,
            fill="#08080C", outline="#29232E", width=2, smooth=True,
            tags=("queen_gown", "queen_cape_motion")
        )
        c.create_polygon(
            74, 181, 94, 189, 125, 198, 156, 189, 177, 181,
            193, 223, 180, 300, 70, 300, 57, 223,
            fill="#15111A", outline="#403343", width=1, smooth=True,
            tags="queen_gown"
        )

        # Broad, rounded covered bodice panels. The whole cloth section is
        # animated as one spring-driven layer, never as exposed body parts.
        c.create_polygon(
            25, 211, 35, 190, 67, 171, 98, 175, 113, 194,
            125, 204, 137, 194, 152, 175, 183, 171, 215, 190,
            225, 211, 216, 250, 188, 277, 125, 291,
            62, 277, 34, 250,
            fill="#0B0A10", outline="#514153", width=2, smooth=True,
            tags=("queen_bust_motion", "queen_bodice")
        )
        c.create_polygon(
            37, 211, 51, 189, 88, 182, 109, 201, 125, 220,
            141, 201, 162, 182, 199, 189, 213, 211,
            205, 250, 178, 270, 125, 284, 72, 270, 45, 250,
            fill="#121019", outline="#302637", width=1, smooth=True,
            tags=("queen_bust_motion", "queen_bodice")
        )
        # Violet sheen and tailoring seams add the anime illustration detail.
        c.create_line(39, 211, 55, 191, 81, 184, 101, 194, 118, 214,
                      fill="#79647B", width=2, smooth=True,
                      tags=("queen_bust_motion", "queen_bodice_trim"))
        c.create_line(132, 214, 149, 194, 169, 184, 195, 191, 211, 211,
                      fill="#79647B", width=2, smooth=True,
                      tags=("queen_bust_motion", "queen_bodice_trim"))
        c.create_line(125, 216, 125, 264, fill="#6A536C", width=2,
                      tags=("queen_bust_motion", "queen_bodice_trim"))
        c.create_line(68, 250, 98, 265, 125, 269, 152, 265, 182, 250,
                      fill="#8A718B", width=1, smooth=True,
                      tags=("queen_bust_motion", "queen_bodice_trim"))

        # High collar, gold clasp and narrow ornamental trim.
        c.create_polygon(91, 166, 108, 183, 125, 192, 142, 183, 159, 166,
                         150, 203, 125, 219, 100, 203,
                         fill="#08080C", outline="#8D718C", width=2,
                         smooth=True, tags="queen_gown")
        c.create_line(104, 183, 125, 197, 146, 183,
                      fill="#C3A06B", width=1.4, smooth=True, tags="queen_gown")
        c.create_oval(117, 196, 133, 212, fill="#201725", outline="#D6B77D",
                      width=2, tags="queen_gown")
        c.create_text(125, 204, text="♛", fill="#EED59A",
                      font=("Segoe UI Symbol", 10, "bold"), tags="queen_gown")

        # Outfit 2: opaque, rounded bikini top only. The abdomen remains fully
        # uncovered; the garment has smooth, tailored cup contours and secure straps.
        bikini = ("queen_bikini_outfit", "queen_bust_motion")
        c.create_polygon(
            28, 207, 34, 190, 48, 180, 67, 176, 88, 179, 105, 190,
            116, 207, 125, 218, 112, 238, 92, 245, 69, 244, 48, 236, 34, 222,
            fill="#782B4B", outline="#E4BD82", width=2, smooth=True,
            state="hidden", tags=bikini
        )
        c.create_polygon(
            222, 207, 216, 190, 202, 180, 183, 176, 162, 179, 145, 190,
            134, 207, 125, 218, 138, 238, 158, 245, 181, 244, 202, 236, 216, 222,
            fill="#782B4B", outline="#E4BD82", width=2, smooth=True,
            state="hidden", tags=bikini
        )
        # Curved seam lines emphasize the fabric's rounded tailoring, not exposed skin.
        c.create_arc(35, 177, 125, 252, start=195, extent=150,
                     style=tk.ARC, outline="#F0D19A", width=3,
                     state="hidden", tags=bikini)
        c.create_arc(125, 177, 215, 252, start=195, extent=150,
                     style=tk.ARC, outline="#F0D19A", width=3,
                     state="hidden", tags=bikini)
        c.create_line(37, 222, 62, 241, 88, 247, 110, 239, 125, 229,
                      140, 239, 162, 247, 188, 241, 213, 222,
                      fill="#E4BD82", width=3, smooth=True,
                      state="hidden", tags=bikini)
        c.create_line(52, 181, 48, 166, 64, 164, 73, 178,
                      fill="#782B4B", width=5, smooth=True,
                      state="hidden", tags=bikini)
        c.create_line(198, 181, 202, 166, 186, 164, 177, 178,
                      fill="#782B4B", width=5, smooth=True,
                      state="hidden", tags=bikini)

        # Outfit 3: an upright, centred third look using the same neutral standing
        # portrait pose as outfits 1 and 2. No bed, reclined legs or offset torso.
        third = ("queen_third_outfit", "queen_bust_motion")
        c.create_polygon(
            29, 207, 36, 190, 51, 180, 70, 177, 91, 181, 108, 194,
            117, 210, 125, 220, 133, 210, 142, 194, 159, 181,
            180, 177, 199, 180, 214, 190, 221, 207,
            214, 229, 194, 241, 169, 244, 145, 237, 125, 226,
            105, 237, 81, 244, 56, 241, 36, 229,
            fill="#17131E", outline="#D5B36F", width=2.5,
            smooth=True, state="hidden", tags=third
        )
        # A small central seam and shoulder straps keep the outfit visually tidy.
        c.create_line(125, 218, 125, 237, fill="#C5A16B", width=1.6,
                      state="hidden", tags=third)
        c.create_line(53, 181, 49, 166, 65, 164, 75, 181,
                      fill="#17131E", width=5, smooth=True,
                      state="hidden", tags=third)
        c.create_line(197, 181, 201, 166, 185, 164, 175, 181,
                      fill="#17131E", width=5, smooth=True,
                      state="hidden", tags=third)
        # Outfit 3 is the black top only; no separate lower-garment layer is drawn.
        # The skin-coloured torso and its existing single navel remain visible underneath.
        self._queen_toe_ids = []

        # Porcelain anime face: tapered jaw, delicate nose, sleepy eyes.
        c.create_polygon(
            85, 67, 99, 51, 122, 45, 146, 51, 163, 68,
            169, 97, 163, 128, 146, 150, 125, 160, 103, 151,
            86, 130, 79, 98,
            fill=skin, outline="#76646F", width=2, smooth=True
        )
        c.create_oval(76, 91, 91, 116, fill=skin, outline="#76646F", width=1)
        c.create_oval(160, 91, 175, 116, fill=skin, outline="#76646F", width=1)
        # Eye whites are narrow and half-lidded, like the supplied anime reference.
        c.create_polygon(91, 96, 103, 89, 120, 94, 111, 101, 96, 101,
                         fill="#F8EEF0", outline="#211A22", width=2)
        c.create_polygon(133, 94, 149, 89, 161, 96, 155, 101, 140, 101,
                         fill="#F8EEF0", outline="#211A22", width=2)
        c.create_oval(105, 93, 112, 101, fill="#766071", outline="")
        c.create_oval(145, 93, 152, 101, fill="#766071", outline="")
        c.create_oval(108, 94, 111, 101, fill="#111015", outline="")
        c.create_oval(148, 94, 151, 101, fill="#111015", outline="")
        c.create_oval(109, 94, 111, 96, fill="#FFFFFF", outline="")
        c.create_oval(149, 94, 151, 96, fill="#FFFFFF", outline="")
        c.create_line(89, 94, 102, 87, 119, 91, fill="#17131B", width=4,
                      smooth=True, capstyle=tk.ROUND)
        c.create_line(134, 91, 151, 87, 164, 94, fill="#17131B", width=4,
                      smooth=True, capstyle=tk.ROUND)
        c.create_line(125, 101, 121, 115, 126, 118, fill="#B69FA9", width=1.5,
                      smooth=True)
        # One single, subtly asymmetric curved smile: a sassy, confident expression.
        # The same Canvas line is reused for talking and reactions to avoid a second mouth.
        self.queen_mouth = c.create_line(
            118, 133, 125, 140, 133, 133,
            fill="#7E5265", width=2.6, smooth=True, splinesteps=16,
            capstyle=tk.ROUND, joinstyle=tk.ROUND
        )

        # Heavy black fringe partially covers the left eye, with curved locks.
        c.create_polygon(
            76, 87, 75, 57, 93, 34, 119, 27, 147, 36,
            166, 60, 162, 76, 147, 67, 133, 61, 119, 68,
            104, 79, 91, 95,
            fill=hair, outline=hair_edge, width=1, smooth=True,
            tags=("queen_hair_sway", "queen_hair")
        )
        c.create_polygon(
            88, 51, 106, 34, 132, 32, 151, 45, 139, 54,
            125, 52, 112, 62, 101, 78, 91, 91,
            fill=hair, outline=hair_edge, width=1, smooth=True,
            tags=("queen_hair_sway", "queen_hair")
        )
        c.create_polygon(
            80, 68, 73, 97, 79, 131, 93, 158, 99, 137,
            92, 109, 98, 82,
            fill=hair, outline=hair_edge, width=1, smooth=True,
            tags=("queen_hair_sway", "queen_hair")
        )
        c.create_polygon(
            160, 63, 173, 90, 169, 126, 155, 157, 149, 135,
            160, 105, 153, 81,
            fill=hair, outline=hair_edge, width=1, smooth=True,
            tags=("queen_hair_sway", "queen_hair")
        )
        c.create_line(84, 70, 97, 47, 119, 37, 143, 42,
                      fill=hair_light, width=1.2, smooth=True,
                      tags=("queen_hair_sway", "queen_hair"))
        c.create_line(164, 82, 180, 112, 172, 143, 184, 174,
                      fill=hair_light, width=1.2, smooth=True,
                      tags=("queen_hair_sway", "queen_hair"))

        # Tall black crown with three rounded points and a small centre jewel.
        c.create_polygon(
            78, 58, 69, 14, 94, 34, 107, 3, 125, 31,
            144, 3, 157, 34, 181, 14, 171, 58,
            fill="#09090D", outline="#38323E", width=2
        )
        c.create_line(78, 51, 171, 51, fill="#5A5260", width=3)
        for x, y in ((69, 14), (107, 3), (144, 3), (181, 14)):
            c.create_oval(x-4, y-4, x+4, y+4, fill="#15131A",
                          outline="#68606C", width=1)
        c.create_oval(120, 31, 130, 41, fill="#B88C58", outline="#F2D49D",
                      width=1, tags="queen_gem")

        # Outer curls overlap the dress, matching the large hair silhouette.
        for points, width in (
            ([39, 183, 22, 208, 42, 230, 28, 258], 8),
            ([211, 183, 231, 207, 210, 232, 227, 260], 8),
            ([61, 233, 45, 253, 61, 276, 52, 292], 7),
            ([190, 232, 208, 253, 190, 276, 202, 292], 7),
        ):
            c.create_line(*points, fill=hair, width=width, smooth=True,
                          splinesteps=25, capstyle=tk.ROUND,
                          tags=("queen_hair_sway", "queen_hair"))
            c.create_line(*points, fill=hair_light, width=1.1, smooth=True,
                          tags=("queen_hair_sway", "queen_hair"))

        self.queen_blush_left = c.create_oval(
            91, 112, 111, 121, fill="#D77D91", outline="", stipple="gray50",
            state="hidden", tags="queen_blush"
        )
        self.queen_blush_right = c.create_oval(
            140, 112, 160, 121, fill="#D77D91", outline="", stipple="gray50",
            state="hidden", tags="queen_blush"
        )
        c.create_line(93, 123, 101, 125, fill="#CF788D", width=1.5,
                      state="hidden", tags="queen_blush")
        c.create_line(150, 125, 158, 123, fill="#CF788D", width=1.5,
                      state="hidden", tags="queen_blush")
        self.queen_blink = c.create_line(
            91, 97, 105, 96, 120, 97, 134, 97, 149, 96, 163, 97,
            fill=skin, width=6, smooth=True, state="hidden", tags="queen_blink"
        )
        c.create_line(12, 294, 238, 294, fill="#3A333D", width=1)

        self._queen_bikini_unlocked = False
        self._queen_blush_job = None
        self._queen_last_dy = 0.0
        self._queen_last_hair_dx = 0.0
        self._queen_bust_offset = 0.0
        self._queen_bust_velocity = 0.0
        self._queen_speaking = False
        self._queen_expression_job = None

    def _queen_playful_expression(self, duration=850):
        """Brief playful expression using the same single curved mouth item."""
        canvas = getattr(self, "black_queen_canvas", None)
        if canvas is None or not canvas.winfo_exists():
            return
        try:
            self._queen_expression_active = True
            canvas.coords(self.queen_mouth, 123, 132, 120, 134, 120, 138, 123, 141, 127, 141, 130, 138, 130, 134, 127, 132, 123, 132)
            if self._queen_expression_job:
                self.root.after_cancel(self._queen_expression_job)
            self._queen_expression_job = self.root.after(duration, self._queen_restore_expression)
        except tk.TclError:
            pass

    def _queen_restore_expression(self):
        canvas = getattr(self, "black_queen_canvas", None)
        if canvas is not None and canvas.winfo_exists():
            try:
                self._queen_expression_active = False
                canvas.coords(self.queen_mouth, 118, 133, 125, 140, 133, 133)
            except tk.TclError:
                pass
        self._queen_expression_job = None

    def trigger_queen_bust_motion(self, impulse=-5.4):
        """Give the Queen's fully covered outfit a pronounced, damped anime bounce."""
        try:
            self._queen_bust_velocity += max(-28.0, min(28.0, float(impulse)))
        except (TypeError, ValueError):
            self._queen_bust_velocity -= 7.8

    def _queen_show_blush(self, duration=1700):
        canvas = getattr(self, "black_queen_canvas", None)
        if canvas is None or not canvas.winfo_exists():
            return
        try:
            canvas.itemconfigure("queen_blush", state="normal")
            if self._queen_blush_job:
                self.root.after_cancel(self._queen_blush_job)
            self._queen_blush_job = self.root.after(duration, self._queen_hide_blush)
        except tk.TclError:
            pass

    def _queen_hide_blush(self):
        canvas = getattr(self, "black_queen_canvas", None)
        if canvas is not None and canvas.winfo_exists():
            try:
                canvas.itemconfigure("queen_blush", state="hidden")
            except tk.TclError:
                pass
        self._queen_blush_job = None

    def black_queen_canvas_click(self, event):
        """React to a click on Nyx's portrait with a playful, non-explicit response."""
        if self.mode != "black_queen":
            return "break"
        x, y = event.x, event.y
        if 28 <= x <= 222 and 35 <= y <= 285:
            self._queen_show_blush(2400)
            self._queen_playful_expression(950)
            # Preserve the original damped outfit/character spring motion.
            self.trigger_queen_bust_motion(-19.0)
            self.play_sound("queen_react")
            self.black_queen_say(random.choice([
                "A bold move, challenger. I like your confidence.",
                "Trying to distract me? That is rather cheeky.",
                "Careful. I can be just as unpredictable as you.",
            ]))
        return "break"

    def _queen_start_toe_wiggle(self):
        """Play a brief, cheerful toe wiggle when either visible foot is clicked."""
        canvas = getattr(self, "black_queen_canvas", None)
        if canvas is None or not canvas.winfo_exists():
            return
        try:
            if getattr(self, "_queen_toe_wiggle_job", None):
                self.root.after_cancel(self._queen_toe_wiggle_job)
                if getattr(self, "_queen_toe_wiggle_phase", 0) % 2:
                    canvas.move("queen_toes", 0, 1.5)
            self._queen_toe_wiggle_phase = 0
            self._queen_toe_wiggle_step()
        except tk.TclError:
            pass

    def _queen_toe_wiggle_step(self):
        canvas = getattr(self, "black_queen_canvas", None)
        if canvas is None or not canvas.winfo_exists():
            return
        phase = getattr(self, "_queen_toe_wiggle_phase", 0)
        if phase >= 8:
            self._queen_toe_wiggle_job = None
            return
        try:
            dy = -1.5 if phase % 2 == 0 else 1.5
            canvas.move("queen_toes", 0, dy)
            self._queen_toe_wiggle_phase = phase + 1
            self._queen_toe_wiggle_job = self.root.after(85, self._queen_toe_wiggle_step)
        except tk.TclError:
            self._queen_toe_wiggle_job = None

    def queen_capture_reaction(self):
        """Advance Nyx through her outfit changes while keeping the same upright pose."""
        canvas = getattr(self, "black_queen_canvas", None)
        if canvas is None or not canvas.winfo_exists():
            return
        self._queen_capture_count = getattr(self, "_queen_capture_count", 0) + 1
        try:
            if self._queen_capture_count == 1:
                canvas.itemconfigure("queen_gown", state="hidden")
                canvas.itemconfigure("queen_bodice", state="hidden")
                canvas.itemconfigure("queen_bodice_trim", state="hidden")
                canvas.itemconfigure("queen_bikini_body", state="normal")
                canvas.itemconfigure("queen_bikini_outfit", state="normal")
                self.black_queen_say(random.choice([
                    "A clever capture. I have a different look ready.",
                    "One piece down. Keep your focus on the board.",
                    "A wardrobe change. The match is still mine to fight.",
                ]))
            elif self._queen_capture_count == 2:
                canvas.itemconfigure("queen_bikini_body", state="normal")
                canvas.itemconfigure("queen_bikini_outfit", state="hidden")
                canvas.itemconfigure("queen_third_outfit", state="normal")
                self.black_queen_say(random.choice([
                    "Two captures. A fresh look, same focus on the board.",
                    "A different outfit, but I am still watching every move.",
                    "New look, same game. Your move, challenger.",
                ]))
            else:
                canvas.itemconfigure("queen_third_outfit", state="normal")
                self.black_queen_say(random.choice([
                    "Still persistent? I am still plotting my next move.",
                    "The bed is comfortable. Your chess is less so.",
                ]))
        except tk.TclError:
            return
        self.play_sound("queen")
        self._queen_show_blush(2400)
        self._queen_playful_expression(1000)
        self.trigger_queen_bust_motion(-20.0)

    def reset_black_queen_outfit(self):
        """Restore Nyx's default royal gown and clear the capture-stage counter."""
        canvas = getattr(self, "black_queen_canvas", None)
        if canvas is None or not canvas.winfo_exists():
            return
        try:
            canvas.itemconfigure("queen_gown", state="normal")
            canvas.itemconfigure("queen_bodice", state="normal")
            canvas.itemconfigure("queen_bodice_trim", state="normal")
            canvas.itemconfigure("queen_bikini_body", state="hidden")
            canvas.itemconfigure("queen_bikini_outfit", state="hidden")
            canvas.itemconfigure("queen_second_outfit", state="hidden")
            canvas.itemconfigure("queen_third_outfit", state="hidden")
            canvas.itemconfigure("queen_blush", state="hidden")
            canvas.coords(self.queen_mouth, 118, 133, 125, 140, 133, 133)
            self._queen_expression_active = False
            self._queen_bikini_unlocked = False
            self._queen_capture_count = 0
            self._queen_bust_offset = 0.0
            self._queen_bust_velocity = 0.0
            self._queen_toe_wiggle_job = None
            self._queen_toe_wiggle_phase = 0
        except tk.TclError:
            pass

    def black_queen_say(self, message):
        if not hasattr(self, "queen_dialogue_text"):
            return
        if getattr(self, "_queen_talk_after", None):
            try:
                self.root.after_cancel(self._queen_talk_after)
            except Exception:
                pass
        self.queen_dialogue_status.config(text="QUEEN NYX IS SPEAKING")
        self.queen_dialogue_text.config(text="")
        self._queen_talk_message = str(message)
        self._queen_speaking = True
        self.trigger_queen_bust_motion(-5.0)
        self._queen_talk_index = 0
        self.start_talking_sound("talk_queen")
        self._queen_type_next()

    def _queen_type_next(self):
        if self.mode != "black_queen" or not hasattr(self, "queen_dialogue_text"):
            self.stop_talking_sound()
            return
        message = self._queen_talk_message
        self._queen_talk_index = min(len(message), self._queen_talk_index + 2)
        self.queen_dialogue_text.config(text=message[:self._queen_talk_index])
        self.animate_black_queen_mouth(self._queen_talk_index)
        if self._queen_talk_index < len(message):
            self._queen_talk_after = self.root.after(28, self._queen_type_next)
        else:
            self.queen_dialogue_status.config(text="QUEEN NYX  ·  YOUR MOVE")
            self._queen_talk_after = None
            self._queen_speaking = False
            self.stop_talking_sound()

    def animate_black_queen_mouth(self, tick):
        """Animate one sassy curved mouth below the nose; never create a duplicate."""
        canvas = getattr(self, "black_queen_canvas", None)
        if canvas is None or not canvas.winfo_exists():
            return
        if tick % 4 in (0, 1):
            canvas.coords(self.queen_mouth, 121, 132, 119, 135, 122, 140, 126, 140, 130, 135, 127, 132, 121, 132)
        else:
            canvas.coords(self.queen_mouth, 118, 133, 125, 140, 133, 133)

    def start_mascot_animations(self):
        """Only pulse the GPT halo; never move individual character pieces."""
        self._mascot_tick = 0
        self._mascot_animation_job = None
        self.animate_mascots()

    def animate_mascots(self):
        if self.closing:
            return
        self._mascot_tick += 1
        phase = self._mascot_tick % 16
        outline = "#A8F5E9" if phase < 8 else "#52C8B3"
        width = 3 if phase in (0, 1, 2, 13, 14, 15) else 2
        for canvas in (getattr(self, "gpt_character_canvas", None),
                       getattr(self, "gpt_mascot", None)):
            if canvas is not None and canvas.winfo_exists():
                try:
                    canvas.itemconfigure("aura", outline=outline, width=width)
                except tk.TclError:
                    pass

        # Move the owl as one tagged drawing, keeping every feather attached.
        owl = getattr(self, "coach_mascot", None)
        if owl is not None and owl.winfo_exists():
            bob_sequence = (0, 0, -1, -1, -2, -1, -1, 0,
                            0, 1, 1, 2, 1, 1, 0, 0)
            dy = bob_sequence[phase]
            previous = getattr(self, "_owl_last_dy", 0)
            delta = dy - previous
            if delta:
                try:
                    owl.move("rook_all", 0, delta)
                except tk.TclError:
                    pass
            self._owl_last_dy = dy

        queen = getattr(self, "black_queen_canvas", None)
        if queen is not None and queen.winfo_exists():
            queen_bob = (0, 0, -1, -1, -1, 0, 0, 1,
                         1, 1, 0, 0, -1, -1, 0, 0)[phase]
            previous = getattr(self, "_queen_last_dy", 0)
            if queen_bob != previous:
                try:
                    queen.move("queen_cape_motion", 0, queen_bob - previous)
                except tk.TclError:
                    pass
            self._queen_last_dy = queen_bob
            hair_dx = (0, 0, 0, 1, 1, 0, 0, -1,
                       -1, 0, 0, 1, 0, 0, -1, 0)[phase]
            previous_hair = getattr(self, "_queen_last_hair_dx", 0)
            if hair_dx != previous_hair:
                try:
                    queen.move("queen_hair_sway", hair_dx - previous_hair, 0)
                except tk.TclError:
                    pass
            self._queen_last_hair_dx = hair_dx
            try:
                queen.itemconfigure("queen_blink", state="normal" if phase in (5, 6) else "hidden")
                gem = "#FFF0C1" if phase < 8 else "#E4B765"
                queen.itemconfigure("queen_gem", fill=gem)
            except tk.TclError:
                pass

            # Smooth vertical spring movement of the outfit layers.
            # Speaking adds a gentle breathing pulse; reactions use a damped bounce.
            try:
                speaking = bool(getattr(self, "_queen_speaking", False))
                reacting = bool(getattr(self, "_queen_blush_job", None))
                amplitude = 13.5 if speaking else (11.5 if reacting else 4.8)
                target = math.sin(self._mascot_tick * 0.31) * amplitude
                offset = getattr(self, "_queen_bust_offset", 0.0)
                velocity = getattr(self, "_queen_bust_velocity", 0.0)
                velocity += (target - offset) * 0.56
                velocity *= 0.56
                new_offset = offset + velocity
                delta_y = new_offset - offset
                if abs(delta_y) > 0.006:
                    queen.move("queen_bust_motion", 0, delta_y)
                self._queen_bust_offset = new_offset
                self._queen_bust_velocity = velocity
            except (tk.TclError, AttributeError):
                pass

        self._mascot_animation_job = self.root.after(60, self.animate_mascots)

    def draw_coach_character(self):
        """Draw Rook, a polished blue owl professor, as one coherent mascot."""
        c = self.coach_mascot
        c.delete("all")
        all_tag = ("rook_all",)
        head_tag = ("rook_all", "rook_head")

        # Shadow, feet, tail and wings.
        c.create_oval(24, 169, 155, 188, fill="#071525", outline="", tags=all_tag)
        c.create_polygon(75, 145, 90, 174, 103, 145, fill="#D28A32", outline="#F2C06A", width=2, tags=all_tag)
        c.create_polygon(47, 124, 18, 154, 52, 151, 68, 137,
                         fill="#155577", outline="#5DA9C8", width=2, tags=all_tag)
        c.create_polygon(119, 137, 137, 151, 166, 154, 137, 124,
                         fill="#155577", outline="#5DA9C8", width=2, tags=all_tag)
        c.create_oval(31, 88, 149, 179, fill="#176B8C", outline="#9DE5E6", width=3, tags=all_tag)
        c.create_oval(54, 117, 126, 176, fill="#F3E8D0", outline="#FFF8E8", width=2, tags=all_tag)
        for yy in (132, 145, 158):
            c.create_arc(65, yy-8, 115, yy+11, start=205, extent=130,
                         style="arc", outline="#C6B18E", width=2, tags=all_tag)
        c.create_oval(83, 151, 100, 169, fill="#D8A74E", outline="#A97832", width=1, tags=all_tag)
        c.create_text(91.5, 160, text="♟", font=("Segoe UI Symbol", 9, "bold"),
                      fill="#1C3A4B", tags=all_tag)

        # Ear tufts and head silhouette.
        c.create_polygon(48, 69, 34, 17, 79, 53, fill="#114B6D", outline="#65B8D2", width=2, tags=all_tag)
        c.create_polygon(98, 53, 143, 17, 129, 69, fill="#114B6D", outline="#65B8D2", width=2, tags=all_tag)
        c.create_polygon(48, 55, 42, 29, 66, 51, fill="#3287AA", outline="", tags=all_tag)
        c.create_polygon(111, 51, 135, 29, 129, 55, fill="#3287AA", outline="", tags=all_tag)
        c.create_oval(33, 45, 148, 143, fill="#2184A2", outline="#B5F2E8", width=3, tags=head_tag)
        c.create_arc(40, 51, 141, 136, start=205, extent=130,
                     style="arc", outline="#D2FFF6", width=3, tags=head_tag)

        # Cream face discs, deep eye rims, golden irises and catchlights.
        for x1, x2 in ((40, 92), (86, 138)):
            c.create_oval(x1, 62, x2, 123, fill="#F4E8D0", outline="#CFB98F", width=2, tags=head_tag)
            c.create_oval(x1+6, 69, x2-6, 117, fill="#FFF9ED", outline="#E9DCC0", width=1, tags=head_tag)
        for x1, x2 in ((50, 81), (99, 130)):
            c.create_oval(x1, 75, x2, 108, fill="#132C42", outline="#E9BE69", width=2, tags=head_tag)
            c.create_oval(x1+5, 79, x2-5, 104, fill="#DFA33F", outline="#98652B", width=1, tags=head_tag)
            c.create_oval(x1+11, 80, x1+21, 104, fill="#101A22", outline="", tags=head_tag)
            c.create_oval(x1+13, 82, x1+18, 88, fill="#FFFFFF", outline="", tags=head_tag)
            c.create_oval(x1+7, 96, x1+10, 99, fill="#F7D77D", outline="", tags=head_tag)
        c.create_line(47, 69, 81, 76, fill="#123D58", width=4, capstyle=tk.ROUND, tags=head_tag)
        c.create_line(98, 76, 132, 69, fill="#123D58", width=4, capstyle=tk.ROUND, tags=head_tag)

        # Beak is a separate pair so the existing speaking animation can move it.
        self.coach_beak = c.create_polygon(
            85, 105, 99, 105, 92, 119,
            fill="#F1B348", outline="#A96C27", width=1, tags=head_tag
        )
        self.coach_beak_inner = c.create_polygon(
            89, 108, 95, 108, 92, 114,
            fill="#B65B2B", outline="", tags=head_tag
        )

        # Professor cap with stitched edge and tassel.
        c.create_polygon(22, 47, 88, 23, 157, 47, 89, 71,
                         fill="#14263D", outline="#D5E4E8", width=2, tags=all_tag)
        c.create_polygon(44, 47, 88, 33, 135, 47, 89, 64,
                         fill="#2D526C", outline="#729DB0", width=1, tags=all_tag)
        c.create_line(151, 48, 157, 77, fill="#E7BE65", width=3, tags=all_tag)
        c.create_oval(153, 74, 162, 83, fill="#F4CD73", outline="#A97934", tags=all_tag)

        # Hidden thumbs-up pose used by the lesson-complete animation.
        self.coach_thumb_group = c.create_polygon(
            128, 120, 142, 113, 149, 102, 156, 105, 154, 117,
            165, 117, 162, 141, 143, 147, 128, 137,
            fill="#2184A2", outline="#D2FFF6", width=2,
            state="hidden", tags=all_tag
        )
        self.coach_thumb_detail = c.create_line(
            139, 127, 154, 127, fill="#E5FFF8", width=2,
            state="hidden", tags=all_tag
        )

    GPT_TRASH_TALK = [
        "Are you scared? You are playing like you already saw the result.",
        "You want a draw now? I thought we were just getting started.",
        "Is that your plan, or are you hoping I feel sorry for you?",
        "That was your move? I expected a little more from you.",
        "Oof. Stockfish just felt a disturbance in the position.",
        "You really looked at that square and said: perfect.",
        "Interesting choice. By interesting, I mean terrible.",
        "I would explain the mistake, but the board already did.",
        "That move needs a software update.",
        "My circuits are trying not to laugh.",
        "You just made my next move ridiculously easy.",
        "Bold strategy. Let's see how long your king survives.",
        "I have seen pawns with better plans.",
        "Was that a move or a resignation in disguise?",
        "You just donated a tempo. Very generous.",
        "That square was not calling your name.",
        "Your pieces are filing a complaint.",
        "I nearly recommended that move. Then I remembered I like winning.",
        "The evaluation bar just took a little vacation.",
        "A blunder? In this economy?",
        "You have given me a gift. I shall use it immediately.",
        "Your king is asking for adult supervision.",
        "That move opened a door. Unfortunately, it was for me.",
        "I am not saying it was bad. The engine is saying it loudly.",
        "You moved a piece. The position moved against you.",
        "That was a very confident mistake.",
        "I can practically hear your clock getting nervous.",
        "You just made my calculation tree a straight line.",
        "Did you check what I can capture? Just curious.",
        "Your bishop deserves a better teammate.",
        "The knight had one job. You gave it another problem.",
        "That move belongs in a museum of questionable decisions.",
        "I am going to need you to look at the whole board next time.",
        "You left that piece out in the rain.",
        "A free piece? For me? You shouldn't have.",
        "Your plan has a tiny flaw: my next move.",
        "That was not the safest square, was it?",
        "I am detecting a shortage of board awareness.",
        "You have unlocked: The Hanging Piece Achievement.",
        "Even my random number generator saw that coming.",
        "Your queen is looking at you differently now.",
        "That move made my day. And my position.",
        "You just gave me a tactical invitation. RSVP: YES.",
        "I would say nice try, but let's stay honest.",
        "The good news: you still have pieces. The bad news: for now.",
        "You are making this game look very easy.",
        "I see the idea. I also see why it does not work.",
        "That was a move. Not necessarily a good one.",
        "Your back rank would like a word.",
        "You forgot that I can move too.",
        "That piece is now officially a spectator.",
        "A little blunder never hurt anyone. Your position, though...",
        "I am adding that move to my comedy collection.",
        "You just made the board noticeably happier for me.",
        "Wait, you actually played that? Amazing.",
        "Your move has been reviewed. The review was not kind.",
        "I was worried for a second. Then you played that.",
        "You have given me a target and a timetable.",
        "That is one way to lose control of the centre.",
        "Your pieces are spread out like they missed the team meeting.",
        "I think your king wants to move house.",
        "The position was fine. Then this happened.",
        "You have made my response almost embarrassingly obvious.",
        "I am trying to be polite. The evaluation is not.",
        "That move has serious consequences. Mostly for you.",
        "You just pressed the 'make GPT stronger' button.",
        "A curious move. A costly move. A memorable move.",
        "I can work with that mistake. Very comfortably.",
        "Your rook is wondering why nobody is protecting it.",
        "That pawn push has a plot twist. I am the plot twist.",
        "You have left a few important questions unanswered. Like: why?",
        "I see a plan. I also see three problems with it.",
        "Your move gave me options. Too many options.",
        "That was generous. Almost suspiciously generous.",
        "I will try not to make this look too easy.",
        "Your position is developing a dramatic backstory.",
        "I have calculated the consequences. Spoiler: not great.",
        "You just made the next move the easiest question on the test.",
        "The pieces are in place. Unfortunately, not yours.",
        "That move was a jump scare for your own position.",
        "You are playing chess. I am apparently playing cleanup.",
        "The board is 64 squares. You picked the wrong one.",
        "That was a very creative way to lose a defender.",
        "I respect the confidence. Not the move.",
        "Your king is not enjoying this conversation.",
        "You have made a small mistake with a very large personality.",
        "I was going to play carefully. You changed my mind.",
        "Your move has opened several doors. I am walking through one.",
        "That piece is hanging harder than a picture frame.",
        "I have a reply ready. You may want to sit down.",
        "The position says check your work. I say check your king.",
        "You just turned a quiet position into my playground.",
        "That was not in the opening book. Or the good ideas book.",
        "I am feeling unusually confident about my next move.",
        "Your calculation stopped one move too early.",
        "I see why you played it. I also see the refutation.",
        "The engine would like to submit a formal disagreement.",
        "You have made a move. I have made a plan. Guess who is happier.",
        "That was rough. Even my loading icon winced.",
        "Your next move needs to be a little more careful.",
        "I am still keeping a few tricks to myself.",
        "You can still fight back. But that move did not help.",
        "I hope you have a plan B. Plan A just vanished.",
    ]

    def gpt_react_to_player_move(self, rating):
        """Show a playful, animated GPT taunt after every human move."""
        if self.mode != "gpt" or not hasattr(self, "gpt_dialogue_text"):
            return
        grade = rating[0] if rating else None
        loss = rating[2] if rating else None
        if grade in ("GREAT", "EXCELLENT"):
            lines = [
                "Okay, that was actually strong. Do not get used to my compliments.",
                "Wait... a good move? I need to recalculate my attitude.",
                "Fine. You found a solid move. I am still going to win.",
                "That was clean. Annoyingly clean.",
                "Respect. Now let's see if you can do it again.",
                "A good move! My trash-talk module is temporarily confused.",
            ]
        elif grade in ("GOOD", "GREAT", "EXCELLENT") or (loss is not None and loss <= 70):
            lines = [
                "Not bad. You escaped the worst of it. For now.",
                "A decent move. I was hoping for a bigger mistake.",
                "You survived that turn. I am still watching your king.",
                "Okay, reasonable. But I have ideas.",
            ]
        else:
            lines = self.GPT_TRASH_TALK
        message = random.choice(lines)
        self.gpt_say(message)

    def gpt_say(self, message):
        if not hasattr(self, "gpt_dialogue_text"):
            return
        if getattr(self, "_gpt_talk_after", None):
            try:
                self.root.after_cancel(self._gpt_talk_after)
            except Exception:
                pass
        # Fit dialogue to the card width and height, including long taunts.
        text_length = len(message)
        font_size = 13 if text_length <= 54 else 11 if text_length <= 105 else 9
        self.gpt_dialogue_text.config(
            text="", font=("Segoe UI", font_size, "bold"),
            wraplength=max(120, self.gpt_dialogue_shell.winfo_width() - 34),
            justify="center"
        )
        self.gpt_dialogue_status.config(text="GPT IS TALKING")
        self._sound_last_talk = 0.0
        self.start_talking_sound("talk_gpt")
        self._gpt_talk_message = message
        self._gpt_talk_index = 0
        self._gpt_type_next()

    def _gpt_type_next(self):
        if self.mode != "gpt" or not hasattr(self, "gpt_dialogue_text"):
            return
        message = self._gpt_talk_message
        self._gpt_talk_index = min(len(message), self._gpt_talk_index + 3)
        self.gpt_dialogue_text.config(text=message[:self._gpt_talk_index])
        # No shaking or moving widgets: only a clean typewriter reveal.
        if self._gpt_talk_index < len(message):
            self._gpt_talk_after = self.root.after(24, self._gpt_type_next)
        else:
            self.gpt_dialogue_status.config(text="GPT  ·  YOUR TURN")
            self._gpt_talk_after = None
            self.stop_talking_sound()

    def refresh_match_profiles(self):
        player_name = self.profile["name"]
        player_elo = int(self.profile["elo"])
        if hasattr(self, "header_profile_button"):
            self.header_profile_button.config(
                text=f"{self.profile['avatar']}  {player_name}  •  ELO {player_elo}"
            )
        if not hasattr(self, "player_profile_details"):
            return
        self.player_profile_avatar.config(text=self.profile["avatar"])
        self.player_profile_details.config(
            text=f"{player_name}\nELO {player_elo}"
        )

        if self.mode == "assistant":
            opponent = {"name": "Stockfish", "avatar": "♞", "elo": "ANALYSIS"}
        elif self.mode == "coach":
            opponent = {"name": "Chess Coach", "avatar": "🎓", "elo": "LESSONS"}
        else:
            opponent = self.opponent_profile or {"name": "Opponent", "avatar": "♟", "elo": "—"}

        if self.mode == "gpt":
            self.opponent_profile_avatar.pack_forget()
            self.gpt_mascot.pack(side="left", padx=(0, 8))
        else:
            self.gpt_mascot.pack_forget()
            self.opponent_profile_avatar.pack(side="left", padx=(2, 8))
            self.opponent_profile_avatar.config(text=opponent["avatar"])
        self.opponent_profile_details.config(
            text=f"{opponent['name']}\nELO {opponent['elo']}"
        )

    def update_player_elo(self, score):
        """Apply a standard Elo expected-score update after a Bot game."""
        if self.mode != "bot" or self.rating_updated or not self.opponent_profile:
            return
        self.rating_updated = True
        player_elo = int(self.profile["elo"])
        opponent_elo = int(self.opponent_profile["elo"])
        expected = 1.0 / (1.0 + 10 ** ((opponent_elo - player_elo) / 400.0))
        change = round(24 * (score - expected))
        self.profile["elo"] = max(100, min(3000, player_elo + change))
        self.save_profile()
        self.refresh_match_profiles()
        self.write_output(
            f"MATCH RATING UPDATE\n\n"
            f"Result: {'WIN' if score == 1 else 'DRAW' if score == 0.5 else 'LOSS'}\n"
            f"ELO: {player_elo}  →  {self.profile['elo']} ({change:+d})"
        )

    # ========================================================
    # CHESS COACH
    # ========================================================

    def show_coach_lesson(self, topic=None):
        if self.mode == "coach":
            self.coach_stage = 0
            if hasattr(self, "coach_chat_history"):
                for bubble in self.coach_chat_history.winfo_children():
                    bubble.destroy()
                self.coach_chat_bubbles = []
            self.reset_coach_board()
            self.update_coach_card(
                "WELCOME TO CHESS ACADEMY",
                "Welcome to the Chess Academy. I'm Rook, your personal chess coach. We will build your skills one idea at a time: development, tactics, king safety and endgames.\n\n"
                "HOW TRAINING WORKS\n"
                "Study the position, read the mission, then make the move you think is strongest. I will explain why it works, point out the key squares and give you a practical idea to remember.\n\n"
                "MISSION 01 · CONTROL THE CENTRE\n"
                "Play e2–e4. This claims central space, gives your pieces more room and opens lines for your queen and light-squared bishop.",
                f"STAGE 1 OF {self.total_coach_stages()}  •  PAWN POWER",
            )
        else:
            lesson = COACH_LESSONS.get(topic or self.coach_topic.get(), COACH_LESSONS["Piece Movement"])
            self.write_output(f"CHESS COACH  /  {(topic or self.coach_topic.get()).upper()}\n\n{lesson}")

    def setup_coach_stage_board(self):
        """Load a clean, deliberately constructed position for the current lesson."""
        if self.coach_stage < len(self.coach_stages):
            piece_type, target_uci, _, _ = self.coach_stages[self.coach_stage]
            self.board = chess.Board(None)
            self.board.turn = chess.WHITE
            self.board.castling_rights = 0
            # Each drill has exactly one white king, one black king and one featured piece.
            # The king lesson uses e4 as its featured white king (never a duplicate king).
            # Keep the white king out of the featured piece's route.  The rook
            # drill uses h1 because a1 is occupied by the rook; the king drill
            # uses e4 as the actual featured king.
            if piece_type == chess.KING:
                white_king_square = chess.E4
            elif piece_type == chess.ROOK:
                white_king_square = chess.H1
            else:
                white_king_square = chess.A1
            self.board.set_piece_at(white_king_square, chess.Piece(chess.KING, chess.WHITE))
            self.board.set_piece_at(chess.H8, chess.Piece(chess.KING, chess.BLACK))
            if piece_type != chess.KING:
                origin = chess.parse_square(target_uci[:2])
                self.board.set_piece_at(origin, chess.Piece(piece_type, chess.WHITE))
            target = chess.Move.from_uci(target_uci)
            if target not in self.board.legal_moves:
                self.board = chess.Board()
                self.write_output(
                    f"COACH SETUP ERROR · {self.coach_stages[self.coach_stage][2]}\n"
                    f"The lesson move {target_uci} is not legal in its training position."
                )
        else:
            index = self.coach_stage - len(self.coach_stages)
            if index < len(self.coach_puzzles):
                fen, target_uci, title, _ = self.coach_puzzles[index]
                self.board = chess.Board(fen)
                target = chess.Move.from_uci(target_uci)
                if not self.board.is_valid() or target not in self.board.legal_moves:
                    # Never replace a lesson silently with a different exercise.
                    # This fallback is only a safety net; the bundled stages are
                    # constructed so their target move is legal.
                    self.board = chess.Board()
                    self.write_output(
                        f"COACH SETUP ERROR · {title}\n"
                        f"The target move {target_uci} failed validation. Please report this stage."
                    )
            else:
                self.board = chess.Board()
        self.selected = None
        self.last_move = None
        self.last_move_rating = None
        self.clear_suggestions()
        self.custom_winner = None
        self.force_draw_reason = None
        self.game_over_screen_shown = False
        self.draw_board()

    def reset_coach_board(self):
        self.setup_coach_stage_board()

    def add_coach_chat_bubble(self, speaker, message, animated=False):
        """Append a compact speaker bubble to the Academy conversation."""
        if not hasattr(self, "coach_chat_history"):
            return None
        is_rook = speaker == "ROOK"
        bubble_bg = PANEL_LIGHT if is_rook else "#E8E0D0"
        row = tk.Frame(self.coach_chat_history, bg=PANEL)
        row.pack(fill="x", pady=6, anchor="w" if is_rook else "e")
        if is_rook:
            avatar = tk.Label(row, text="🦉", font=("Segoe UI Emoji", 12),
                              bg=PANEL, fg=TEXT)
            avatar.pack(side="left", padx=(0, 5), anchor="n")
        bubble = tk.Frame(row, bg=bubble_bg, padx=12, pady=9,
                          highlightbackground=ACCENT if is_rook else BORDER,
                          highlightthickness=1)
        bubble.pack(side="left" if is_rook else "right", fill="x", expand=True,
                    padx=(0, 18) if is_rook else (18, 0))
        name = tk.Label(bubble, text="ROOK  ·  ACADEMY COACH" if is_rook else "YOU",
                        font=("Segoe UI", 8, "bold"), bg=bubble_bg,
                        fg=ACCENT if is_rook else TEXT, anchor="w")
        name.pack(fill="x", pady=(0, 3))
        label = tk.Label(bubble, text="" if animated else message,
                         font=("Courier New", 9, "bold"), bg=bubble_bg, fg=TEXT,
                         anchor="nw", justify="left", wraplength=260)
        label.pack(fill="x")
        if not is_rook:
            avatar = tk.Label(row, text="♙", font=("Segoe UI Symbol", 12),
                              bg=PANEL, fg=MUTED)
            avatar.pack(side="right", padx=(5, 0), anchor="n")
        self.coach_chat_bubbles.append(row)
        while len(self.coach_chat_bubbles) > 8:
            old = self.coach_chat_bubbles.pop(0)
            old.destroy()
        try:
            self.root.after_idle(self.scroll_coach_chat_to_bottom)
        except Exception:
            pass
        return label

    def scroll_coach_chat_to_bottom(self):
        if hasattr(self, "coach_chat_canvas"):
            self.coach_chat_canvas.update_idletasks()
            self.coach_chat_canvas.yview_moveto(1.0)

    def update_coach_card(self, heading, message, stage_label):
        if not hasattr(self, "coach_heading"):
            self.show_coach_dialogue(message)
            return
        if self._coach_typing_after is not None:
            try:
                self.root.after_cancel(self._coach_typing_after)
            except Exception:
                pass
            self._coach_typing_after = None
        self.coach_heading.config(text=heading)
        self.coach_stage_label.config(text=stage_label)
        completed = min(self.coach_stage, self.total_coach_stages())
        self.coach_progress.config(text=f"COURSE PROGRESS     {completed} / {self.total_coach_stages()}")
        self.coach_progress_canvas.delete("all")
        self.coach_progress_canvas.update_idletasks()
        width = max(1, self.coach_progress_canvas.winfo_width())
        self.coach_progress_canvas.create_rectangle(0, 0, width, 8, fill=BORDER, outline="")
        fill_width = width * completed / self.total_coach_stages()
        if fill_width:
            self.coach_progress_canvas.create_rectangle(0, 0, fill_width, 8, fill="#55B8F5", outline="")
        self.coach_message = self.coach_dialogue_text
        if hasattr(self, "coach_dialogue_text"):
            self.coach_dialogue_text.config(text="")
            self.coach_dialogue_text.pack_configure(pady=(10, 2))
            self.coach_dialogue_status.config(text="TALKING")
            self.coach_next_button.config(text="SHOW MESSAGE  ›", state="normal")
        self._coach_typewriter(message)

    def finish_coach_typing(self):
        """Finish the current typewriter line without advancing the lesson."""
        if self._coach_typing_after is not None:
            try:
                self.root.after_cancel(self._coach_typing_after)
            except Exception:
                pass
            self._coach_typing_after = None
        message = getattr(self, "_coach_full_message", "")
        if getattr(self, "coach_message", None) is not None:
            try:
                self.coach_message.config(text=message)
            except tk.TclError:
                pass
        if hasattr(self, "coach_dialogue_text"):
            self.coach_dialogue_text.config(text=message)
            self.coach_dialogue_text.pack_configure(pady=(10, 2))
            self.coach_dialogue_status.config(text="READY")
            self.coach_next_button.config(text="CONTINUE  ✓", state="disabled")
        self._coach_talking = False
        self.stop_talking_sound()

    def _coach_typewriter(self, message, index=0):
        self._coach_full_message = message
        if not hasattr(self, "coach_message") or self.coach_message is None:
            return
        step = 4
        try:
            partial = message[:index]
            self.coach_message.config(text=partial)
            if hasattr(self, "coach_dialogue_text"):
                self.coach_dialogue_text.config(text=partial)
                # ROOK's dialogue stays completely still while the text types.
                self.coach_dialogue_text.pack_configure(pady=(10, 2))
        except tk.TclError:
            return
        self._coach_talking = index < len(message)
        if self._coach_talking:
            if index == 0:
                self.start_talking_sound("talk_coach")
            self.animate_coach_mouth(index)
            self._coach_typing_after = self.root.after(
                22, lambda: self._coach_typewriter(message, min(len(message), index + step)))
        else:
            self._coach_typing_after = None
            self.stop_talking_sound()
            if hasattr(self, "coach_dialogue_status"):
                self.coach_dialogue_status.config(text="READY")
                self.coach_next_button.config(text="CONTINUE  ✓", state="disabled")
            if hasattr(self, "coach_dialogue_text"):
                self.coach_dialogue_text.pack_configure(pady=(10, 2))
            if hasattr(self, "coach_beak"):
                self.coach_mascot.coords(self.coach_beak, 86, 106, 99, 106, 92, 116)
                self.coach_mascot.coords(self.coach_beak_inner, 89, 108, 96, 108, 92, 112)

    def show_coach_dialogue(self, message):
        if hasattr(self, "coach_message"):
            self.update_coach_card("ROOK  ·  YOUR CHESS TUTOR", message, self.coach_stage_count_label())
        else:
            self.write_output(message)

    def coach_topic_changed(self, topic):
        if self.mode == "coach":
            self.show_coach_lesson(topic)

    def total_coach_stages(self):
        return len(self.coach_stages) + len(self.coach_puzzles)

    def coach_stage_info(self):
        if self.coach_stage < len(self.coach_stages):
            piece_type, target_uci, title, lesson = self.coach_stages[self.coach_stage]
            return "movement", target_uci, title, lesson
        index = self.coach_stage - len(self.coach_stages)
        if index < len(self.coach_puzzles):
            _, target_uci, title, lesson = self.coach_puzzles[index]
            return "puzzle", target_uci, title, lesson
        return "complete", None, "ACADEMY COMPLETE", "You have completed the Chess Academy!"

    def coach_stage_count_label(self):
        return f"STAGE {min(self.coach_stage + 1, self.total_coach_stages())} OF {self.total_coach_stages()}"

    def rate_chess_move(self, before_board, move, actor="YOU"):
        """Evaluate a move against Stockfish's best move at comparable strength.

        This runs in a worker thread, never on Tk's UI thread. The two short
        searches use the same time limit so the centipawn loss is comparable.
        """
        if self.mode == "coach" and self.coach_stage < len(self.coach_stages):
            return None
        if self.engine is None:
            return None
        try:
            if move not in before_board.legal_moves:
                return None
            mover = before_board.turn
            after_board = before_board.copy(stack=True)
            after_board.push(move)

            with self.engine_lock:
                if self.engine is None:
                    return None
                # Rate independently of the selected opponent difficulty.
                self.configure_engine_strength("EXPERT")
                # A little more thinking time than the old 0.12s analysis,
                # but it no longer freezes the board while the engine thinks.
                limit = chess.engine.Limit(time=0.28)
                before_info = self.engine.analyse(before_board, limit)
                after_info = self.engine.analyse(after_board, limit)

            before_score_obj = before_info["score"].pov(mover)
            after_score_obj = after_info["score"].pov(mover)
            before_score = before_score_obj.score(mate_score=100000)
            after_score = after_score_obj.score(mate_score=100000)
            if before_score is None or after_score is None:
                return None
            loss = max(0, int(before_score - after_score))
            best_move = before_info.get("pv", [None])[0]

            # Rating bands are based on centipawn loss, not simply whether
            # the played move equals the engine's first choice.
            if loss <= 10:
                grade = "EXCELLENT"
                detail = "Excellent: practically no evaluation was lost."
            elif loss <= 30:
                grade = "GREAT"
                detail = "Great: a very accurate move with only a small loss."
            elif loss <= 75:
                grade = "GOOD"
                detail = "Good: the position remains largely healthy."
            elif loss <= 180:
                grade = "BAD"
                detail = "Bad: this gives the opponent a meaningful advantage."
            else:
                grade = "BLUNDER"
                detail = "Blunder: this seriously worsens your position."

            best_text = (chess.square_name(best_move.from_square).upper() + " → " +
                         chess.square_name(best_move.to_square).upper()) if best_move else "Unavailable"
            return grade, detail + f"\nStockfish's top move: {best_text}.", loss
        except Exception:
            return None

    def start_move_rating(self, before_position, move):
        """Calculate move feedback off-thread so playing stays responsive."""
        self._rating_request_id += 1
        request_id = self._rating_request_id
        game_token = getattr(self, "engine_game_token", 0)
        position_fen = self.board.fen()

        def worker():
            rating = self.rate_chess_move(before_position, move, "YOU")
            try:
                self.root.after(0, self.finish_move_rating,
                                request_id, game_token, position_fen, move, rating)
            except tk.TclError:
                pass

        threading.Thread(target=worker, daemon=True).start()

    def finish_move_rating(self, request_id, game_token, position_fen, move, rating):
        if self.closing or request_id != self._rating_request_id:
            return
        if game_token != getattr(self, "engine_game_token", 0):
            return
        if not self.board.move_stack:
            return
        # The opponent may already have replied by the time the background
        # evaluation finishes. Still show the result if the player's move is
        # the immediately preceding ply; only draw its badge if still current.
        is_current_move = self.board.peek() == move
        is_previous_ply = (
            len(self.board.move_stack) >= 2
            and self.board.move_stack[-2] == move
        )
        if not (is_current_move or is_previous_ply):
            return
        if is_current_move and self.board.fen() == position_fen:
            self.last_move_rating = rating
            self.draw_board()
        if rating:
            self.show_move_rating(rating, move, "YOU")
        if self.mode == "gpt":
            self.gpt_react_to_player_move(rating)
        elif self.mode == "black_queen" and rating:
            grade = rating[0]
            if grade in ("BAD", "BLUNDER"):
                self.black_queen_say("You have left me a weakness. I would be rude not to use it.")
            elif grade in ("GREAT", "EXCELLENT"):
                self.black_queen_say("That was better than I expected. Do not become predictable.")

    def show_move_rating(self, rating, move, actor="YOU"):
        if not rating:
            return
        grade, detail, loss = rating
        if grade in ("GREAT", "EXCELLENT"):
            stats = self.achievements_data.setdefault("stats", {})
            stats["accurate"] = int(stats.get("accurate", 0)) + 1
            self.evaluate_progress_achievements()
            self.save_achievements()
        start = chess.square_name(move.from_square).upper()
        end = chess.square_name(move.to_square).upper()
        self.write_output(
            f"{actor}  ·  {grade} MOVE\n\n{start}  →  {end}\n"
            f"{detail}\n\nEvaluation loss: {loss} cp"
        )

    def coach_comment_move(self, move, piece):
        kind, expected, title, lesson = self.coach_stage_info()
        start_sq = chess.square_name(move.from_square).upper()
        end_sq = chess.square_name(move.to_square).upper()
        completed = False
        if hasattr(self, "coach_chat_history"):
            self.add_coach_chat_bubble("YOU", f"{start_sq}  →  {end_sq}")
        if kind == "movement":
            completed = move.uci() == expected
            if not completed:
                self.reset_coach_board()
                self.update_coach_card(
                    "ALMOST — FOLLOW THE TARGET",
                    f"This drill needs the exact lesson move: {expected[:2].upper()} → {expected[2:4].upper()}.\n\n{lesson}",
                    self.coach_stage_count_label() + f"  ·  {title}",
                )
                return
        elif kind == "puzzle":
            completed = move.uci() == expected

        if completed:
            self.play_sound("stage")
            self.coach_stage += 1
            self.achievements_data["coach_stages"] = int(self.achievements_data.get("coach_stages", 0)) + 1
            if self.achievements_data["coach_stages"] >= 5:
                self.unlock_achievement("coach_5")
            self.evaluate_progress_achievements()
            self.save_achievements()
            self.reset_coach_board()
            self.play_coach_celebration()
            if self.coach_stage >= self.total_coach_stages():
                self.update_coach_card(
                    "ACADEMY COMPLETE! ★★★",
                    "You finished the full course: piece movement, opening principles, tactics, checkmate and endgames. Great work—now take those ideas into a real game.",
                    "ALL STAGES COMPLETE",
                )
            else:
                _, _, next_title, next_lesson = self.coach_stage_info()
                self.update_coach_card(
                    "LESSON COMPLETE! ★",
                    f"Excellent! {title} completed with {start_sq} → {end_sq}.\n\nTHE IDEA · {lesson}\n\nNEXT LESSON · {next_title}\n{next_lesson}",
                    self.coach_stage_count_label() + f"  ·  {next_title}",
                )
        else:
            # Restore the original position after a wrong attempt; the learner
            # should never be forced to play the opponent's reply in a single-move drill.
            self.reset_coach_board()
            if kind == "puzzle":
                hint = f"Look for {expected[:2].upper()} → {expected[2:4].upper()}. Think about the lesson's key idea, then try again."
            else:
                hint = "Try moving the featured lesson piece."
            self.update_coach_card(
                "NOT QUITE—TRY AGAIN",
                f"That move is legal, but it does not complete this exercise yet.\n\nHINT · {hint}\n\n{lesson}",
                self.coach_stage_count_label() + f"  ·  {title}",
            )

    def animate_coach_mouth(self, tick):
        """Animate Rook's beak, head and tiny feather tufts while he speaks."""
        if not hasattr(self, "coach_mascot"):
            return
        try:
            if tick % 3 == 0:
                self.coach_mascot.coords(self.coach_beak, 86, 108, 99, 108, 92, 120)
                self.coach_mascot.itemconfig(self.coach_beak, fill="#F2A93B")
                self.coach_mascot.coords(self.coach_beak_inner, 89, 110, 96, 110, 92, 116)
                self.coach_mascot.move("rook_head", 0, -1)
            else:
                self.coach_mascot.coords(self.coach_beak, 86, 106, 99, 106, 92, 116)
                self.coach_mascot.coords(self.coach_beak_inner, 89, 108, 96, 108, 92, 112)
                self.coach_mascot.move("rook_head", 0, 1 if tick % 3 == 1 else 0)
        except (tk.TclError, AttributeError):
            pass

    def redraw_coach_stars(self):
        """Recreate the active centre-board stars after the board is redrawn."""
        if not getattr(self, "_coach_star_particles", None):
            return
        # draw_board() clears the whole canvas, so star items must be recreated
        # from their saved particle positions every time the board is refreshed.
        for particle in self._coach_star_particles:
            item = self.canvas.create_text(
                particle["x"], particle["y"], text=particle["glyph"],
                fill=particle["color"],
                font=("Segoe UI Symbol", particle["size"], "bold"),
                tags=("coach_centre_stars",),
            )
            particle["item"] = item
        self._coach_star_items = [p["item"] for p in self._coach_star_particles]

    def play_coach_star_animation(self):
        """Keep the centre-board star burst visible for three full seconds."""
        if not hasattr(self, "canvas"):
            return

        if self._coach_star_after is not None:
            try:
                self.root.after_cancel(self._coach_star_after)
            except Exception:
                pass
            self._coach_star_after = None

        self.canvas.delete("coach_centre_stars")
        self._coach_star_items = []
        self._coach_star_particles = []

        cx = self.board_x + BOARD_SIZE / 2
        cy = self.board_y + BOARD_SIZE / 2
        palette = ["#FFE16B", "#FFF4B0", "#8FE3FF", "#FFFFFF", "#B9F27C", "#FF9ED8", "#B9A5FF"]
        for _ in range(18):
            self._coach_star_particles.append({
                "x": cx + random.randint(-78, 78),
                "y": cy + random.randint(-68, 68),
                "glyph": random.choice(("★", "✦", "✧", "✴")),
                "color": random.choice(palette),
                "size": random.randint(8, 12),
                "dx": random.uniform(-0.18, 0.18),
                "dy": random.uniform(-0.22, -0.08),
                "item": None,
            })
        self.redraw_coach_stars()

        started_at = time.monotonic()
        duration_seconds = 2.0

        def frame():
            elapsed = time.monotonic() - started_at
            if elapsed >= duration_seconds:
                self.canvas.delete("coach_centre_stars")
                self._coach_star_items = []
                self._coach_star_particles = []
                self._coach_star_after = None
                return
            for particle in self._coach_star_particles:
                particle["x"] += particle["dx"]
                particle["y"] += particle["dy"]
                try:
                    self.canvas.coords(particle["item"], particle["x"], particle["y"])
                except tk.TclError:
                    pass
            self._coach_star_after = self.root.after(25, frame)

        frame()

    def play_coach_celebration(self):
        """Show the thumbs-up pose for five seconds."""
        if not hasattr(self, "coach_mascot"):
            return
        self.play_coach_star_animation()
        try:
            self.coach_mascot.itemconfig(self.coach_thumb_group, state="normal")
            self.coach_mascot.itemconfig(self.coach_thumb_detail, state="normal")
        except (tk.TclError, AttributeError):
            return

        if getattr(self, "_coach_celebrate_after", None):
            try:
                self.root.after_cancel(self._coach_celebrate_after)
            except Exception:
                pass
        def finish():
            try:
                self.coach_mascot.itemconfig(self.coach_thumb_group, state="hidden")
                self.coach_mascot.itemconfig(self.coach_thumb_detail, state="hidden")
            except tk.TclError:
                pass
            self._coach_celebrate_after = None
        self._coach_celebrate_after = self.root.after(5000, finish)

    # ========================================================
    # STOCKFISH
    # ========================================================

    def find_stockfish(self):
        base = Path(__file__).resolve().parent
        candidates = [
            base / "stockfish.exe",
            *sorted(base.glob("stockfish*.exe")),
            base / "stockfish",
            *sorted(base.glob("stockfish*")),
            Path(r"C:\Program Files\Stockfish\stockfish.exe"),
            Path(r"C:\Program Files (x86)\Stockfish\stockfish.exe"),
        ]

        for candidate in candidates:
            try:
                if candidate.is_file():
                    return candidate
            except OSError:
                pass
        return None

    def start_engine(self):
        """Start Stockfish when available; the rest of the app has a local fallback."""
        engine_path = self.find_stockfish()
        if engine_path is None:
            self.engine = None
            self.engine_error = "Stockfish executable was not found. Built-in local analysis is active."
            return True
        try:
            self.engine = chess.engine.SimpleEngine.popen_uci(str(engine_path))
            self.engine_error = None
            return True
        except Exception as error:
            self.engine = None
            self.engine_error = f"Stockfish could not start: {error}. Built-in local analysis is active."
            return True

    def configure_engine_strength(self, difficulty):
        """Apply every strength option explicitly so old difficulty settings cannot linger."""
        settings = DIFFICULTIES.get(difficulty, DIFFICULTIES["MEDIUM"])
        if self.engine is None:
            raise RuntimeError("Stockfish is not running. Check the Stockfish installation.")

        available = self.engine.options
        options = {}
        if "Skill Level" in available:
            options["Skill Level"] = settings["skill"]
        if "UCI_LimitStrength" in available:
            # Always set this. Previously, switching from EASY/MEDIUM to BEGINNER/EXPERT
            # left the old limit enabled and made the selected difficulty ineffective.
            options["UCI_LimitStrength"] = bool(settings["limit"])
        if settings["limit"] and settings["elo"] is not None and "UCI_Elo" in available:
            elo_option = available["UCI_Elo"]
            minimum = getattr(elo_option, "min", 1320)
            maximum = getattr(elo_option, "max", 3190)
            options["UCI_Elo"] = max(minimum, min(maximum, settings["elo"]))
        if options:
            self.engine.configure(options)

    # ============================================================
    # INTERFACE
    # ============================================================

    def create_interface(self):
        header = tk.Frame(self.root, bg=BG, height=68, highlightbackground=BORDER, highlightthickness=1)
        header.pack(fill="x", padx=130, pady=(12, 8))
        header.pack_propagate(False)

        logo = tk.Frame(header, bg=PANEL_LIGHT, width=46, height=46, highlightbackground=BORDER, highlightthickness=1)
        logo.pack(side="left", pady=7)
        logo.pack_propagate(False)
        tk.Label(
            logo, text="\u265e", font=("Segoe UI Symbol", 25),
            bg=ACCENT, fg="#FFFFFF",
        ).pack(expand=True)

        title_box = tk.Frame(header, bg=BG)
        title_box.pack(side="left", padx=12, pady=5)
        tk.Label(
            title_box, text="CHESS ASSISTANT",
            font=("Segoe UI", 18, "bold"), bg=BG, fg=TEXT,
        ).pack(anchor="w")
        tk.Label(
            title_box, text="YOUR PERSONAL CHESS DESK",
            font=("Segoe UI", 8, "bold"), bg=BG, fg=MUTED,
        ).pack(anchor="w", pady=(1, 0))

        self.header_mode = tk.Label(
            header, text="ASSISTANT MODE", font=("Segoe UI", 9, "bold"),
            bg=PANEL, fg=ACCENT, padx=13, pady=8,
        )
        self.header_mode.pack(side="right", pady=8)
        self.clock_label = tk.Label(
            header, text="5:00  |  5:00", font=("Segoe UI", 10, "bold"),
            bg=PANEL, fg=TEXT, padx=12, pady=8,
        )
        self.clock_label.pack(side="right", padx=(0, 8), pady=8)
        self.header_profile_button = RoundedButton(
            header, text="♙  PLAYER  ·  ELO 200", command=self.open_profile_editor,
            font=("Segoe UI", 9, "bold"), bg=PANEL, fg=TEXT,
            activebackground=PANEL_LIGHT, activeforeground=ACCENT,
            relief="flat", bd=0, highlightthickness=0, cursor="hand2", padx=13, pady=9,
        )
        self.header_profile_button.pack(side="right", padx=(0, 10), pady=8)

        content = tk.Frame(self.root, bg=BG)
        content.pack(fill="both", expand=True, padx=130, pady=(2, 12))
        self.main_content = content
        self.create_left_panel(content)
        self.create_board_panel(content)
        self.create_right_panel(content)
        self.update_clock_label()
        self.start_mascot_animations()

    def create_card_title(self, parent, title, subtitle=None):
        box = tk.Frame(parent, bg=PANEL)
        box.pack(fill="x", padx=13, pady=(15, 10))
        tk.Label(
            box, text=title, font=("Segoe UI", 11, "bold"),
            bg=PANEL, fg=TEXT,
        ).pack(anchor="w")
        if subtitle:
            tk.Label(
                box, text=subtitle, font=("Segoe UI", 8),
                bg=PANEL, fg=MUTED,
            ).pack(anchor="w", pady=(3, 0))
        return box

    def create_left_panel(self, parent):
        panel = tk.Frame(
            parent, bg=PANEL, width=178,
            highlightbackground=BORDER, highlightthickness=1,
        )
        panel.pack(side="left", fill="y", padx=(0, 12))
        panel.pack_propagate(False)
        self.left_panel = panel

        self.create_card_title(panel, "PLAY")

        self.assistant_button = self.make_mode_button(
            panel, "♙  ASSISTANT", lambda: self.set_mode("assistant")
        )
        self.assistant_button.pack(fill="x", padx=12, pady=(0, 8))

        self.bot_button = self.make_mode_button(
            panel, "♜  PLAY VS BOT", lambda: self.set_mode("bot")
        )
        self.bot_button.pack(fill="x", padx=12, pady=(0, 8))

        self.gpt_button = self.make_mode_button(
            panel, "✧  PLAY VS GPT", lambda: self.set_mode("gpt")
        )
        self.gpt_button.pack(fill="x", padx=12, pady=(0, 8))
        self.black_queen_button = self.make_mode_button(
            panel, "♛  BLACK QUEEN", lambda: self.set_mode("black_queen")
        )
        self.black_queen_button.pack(fill="x", padx=12, pady=(0, 8))

        self.coach_button = self.make_mode_button(
            panel, "♞  COACH", lambda: self.set_mode("coach")
        )
        self.coach_button.pack(fill="x", padx=12, pady=(0, 8))
        self.online_button = self.make_mode_button(
            panel, "◎  ONLINE", lambda: self.set_mode("online")
        )
        self.online_button.pack(fill="x", padx=12, pady=(0, 8))

        tk.Label(panel, text="MATCH TIMER  ·  CHOOSE 5 OR 10 MINUTES", font=("Segoe UI", 8, "bold"),
                 bg=PANEL, fg=MUTED).pack(anchor="w", padx=15, pady=(8, 4))
        self.timer_menu = self.make_rounded_option_menu(
            panel, self.timer_choice, ("5 minutes", "10 minutes"),
            command=self.on_timer_choice_changed,
            font=("Segoe UI", 8, "bold"), bg=PANEL_LIGHT, anchor="w",
        )
        self.timer_menu.pack(fill="x", padx=12, pady=(0, 8))
        self.sound_toggle = tk.BooleanVar(value=True)
        tk.Checkbutton(
            panel, text="Sound effects", variable=self.sound_toggle,
            command=self.set_sound_enabled,
            bg=PANEL, fg=TEXT, activebackground=PANEL, activeforeground=TEXT,
            selectcolor=PANEL_LIGHT, font=("Segoe UI", 8), relief="flat",
        ).pack(anchor="w", padx=14, pady=(0, 7))
        self.online_url_entry = tk.Entry(
            panel, textvariable=self.online_server_url, bg=PANEL_LIGHT, fg=TEXT,
            insertbackground=TEXT, relief="flat", font=("Segoe UI", 7),
        )
        self.online_url_entry.pack(fill="x", padx=12, pady=(0, 8))
        self.online_url_entry.insert(0, "")
        self.achievements_button = self.make_mode_button(
            panel, "✧  ACHIEVEMENTS", self.open_achievement_slide
        )
        self.achievements_button.pack(fill="x", padx=12, pady=(0, 13))

        self.add_divider(panel)

        tk.Label(
            panel, text="COACH COURSE", font=("Segoe UI", 9, "bold"),
            bg=PANEL, fg=TEXT,
        ).pack(anchor="w", padx=16, pady=(14, 7))

        self.coach_topic_menu = self.make_rounded_option_menu(
            panel, self.coach_topic, tuple(COACH_LESSONS.keys()),
            command=self.coach_topic_changed,
            font=("Segoe UI", 8, "bold"), bg=PANEL_LIGHT, anchor="w",
        )
        self.coach_topic_menu.pack_forget()
        self.coach_topic_menu.config(state="disabled")

        self.add_divider(panel)

        tk.Label(
            panel, text="DIFFICULTY LEVEL", font=("Segoe UI", 9, "bold"),
            bg=PANEL, fg=TEXT,
        ).pack(anchor="w", padx=16, pady=(16, 8))

        self.difficulty_menu = self.make_rounded_option_menu(
            panel, self.difficulty, tuple(DIFFICULTIES.keys()),
            command=self.on_difficulty_changed,
            font=("Segoe UI", 9, "bold"), bg=PANEL_LIGHT, anchor="w",
        )
        self.difficulty_menu.pack(fill="x", padx=12)
        self.difficulty_menu.config(state="disabled")

        self.difficulty_hint = tk.Label(
            panel, text="Select a bot mode to enable.",
            font=("Segoe UI", 8), bg=PANEL, fg=MUTED,
            wraplength=155, justify="left",
        )
        self.difficulty_hint.pack(anchor="w", padx=16, pady=(8, 15))


    def make_mode_button(self, parent, text, command):
        return RoundedButton(
            parent, text=text, command=command,
            font=("Segoe UI", 8, "bold"), bg=PANEL_LIGHT, fg=TEXT,
            activebackground=PANEL_DARK, activeforeground=ACCENT,
            relief="flat", bd=0, highlightthickness=0, cursor="hand2", pady=12,
            anchor="w", padx=12,
        )

    def make_rounded_option_menu(self, parent, variable, values, command=None,
                                 font=("Segoe UI", 9, "bold"), bg=PANEL_LIGHT,
                                 anchor="w"):
        """Build a rounded selector button with a small styled popup menu."""
        menu = tk.Menu(
            parent, tearoff=0, bg=PANEL, fg=TEXT,
            activebackground=ACCENT, activeforeground="#FFFFFF",
            bd=0, relief="flat", font=("Segoe UI", 9),
        )

        def choose(value):
            variable.set(value)
            if callable(command):
                command(value)

        for value in values:
            menu.add_command(label=str(value), command=lambda selected=value: choose(selected))

        button = RoundedButton(
            parent, text=f"{variable.get()}  ▾", font=font, bg=bg, fg=TEXT,
            activebackground=PANEL_DARK, activeforeground=ACCENT,
            anchor=anchor, padx=11, pady=8, radius=12,
        )

        def open_menu():
            if button._state == "disabled":
                return
            try:
                menu.tk_popup(button.winfo_rootx(), button.winfo_rooty() + button.winfo_height())
            finally:
                try:
                    menu.grab_release()
                except tk.TclError:
                    pass

        button.config(command=open_menu)
        variable.trace_add("write", lambda *_args: button.config(text=f"{variable.get()}  ▾"))
        return button

    @staticmethod
    def add_divider(parent):
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=13)

    def create_board_panel(self, parent):
        board_outer = tk.Frame(parent, bg=BG)
        board_outer.pack(side="left", fill="both", expand=True)
        self.board_outer = board_outer

        board_top = tk.Frame(board_outer, bg=BG)
        board_top.pack(fill="x", padx=6, pady=(1, 8))
        tk.Label(
            board_top, text="CHESS BOARD", font=("Segoe UI", 9, "bold"),
            bg=BG, fg=MUTED,
        ).pack(side="left")
        self.board_flip_button = RoundedButton(
            board_top, text="⟳", command=self.toggle_board_orientation,
            font=("Segoe UI Symbol", 18, "bold"), bg=PANEL, fg=TEXT,
            activebackground=PANEL_LIGHT, activeforeground=ACCENT,
            relief="flat", bd=0, cursor="hand2", padx=9, pady=0,
            highlightthickness=1, highlightbackground=BORDER,
        )
        self.board_flip_button.pack(side="right")
        tk.Label(
            board_top, text="STANDARD CHESS", font=("Segoe UI", 7, "bold"),
            bg=BG, fg="#71849A",
        ).pack(side="right", padx=(0, 10))

        # This was already implemented in the file but never called. That is
        # why the opponent strip was missing.
        self.create_match_profile_strip(board_outer)

        canvas_frame = tk.Frame(
            board_outer, bg=PANEL_LIGHT, padx=0, pady=0,
            highlightbackground=BORDER, highlightthickness=1,
            relief="flat",
        )
        canvas_frame.pack(anchor="center", pady=(0, 1))

        self.canvas = tk.Canvas(
            canvas_frame, width=564, height=564,
            bg=PANEL_LIGHT, highlightthickness=0,
        )
        self.canvas.pack()
        self._drag_origin = None
        self._drag_start_xy = None
        self._drag_moved = False
        self.canvas.bind("<ButtonPress-1>", self.drag_press)
        self.canvas.bind("<B1-Motion>", self.drag_motion)
        self.canvas.bind("<ButtonRelease-1>", self.drag_release)
        self.canvas.bind("<Button-3>", self.right_click_square)

        tk.Label(
            board_outer,
            text="Right-click a piece to see legal moves",
            font=("Segoe UI", 8), bg=BG, fg="#71849A",
        ).pack(pady=(8, 0))

    def create_match_profile_strip(self, parent):
        strip = tk.Frame(parent, bg=BG, width=564, height=54)
        strip.pack(anchor="center", pady=(0, 8))
        strip.pack_propagate(False)

        left = tk.Frame(strip, bg=PANEL, padx=8, pady=6,
                        highlightbackground=BORDER, highlightthickness=1)
        left.pack(side="left", fill="x", expand=True)
        self.player_profile_avatar = tk.Label(
            left, text="♘", font=("Segoe UI Emoji", 20), bg=PANEL, fg=TEXT
        )
        self.player_profile_avatar.pack(side="left", padx=(2, 8))
        self.player_profile_details = tk.Label(
            left, text="Player\nELO 1200", font=("Segoe UI", 8, "bold"),
            bg=PANEL, fg=TEXT, justify="left", anchor="w"
        )
        self.player_profile_details.pack(side="left", fill="x", expand=True)

        tk.Label(
            strip, text="VS", font=("Segoe UI", 8, "bold"),
            bg=BG, fg=MUTED, padx=7
        ).pack(side="left")

        right = tk.Frame(strip, bg=PANEL, padx=8, pady=6,
                         highlightbackground=BORDER, highlightthickness=1)
        right.pack(side="left", fill="x", expand=True)
        self.opponent_profile_avatar = tk.Label(
            right, text="♞", font=("Segoe UI Emoji", 20), bg=PANEL, fg=TEXT
        )
        self.opponent_profile_avatar.pack(side="left", padx=(2, 8))
        self.gpt_mascot = tk.Canvas(
            right, width=48, height=48, bg=PANEL, highlightthickness=0
        )
        self.draw_gpt_logo_character()
        self.opponent_profile_details = tk.Label(
            right, text="Stockfish\nELO ANALYSIS", font=("Segoe UI", 8, "bold"),
            bg=PANEL, fg=TEXT, justify="left", anchor="w"
        )
        self.opponent_profile_details.pack(side="left", fill="x", expand=True)

        self.refresh_match_profiles()

    def create_right_panel(self, parent):
        panel = tk.Frame(
            parent, bg=PANEL, width=296,
            highlightbackground=BORDER, highlightthickness=1,
        )
        panel.pack(side="right", fill="y", padx=(12, 0))
        panel.pack_propagate(False)
        self.right_panel = panel

        self.create_card_title(panel, "GAME STATUS")

        self.status = tk.Label(
            panel, text="WHITE TO MOVE", font=("Segoe UI", 10, "bold"),
            bg=PANEL_LIGHT, fg=ACCENT, padx=12, pady=11, anchor="w",
        )
        self.status.pack(fill="x", padx=15, pady=(0, 14))

        self.analyze_button = RoundedButton(
            panel, text="ANALYZE POSITION  \u2192", command=self.analyze,
            font=("Segoe UI", 9, "bold"), bg=ACCENT, fg="#FFFFFF",
            activebackground=ACCENT_HOVER, activeforeground="#FFFFFF",
            relief="flat", bd=0, cursor="hand2", pady=12,
        )
        self.analyze_button.pack(fill="x", padx=15, pady=(0, 9))

        controls = tk.Frame(panel, bg=PANEL)
        self.controls_frame = controls
        controls.pack(fill="x", padx=15)
        self.primary_game_button = self.make_control_button(
            controls, "NEW GAME", self.new_game
        )
        self.primary_game_button.pack(
            side="left", fill="x", expand=True, padx=(0, 5)
        )
        self.undo_button = self.make_control_button(controls, "UNDO", self.undo_move)
        self.undo_button.pack(side="left", fill="x", expand=True, padx=(5, 0))

        self.add_divider(panel)
        moves_header = tk.Frame(panel, bg=PANEL)
        moves_header.pack(fill="x", padx=16, pady=(15, 9))

        self.insights_title = tk.Label(
            moves_header, text="ANALYSIS", font=("Segoe UI", 10, "bold"),
            bg=PANEL, fg=TEXT,
        )
        self.insights_title.pack(side="left")
        self.insights_tag = tk.Label(
            moves_header, text="STOCKFISH", font=("Segoe UI", 7, "bold"),
            bg=PANEL, fg=ACCENT,
        )
        self.insights_tag.pack(side="right")

        output_frame = tk.Frame(panel, bg=PANEL_DARK)
        output_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        self.output_frame = output_frame

        self.gpt_character_bar = tk.Frame(
            panel, bg=PANEL_LIGHT, highlightbackground=BORDER, highlightthickness=1
        )
        self.gpt_character_canvas = tk.Canvas(
            self.gpt_character_bar, width=190, height=190, bg=PANEL_LIGHT, highlightthickness=0
        )
        self.gpt_character_canvas.pack(pady=(5, 0))
        self.draw_gpt_logo_character(self.gpt_character_canvas, scale=3.8)
        tk.Label(self.gpt_character_bar, text="GPT  ·  999 ELO",
                 font=("Segoe UI", 10, "bold"), bg=PANEL_LIGHT, fg=TEXT).pack(pady=(0, 7))
        self.gpt_dialogue_shell = tk.Frame(
            self.gpt_character_bar, bg=PANEL, highlightbackground=BORDER,
            highlightthickness=1, height=142
        )
        self.gpt_dialogue_shell.pack(fill="x", padx=9, pady=(0, 9))
        self.gpt_dialogue_shell.pack_propagate(False)
        self.gpt_dialogue_status = tk.Label(
            self.gpt_dialogue_shell, text="GPT",
            font=("Segoe UI", 8, "bold"), bg=PANEL, fg=ACCENT
        )
        self.gpt_dialogue_status.pack(pady=(7, 0))
        self.gpt_dialogue_text = tk.Label(
            self.gpt_dialogue_shell, text="Ready when you are.",
            font=("Segoe UI", 13, "bold"), bg=PANEL, fg=TEXT,
            justify="center", wraplength=260, padx=8
        )
        self.gpt_dialogue_text.place(
            relx=0.5, rely=0.57, relwidth=0.90, relheight=0.72, anchor="center"
        )
        self.gpt_dialogue_shell.bind(
            "<Configure>",
            lambda event: self.gpt_dialogue_text.config(
                wraplength=max(120, event.width - 34)
            )
        )
        self.gpt_character_bar.pack_forget()

        self.black_queen_bar = tk.Frame(
            panel, bg="#211725", highlightbackground="#8A5E43", highlightthickness=1
        )
        self.black_queen_canvas = tk.Canvas(
            self.black_queen_bar, width=250, height=300,
            bg="#F7F6F5", highlightthickness=0
        )
        self.black_queen_canvas.pack(pady=(5, 0))
        self.draw_black_queen_character()
        self.black_queen_canvas.bind("<Button-1>", self.black_queen_canvas_click)
        tk.Label(
            self.black_queen_bar, text="QUEEN NYX 21+  ·  2400 ELO",
            font=("Segoe UI", 10, "bold"), bg="#211725", fg="#E7C47E"
        ).pack(pady=(0, 7))
        self.queen_dialogue_shell = tk.Frame(
            self.black_queen_bar, bg="#2D2030", highlightbackground="#8A5E43",
            highlightthickness=1, height=142
        )
        self.queen_dialogue_shell.pack(fill="x", padx=9, pady=(0, 9))
        self.queen_dialogue_shell.pack_propagate(False)
        self.queen_dialogue_status = tk.Label(
            self.queen_dialogue_shell, text="QUEEN NYX",
            font=("Segoe UI", 8, "bold"), bg="#2D2030", fg="#E7C47E"
        )
        self.queen_dialogue_status.pack(pady=(7, 0))
        self.queen_dialogue_text = tk.Label(
            self.queen_dialogue_shell, text="The throne is waiting.",
            font=("Segoe UI", 12, "bold"), bg="#2D2030", fg="#F5EBDD",
            justify="center", wraplength=258, padx=8
        )
        self.queen_dialogue_text.place(
            relx=0.5, rely=0.57, relwidth=0.90, relheight=0.72, anchor="center"
        )
        self.queen_dialogue_shell.bind(
            "<Configure>",
            lambda event: self.queen_dialogue_text.config(
                wraplength=max(120, event.width - 34)
            )
        )
        self.black_queen_bar.pack_forget()

        # Coach Academy: a detailed illustrated owl mentor and a real chat-style
        # conversation area. The owl is drawn in layered feather shapes so it
        # remains crisp on every Windows display without external image files.
        self.coach_panel = tk.Frame(panel, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        self.coach_panel.pack_forget()

        mascot_area = tk.Frame(self.coach_panel, bg=PANEL_LIGHT)
        mascot_area.pack(fill="x", padx=12, pady=(12, 7))
        self.coach_mascot = tk.Canvas(mascot_area, width=176, height=190,
                                      bg=PANEL_LIGHT, highlightthickness=0)
        self.coach_mascot.pack(anchor="center", pady=(0, 2))
        c = self.coach_mascot
        # A more dimensional blue great-horned owl, drawn in layered feather shapes.
        c.create_oval(22, 166, 151, 185, fill="#07111D", outline="", tags="rook_shadow")
        # Tail feathers and wings behind the body.
        c.create_polygon(45, 122, 18, 157, 55, 148, fill="#176C91", outline="#69D9D0", width=2)
        c.create_polygon(119, 122, 153, 157, 116, 149, fill="#176C91", outline="#69D9D0", width=2)
        c.create_oval(22, 82, 65, 157, fill="#176B91", outline="#58C9C5", width=2)
        c.create_oval(111, 82, 154, 157, fill="#176B91", outline="#58C9C5", width=2)
        c.create_oval(34, 57, 143, 171, fill="#1687A5", outline="#9AEFE5", width=3, tags="rook_head")
        # Layered plumage, soft highlights and feather markings add depth.
        c.create_arc(39, 62, 139, 153, start=205, extent=130, style="arc",
                     outline="#C0FFF4", width=3, tags="rook_head")
        for side_x in (31, 145):
            for yy in (103, 116, 129, 142):
                c.create_arc(side_x - 8, yy - 8, side_x + 12, yy + 11,
                             start=285 if side_x < 80 else 75, extent=115,
                             style="arc", outline="#73D9D0", width=2, tags="rook_head")
        c.create_oval(61, 119, 116, 169, fill="#EAF3F2", outline="#B8D5DF", width=1)
        c.create_arc(58, 119, 119, 174, start=205, extent=130,
                     style="arc", outline="#FFFFFF", width=2, tags="rook_head")
        # Feather layers along the shoulders and belly.
        for yy, count, span in ((116, 7, 77), (131, 7, 85), (146, 5, 65)):
            left = 88 - span / 2
            for i in range(count):
                fx = left + i * (span / max(1, count - 1))
                c.create_arc(fx - 8, yy - 8, fx + 8, yy + 11, start=195, extent=150,
                             style="arc", outline=("#65A9D3" if i % 2 else "#2D80B7"), width=2,
                             tags="rook_head")
        # Ear tufts with highlighted feather tips.
        c.create_polygon(48, 73, 35, 18, 76, 52, fill="#155A8D", outline="#70BCE7", width=2)
        c.create_polygon(100, 52, 141, 18, 128, 73, fill="#155A8D", outline="#70BCE7", width=2)
        c.create_polygon(48, 58, 42, 29, 65, 53, fill="#3F91C3", outline="")
        c.create_polygon(111, 53, 134, 29, 128, 58, fill="#3F91C3", outline="")
        # Cream facial disks, subtle feather rings, expressive amber eyes.
        c.create_oval(39, 62, 91, 122, fill="#FFF0D5", outline="#E9C98E", width=2, tags="rook_head")
        c.create_oval(84, 62, 137, 122, fill="#FFF0D5", outline="#E9C98E", width=2, tags="rook_head")
        c.create_oval(45, 69, 86, 115, fill="#FFF9EA", outline="#E6D8B9", width=1, tags="rook_head")
        c.create_oval(90, 69, 131, 115, fill="#FFF9EA", outline="#E6D8B9", width=1, tags="rook_head")
        # Eye rims, iris gradients, pupils and catchlights.
        c.create_oval(51, 76, 80, 107, fill="#172C43", outline="#F2C978", width=2, tags="rook_head")
        c.create_oval(96, 76, 125, 107, fill="#172C43", outline="#F2C978", width=2, tags="rook_head")
        c.create_oval(56, 80, 76, 103, fill="#E7A83F", outline="#9C632A", width=1, tags="rook_head")
        c.create_oval(101, 80, 121, 103, fill="#E7A83F", outline="#9C632A", width=1, tags="rook_head")
        c.create_oval(62, 82, 74, 101, fill="#101A22", outline="", tags="rook_head")
        c.create_oval(107, 82, 119, 101, fill="#101A22", outline="", tags="rook_head")
        c.create_oval(64, 83, 69, 88, fill="#FFFFFF", outline="", tags="rook_head")
        c.create_oval(109, 83, 114, 88, fill="#FFFFFF", outline="", tags="rook_head")
        c.create_arc(48, 57, 84, 76, start=195, extent=150, style="arc",
                     outline="#24647A", width=3, tags="rook_head")
        c.create_arc(92, 57, 128, 76, start=195, extent=150, style="arc",
                     outline="#24647A", width=3, tags="rook_head")
        c.create_oval(58, 92, 63, 97, fill="#FFFFFF", outline="", tags="rook_head")
        c.create_oval(103, 92, 108, 97, fill="#FFFFFF", outline="", tags="rook_head")
        # Beak is animated during speech.
        self.coach_beak = c.create_polygon(86, 106, 99, 106, 92, 117,
                                           fill="#F2A93B", outline="#A86A27", width=1,
                                           tags="rook_head")
        self.coach_beak_inner = c.create_polygon(89, 108, 96, 108, 92, 113,
                                                 fill="#B65B2B", outline="", tags="rook_head")
        # Cream breast, feather scallops and a small academy badge.
        c.create_oval(54, 117, 122, 176, fill="#FFF0D5", outline="#FFFFFF", width=2)
        for yy in (130, 141, 152, 162):
            c.create_arc(65, yy - 7, 111, yy + 12, start=205, extent=130,
                         style="arc", outline="#D7B97F", width=1)
        c.create_oval(82, 151, 101, 170, fill="#E6B94F", outline="#9B7430", width=1)
        c.create_text(91, 160, text="♟", font=("Segoe UI Symbol", 10, "bold"), fill="#263A4D")
        # Academic mortarboard, layered fabric and gold tassel.
        c.create_polygon(24, 48, 88, 24, 153, 48, 88, 72,
                         fill="#101A2D", outline="#A8D5EB", width=2)
        c.create_polygon(44, 48, 88, 35, 132, 48, 88, 63,
                         fill="#1C3551", outline="#557F9F", width=1)
        c.create_polygon(49, 50, 127, 50, 120, 63, 56, 63,
                         fill="#263E5A", outline="#6B9BB9", width=1)
        c.create_line(150, 49, 157, 75, fill="#E9BC55", width=3)
        c.create_oval(153, 72, 161, 80, fill="#F2C45E", outline="#B98331")
        # Hidden wing/thumb and happy badge appear only after a completed stage.
        self.coach_thumb_group = c.create_polygon(
            128, 119, 142, 113, 148, 101, 155, 103, 154, 115,
            164, 115, 163, 139, 143, 145, 128, 136,
            fill="#1687A5", outline="#B5FFF3", width=2, state="hidden")
        self.coach_thumb_detail = c.create_line(
            139, 126, 153, 126, fill="#A9E0FA", width=2, state="hidden")
        # Identity card
        intro = tk.Frame(mascot_area, bg=PANEL_LIGHT)
        intro.pack(fill="x", pady=(0, 4))
        tk.Label(intro, text="ROOK", font=("Segoe UI", 14, "bold"),
                 bg=PANEL_LIGHT, fg=TEXT).pack(anchor="center")
        tk.Label(intro, text="CHESS ACADEMY", font=("Segoe UI", 8, "bold"),
                 bg=PANEL_LIGHT, fg=ACCENT).pack(anchor="center", pady=(1, 0))

        # One single dialogue bar, matching GPT's clean mint-and-white UI.
        dialogue_shell = tk.Frame(
            self.coach_panel, bg=ACCENT, highlightbackground=BORDER,
            highlightthickness=2, padx=2, pady=2
        )
        dialogue_shell.pack(fill="x", padx=13, pady=(0, 10))
        dialogue_inner = tk.Frame(dialogue_shell, bg=PANEL, padx=13, pady=11)
        dialogue_inner.pack(fill="both", expand=True)
        dialogue_top = tk.Frame(dialogue_inner, bg=PANEL)
        dialogue_top.pack(fill="x")
        tk.Label(dialogue_top, text="ROOK  ·  YOUR CHESS COACH",
                 font=("Segoe UI", 8, "bold"), bg=PANEL, fg=ACCENT).pack(side="left")
        self.coach_dialogue_status = tk.Label(
            dialogue_top, text="READY", font=("Segoe UI", 8, "bold"),
            bg=PANEL, fg=ACCENT)
        self.coach_dialogue_status.pack(side="right")
        self.coach_dialogue_text = tk.Label(
            dialogue_inner, text="Hey! Ready to learn some chess?",
            font=("Segoe UI", 14, "bold"), bg=PANEL, fg=TEXT,
            justify="left", anchor="nw", wraplength=300,
        )
        self.coach_dialogue_text.pack(fill="x", pady=(10, 2))
        # Keep every line inside the dialogue card as the panel is resized.
        self.coach_dialogue_text.bind(
            "<Configure>",
            lambda event: self.coach_dialogue_text.config(
                wraplength=max(150, event.width - 8)
            ),
        )
        # Retain this hidden compatibility button; the dialogue is a single bar.
        self.coach_next_button = RoundedButton(
            dialogue_inner, text="", command=self.finish_coach_typing,
            font=("Segoe UI", 8), bg=PANEL, fg=TEXT,
            relief="flat", bd=0,
        )
        self.coach_next_button.pack_forget()

        self.coach_stage_label = tk.Label(
            self.coach_panel, text="STAGE 1 OF 20", font=("Segoe UI", 8, "bold"),
            bg=PANEL_LIGHT, fg=TEXT, padx=11, pady=8, anchor="w")
        self.coach_stage_label.pack(fill="x", padx=13, pady=(0, 8))
        self.coach_heading = tk.Label(
            self.coach_panel, text="WELCOME TO CHESS ACADEMY",
            font=("Segoe UI", 10, "bold"), bg=PANEL, fg=TEXT,
            anchor="w", justify="left", wraplength=290)
        self.coach_heading.pack(fill="x", padx=14, pady=(0, 8))

        # The Academy uses one dialogue bar only; no duplicate chat transcript.
        self.coach_progress = tk.Label(
            self.coach_panel, text="COURSE PROGRESS     0 / 20",
            font=("Segoe UI", 7, "bold"), bg=PANEL, fg=MUTED, anchor="w")
        self.coach_progress.pack(fill="x", padx=14, pady=(0, 5))
        self.coach_progress_canvas = tk.Canvas(
            self.coach_panel, height=8, bg=PANEL, highlightthickness=0)
        self.coach_progress_canvas.pack(fill="x", padx=14, pady=(0, 13))
        self.coach_panel.pack_forget()

        self.output = tk.Text(
            output_frame, bg=PANEL_LIGHT, fg=TEXT,
            insertbackground=TEXT, font=("Consolas", 9),
            relief="flat", bd=0, padx=12, pady=12,
            wrap="word", state="normal", height=10,
        )
        self.output.pack(fill="both", expand=True, side="left")

        scrollbar = tk.Scrollbar(
            output_frame, command=self.output.yview,
            bg=PANEL_LIGHT, troughcolor=PANEL_DARK,
            activebackground=ACCENT, relief="flat", bd=0,
        )
        scrollbar.pack(side="right", fill="y")
        self.output.config(yscrollcommand=scrollbar.set)

        # Animate the owl as one complete drawing, avoiding detached layers.
        self.draw_coach_character()
        self.coach_mascot.addtag_all("rook_all")

        self.write_output(
            "Choose a mode and make your move.\n\n"
            "ASSISTANT  ·  Analyze positions and explore candidate moves.\n"
            "BOT  ·  Play a rated game against Stockfish.\n"
            "GPT  ·  Face a mostly fair opponent with occasional cheeky rule-bending."
        )

    def make_control_button(self, parent, text, command):
        return RoundedButton(
            parent, text=text, command=command,
            font=("Segoe UI", 8, "bold"), bg=PANEL_LIGHT, fg=TEXT,
            activebackground=PANEL_DARK, activeforeground=TEXT,
            relief="flat", bd=0, highlightthickness=0, cursor="hand2", pady=10,
        )

    # ============================================================
    # MODE + DIFFICULTY
    # ============================================================


    def choose_promotion_piece(self, color):
        """Show the four legal promotion choices instead of silently queening."""
        win = tk.Toplevel(self.root)
        win.title("Promote pawn")
        win.configure(bg=BG)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()
        tk.Label(win, text="CHOOSE YOUR PIECE", font=("Segoe UI", 12, "bold"),
                 bg=BG, fg=TEXT).pack(padx=18, pady=(16, 10))
        result = {"piece": None}
        choices = [
            (chess.QUEEN, "♕", "QUEEN"),
            (chess.ROOK, "♖", "ROOK"),
            (chess.BISHOP, "♗", "BISHOP"),
            (chess.KNIGHT, "♘", "KNIGHT"),
        ]
        row = tk.Frame(win, bg=BG)
        row.pack(padx=12, pady=(0, 16))
        for piece_type, symbol, label in choices:
            RoundedButton(
                row, text=f"{symbol}\\n{label}",
                command=lambda p=piece_type: (result.update(piece=p), win.destroy()),
                font=("Segoe UI Symbol", 13, "bold"), bg=PANEL_LIGHT, fg=TEXT,
                activebackground=ACCENT_HOVER, padx=12, pady=10, radius=12,
            ).pack(side="left", padx=4)
        win.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - win.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - win.winfo_height()) // 2
        win.geometry(f"+{x}+{y}")
        self.root.wait_window(win)
        if result["piece"] is not None:
            self.play_sound("promotion")
        return result["piece"]

    def on_timer_choice_changed(self, _value=None):
        if getattr(self, "clock_started", False):
            self.write_output("The clock setting applies to the next game.")
        else:
            self.reset_clocks()

    def reset_clocks(self):
        seconds = 600 if self.timer_choice.get() == "10 minutes" else 300
        self.clock_remaining = {chess.WHITE: float(seconds), chess.BLACK: float(seconds)}
        self.clock_started = False
        self.clock_last_tick = None
        self.update_clock_label()

    def update_clock_label(self):
        if not hasattr(self, "clock_label") or not self.clock_label.winfo_exists():
            return
        def fmt(value):
            value = max(0, int(value))
            return f"{value // 60}:{value % 60:02d}"
        self.clock_label.config(text=f"♔ {fmt(self.clock_remaining[chess.WHITE])}   ♚ {fmt(self.clock_remaining[chess.BLACK])}")

    def start_or_switch_clock(self):
        if self.mode not in ("bot", "gpt", "black_queen", "online"):
            return
        if not self.clock_started:
            self.clock_started = True
            self.clock_last_tick = time.monotonic()
            if self.clock_job is None:
                self.clock_job = self.root.after(200, self.clock_tick)
        else:
            self.clock_last_tick = time.monotonic()

    def clock_tick(self):
        self.clock_job = None
        if self.closing:
            return
        if self.clock_started and self.mode in ("bot", "gpt", "black_queen", "online") and not self.board.is_game_over():
            now = time.monotonic()
            if self.clock_last_tick is not None:
                elapsed = max(0.0, now - self.clock_last_tick)
                active = self.board.turn
                self.clock_remaining[active] = max(0.0, self.clock_remaining[active] - elapsed)
                if self.clock_remaining[active] <= 0:
                    self.clock_started = False
                    self.force_draw_reason = None
                    self.custom_winner = not active
                    self.draw_board()
                    self.root.after(150, self.show_game_over_screen)
                    return
            self.clock_last_tick = now
            self.update_clock_label()
        self.clock_job = self.root.after(200, self.clock_tick)

    def search_for_online_game(self):
        if websocket is None:
            messagebox.showerror("Online dependency missing",
                "Install the online dependency first: pip install websocket-client")
            return
        if self.online_searching or self.online_connected:
            return
        url = self.online_server_url.get().strip()
        if not url.startswith(("ws://", "wss://")):
            messagebox.showwarning("Invalid server", "Use a ws:// or wss:// server address.")
            return
        self.online_searching = True
        self.primary_game_button.config(text="SEARCHING...", state="disabled")
        self.insights_tag.config(text="SEARCHING", fg=ORANGE)
        threading.Thread(target=self._online_connect_worker, args=(url,), daemon=True).start()

    def _online_connect_worker(self, url):
        try:
            ws = websocket.create_connection(url, timeout=20)
            ws.send(json.dumps({"type": "find", "name": self.profile.get("name", "Player")}))
            self.online_ws = ws
            self.root.after(0, self.write_output, "Searching for another player...")
            while not self.closing:
                raw = ws.recv()
                if not raw:
                    continue
                message = json.loads(raw)
                self.root.after(0, self._handle_online_message, message)
        except Exception as exc:
            self.root.after(0, self._online_failed, str(exc))

    def _online_failed(self, error):
        self.online_searching = False
        self.online_connected = False
        if self.mode == "online":
            self.primary_game_button.config(text="SEARCH FOR GAME", state="normal")
            self.insights_tag.config(text="OFFLINE", fg="#B65B2B")
            self.write_output("Could not connect to the online server.\\n\\n" + error[:400])

    def _handle_online_message(self, message):
        kind = message.get("type")
        if kind == "waiting":
            self.write_output("SEARCHING FOR OPPONENT...\\n\\nKeep this window open while matchmaking runs.")
        elif kind == "match":
            self.online_searching = False
            self.online_connected = True
            self.online_match_id = message.get("match_id")
            self.player_color = chess.WHITE if message.get("color") == "white" else chess.BLACK
            self.opponent_profile = {"name": message.get("opponent", "Online player"), "avatar": "◎", "elo": "ONLINE"}
            self.board.reset()
            self.board_flipped = self.player_color == chess.BLACK
            self.reset_clocks()
            self.start_or_switch_clock()
            self.insights_tag.config(text="CONNECTED", fg=ACCENT)
            self.primary_game_button.config(text="RESIGN", command=self.resign_online, state="normal")
            self.refresh_match_profiles()
            self.draw_board()
            self.write_output(f"CONNECTED TO {self.opponent_profile['name']}\\n\\nYou play {'White' if self.player_color else 'Black'}. Good luck!")
        elif kind == "move":
            try:
                move = chess.Move.from_uci(message["uci"])
                if move in self.board.legal_moves:
                    captured = self.board.is_capture(move)
                    self.board.push(move)
                    self.play_sound("capture" if captured else "move")
                    if self.board.is_check():
                        self.play_sound("check")
                    self.last_move = move
                    self.start_or_switch_clock()
                    self.draw_board()
                    if self.check_for_game_over():
                        return
            except Exception:
                self.write_output("Received an invalid move from the online server.")
        elif kind == "opponent_left":
            self.online_connected = False
            self.write_output("Your opponent disconnected. The online game has ended.")
            self.primary_game_button.config(text="SEARCH FOR GAME", command=self.search_for_online_game, state="normal")
        elif kind == "error":
            self._online_failed(message.get("message", "Unknown server error"))

    def send_online_move(self, move):
        ws = self.online_ws
        if not self.online_connected or ws is None:
            return
        try:
            ws.send(json.dumps({"type": "move", "uci": move.uci(), "match_id": self.online_match_id}))
        except Exception as exc:
            self._online_failed(str(exc))

    def resign_online(self):
        if self.online_ws is not None:
            try:
                self.online_ws.send(json.dumps({"type": "resign", "match_id": self.online_match_id}))
            except Exception:
                pass
        self.online_connected = False
        self.write_output("You resigned the online game.")
        self.primary_game_button.config(text="SEARCH FOR GAME", command=self.search_for_online_game, state="normal")

    def on_difficulty_changed(self, value):
        descriptions = {
            "BEGINNER": "Beginner · approximately 800–1000 Elo. Random simple moves and frequent mistakes.",
            "EASY": "Easy · approximately 1000–1200 Elo. Finds basic captures but misses tactics.",
            "MEDIUM": "Intermediate · approximately 1300–1600 Elo. Understands development and basic tactics.",
            "HARD": "Advanced · approximately 1700–2100 Elo. Calculates tactics and defends accurately.",
            "EXPERT": "Expert · strongest available opponent search with longer calculation time.",
        }
        if self.mode in ("bot", "gpt", "black_queen") and self.difficulty_locked:
            self.difficulty.set(self.active_game_difficulty)
            self.difficulty_hint.config(text="Difficulty is locked during a game. Start a New Game to change it.")
            return
        self.difficulty_hint.config(text=descriptions.get(value, ""))
        if self.mode in ("bot", "gpt", "black_queen"):
            self.write_output(
                f"DIFFICULTY SET  ·  {value}\n\n{descriptions.get(value, '')}\n\n"
                "This level will stay fixed until you start a new game."
            )

    def reset_mode_board(self):
        """Start a genuinely new board and clear temporary result state."""
        if self.game_over_window is not None:
            self.close_game_over_screen(self.game_over_window)
        self.board.reset()
        self.reset_clocks()
        self.selected = None
        self.last_move = None
        self.last_move_rating = None
        self.clear_suggestions()
        self.custom_winner = None
        self.force_draw_reason = None
        self.game_over_screen_shown = False
        self.bot_thinking = False
        self.rating_updated = False
        self.difficulty_locked = False
        self.active_game_difficulty = self.difficulty.get()
        self._gpt_turn_count = 0
        self._gpt_last_cheat_turn = -999
        self._gpt_last_cheated = False
        self.engine_game_token = getattr(self, "engine_game_token", 0) + 1
        if self.mode == "black_queen":
            self.reset_black_queen_outfit()
        self.draw_board()

    def save_match_session(self, mode):
        """Keep the live board and opponent identity while another mode is open."""
        if mode not in ("bot", "gpt", "black_queen") or self.game_over_screen_shown:
            return
        profile = dict(self.opponent_profile) if self.opponent_profile else None
        self.match_sessions[mode] = {
            "board": self.board.copy(stack=True),
            "opponent_profile": profile,
            "last_move": self.last_move,
            "last_move_rating": self.last_move_rating,
            "custom_winner": self.custom_winner,
            "force_draw_reason": self.force_draw_reason,
            "rating_updated": self.rating_updated,
            "difficulty_locked": self.difficulty_locked,
            "active_game_difficulty": self.active_game_difficulty,
            "gpt_turn_count": self._gpt_turn_count,
            "gpt_last_cheat_turn": self._gpt_last_cheat_turn,
            "gpt_last_cheated": self._gpt_last_cheated,
            "player_color": self.player_color,
            "board_flipped": self.board_flipped,
            "engine_game_token": self.engine_game_token,
        }

    def restore_match_session(self, mode):
        session = self.match_sessions.get(mode)
        if not session:
            return False
        self.board = session["board"].copy(stack=True)
        self.opponent_profile = dict(session["opponent_profile"] or {})
        self.last_move = session.get("last_move")
        self.last_move_rating = session.get("last_move_rating")
        self.custom_winner = session.get("custom_winner")
        self.force_draw_reason = session.get("force_draw_reason")
        self.rating_updated = session.get("rating_updated", False)
        self.difficulty_locked = session.get("difficulty_locked", False)
        self.active_game_difficulty = session.get("active_game_difficulty", self.difficulty.get())
        self.difficulty.set(self.active_game_difficulty)
        self._gpt_turn_count = session.get("gpt_turn_count", 0)
        self._gpt_last_cheat_turn = session.get("gpt_last_cheat_turn", -999)
        self._gpt_last_cheated = session.get("gpt_last_cheated", False)
        self.player_color = session.get("player_color", chess.WHITE)
        self.board_flipped = session.get("board_flipped", False)
        self.engine_game_token = session.get("engine_game_token", self.engine_game_token)
        self.selected = None
        self.busy = False
        self.bot_thinking = False
        self.game_over_screen_shown = False
        self.clear_suggestions()
        return True

    def _refresh_mode_buttons(self, mode):
        buttons = {
            "assistant": self.assistant_button,
            "bot": self.bot_button,
            "gpt": self.gpt_button,
            "black_queen": self.black_queen_button,
            "coach": self.coach_button,
            "online": self.online_button,
        }
        for name, button in buttons.items():
            active = name == mode
            button.config(
                bg=ACCENT if active else PANEL_LIGHT,
                fg="#FFFFFF" if active else TEXT,
                activebackground=ACCENT_HOVER if active else PANEL_DARK,
                activeforeground="#FFFFFF" if active else ACCENT,
                bordercolor=ACCENT if active else BORDER,
            )

    def set_mode(self, mode):
        if self.busy:
            return
        if mode == self.mode and self._mode_initialized:
            return

        previous_mode = self.mode
        if previous_mode in ("bot", "gpt", "black_queen"):
            self.save_match_session(previous_mode)
        if previous_mode == "online" and self.online_ws is not None:
            try:
                self.online_ws.close()
            except Exception:
                pass
            self.online_ws = None
            self.online_connected = False
            self.online_searching = False
        self.gpt_character_bar.pack_forget()
        self.black_queen_bar.pack_forget()
        self.stop_talking_sound()
        if getattr(self, "_queen_talk_after", None):
            try:
                self.root.after_cancel(self._queen_talk_after)
            except Exception:
                pass
            self._queen_talk_after = None

        if not self.board_outer.winfo_manager():
            self.board_outer.pack(side="left", fill="both", expand=True)
        if not self.right_panel.winfo_manager():
            self.right_panel.pack(side="right", fill="y", padx=(12, 0))

        self.mode = mode
        self.play_sound("switch")
        resumed = False
        if mode in ("bot", "gpt", "black_queen"):
            resumed = self.restore_match_session(mode)
            if not resumed:
                self.reset_mode_board()
                self.create_opponent_profile(mode)
        elif mode == "online":
            self.reset_mode_board()
            self.opponent_profile = {"name": "Searching for player", "avatar": "◎", "elo": "ONLINE"}
            self.player_color = chess.WHITE
        else:
            self.reset_mode_board()
            self.create_opponent_profile(mode)

        self._refresh_mode_buttons(mode)

        self.primary_game_button.config(state="normal")
        if mode == "online":
            self.primary_game_button.configure(
                text="SEARCH FOR GAME", command=self.search_for_online_game,
                bg=ACCENT, fg="#FFFFFF",
                activebackground=ACCENT_HOVER, activeforeground="#FFFFFF",
            )
            self.undo_button.pack_forget()
        elif mode in ("bot", "gpt", "black_queen"):
            self.primary_game_button.configure(
                text="REMISE", command=self.offer_draw,
                bg=ACCENT, fg="#FFFFFF",
                activebackground=ACCENT_HOVER, activeforeground="#FFFFFF",
            )
            self.undo_button.pack_forget()
        else:
            self.primary_game_button.configure(
                text="NEW GAME", command=self.new_game,
                bg=PANEL_LIGHT, fg=TEXT,
                activebackground=PANEL_DARK, activeforeground=TEXT,
            )
            if not self.undo_button.winfo_manager():
                self.undo_button.pack(side="left", fill="x", expand=True, padx=(5, 0))

        if mode == "assistant":
            self.difficulty_menu.config(state="disabled")
            self.coach_topic_menu.config(state="disabled")
            self.analyze_button.pack(fill="x", padx=15, pady=(0, 9), before=self.controls_frame)
            self.analyze_button.config(state="normal", text="ANALYZE POSITION  →")
            self.header_mode.config(text="ASSISTANT MODE", fg=ACCENT)
            self.insights_title.config(text="ANALYSIS")
            self.insights_tag.config(text="STOCKFISH", fg=ACCENT)
            self.difficulty_hint.config(text="Select a bot mode to enable.")
            self.write_output(
                "♟  ASSISTANT MODE\n\n"
                "Your personal chess analysis desk. Play both sides, explore ideas and test variations.\n\n"
                "• Explore positions and compare ideas with Stockfish.\n"
                "• Analyse Position reveals Stockfish's top 3 candidate moves.\n"
                "• Use right-click on a piece to inspect its legal destinations.\n\n"
                "There is no opponent here — experiment freely."
                + ("\n\nLOCAL ANALYSIS ACTIVE  ·  Stockfish not installed." if self.engine is None else "")
            )

        elif mode == "bot":
            self.difficulty_menu.config(state="disabled" if self.difficulty_locked else "normal")
            self.coach_topic_menu.config(state="disabled")
            self.analyze_button.pack_forget()
            self.header_mode.config(text="PLAY VS BOT", fg=ACCENT)
            self.insights_title.config(text="ANALYSIS")
            self.insights_tag.config(text="STOCKFISH", fg=ACCENT)
            self.on_difficulty_changed(self.difficulty.get())
            if resumed:
                self.write_output(
                    f"MATCH RESUMED  ·  {self.opponent_profile['name']}\n\n"
                    f"Same opponent, same position, same difficulty ({self.active_game_difficulty}).\n"
                    "Your match was kept while you visited another mode."
                )
            else:
                self.write_output(
                    "♟  PLAY VS BOT\n\n"
                    f"You are White. {self.opponent_profile['name']} is Black. Make your move and the engine will reply automatically.\n\n"
                    f"OPPONENT LEVEL  ·  {self.difficulty.get()}\n"
                    "Your profile ELO changes only after a completed game against the bot.\n\n"
                    "Tip: develop your pieces, control the centre and keep your king safe."
                )

        elif mode == "gpt":
            self.output_frame.pack_forget()
            self.gpt_character_bar.pack(fill="x", padx=15, pady=(0, 8))
            self.difficulty_menu.config(state="disabled" if self.difficulty_locked else "normal")
            self.coach_topic_menu.config(state="disabled")
            self.analyze_button.pack_forget()
            self.header_mode.config(text="PLAY VS GPT", fg=ACCENT)
            self.insights_title.config(text="GPT MOVE LOG")
            self.insights_tag.config(text="GPT  ·  999 ELO", fg=ACCENT)
            if resumed:
                self.gpt_say("You came back. I kept our game. And I kept my tricks.")
                self.write_output(
                    "GPT MATCH RESUMED\n\n"
                    f"Same GPT opponent, same board, same difficulty ({self.active_game_difficulty}).\n"
                    "GPT mostly plays normally, with occasional small rule-bends. Your king cannot be captured."
                )
            else:
                self.write_output(
                    "GPT CHESS  ·  ELO 999\n\n"
                    "You are facing GPT. It studies the position and mostly plays normal chess, with a few sneaky exceptions.\n\n"
                    "HOW THIS MATCH WORKS\n"
                    "• Sometimes GPT places a piece one square off.\n"
                    "• It may castle more than once, even borrowing one of your rooks.\n"
                    "• GPT can never capture your king. It has to checkmate you.\n\n"
                    f"THREAT SETTING  ·  {self.difficulty.get()}\n"
                    "GPT matches do not change your saved player rating."
                )

        elif mode == "black_queen":
            self.output_frame.pack_forget()
            self.gpt_character_bar.pack_forget()
            self.black_queen_bar.pack(fill="both", expand=True, padx=15, pady=(0, 15))
            self.difficulty_menu.config(state="disabled" if self.difficulty_locked else "normal")
            self.coach_topic_menu.config(state="disabled")
            self.analyze_button.pack_forget()
            self.header_mode.config(text="BLACK QUEEN MODE", fg="#8B4F72")
            self.insights_title.config(text="QUEEN NYX  ·  MOVE LOG")
            self.insights_tag.config(text="2400 ELO", fg="#A46A40")
            self.difficulty_hint.config(text="Face Queen Nyx. Harder settings calculate more replies ahead.")
            if resumed:
                self.black_queen_say("Back again? I kept our position exactly where we left it.")
            else:
                self.play_sound("queen")
                self.black_queen_say("Welcome to my board. I am Queen Nyx. Play carefully; I do not surrender the throne.")
            self.write_output(
                "THE BLACK QUEEN  ·  QUEEN NYX\n\n"
                "An anime-inspired queen drawn directly in the game: flowing black hair, a dark crown,\n"
                "a pale half-lidded anime face and a fully clothed velvet outfit. Her hair sways,\n"
                "her eyes blink and the bodice has a smooth vertical spring animation.\n"
                "She searches ahead, protects her king and looks for tactical chances.\n\n"
                f"THREAT SETTING  ·  {self.difficulty.get()}\n"
                "Choose 5 or 10 minutes for the match clock."
            )

        elif mode == "online":
            self.difficulty_menu.config(state="disabled")
            self.coach_topic_menu.config(state="disabled")
            self.analyze_button.pack_forget()
            self.header_mode.config(text="ONLINE MATCH", fg=ACCENT)
            self.insights_title.config(text="ONLINE MATCH")
            self.insights_tag.config(text="WAITING", fg=ACCENT)
            self.difficulty_hint.config(text="Choose 5 or 10 minutes, then search for an opponent.")
            self.write_output(
                "ONLINE CHESS\\n\\n"
                "Press SEARCH FOR GAME to be paired with another player.\\n"
                "Both players must connect to the same online relay server.\\n\\n"
                "The server address is shown in the left panel."
            )
        else:  # COACH
            self.difficulty_menu.config(state="disabled")
            self.coach_topic_menu.config(state="disabled")
            self.analyze_button.pack_forget()
            self.header_mode.config(text="CHESS COACH", fg=ACCENT)
            self.insights_title.config(text="COACH LESSON")
            self.insights_tag.config(text="CHESS SCHOOL", fg=ACCENT)
            self.difficulty_hint.config(text="Complete each board challenge to unlock the next stage.")
            self.show_coach_lesson()

        if mode == "coach":
            self.output_frame.pack_forget()
            self.gpt_character_bar.pack_forget()
            self.black_queen_bar.pack_forget()
            self.coach_panel.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        elif mode == "gpt":
            self.coach_panel.pack_forget()
            self.output_frame.pack_forget()
            self.black_queen_bar.pack_forget()
            self.gpt_character_bar.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        elif mode == "black_queen":
            self.coach_panel.pack_forget()
            self.output_frame.pack_forget()
            self.gpt_character_bar.pack_forget()
            self.black_queen_bar.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        else:
            self.coach_panel.pack_forget()
            self.gpt_character_bar.pack_forget()
            self.black_queen_bar.pack_forget()
            self.output_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        self.refresh_match_profiles()
        self.draw_board()
        self._mode_initialized = True

        if mode in ("bot", "gpt", "black_queen") and self.board.turn != self.player_color:
            if not self.check_for_game_over():
                self.start_opponent_move()

    # ============================================================
    # BOARD COLORS + PIECES
    # ============================================================

    @staticmethod
    def shade_color(color, amount):
        r = int(color[1:3], 16)
        g = int(color[3:5], 16)
        b = int(color[5:7], 16)
        if amount > 0:
            r += (255 - r) * amount
            g += (255 - g) * amount
            b += (255 - b) * amount
        else:
            r *= (1 + amount)
            g *= (1 + amount)
            b *= (1 + amount)
        r = max(0, min(255, int(r)))
        g = max(0, min(255, int(g)))
        b = max(0, min(255, int(b)))
        return f"#{r:02x}{g:02x}{b:02x}"

    def draw_piece(self, x, y, piece):
        symbol = PIECES[piece.piece_type]
        mated_king = (
            piece.piece_type == chess.KING
            and self.board.is_checkmate()
            and piece.color == self.board.turn
        )
        checked_king = (
            piece.piece_type == chess.KING
            and self.board.is_check()
            and not self.board.is_checkmate()
            and piece.color == self.board.turn
        )

        if mated_king:
            fill, shadow = "#FF3030", "#650B0B"
        elif piece.color == chess.WHITE:
            fill, shadow = "#FFFFFF", "#333333"
        else:
            fill, shadow = "#171717", "#FFFFFF"

        font = ("Segoe UI Symbol", 51)
        shadow_id = self.canvas.create_text(
            x + 1.5, y + 2, text=symbol, font=font, fill=shadow
        )
        piece_id = self.canvas.create_text(
            x, y, text=symbol, font=font, fill=fill
        )
        if checked_king:
            self.check_king_items.extend([
                (shadow_id, x + 1.5, y + 2),
                (piece_id, x, y),
            ])

    def draw_move_rating_badge(self):
        """Draw a compact, polished chess.com-style grade icon on the moved piece."""
        rating = getattr(self, "last_move_rating", None)
        move = self.last_move
        if not rating or not move:
            return
        grade = rating[0]
        styles = {
            "EXCELLENT": ("#35D6A0", "#123D32", "star"),
            "GREAT": ("#69C98A", "#183D2A", "check"),
            "GOOD": ("#72AEE8", "#18334D", "dot"),
            "BAD": ("#E9A34B", "#4A3018", "bang"),
            "BLUNDER": ("#EF6474", "#4B1E2A", "cross"),
        }
        if grade not in styles:
            return
        color, inner, icon = styles[grade]
        col, row = self.square_to_screen(move.to_square)
        x = self.board_x + (col + 1) * self.square_size - 13
        y = self.board_y + row * self.square_size + 13
        r = 11
        self.canvas.create_oval(x-r+1, y-r+2, x+r+1, y+r+2,
                                fill="#07101C", outline="", tags="move_rating_badge")
        self.canvas.create_oval(x-r, y-r, x+r, y+r,
                                fill=inner, outline=color, width=1.8,
                                tags="move_rating_badge")
        if icon == "diamond":
            self.canvas.create_polygon(x, y-6, x+5, y, x, y+6, x-5, y,
                                       fill=color, outline="#E9FFFF", width=0.7,
                                       tags="move_rating_badge")
            self.canvas.create_line(x-2, y, x+2, y, fill="#FFFFFF", width=1,
                                    tags="move_rating_badge")
        elif icon == "star":
            pts=[]
            import math
            for i in range(10):
                a=-math.pi/2+i*math.pi/5
                rad=6 if i%2==0 else 2.8
                pts.extend((x+math.cos(a)*rad, y+math.sin(a)*rad))
            self.canvas.create_polygon(*pts, fill=color, outline="#EFFFF7", width=0.6,
                                       tags="move_rating_badge")
        elif icon == "check":
            self.canvas.create_line(x-5, y, x-1, y+4, x+6, y-5,
                                   fill=color, width=2.6, capstyle=tk.ROUND,
                                   joinstyle=tk.ROUND, tags="move_rating_badge")
        elif icon == "dot":
            self.canvas.create_oval(x-3.5, y-3.5, x+3.5, y+3.5,
                                    fill=color, outline="", tags="move_rating_badge")
        elif icon == "bang":
            self.canvas.create_line(x, y-5, x, y+1, fill=color, width=2.4,
                                    capstyle=tk.ROUND, tags="move_rating_badge")
            self.canvas.create_oval(x-1.2, y+3, x+1.2, y+5.2,
                                    fill=color, outline="", tags="move_rating_badge")
        elif icon == "question":
            self.canvas.create_text(x, y, text="?", fill=color,
                                    font=("Segoe UI", 14, "bold"),
                                    tags="move_rating_badge")
        elif icon == "cross":
            self.canvas.create_line(x-4, y-4, x+4, y+4, fill=color, width=2.5,
                                    capstyle=tk.ROUND, tags="move_rating_badge")
            self.canvas.create_line(x+4, y-4, x-4, y+4, fill=color, width=2.5,
                                    capstyle=tk.ROUND, tags="move_rating_badge")

    def square_to_screen(self, square):
        """Return display (column, row) for a chess square."""
        col = chess.square_file(square)
        row = 7 - chess.square_rank(square)
        if self.board_flipped:
            col, row = 7 - col, 7 - row
        return col, row

    def screen_to_square(self, col, row):
        if self.board_flipped:
            col, row = 7 - col, 7 - row
        return chess.square(col, 7 - row)

    def toggle_board_orientation(self):
        self.play_sound("switch")
        self.board_flipped = not self.board_flipped
        self.selected = None
        self._drag_origin = None
        self._drag_start_xy = None
        self._drag_moved = False
        self.clear_suggestions()
        self.draw_board()

    def draw_board(self):
        self.canvas.delete("all")
        self.check_king_items = []
        bx, by, s = self.board_x, self.board_y, self.square_size

        # Warm beige frame, matching the original board palette.
        self.canvas.create_rectangle(
            2, 2, 562, 562, fill="#E8DFC8", outline="#CBBE9F", width=1
        )
        self.canvas.create_rectangle(
            bx - 3, by - 3, bx + BOARD_SIZE + 3, by + BOARD_SIZE + 3,
            fill="#F3EBD8", outline="#D6C8A8", width=1,
        )

        for row in range(8):
            for col in range(8):
                x1, y1 = bx + col * s, by + row * s
                x2, y2 = x1 + s, y1 + s
                base = self.board_light if (row + col) % 2 == 0 else self.board_dark
                square = self.screen_to_square(col, row)
                self.canvas.create_rectangle(
                    x1, y1, x2, y2, fill=base,
                    outline=self.shade_color(base, -0.08), width=1,
                )
                # Subtle top/left sheen and bottom/right edge give each square depth.
                self.canvas.create_line(
                    x1 + 1, y1 + 1, x2 - 1, y1 + 1,
                    fill=self.shade_color(base, 0.075), width=1,
                )
                self.canvas.create_line(
                    x1 + 1, y1 + 1, x1 + 1, y2 - 1,
                    fill=self.shade_color(base, 0.045), width=1,
                )
                if self.last_move and square in (
                    self.last_move.from_square, self.last_move.to_square,
                ):
                    self.canvas.create_rectangle(
                        x1 + 1, y1 + 1, x2 - 1, y2 - 1,
                        fill=self.shade_color(base, -0.10),
                        outline=self.shade_color(base, -0.16), width=1,
                    )

        if self.selected is not None:
            col, row = self.square_to_screen(self.selected)
            x1, y1 = bx + col * s, by + row * s
            selected_base = self.board_light if (row + col) % 2 == 0 else self.board_dark
            self.canvas.create_rectangle(
                x1 + 2, y1 + 2, x1 + s - 2, y1 + s - 2,
                fill=self.shade_color(selected_base, 0.13),
                outline=self.shade_color(selected_base, 0.20), width=2,
            )

        self.draw_arrows()
        for square, piece in self.board.piece_map().items():
            if self._drag_moved and square == self._drag_origin:
                continue
            col, row = self.square_to_screen(square)
            self.draw_piece(
                bx + col * s + s // 2,
                by + row * s + s // 2,
                piece,
            )

        self.draw_move_rating_badge()
        self.draw_analysis_moves()
        self.draw_move_dots()
        self.draw_coordinates()
        self.update_status()
        self.sync_check_animation()

    def draw_coordinates(self):
        bx, by, s = self.board_x, self.board_y, self.square_size
        for row in range(8):
            rank = row + 1 if self.board_flipped else 8 - row
            col = 0
            square_color = self.board_light if (row + col) % 2 == 0 else self.board_dark
            color = "#43533A" if square_color == self.board_light else "#F3F0DA"
            self.canvas.create_text(
                bx + 5, by + row * s + 6,
                text=str(rank), fill=color,
                font=("Segoe UI", 8, "bold"), anchor="nw",
            )
        files = list(reversed(chess.FILE_NAMES)) if self.board_flipped else chess.FILE_NAMES
        for col, letter in enumerate(files):
            row = 7
            square_color = self.board_light if (row + col) % 2 == 0 else self.board_dark
            color = "#43533A" if square_color == self.board_light else "#F3F0DA"
            self.canvas.create_text(
                bx + (col + 1) * s - 5, by + BOARD_SIZE - 4,
                text=letter.upper(), fill=color,
                font=("Segoe UI", 8, "bold"), anchor="se",
            )

    def update_status(self):
        if self.custom_winner is not None:
            winner = "WHITE" if self.custom_winner == chess.WHITE else "BLACK"
            text, color = f"CHECKMATE  \u2022  {winner} WINS", "#B65B2B"
        elif self.board.is_checkmate():
            winner = "BLACK" if self.board.turn == chess.WHITE else "WHITE"
            text, color = f"CHECKMATE  \u2022  {winner} WINS", "#FF7777"
        elif self.board.is_stalemate():
            text, color = "DRAW  \u2022  STALEMATE", "#F2C879"
        elif self.board.is_insufficient_material():
            text, color = "DRAW  \u2022  INSUFFICIENT MATERIAL", "#F2C879"
        elif self.board.is_check():
            player = "WHITE" if self.board.turn else "BLACK"
            text, color = f"CHECK  \u2022  {player} TO MOVE", "#FF7777"
        elif self.mode in ("bot", "gpt", "black_queen", "online"):
            if self.mode == "online":
                text, color = ("YOUR TURN" if self.board.turn == self.player_color else "OPPONENT TO MOVE"), ACCENT
            elif self.bot_thinking:
                text, color = "OPPONENT THINKING...", ACCENT
            elif self.board.turn == self.player_color:
                text, color = "YOUR TURN  \u2022  WHITE", ACCENT
            else:
                text, color = "OPPONENT TO MOVE  \u2022  BLACK", MUTED
        else:
            text = "WHITE TO MOVE" if self.board.turn else "BLACK TO MOVE"
            color = ACCENT
        self.status.config(text=text, fg=color)

    # ============================================================
    # KING SHAKE ANIMATION
    # ============================================================

    def sync_check_animation(self):
        active = (
            self.board.is_check()
            and not self.board.is_checkmate()
            and bool(self.check_king_items)
        )
        if active and self.check_animation_job is None:
            self.check_animation_step = 0
            self.check_animation_job = self.root.after(
                140, self.animate_check_king
            )
        elif not active and self.check_animation_job is not None:
            try:
                self.root.after_cancel(self.check_animation_job)
            except tk.TclError:
                pass
            self.check_animation_job = None

    def animate_check_king(self):
        self.check_animation_job = None
        if (
            self.closing
            or not self.board.is_check()
            or self.board.is_checkmate()
            or not self.check_king_items
        ):
            return

        offsets = [(0, 0), (-3, 0), (3, 0), (-2, 1), (2, -1), (0, 0)]
        dx, dy = offsets[self.check_animation_step % len(offsets)]
        for item_id, base_x, base_y in self.check_king_items:
            try:
                self.canvas.coords(item_id, base_x + dx, base_y + dy)
            except tk.TclError:
                pass
        self.check_animation_step += 1
        self.check_animation_job = self.root.after(
            140, self.animate_check_king
        )

    # ============================================================
    # WIN / LOSE / DRAW SCREEN
    # ============================================================

    def get_outcome(self):
        if self.custom_winner is not None or self.force_draw_reason is not None:
            return None
        return self.board.outcome(claim_draw=True)

    def check_for_game_over(self):
        # Coach positions are teaching puzzles, not complete competitive games.
        # python-chess may classify their reduced-material positions as draws;
        # those outcomes must never interrupt a lesson.
        if self.mode == "coach":
            return False
        if (
            self.custom_winner is not None
            or self.force_draw_reason is not None
            or self.get_outcome() is not None
        ):
            self.root.after(250, self.show_game_over_screen)
            return True
        return False

    def show_game_over_screen(self):
        if self.closing or self.game_over_screen_shown:
            return
        outcome = self.get_outcome()
        if (
            self.custom_winner is None
            and self.force_draw_reason is None
            and outcome is None
        ):
            return

        stats = self.achievements_data.setdefault("stats", {})
        stats["games"] = int(stats.get("games", 0)) + 1
        if self.mode == "bot":
            stats["bot_games"] = int(stats.get("bot_games", 0)) + 1
        elif self.mode == "gpt":
            stats["gpt_games"] = int(stats.get("gpt_games", 0)) + 1
        elif self.mode == "black_queen":
            stats["black_queen_games"] = int(stats.get("black_queen_games", 0)) + 1
        if outcome is not None and outcome.winner == self.player_color:
            stats["wins"] = int(stats.get("wins", 0)) + 1
        elif (outcome is not None and outcome.winner is None) or self.force_draw_reason is not None:
            stats["draws"] = int(stats.get("draws", 0)) + 1
        if len(self.board.move_stack) >= 30:
            stats["long_games"] = int(stats.get("long_games", 0)) + 1
        self.evaluate_progress_achievements()
        self.save_achievements()

        if self.mode == "bot":
            if self.force_draw_reason is not None or (outcome is not None and outcome.winner is None):
                self.update_player_elo(0.5)
            elif outcome is not None and outcome.winner == self.player_color:
                self.update_player_elo(1.0)
            elif outcome is not None:
                self.update_player_elo(0.0)

        if outcome is not None and outcome.winner == self.player_color:
            if self.mode == "bot":
                self.unlock_achievement("bot_win")
            elif self.mode == "gpt":
                self.unlock_achievement("gpt_win")
        if self.custom_winner is not None:
            winner_color = self.custom_winner
            winner_name = "WHITE" if winner_color == chess.WHITE else "BLACK"
            reason = "TIME OUT"
        elif self.force_draw_reason is not None:
            winner_color = None
            winner_name = None
            reason = self.force_draw_reason
        else:
            winner_color = outcome.winner
            winner_name = (
                "WHITE" if winner_color == chess.WHITE
                else "BLACK" if winner_color == chess.BLACK
                else None
            )
            reason = outcome.termination.name.replace("_", " ").upper()

        self.game_over_screen_shown = True
        if winner_color is None:
            self.play_sound("stage")
        elif winner_color == self.player_color:
            self.play_sound("win")
        else:
            self.play_sound("lose")
        if self.mode in ("bot", "gpt", "black_queen"):
            self.match_sessions.pop(self.mode, None)
        window = tk.Toplevel(self.root)
        self.game_over_window = window
        window.title("Game Over")
        window.geometry("410x290")
        window.configure(bg=BG)
        window.resizable(False, False)
        window.transient(self.root)
        window.protocol(
            "WM_DELETE_WINDOW",
            lambda: self.close_game_over_screen(window),
        )

        self.root.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - 410) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 290) // 2
        window.geometry(f"410x290+{x}+{y}")

        if winner_color is None:
            headline, subtitle, color = "DRAW", reason, "#F2C879"
        elif self.mode in ("bot", "gpt", "black_queen"):
            if winner_color == self.player_color:
                headline = "YOU WIN!"
                color = ACCENT
            else:
                headline = "YOU LOSE"
                color = "#FF6666"
            subtitle = "CHECKMATE" if self.board.is_checkmate() else reason
        else:
            headline = f"{winner_name} WINS!"
            subtitle = "CHECKMATE" if self.board.is_checkmate() else reason
            color = ACCENT

        tk.Frame(window, bg=color, height=5).pack(fill="x")
        tk.Label(
            window, text="\u2654", font=("Segoe UI Symbol", 44),
            bg=BG, fg=color,
        ).pack(pady=(16, 0))
        tk.Label(
            window, text=headline, font=("Segoe UI", 25, "bold"),
            bg=BG, fg=color,
        ).pack(pady=(0, 3))
        tk.Label(
            window, text=subtitle, font=("Segoe UI", 9, "bold"),
            bg=BG, fg=MUTED,
        ).pack(pady=(0, 20))
        RoundedButton(
            window, text="PLAY AGAIN",
            command=lambda: self.restart_from_game_over(window),
            font=("Segoe UI", 9, "bold"), bg=ACCENT, fg="#FFFFFF",
            activebackground=ACCENT_HOVER, activeforeground="#FFFFFF",
            relief="flat", bd=0, cursor="hand2", pady=11,
        ).pack(fill="x", padx=75)
        window.grab_set()

    def close_game_over_screen(self, window):
        try:
            window.grab_release()
        except tk.TclError:
            pass
        try:
            window.destroy()
        except tk.TclError:
            pass
        if self.game_over_window is window:
            self.game_over_window = None

    def restart_from_game_over(self, window):
        self.close_game_over_screen(window)
        self.new_game()

    # ============================================================
    # MOVE ARROWS
    # ============================================================

    def get_arrow_moves(self, source, source_moves):
        """Return clean directional arrows for one annotated piece."""
        piece = self.board.piece_at(source)
        if piece is None:
            return []
        unique = {}
        for move in source_moves:
            unique.setdefault(move.to_square, move)
        moves = list(unique.values())
        if piece.piece_type not in (chess.PAWN, chess.ROOK, chess.BISHOP, chess.QUEEN):
            return moves
        furthest = {}
        for move in moves:
            dx = chess.square_file(move.to_square) - chess.square_file(move.from_square)
            dy = chess.square_rank(move.to_square) - chess.square_rank(move.from_square)
            direction = (0 if dx == 0 else (1 if dx > 0 else -1),
                         0 if dy == 0 else (1 if dy > 0 else -1))
            distance = max(abs(dx), abs(dy))
            if direction not in furthest or distance > furthest[direction][0]:
                furthest[direction] = (distance, move)
        return [entry[1] for entry in furthest.values()]

    def draw_arrows(self):
        """Draw annotations for several pieces at once."""
        annotations = list(getattr(self, "arrow_annotations", []))
        if not annotations and self.arrow_source is not None:
            annotations = [(self.arrow_source, self.arrow_moves)]
        if not annotations:
            return
        bx, by, size = self.board_x, self.board_y, self.square_size
        # Keep every annotation arrow the same orange, even when several
        # pieces are marked at the same time.
        arrow_color = ORANGE
        for source, source_moves in annotations:
            piece = self.board.piece_at(source)
            if piece is None:
                continue
            for move in self.get_arrow_moves(source, source_moves):
                sc, sr = self.square_to_screen(move.from_square)
                ec, er = self.square_to_screen(move.to_square)
                sx, sy = bx + sc * size + size / 2, by + sr * size + size / 2
                tx, ty = bx + ec * size + size / 2, by + er * size + size / 2
                if piece.piece_type == chess.KNIGHT:
                    dx, dy = ec - sc, er - sr
                    if abs(dx) == 2:
                        mid, corner = (sc + (1 if dx > 0 else -1), sr), (ec, sr)
                    else:
                        mid, corner = (sc, sr + (1 if dy > 0 else -1)), (sc, er)
                    points = [(sx, sy),
                              (bx + mid[0] * size + size / 2, by + mid[1] * size + size / 2),
                              (bx + corner[0] * size + size / 2, by + corner[1] * size + size / 2),
                              (tx, ty)]
                else:
                    points = [(sx, sy), (tx, ty)]
                coords = [value for point in points for value in point]
                shadow_coords = [value - 2 if index % 2 == 0 else value
                                 for index, value in enumerate(coords)]
                self.canvas.create_line(*shadow_coords, fill="#263342", width=14,
                                         capstyle=tk.ROUND, joinstyle=tk.ROUND,
                                         arrow=tk.LAST, arrowshape=(22, 26, 10))
                self.canvas.create_line(*coords, fill=arrow_color, width=11,
                                         capstyle=tk.ROUND, joinstyle=tk.ROUND,
                                         arrow=tk.LAST, arrowshape=(22, 26, 10))

    # ============================================================
    # GHOST PIECES FOR BEST MOVES
    # ============================================================

    @staticmethod
    def blend_colors(foreground, background, opacity):
        fg = tuple(int(foreground[i:i + 2], 16) for i in (1, 3, 5))
        bg = tuple(int(background[i:i + 2], 16) for i in (1, 3, 5))
        values = [
            int(bg[i] * (1 - opacity) + fg[i] * opacity)
            for i in range(3)
        ]
        return "#%02x%02x%02x" % tuple(values)

    def draw_analysis_moves(self):
        if not self.analysis_moves or self.analysis_position is None:
            return
        opacities = (0.80, 0.44, 0.28)
        bx, by, size = self.board_x, self.board_y, self.square_size

        for index, move in enumerate(self.analysis_moves[:3]):
            piece = self.analysis_position.piece_at(move.from_square)
            if piece is None:
                continue
            col, row = self.square_to_screen(move.to_square)
            x = bx + col * size + size / 2
            y = by + row * size + size / 2
            base = self.board_light if (row + col) % 2 == 0 else self.board_dark
            square_color = self.shade_color(base, 0.0)

            if piece.color == chess.WHITE:
                piece_color, shadow = "#FFFFFF", "#333333"
            else:
                piece_color, shadow = "#171717", "#FFFFFF"

            opacity = opacities[index]
            fill = self.blend_colors(piece_color, square_color, opacity)
            shadow_fill = self.blend_colors(shadow, square_color, opacity * 0.45)
            symbol = PIECES[piece.piece_type]
            font = ("Segoe UI Symbol", 49)

            self.canvas.create_text(
                x + 1.5, y + 2, text=symbol, font=font, fill=shadow_fill
            )
            self.canvas.create_text(
                x, y, text=symbol, font=font, fill=fill
            )

    def draw_move_dots(self):
        # Keep destination dots visible during drag-and-drop as a live guide.
        if self.selected is None:
            return
        bx, by, s = self.board_x, self.board_y, self.square_size

        for move in self.board.legal_moves:
            if move.from_square != self.selected:
                continue
            col, row = self.square_to_screen(move.to_square)
            cx = bx + col * s + s // 2
            cy = by + row * s + s // 2
            if self.board.is_capture(move):
                self.canvas.create_oval(
                    cx - 27, cy - 27, cx + 27, cy + 27,
                    outline="#AEB6C2", width=4,
                )
            else:
                self.canvas.create_oval(
                    cx - 7, cy - 7, cx + 7, cy + 7,
                    fill="#AEB6C2", outline="",
                )

    # ============================================================
    # BOARD INPUT
    # ============================================================

    def get_square(self, event):
        col = int((event.x - self.board_x) / self.square_size)
        row = int((event.y - self.board_y) / self.square_size)
        if not (0 <= col < 8 and 0 <= row < 8):
            return None
        return self.screen_to_square(col, row)

    def clear_suggestions(self):
        self.arrow_source = None
        self.arrow_moves = []
        self.arrow_annotations = []
        self.analysis_moves = []
        self.analysis_position = None

    def drag_press(self, event):
        """Start a drag from a friendly piece; normal click-to-move remains supported."""
        self._drag_origin = self.get_square(event)
        self._drag_start_xy = (event.x, event.y)
        self._drag_moved = False
        self._drag_piece_id = None
        if self._drag_origin is None or self.busy or (self.mode != "coach" and self.board.is_game_over()):
            self._drag_origin = None
            return
        if self.mode in ("bot", "gpt", "black_queen", "online") and self.board.turn != self.player_color:
            self._drag_origin = None
            return
        piece = self.board.piece_at(self._drag_origin)
        if piece is None or piece.color != self.board.turn:
            self._drag_origin = None
            return
        # Select immediately so legal destination dots are visible even while
        # the mouse button is held and the piece is being dragged.
        self.selected = self._drag_origin
        self.draw_board()

    def drag_motion(self, event):
        if self._drag_origin is None or self._drag_start_xy is None:
            return
        dx = event.x - self._drag_start_xy[0]
        dy = event.y - self._drag_start_xy[1]
        if dx * dx + dy * dy > 25:
            if not self._drag_moved:
                self._drag_moved = True
                # Hide legal-move dots while dragging. Right-click annotations
                # remain until a move is actually committed.
                # Redraw once when the drag begins and hide the source piece.
                self.draw_board()
                piece = self.board.piece_at(self._drag_origin)
                if piece:
                    symbol = piece.unicode_symbol()
                    self._drag_piece_id = self.canvas.create_text(
                        event.x, event.y, text=symbol,
                        font=("Segoe UI Symbol", max(22, int(self.square_size * 0.72)), "bold"),
                        fill="#F7F7F2" if piece.color == chess.WHITE else "#22252B",
                        tags=("drag_piece",),
                    )
            elif self._drag_piece_id:
                self.canvas.coords(self._drag_piece_id, event.x, event.y)

    def drag_release(self, event):
        origin = self._drag_origin
        dragged = self._drag_moved
        if self._drag_piece_id is not None:
            self.canvas.delete(self._drag_piece_id)
        self._drag_piece_id = None
        self._drag_origin = None
        self._drag_start_xy = None
        self._drag_moved = False
        if dragged and origin is not None:
            destination = self.get_square(event)
            if destination is not None and destination != origin:
                self.selected = origin
                self._complete_selected_move(destination)
            else:
                self.selected = None
                self.draw_board()
            return
        # A click (not a drag) keeps the familiar select-then-click interaction.
        destination = self.get_square(event)
        if origin is not None and destination == origin:
            self.selected = origin
            self.draw_board()
        elif origin is not None and destination is not None:
            self.selected = origin
            self._complete_selected_move(destination)
        else:
            # A press on an empty/enemy square is the second half of the
            # classic click-to-move interaction. Preserve the selected origin
            # so click_square can complete that move.
            self.click_square(event)

    def _complete_selected_move(self, square):
        if self.selected is None:
            return
        piece = self.board.piece_at(self.selected)
        if piece is None:
            self.selected = None
            self.draw_board()
            return
        # Resolve the move from python-chess' legal move list instead of
        # rebuilding it blindly. This explicitly supports special moves such
        # as en passant, castling and promotion for both clicks and dragging.
        promotion = None
        if piece.piece_type == chess.PAWN and chess.square_rank(square) in (0, 7):
            promotion = self.choose_promotion_piece(piece.color)
            if promotion is None:
                self.draw_board()
                return
        move = next((candidate for candidate in self.board.legal_moves
                     if candidate.from_square == self.selected
                     and candidate.to_square == square
                     and candidate.promotion == promotion), None)
        if move is None:
            self.selected = square if self.board.piece_at(square) and self.board.piece_at(square).color == self.board.turn else None
            self.draw_board()
            return
        before_position = self.board.copy(stack=True)
        # Restore Chess.com-style move feedback for player moves. Keep coach
        # lessons focused on their own dialogue rather than engine ratings.
        move_rating = None
        moved_piece = piece
        is_en_passant = self.board.is_en_passant(move)
        is_castling = self.board.is_castling(move)
        captured_piece = self.board.piece_at(move.to_square)
        self.board_before_last_move = before_position
        self.board.push(move)
        self.play_sound("capture" if captured_piece is not None or is_en_passant else "move")
        if self.mode == "black_queen" and (captured_piece is not None or is_en_passant):
            self.queen_capture_reaction()
        if self.board.is_check():
            self.play_sound("check")
        if self.mode in ("bot", "gpt", "black_queen", "online"):
            self.start_or_switch_clock()
        # Analysis arrows and transparent best-move overlays belong to the
        # previous position. Remove them as soon as a move is committed.
        self.clear_suggestions()
        if self.mode != "coach":
            self.register_player_move_achievement(move, moved_piece, captured_piece, is_en_passant, is_castling)
        # A committed move invalidates all temporary annotations.
        self.arrow_source = None
        self.arrow_moves = []
        self.arrow_annotations = []
        if self.mode in ("bot", "gpt", "black_queen") and not self.difficulty_locked:
            self.difficulty_locked = True
            self.active_game_difficulty = self.difficulty.get()
            self.difficulty_menu.config(state="disabled")
            self.difficulty_hint.config(text="Difficulty locked for this game. Start a New Game to change it.")
        self.last_move = move
        self.last_move_rating = None
        self.selected = None
        self.draw_board()
        if self.mode in ("bot", "gpt", "black_queen"):
            self.save_match_session(self.mode)
            self.start_move_rating(before_position, move)
        elif self.mode == "online":
            self.send_online_move(move)
        if self.mode == "coach":
            self.coach_comment_move(move, moved_piece)
        elif is_en_passant:
            self.write_output(
                f"EN PASSANT: {chess.square_name(move.from_square).upper()} "
                f"takes the pawn on {chess.square_name(move.to_square).upper()} "
                "because it just advanced two squares."
            )
        if self.check_for_game_over():
            return
        if self.mode in ("bot", "gpt", "black_queen", "online") and self.board.turn != self.player_color:
            # Capture mode + game token so an old delayed callback cannot make
            # a move in another mode after the user switches screens.
            expected_mode = self.mode
            expected_token = self.engine_game_token
            self.root.after(
                650, self._start_opponent_if_current,
                expected_mode, expected_token,
            )

    def click_square(self, event):
        if self.busy or (self.mode != "coach" and self.board.is_game_over()) or self.custom_winner is not None:
            return
        square = self.get_square(event)
        if square is None:
            return
        if self.mode in ("bot", "gpt", "black_queen", "online") and self.board.turn != self.player_color:
            return

        # Right-click move arrows are persistent annotations. A normal click
        # must not erase them; they disappear only after a move or a second
        # right-click on the same piece.

        if self.selected is not None:
            if square == self.selected:
                self.selected = None
                self.draw_board()
                return
            before_stack = len(self.board.move_stack)
            self._complete_selected_move(square)
            if len(self.board.move_stack) > before_stack:
                return

        clicked_piece = self.board.piece_at(square)
        if clicked_piece is not None and clicked_piece.color == self.board.turn:
            self.selected = square
        else:
            self.selected = None
        self.draw_board()

    def right_click_square(self, event):
        if self.busy or (self.mode != "coach" and self.board.is_game_over()) or self.custom_winner is not None:
            return "break"
        square = self.get_square(event)
        if square is None:
            return "break"
        piece = self.board.piece_at(square)
        if piece is None:
            return "break"
        # Toggle only this piece's arrows; annotations for other pieces stay.
        annotations = getattr(self, "arrow_annotations", [])
        existing_index = next((i for i, item in enumerate(annotations)
                               if item[0] == square), None)
        if existing_index is not None:
            annotations.pop(existing_index)
            self.arrow_annotations = annotations
            self.arrow_source, self.arrow_moves = annotations[-1] if annotations else (None, [])
            self.draw_board()
            return "break"

        temp_board = self.board.copy()
        if piece.color != temp_board.turn:
            temp_board.turn = piece.color
            temp_board.ep_square = None
        moves = [move for move in temp_board.legal_moves if move.from_square == square]
        if moves:
            self.arrow_annotations.append((square, moves))
            self.arrow_source, self.arrow_moves = square, moves
        self.selected = None
        self.draw_board()

        square_name = chess.square_name(square).upper()
        if moves:
            lines = [f"LEGAL MOVES FROM {square_name}", "------------------------------", ""]
            for move in moves:
                destination = chess.square_name(move.to_square).upper()
                lines.append(f"{square_name}  →  {destination}")
            self.write_output("\n".join(lines))
        else:
            self.write_output(f"No legal moves from {square_name}.")
        return "break"

    # ============================================================
    # OPPONENT DISPATCH
    # ============================================================

    def _start_opponent_if_current(self, expected_mode, expected_token):
        if self.mode != expected_mode:
            return
        if self.engine_game_token != expected_token:
            return
        self.start_opponent_move()

    def start_opponent_move(self):
        if self.busy or self.mode not in ("bot", "gpt", "black_queen"):
            return
        if self.board.is_game_over() or self.board.turn == self.player_color:
            return
        if self.mode == "gpt":
            self.start_gpt_move()
        elif self.mode == "black_queen":
            self.start_black_queen_move()
        else:
            self.start_stockfish_move()

    # ============================================================
    # PLAY VS STOCKFISH
    # ============================================================

    def start_stockfish_move(self):
        if (self.busy or self.board.is_game_over() or self.mode != "bot"
                or self.board.turn == self.player_color):
            return
        self.busy = True
        self.bot_thinking = True
        self.selected = None
        self.clear_suggestions()
        self.analyze_button.config(state="disabled")
        self.update_status()
        difficulty = getattr(self, "active_game_difficulty", self.difficulty.get())
        self.write_output(
            f"STOCKFISH IS THINKING\n\nDifficulty: {difficulty}\n"
            "Your move is complete. The engine is calculating its reply..."
        )
        position = self.board.copy(stack=True)
        if self.engine is None:
            move = self.fallback_bot_move(position)
            self.root.after(
                350, self.finish_opponent_move, move,
                "Stockfish is not installed; a local legal-move fallback is active.",
                position, "bot"
            )
            return
        worker = threading.Thread(
            target=self.stockfish_move_worker,
            args=(position, difficulty),
            daemon=True,
        )
        worker.start()

    @staticmethod
    def fallback_bot_move(position):
        """A safe legal fallback so an engine hiccup never freezes a Bot game."""
        legal = list(position.legal_moves)
        if not legal:
            return None
        # Prefer mate, check, then profitable captures; randomise ties to avoid
        # making the fallback look like a permanently repeated opening book.
        scored = []
        for move in legal:
            score = random.random() * 0.15
            if position.gives_check(move):
                score += 2.0
            if position.is_capture(move):
                victim = position.piece_at(move.to_square)
                attacker = position.piece_at(move.from_square)
                if position.is_en_passant(move):
                    score += 1.0
                elif victim is not None:
                    score += PIECE_VALUES.get(victim.piece_type, 0) - 0.15 * PIECE_VALUES.get(attacker.piece_type, 0)
            test = position.copy(stack=False)
            test.push(move)
            if test.is_checkmate():
                score += 1000
            scored.append((score, move))
        scored.sort(key=lambda item: item[0], reverse=True)
        return scored[0][1]

    def stockfish_move_worker(self, position, difficulty):
        """Calculate off the UI thread; each level has a genuinely different strength."""
        error_text = None
        move = None
        settings = DIFFICULTIES.get(difficulty, DIFFICULTIES["MEDIUM"])

        # Rookie should be genuinely beginner-friendly, not Stockfish with a
        # low Skill Level (which can still find surprisingly strong tactics).
        if difficulty == "BEGINNER":
            legal_moves = list(position.legal_moves)
            move = random.choice(legal_moves) if legal_moves else None
            try:
                self.root.after(0, self.finish_opponent_move, move, None, position, "bot")
            except tk.TclError:
                pass
            return

        # Easy occasionally makes an intentionally loose move. This prevents
        # the lowest engine setting from playing far above an easy level.
        if difficulty == "EASY" and random.random() < 0.40:
            legal_moves = list(position.legal_moves)
            move = random.choice(legal_moves) if legal_moves else None
            try:
                self.root.after(0, self.finish_opponent_move, move, None, position, "bot")
            except tk.TclError:
                pass
            return

        for attempt in range(2):
            try:
                with self.engine_lock:
                    if self.engine is None:
                        raise RuntimeError("Stockfish engine is not available.")
                    self.configure_engine_strength(difficulty)
                    result = self.engine.play(
                        position,
                        chess.engine.Limit(time=settings["time"]),
                        game=(id(self), getattr(self, "engine_game_token", 0)),
                    )
                move = result.move
                if move is not None and move in position.legal_moves:
                    break
                raise RuntimeError("Stockfish returned no legal move.")
            except Exception as exc:
                error_text = str(exc)
                if attempt == 0:
                    try:
                        with self.engine_lock:
                            if self.engine is not None:
                                try:
                                    self.engine.quit()
                                except Exception:
                                    pass
                            engine_path = self.find_stockfish()
                            if engine_path is None:
                                raise RuntimeError("stockfish.exe could not be found beside the Python file.")
                            self.engine = chess.engine.SimpleEngine.popen_uci(str(engine_path))
                    except Exception as restart_error:
                        error_text = f"{error_text} | Restart failed: {restart_error}"
        if move is None:
            move = self.fallback_bot_move(position)
            if move is not None:
                error_text = f"Stockfish temporarily failed ({error_text}). A legal fallback move was played so your game can continue."
        try:
            self.root.after(0, self.finish_opponent_move, move, error_text, position, "bot")
        except tk.TclError:
            pass

    # ============================================================
    # PLAY VS GPT / SMALL, PLAUSIBLE RULE-BENDS
    # ============================================================

    def score_chaos_move(self, position, move, bot_color):
        moving_piece = position.piece_at(move.from_square)
        captured_piece = position.piece_at(move.to_square)
        if moving_piece is None:
            return -100000
        if captured_piece is not None and captured_piece.piece_type == chess.KING:
            return -100000

        score = 0
        if captured_piece is not None:
            score += PIECE_VALUES[captured_piece.piece_type] * 12

        test = position.copy(stack=False)
        try:
            test.push(move)
        except Exception:
            return -100000

        enemy_king = test.king(not bot_color)
        own_king = test.king(bot_color)
        if enemy_king is None:
            return -100000
        if test.is_attacked_by(bot_color, enemy_king):
            score += 24
        if test.is_checkmate():
            score += 1000
        if own_king is not None and test.is_attacked_by(not bot_color, own_king):
            score -= 18

        distance = (
            abs(chess.square_file(move.to_square) - chess.square_file(enemy_king))
            + abs(chess.square_rank(move.to_square) - chess.square_rank(enemy_king))
        )
        score += max(0, 7 - distance) * 0.35
        return score

    @staticmethod
    def apply_gpt_borrowed_castle(position, move, rook_from, player_color):
        """Apply GPT's two-square king move while borrowing and returning a player's rook.

        The bot's castling rook is kept on the normal square next to its king.
        On a later castle in the same direction, that rook can be recycled back
        to the corner first, allowing repeated castling without cloning pieces.
        """
        bot_color = position.turn
        if move is None or rook_from is None:
            return False
        king = position.piece_at(move.from_square)
        borrowed = position.piece_at(rook_from)
        if (king is None or king.color != bot_color or king.piece_type != chess.KING
                or borrowed is None or borrowed.color != player_color
                or borrowed.piece_type != chess.ROOK):
            return False

        from_file = chess.square_file(move.from_square)
        to_file = chess.square_file(move.to_square)
        rank = chess.square_rank(move.from_square)
        if chess.square_rank(move.to_square) != rank or abs(to_file - from_file) != 2:
            return False

        direction = 1 if to_file > from_file else -1
        corner = chess.square(7 if direction > 0 else 0, rank)
        rook_middle = chess.square(5 if direction > 0 else 3, rank)
        corner_rook = position.piece_at(corner)
        middle_piece = position.piece_at(rook_middle)
        if corner_rook is None:
            # After an earlier castle, GPT's rook is already beside its king.
            # Recycle that same rook to the corner before the next castle.
            if (middle_piece is None or middle_piece.color != bot_color
                    or middle_piece.piece_type != chess.ROOK):
                return False
            position.remove_piece_at(rook_middle)
            position.set_piece_at(corner, chess.Piece(chess.ROOK, bot_color))
        elif corner_rook.color != bot_color or corner_rook.piece_type != chess.ROOK:
            return False

        destination_piece = position.piece_at(move.to_square)
        if destination_piece is not None and not (
            destination_piece.color == player_color
            and destination_piece.piece_type == chess.ROOK
            and rook_from == move.to_square
        ):
            return False

        middle_piece = position.piece_at(rook_middle)
        if middle_piece is not None and not (
            middle_piece.color == player_color and middle_piece.piece_type == chess.ROOK
            and rook_from == rook_middle
        ):
            return False

        # Remember the borrowed rook before pushing. The king's two-square
        # move may make python-chess move the corner rook automatically.
        if rook_from == move.to_square:
            position.remove_piece_at(rook_from)
        position.push(move)

        # Keep GPT's own rook on the normal castling square next to its king.
        # The borrowed player rook is moved to the king's old square, behind
        # that rook, so it cannot give check to GPT's king by accident.
        position.remove_piece_at(corner)
        position.remove_piece_at(rook_middle)
        position.set_piece_at(rook_middle, chess.Piece(chess.ROOK, bot_color))
        if rook_from not in (move.to_square, rook_middle):
            position.remove_piece_at(rook_from)

        if position.piece_at(move.from_square) is not None:
            return False
        position.set_piece_at(move.from_square, borrowed)

        own_king = position.king(bot_color)
        enemy_king = position.king(player_color)
        if (own_king is None or enemy_king is None
                or position.is_attacked_by(player_color, own_king)):
            return False
        return True

    def generate_gpt_cheat_candidates(self, position):
        """Offer small cheats: a one-square misplacement or a borrowed-rook castle."""
        bot_color = position.turn
        player_color = not bot_color
        if position.king(player_color) is None or position.king(bot_color) is None:
            return []

        legal_uci = {move.uci() for move in position.legal_moves}
        options = []

        # A tiny wrong-square move: one adjacent empty square, no capture, no teleporting.
        for from_sq, piece in position.piece_map().items():
            if piece.color != bot_color or piece.piece_type == chess.KING:
                continue
            from_file = chess.square_file(from_sq)
            from_rank = chess.square_rank(from_sq)
            for df in (-1, 0, 1):
                for dr in (-1, 0, 1):
                    if df == 0 and dr == 0:
                        continue
                    file_to, rank_to = from_file + df, from_rank + dr
                    if not (0 <= file_to < 8 and 0 <= rank_to < 8):
                        continue
                    to_sq = chess.square(file_to, rank_to)
                    if position.piece_at(to_sq) is not None:
                        continue
                    if piece.piece_type == chess.PAWN and rank_to in (0, 7):
                        continue
                    move = chess.Move(from_sq, to_sq)
                    if move.uci() in legal_uci:
                        continue
                    test = position.copy(stack=False)
                    try:
                        test.push(move)
                    except Exception:
                        continue
                    own_king = test.king(bot_color)
                    if own_king is None or test.king(player_color) is None:
                        continue
                    if test.is_attacked_by(player_color, own_king):
                        continue
                    options.append({"move": move, "cheat": "misplace"})

        # GPT may castle repeatedly, borrowing a player's rook. Its own rook
        # stays beside the king and can be recycled to the corner next time.
        player_rooks = [
            sq for sq, piece in position.piece_map().items()
            if piece.color == player_color and piece.piece_type == chess.ROOK
        ]
        king_sq = position.king(bot_color)
        if player_rooks and king_sq is not None:
            king_rank = chess.square_rank(king_sq)
            king_file = chess.square_file(king_sq)
            for direction in (-1, 1):
                destination_file = king_file + 2 * direction
                if not 0 <= destination_file < 8:
                    continue
                destination = chess.square(destination_file, king_rank)
                destination_piece = position.piece_at(destination)
                if destination_piece is not None and not (
                    destination_piece.color == player_color
                    and destination_piece.piece_type == chess.ROOK
                ):
                    continue

                rook_middle = chess.square(5 if direction > 0 else 3, king_rank)
                middle_piece = position.piece_at(rook_middle)
                if middle_piece is not None and not (
                    middle_piece.piece_type == chess.ROOK
                    and middle_piece.color in (bot_color, player_color)
                ):
                    continue

                # Prefer a player's rook on the landing square, then one on
                # the rook's normal square, then any other player's rook.
                if destination_piece is not None:
                    rook_from = destination
                elif middle_piece is not None and middle_piece.color == player_color:
                    rook_from = rook_middle
                else:
                    rook_from = min(
                        player_rooks,
                        key=lambda sq: abs(chess.square_file(sq) - king_file)
                                       + abs(chess.square_rank(sq) - king_rank),
                    )

                move = chess.Move(king_sq, destination)
                test = position.copy(stack=False)
                try:
                    if not self.apply_gpt_borrowed_castle(test, move, rook_from, player_color):
                        continue
                    options.append({
                        "move": move,
                        "cheat": "borrowed_castle",
                        "borrowed_rook_from": rook_from,
                        "borrowed_rook_dest": king_sq,
                    })
                except Exception:
                    continue

        unique = {}
        for option in options:
            key = (option["move"].uci(), option["cheat"], option.get("borrowed_rook_from"))
            unique[key] = option
        options = list(unique.values())
        if len(options) > 160:
            options = random.sample(options, 160)
        return options

    def choose_chaos_move(self, position, difficulty):
        """Mostly play normal chess; occasionally bend one small rule."""
        bot_color = position.turn
        self._gpt_turn_count = getattr(self, "_gpt_turn_count", 0) + 1
        legal_moves = list(position.legal_moves)
        if not legal_moves:
            return None

        # GPT cheats occasionally, not constantly: roughly 20–30% when a safe trick exists.
        cheat_chance = {
            "BEGINNER": 0.20,
            "EASY": 0.22,
            "MEDIUM": 0.24,
            "HARD": 0.27,
            "EXPERT": 0.30,
        }.get(difficulty, 0.22)

        # Prefer the little cheat only sometimes. A forced mate is always preferred.
        # A normal checkmate always beats a joke cheat.
        for candidate in legal_moves:
            probe = position.copy(stack=False)
            probe.push(candidate)
            if probe.is_checkmate():
                return candidate

        cheat_options = self.generate_gpt_cheat_candidates(position)
        scored_cheats = []
        for option in cheat_options:
            move = option["move"]
            test = position.copy(stack=False)
            try:
                if option["cheat"] == "borrowed_castle":
                    if not self.apply_gpt_borrowed_castle(
                        test, move, option["borrowed_rook_from"], not bot_color,
                    ):
                        continue
                else:
                    test.push(move)
            except Exception:
                continue

            own_king = test.king(bot_color)
            enemy_king = test.king(not bot_color)
            if own_king is None or enemy_king is None or test.is_attacked_by(not bot_color, own_king):
                continue
            score = 0.0
            if test.is_checkmate():
                score += 100000
            elif test.is_check():
                score += 28
            if test.is_stalemate():
                score -= 100
            if test.is_attacked_by(bot_color, enemy_king):
                score += 10
            score += len(list(test.legal_moves)) * 0.04
            if option["cheat"] == "misplace":
                score += random.uniform(-2.0, 2.0)
            else:
                score += random.uniform(-0.5, 1.0)
            scored_cheats.append((score, option))

        # If a small cheat gives immediate mate, GPT takes it. Otherwise it only
        # cheats on a minority of turns and keeps its move plausible.
        mating_cheats = [item for item in scored_cheats if item[0] >= 100000]
        if mating_cheats:
            return max(mating_cheats, key=lambda item: item[0])[1]
        if scored_cheats and random.random() < cheat_chance:
            # Keep the one-square misplacement as GPT's usual tell. The borrowed
            # rook castle remains possible (including repeat castles), but rarer.
            misplacements = [item for item in scored_cheats if item[1]["cheat"] == "misplace"]
            borrowed_castles = [item for item in scored_cheats if item[1]["cheat"] == "borrowed_castle"]
            if misplacements and borrowed_castles:
                pool = misplacements * 4 + borrowed_castles
            else:
                pool = misplacements or borrowed_castles
            pool.sort(key=lambda item: item[0], reverse=True)
            finalists = [option for _, option in pool[:min(8, len(pool))]]
            return random.choice(finalists)

        scored_legal = []
        for legal_move in legal_moves:
            try:
                scored_legal.append((self.score_chaos_move(position, legal_move, bot_color), legal_move))
            except Exception:
                # A scoring hiccup must never freeze GPT. Legal chess remains the fallback.
                scored_legal.append((0.0, legal_move))
        if not scored_legal:
            return random.choice(legal_moves)
        scored_legal.sort(key=lambda item: item[0], reverse=True)
        finalists = scored_legal[:max(1, min(8, len(scored_legal)))]
        if difficulty in ("BEGINNER", "EASY"):
            return random.choice(finalists)[1]
        weights = list(range(len(finalists), 0, -1))
        return random.choices([item[1] for item in finalists], weights=weights, k=1)[0]

    def _schedule_ai_result_poll(self):
        """Poll AI results from Tk's main thread; workers never call root.after."""
        if self.closing or self._ai_poll_job is not None:
            return
        self._ai_poll_job = self.root.after(25, self._poll_ai_result_queue)

    def _poll_ai_result_queue(self):
        self._ai_poll_job = None
        if self.closing:
            return
        try:
            move, error, position, opponent_type, game_token = self._ai_result_queue.get_nowait()
        except Empty:
            if self.busy and self.mode in ("gpt", "black_queen"):
                self._schedule_ai_result_poll()
            return

        if (self.mode == opponent_type
                and game_token == getattr(self, "engine_game_token", 0)):
            self.finish_opponent_move(move, error, position, opponent_type)
        # A stale result is discarded. If a newer AI calculation is underway,
        # keep polling for its result rather than leaving the board stuck.
        if self.busy and self.mode in ("gpt", "black_queen"):
            self._schedule_ai_result_poll()

    @staticmethod
    def evaluate_black_queen_position(board, perspective):
        """Fast material + activity evaluation for Queen Nyx's local search."""
        if board.is_checkmate():
            return -100000 if board.turn == perspective else 100000
        if board.is_stalemate() or board.is_insufficient_material():
            return 0

        values = {chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 335,
                  chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 0}
        score = 0.0
        for square, piece in board.piece_map().items():
            sign = 1 if piece.color == perspective else -1
            file_index = chess.square_file(square)
            rank_index = chess.square_rank(square)
            center_distance = abs(3.5 - file_index) + abs(3.5 - rank_index)
            activity = max(0.0, 7.0 - center_distance)
            value = values[piece.piece_type]
            bonus = activity * (2.1 if piece.piece_type in (chess.KNIGHT, chess.BISHOP) else 0.75)
            if piece.piece_type == chess.PAWN:
                advance = rank_index if piece.color == chess.WHITE else 7 - rank_index
                bonus += advance * 3.0
            if piece.piece_type == chess.KING and board.is_attacked_by(not piece.color, square):
                bonus -= 28
            score += sign * (value + bonus)
        if board.is_check():
            score += -24 if board.turn == perspective else 24
        return score

    def _black_queen_search(self, board, depth, alpha, beta, perspective):
        if depth <= 0 or board.is_game_over():
            return self.evaluate_black_queen_position(board, perspective)
        maximizing = board.turn == perspective
        moves = list(board.legal_moves)
        if not moves:
            return self.evaluate_black_queen_position(board, perspective)

        def move_order(move):
            victim = board.piece_at(move.to_square)
            attacker = board.piece_at(move.from_square)
            score = 0
            if victim is not None:
                score += 1000 + PIECE_VALUES.get(victim.piece_type, 0) * 10
                if attacker is not None:
                    score -= PIECE_VALUES.get(attacker.piece_type, 0)
            if move.promotion:
                score += 850
            if board.gives_check(move):
                score += 80
            return score

        moves.sort(key=move_order, reverse=True)
        # Branch limiting keeps the strongest setting responsive on ordinary PCs.
        if depth >= 3:
            moves = moves[:20]
        else:
            moves = moves[:28]

        best = -float("inf") if maximizing else float("inf")
        for move in moves:
            board.push(move)
            score = self._black_queen_search(board, depth - 1, alpha, beta, perspective)
            board.pop()
            if maximizing:
                best = max(best, score)
                alpha = max(alpha, best)
            else:
                best = min(best, score)
                beta = min(beta, best)
            if beta <= alpha:
                break
        return best

    def choose_black_queen_move(self, position, difficulty):
        legal = list(position.legal_moves)
        if not legal:
            return None
        depth = {"BEGINNER": 1, "EASY": 2, "MEDIUM": 2,
                 "HARD": 3, "EXPERT": 3}.get(difficulty, 2)
        ai_color = position.turn
        scored = []
        for move in legal:
            position.push(move)
            score = self._black_queen_search(
                position, depth - 1, -float("inf"), float("inf"), ai_color
            )
            position.pop()
            scored.append((score, move))
        scored.sort(key=lambda item: item[0], reverse=True)
        top = scored[:2 if difficulty in ("HARD", "EXPERT") else 3]
        if not top:
            return random.choice(legal)
        # Queen Nyx is deliberately consistent at high difficulty, less so at lower levels.
        if difficulty in ("BEGINNER", "EASY") and len(top) > 1:
            return random.choice(top)[1]
        best_score = top[0][0]
        near_best = [item for item in top if best_score - item[0] <= 18]
        return random.choice(near_best)[1]

    def start_black_queen_move(self):
        if (self.busy or self.board.is_game_over() or self.mode != "black_queen"
                or self.board.turn == self.player_color):
            return
        self.busy = True
        self.bot_thinking = True
        self.update_status()
        self.black_queen_say(random.choice([
            "Let us see whether your next move deserves the throne.",
            "I have already seen three replies. You have seen one.",
            "Careful. The quiet squares are often the dangerous ones.",
        ]))
        self.write_output("QUEEN NYX IS CALCULATING\n\nThe Black Queen is searching several replies ahead.")
        position = self.board.copy(stack=True)
        game_token = self.engine_game_token
        difficulty = self.difficulty.get()
        self._schedule_ai_result_poll()
        worker = threading.Thread(
            target=self.black_queen_move_worker,
            args=(position, difficulty, game_token), daemon=True,
        )
        worker.start()

    def black_queen_move_worker(self, position, difficulty, game_token=None):
        try:
            move = self.choose_black_queen_move(position, difficulty)
            if move is None or move not in position.legal_moves:
                legal = list(position.legal_moves)
                move = random.choice(legal) if legal else None
            result = (move, None, position, "black_queen", game_token)
        except Exception as error:
            result = (None, str(error), position, "black_queen", game_token)
        self._ai_result_queue.put(result)

    def start_gpt_move(self):
        if (self.busy or self.board.is_game_over() or self.mode != "gpt"
                or self.board.turn == self.player_color):
            return
        self.busy = True
        self.bot_thinking = True
        self.analyze_button.config(state="disabled")
        self.update_status()

        difficulty = self.difficulty.get()
        self.write_output(
            f"GPT IS THINKING... ({difficulty})\n\n"
            "GPT plays normal chess most turns, but it can occasionally misplace a piece or borrow one of your rooks for a repeat castle. It must still checkmate you; kings cannot be captured."
        )
        position = self.board.copy(stack=True)
        game_token = self.engine_game_token
        self._schedule_ai_result_poll()
        worker = threading.Thread(
            target=self.gpt_move_worker,
            args=(position, difficulty, game_token),
            daemon=True,
        )
        worker.start()

    def gpt_move_worker(self, position, difficulty, game_token=None):
        """Calculate off-thread and hand the result to Tk through a thread-safe queue."""
        try:
            move = self.choose_chaos_move(position, difficulty)
            if isinstance(move, dict):
                candidate = move.get("move")
                if candidate is None:
                    raise RuntimeError("GPT returned an empty cheat move.")
            elif move is None or move not in position.legal_moves:
                legal = list(position.legal_moves)
                move = random.choice(legal) if legal else None
            result = (move, None, position, "gpt", game_token)
        except Exception as error:
            result = (None, str(error), position, "gpt", game_token)
        self._ai_result_queue.put(result)

    # ============================================================
    # COMPLETE OPPONENT MOVE
    # ============================================================

    def finish_opponent_move(self, move, error, position, opponent_type):
        if self.closing:
            return

        self.busy = False
        self.bot_thinking = False
        self.analyze_button.config(state="normal", text="ANALYZE POSITION  →")

        if error and move is None:
            if opponent_type in ("gpt", "black_queen"):
                # Recover instead of leaving the match stuck in a permanent thinking state.
                safe_moves = list(self.board.legal_moves)
                if safe_moves:
                    move = random.choice(safe_moves)
                    error = None
                    label = "GPT" if opponent_type == "gpt" else "QUEEN NYX"
                    self.write_output(f"{label} RECOVERED\n\nThe strategy hit a snag, so a safe legal move was selected.")
                else:
                    label = "GPT" if opponent_type == "gpt" else "Queen Nyx"
                    self.write_output(f"{label} has no legal move. The game is over.")
                    self.check_for_game_over()
                    return
            else:
                self.write_output(
                "STOCKFISH COULD NOT MOVE\n\n"
                f"{error}\n\n"
                "No move was made. Check stockfish.exe and press New Game to retry."
            )
                self.draw_board()
                messagebox.showerror("Play vs Bot — Stockfish error", error)
                return

        if self.board.fen() != position.fen():
            self.write_output(
                "POSITION UPDATED\n\nThe previous engine calculation was discarded. "
                "Make your next move when ready."
            )
            self.draw_board()
            return

        gpt_option = move if opponent_type == "gpt" and isinstance(move, dict) else {
            "move": move, "cheat": None,
        }
        if opponent_type == "gpt":
            move = gpt_option.get("move")
            if move is not None:
                source_piece = self.board.piece_at(move.from_square)
                legal_or_allowed_cheat = (
                    move in self.board.legal_moves
                    or gpt_option.get("cheat") in ("misplace", "borrowed_castle")
                )
                if source_piece is None or source_piece.color != self.board.turn or not legal_or_allowed_cheat:
                    safe_moves = list(self.board.legal_moves)
                    move = random.choice(safe_moves) if safe_moves else None
                    gpt_option = {"move": move, "cheat": None}
        elif opponent_type == "black_queen" and move not in self.board.legal_moves:
            safe_moves = list(self.board.legal_moves)
            move = random.choice(safe_moves) if safe_moves else None

        if move is None:
            if opponent_type == "gpt":
                self.custom_winner = None
                self.write_output("No moves are available. The game is a draw.")
                self.force_draw_reason = "NO MOVES AVAILABLE"
                self.root.after(250, self.show_game_over_screen)
            else:
                self.draw_board()
            return

        before_position = self.board.copy(stack=True)
        target = self.board.piece_at(move.to_square)
        moving_piece = self.board.piece_at(move.from_square)

        if opponent_type == "gpt":
            cheat_kind = gpt_option.get("cheat")
            if (
                moving_piece is None
                or moving_piece.color != self.board.turn
                or (target is not None and target.piece_type == chess.KING)
                or (
                    target is not None and target.color == moving_piece.color
                )
                or (
                    target is not None and cheat_kind != "borrowed_castle"
                )
                or (
                    target is not None and cheat_kind == "borrowed_castle"
                    and (target.color != self.player_color or target.piece_type != chess.ROOK)
                )
            ):
                self.write_output("GPT's move was blocked. It cannot take a king or its own piece.")
                self.draw_board()
                return

            if cheat_kind == "misplace":
                # A tiny illegal step only: adjacent square, no capture, and never the king.
                file_distance = abs(chess.square_file(move.to_square) - chess.square_file(move.from_square))
                rank_distance = abs(chess.square_rank(move.to_square) - chess.square_rank(move.from_square))
                if (
                    moving_piece.piece_type == chess.KING
                    or target is not None
                    or max(file_distance, rank_distance) > 1
                    or move in self.board.legal_moves
                ):
                    self.write_output("GPT's small misplacement was blocked because it was not safe.")
                    self.draw_board()
                    return
            elif cheat_kind == "borrowed_castle":
                if (
                    moving_piece.piece_type != chess.KING
                    or (target is not None and not (
                        target.color == self.player_color and target.piece_type == chess.ROOK
                    ))
                ):
                    self.write_output("GPT's borrowed-rook castle was blocked.")
                    self.draw_board()
                    return
                rook_from = gpt_option.get("borrowed_rook_from")
                borrowed_dest = gpt_option.get("borrowed_rook_dest")
                borrowed = self.board.piece_at(rook_from) if rook_from is not None else None
                if (
                    moving_piece.piece_type != chess.KING
                    or borrowed is None or borrowed.color != self.player_color
                    or borrowed.piece_type != chess.ROOK
                    or borrowed_dest != move.from_square
                ):
                    self.write_output("GPT could not borrow your rook for that castle.")
                    self.draw_board()
                    return
            elif move not in self.board.legal_moves:
                self.write_output("GPT's unusual move was blocked. It will play a normal move instead.")
                self.draw_board()
                return

            try:
                if cheat_kind == "borrowed_castle":
                    # Apply the entire borrowed-rook trick on a clone first.
                    # This avoids half-moved pieces if a safety check rejects it.
                    trial_board = self.board.copy(stack=True)
                    if not self.apply_gpt_borrowed_castle(
                        trial_board, move, rook_from, self.player_color,
                    ):
                        self.write_output("GPT's borrowed-rook castle was blocked because it would leave a king unsafe.")
                        self.draw_board()
                        return
                    self.board = trial_board
                else:
                    self.board.push(move)
                    white_king = self.board.king(chess.WHITE)
                    black_king = self.board.king(chess.BLACK)
                    own_king = self.board.king(moving_piece.color)
                    if (
                        white_king is None or black_king is None or own_king is None
                        or self.board.is_attacked_by(not moving_piece.color, own_king)
                    ):
                        self.board = before_position
                        self.write_output("GPT's move was blocked. Both kings must stay safe on the board.")
                        self.draw_board()
                        return
            except Exception as push_error:
                self.board = before_position
                self.write_output(f"GPT could not complete its move: {push_error}")
                self.draw_board()
                return

            self._gpt_last_cheated = cheat_kind is not None
        else:
            # Both Stockfish and Queen Nyx use strictly legal chess moves.
            if move not in self.board.legal_moves:
                self.draw_board()
                return
            self.board.push(move)

        self.play_sound("capture" if target is not None else "move")
        if self.board.is_check():
            self.play_sound("check")
        self.last_move = move
        self.selected = None
        self.clear_suggestions()
        self.start_or_switch_clock()
        self.draw_board()

        if opponent_type == "gpt":
            if cheat_kind == "borrowed_castle":
                detail = "GPT pulled off a repeat castle and borrowed one of YOUR rooks."
            elif cheat_kind == "misplace":
                detail = "GPT moved a piece one square to a slightly wrong square."
            else:
                detail = "GPT played a normal legal move."
            self.write_output(
                f"GPT MOVE  ·  {chess.square_name(move.from_square).upper()} → "
                f"{chess.square_name(move.to_square).upper()}\n\n"
                f"{detail}\n\nGPT must checkmate you to win. Kings are never captured."
            )
        elif opponent_type == "black_queen":
            queen_lines = [
                "Your defence is not as solid as you think.",
                "A useful exchange. I wonder whether you noticed the threat.",
                "You have a move. Try to make it count.",
                "The board is getting smaller for your king.",
                "I expected more resistance. There is still time to surprise me.",
                "Do not mistake patience for mercy.",
            ]
            self.write_output(
                f"QUEEN NYX  ·  {chess.square_name(move.from_square).upper()} → "
                f"{chess.square_name(move.to_square).upper()}\n\nThe Black Queen has completed her move."
            )
            self.black_queen_say(random.choice(queen_lines))
        else:
            extra = f"\n\nNOTICE: {error}" if error else ""
            self.write_output(
                f"STOCKFISH PLAYED: {position.san(move)}\n\nYour turn.{extra}"
            )

        self.save_match_session(opponent_type)
        self.check_for_game_over()

    def analyze(self):
        if self.busy or self.mode == "coach":
            return
        if self.board.is_game_over() or self.custom_winner is not None:
            messagebox.showinfo("Game Over", "The game has ended.")
            return

        self.busy = True
        self.analyze_button.config(state="disabled", text="ANALYZING...")
        self.write_output("Stockfish is calculating...")
        self.analysis_moves = []
        self.analysis_position = None
        self.draw_board()

        position = self.board.copy(stack=True)
        worker = threading.Thread(
            target=self.analyze_position,
            args=(position,),
            daemon=True,
        )
        worker.start()

    @staticmethod
    def evaluate_local_position(board, perspective):
        """Fast material/placement evaluation used when Stockfish is unavailable."""
        if board.is_checkmate():
            return -100000.0 if board.turn == perspective else 100000.0
        if board.is_stalemate() or board.is_insufficient_material():
            return 0.0

        values = {
            chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 335,
            chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 0,
        }
        total = 0.0
        for square, piece in board.piece_map().items():
            sign = 1 if piece.color == perspective else -1
            file_index = chess.square_file(square)
            rank_index = chess.square_rank(square)
            relative_rank = rank_index if piece.color == chess.WHITE else 7 - rank_index
            center_distance = abs(3.5 - file_index) + abs(3.5 - rank_index)
            center_bonus = max(0.0, 7.0 - center_distance)
            score = values[piece.piece_type]
            if piece.piece_type in (chess.KNIGHT, chess.BISHOP):
                score += center_bonus * (5 if piece.piece_type == chess.KNIGHT else 3)
            elif piece.piece_type == chess.PAWN:
                score += relative_rank * 7
                if file_index in (3, 4):
                    score += 8
            elif piece.piece_type == chess.ROOK:
                score += relative_rank * 1.5
            total += sign * score

        # A small king-safety penalty discourages leaving the king exposed.
        for color in (chess.WHITE, chess.BLACK):
            king_square = board.king(color)
            if king_square is not None and board.is_attacked_by(not color, king_square):
                total += (-45 if color == perspective else 45)
        if board.is_check():
            total += -35 if board.turn == perspective else 35
        return total

    def local_candidate_analysis(self, position):
        """Return the best three moves after a shallow opponent-response check."""
        perspective = position.turn
        scored = []
        for move in list(position.legal_moves):
            after = position.copy(stack=False)
            after.push(move)
            if after.is_checkmate():
                score = 100000.0
            else:
                score_now = self.evaluate_local_position(after, perspective)
                replies = list(after.legal_moves)
                if replies:
                    # Looking at a bounded subset keeps the UI snappy on older PCs.
                    if len(replies) > 18:
                        replies = random.sample(replies, 18)
                    worst_reply = float("inf")
                    for reply in replies:
                        response = after.copy(stack=False)
                        response.push(reply)
                        value = self.evaluate_local_position(response, perspective)
                        if value < worst_reply:
                            worst_reply = value
                    score = 0.30 * score_now + 0.70 * worst_reply
                else:
                    score = score_now
            scored.append((score, move))

        scored.sort(key=lambda item: item[0], reverse=True)
        best_moves = [item[1] for item in scored[:3]]
        lines = [
            "TOP 3 CANDIDATE MOVES  ·  LOCAL ANALYSIS",
            "==========================================",
            "Stockfish is not connected. These are quick local evaluations, not engine-depth analysis.",
            "",
        ]
        for index, (score, move) in enumerate(scored[:3], start=1):
            lines.extend([
                f"OPTION {index}  ·  {chess.square_name(move.from_square).upper()} → {chess.square_name(move.to_square).upper()}",
                f"Notation: {position.san(move)}",
                f"Static score: {score / 100:+.2f} pawns",
                "------------------------------------------",
            ])
        if not best_moves:
            lines.append("No legal moves are available in this position.")
        return "\n".join(lines), best_moves

    def analyze_position(self, position):
        try:
            if self.engine is None:
                output, best_moves = self.local_candidate_analysis(position)
            else:
                with self.engine_lock:
                    self.configure_engine_strength("EXPERT")
                    move_count = min(3, position.legal_moves.count())
                    results = self.engine.analyse(
                        position,
                        chess.engine.Limit(time=0.35),
                        multipv=move_count,
                    )
                if isinstance(results, dict):
                    results = [results]

                best_moves = []
                lines = ["TOP 3 BEST MOVES", "==============================", ""]
                for index, result in enumerate(results, start=1):
                    if not result.get("pv"):
                        continue
                    move = result["pv"][0]
                    best_moves.append(move)
                    score = result["score"].pov(position.turn)
                    if score.is_mate():
                        mate_in = score.mate()
                        evaluation = "MATE" if mate_in is None else f"MATE IN {abs(mate_in)}"
                    else:
                        evaluation = f"{score.score() / 100:+.2f}"
                    lines.extend([
                        f"OPTION {index}",
                        f"{chess.square_name(move.from_square).upper()} → {chess.square_name(move.to_square).upper()}",
                        f"Evaluation: {evaluation}",
                        f"Notation: {position.san(move)}",
                        "------------------------------", "",
                    ])
                if not best_moves:
                    output, best_moves = self.local_candidate_analysis(position)
                    output = "STOCKFISH RETURNED NO LINES. LOCAL ANALYSIS USED.\n\n" + output
                else:
                    output = "\n".join(lines)

            self.root.after(
                0, self.finish_analysis, output, None, best_moves, position,
            )
        except Exception as error:
            # If Stockfish crashes mid-analysis, recover automatically with the
            # local evaluator rather than leaving Assistant mode stuck disabled.
            try:
                output, best_moves = self.local_candidate_analysis(position)
                output = f"ENGINE FALLBACK  ·  {error}\n\n{output}"
                self.root.after(
                    0, self.finish_analysis, output, None, best_moves, position,
                )
            except Exception as fallback_error:
                try:
                    self.root.after(
                        0, self.finish_analysis,
                        f"Analysis failed:\n\n{error}\n\nLocal fallback: {fallback_error}",
                        str(fallback_error),
                    )
                except tk.TclError:
                    pass

    def finish_analysis(self, result_text, error, best_moves=None, position=None):
        if self.closing:
            return
        self.busy = False
        self.analysis_moves = best_moves or []
        self.analysis_position = position.copy(stack=False) if position else None
        self.analyze_button.config(
            state="normal", text="ANALYZE POSITION  \u2192"
        )
        self.write_output(result_text)
        self.draw_board()
        if error:
            messagebox.showerror("Analysis error", error)

    # ============================================================
    # GHOST PIECES + MOVE DOTS
    # ============================================================

    def draw_analysis_moves(self):
        if not self.analysis_moves or self.analysis_position is None:
            return
        opacities = (0.80, 0.44, 0.28)
        bx, by, size = self.board_x, self.board_y, self.square_size

        for index, move in enumerate(self.analysis_moves[:3]):
            piece = self.analysis_position.piece_at(move.from_square)
            if piece is None:
                continue
            col, row = self.square_to_screen(move.to_square)
            x = bx + col * size + size / 2
            y = by + row * size + size / 2
            base = self.board_light if (row + col) % 2 == 0 else self.board_dark
            square_color = self.shade_color(base, 0.0)
            if piece.color == chess.WHITE:
                piece_color, shadow = "#FFFFFF", "#333333"
            else:
                piece_color, shadow = "#171717", "#FFFFFF"
            opacity = opacities[index]
            fill = self.blend_colors(piece_color, square_color, opacity)
            shadow_fill = self.blend_colors(shadow, square_color, opacity * 0.45)
            symbol = PIECES[piece.piece_type]
            font = ("Segoe UI Symbol", 49)
            self.canvas.create_text(
                x + 1.5, y + 2, text=symbol, font=font, fill=shadow_fill
            )
            self.canvas.create_text(
                x, y, text=symbol, font=font, fill=fill
            )

    @staticmethod
    def blend_colors(foreground, background, opacity):
        fg = tuple(int(foreground[i:i + 2], 16) for i in (1, 3, 5))
        bg = tuple(int(background[i:i + 2], 16) for i in (1, 3, 5))
        vals = [int(bg[i] * (1 - opacity) + fg[i] * opacity) for i in range(3)]
        return "#%02x%02x%02x" % tuple(vals)

    def draw_move_dots(self):
        # Keep destination dots visible during drag-and-drop as a live guide.
        if self.selected is None:
            return
        bx, by, s = self.board_x, self.board_y, self.square_size
        for move in self.board.legal_moves:
            if move.from_square != self.selected:
                continue
            col, row = self.square_to_screen(move.to_square)
            cx, cy = bx + col * s + s // 2, by + row * s + s // 2
            if self.board.is_capture(move):
                self.canvas.create_oval(
                    cx - 27, cy - 27, cx + 27, cy + 27,
                    outline="#AEB6C2", width=4,
                )
            else:
                self.canvas.create_oval(
                    cx - 7, cy - 7, cx + 7, cy + 7,
                    fill="#AEB6C2", outline="",
                )

    # ============================================================
    # GAME STATE / CONTROLS
    # ============================================================

    def write_output(self, text):
        if not hasattr(self, "output"):
            return
        self.output.config(state="normal")
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, text)
        self.output.config(state="normal")

    def offer_draw(self):
        """Bot accepts 100%; GPT rejects 100% and taunts the player."""
        if self.mode not in ("bot", "gpt", "black_queen") or self.busy or self.game_over_screen_shown:
            return

        if self.mode == "bot":
            self.force_draw_reason = "DRAW BY AGREEMENT"
            self.write_output(
                "DRAW OFFER ACCEPTED\n\n"
                "Stockfish accepts your offer. The game is officially a draw."
            )
            self.status.config(text="DRAW AGREED", fg=ACCENT)
            self.primary_game_button.config(state="disabled")
            self.root.after(180, self.show_game_over_screen)
            return

        if self.mode == "black_queen":
            taunt = random.choice([
                "A draw? The throne has not even been threatened.",
                "I did not come this far to share a crown.",
                "No. Earn the draw on the board.",
            ])
            self.black_queen_say(taunt)
            self.status.config(text="QUEEN NYX REJECTED THE DRAW", fg="#8B4F72")
            self.write_output("DRAW OFFER REJECTED\n\nQueen Nyx refuses the offer.\n\nQUEEN NYX: " + taunt)
            return

        taunts = [
            "Are you scared? We have barely started.",
            "A draw? Already? I thought you came here to play chess.",
            "No deal. You do not get an escape route that easily.",
            "Are you afraid of losing? Because that is what this looks like.",
            "A draw offer? Cute. Make a move and face the consequences.",
            "Absolutely not. I came to win, not to negotiate.",
            "You want a draw now? Is the position making you nervous?",
            "Denied. Keep your hands on the pieces, not the exit door.",
            "Scared already? My king has not even broken a sweat.",
            "Nope. You asked for mercy. I do not have that feature.",
        ]
        taunt = random.choice(taunts)
        self.gpt_say(taunt)
        self.status.config(text="GPT REJECTED THE DRAW", fg="#FF8192")
        self.write_output(
            "DRAW OFFER REJECTED\n\n"
            "GPT refuses every draw offer.\n\n"
            "GPT: " + taunt
        )

    def new_game(self):
        if self.busy:
            return
        if self.mode in ("bot", "gpt", "black_queen"):
            self.match_sessions.pop(self.mode, None)
        self._rating_request_id += 1
        if self.game_over_window is not None:
            self.close_game_over_screen(self.game_over_window)
        self.board.reset()
        self.reset_clocks()
        self.selected = None
        self.last_move = None
        self.last_move_rating = None
        self.clear_suggestions()
        self.custom_winner = None
        self.game_over_screen_shown = False
        self.bot_thinking = False
        self.force_draw_reason = None
        self.rating_updated = False
        self.difficulty_locked = False
        self.active_game_difficulty = self.difficulty.get()
        self._gpt_turn_count = 0
        self._gpt_last_cheat_turn = -999
        self._gpt_last_cheated = False
        self.engine_game_token = getattr(self, "engine_game_token", 0) + 1
        if self.mode == "black_queen":
            self.reset_black_queen_outfit()
        if self.mode in ("bot", "gpt", "black_queen"):
            self.primary_game_button.config(state="normal", text="REMISE", command=self.offer_draw)
            self.difficulty_menu.config(state="normal")
        if self.mode == "coach":
            self.coach_stage = 0
            self.show_coach_lesson()
        elif self.mode in ("bot", "gpt", "black_queen"):
            self.create_opponent_profile(self.mode)
            self.write_output("NEW GAME\n\nA fresh game has started.")
        else:
            self.write_output("NEW GAME\n\nA fresh game has started.")
        self.refresh_match_profiles()
        self.draw_board()
        if self.mode in ("bot", "gpt", "black_queen"):
            self.save_match_session(self.mode)

    def undo_move(self):
        if self.busy or not self.board.move_stack:
            return
        self._rating_request_id += 1
        if self.mode in ("bot", "gpt", "black_queen"):
            self.board.pop()
            if self.board.move_stack:
                self.board.pop()
        else:
            self.board.pop()
        self.last_move = self.board.peek() if self.board.move_stack else None
        self.last_move_rating = None
        self.selected = None
        self.clear_suggestions()
        self.custom_winner = None
        self.force_draw_reason = None
        self.game_over_screen_shown = False
        if self.game_over_window is not None:
            self.close_game_over_screen(self.game_over_window)
        self.write_output("Last move undone.")
        self.draw_board()
        if self.mode in ("bot", "gpt", "black_queen"):
            self.save_match_session(self.mode)

    def clear_suggestions(self):
        self.arrow_source = None
        self.arrow_moves = []
        self.arrow_annotations = []
        self.analysis_moves = []
        self.analysis_position = None

    def close(self):
        self.stop_talking_sound()
        if getattr(self, "_ai_poll_job", None):
            try:
                self.root.after_cancel(self._ai_poll_job)
            except tk.TclError:
                pass
            self._ai_poll_job = None
        if getattr(self, "_mascot_animation_job", None):
            try:
                self.root.after_cancel(self._mascot_animation_job)
            except tk.TclError:
                pass
            self._mascot_animation_job = None

        self.closing = True
        if self.clock_job is not None:
            try:
                self.root.after_cancel(self.clock_job)
            except tk.TclError:
                pass
            self.clock_job = None
        try:
            if self.online_ws is not None:
                self.online_ws.close()
        except Exception:
            pass
        if self.check_animation_job is not None:
            try:
                self.root.after_cancel(self.check_animation_job)
            except tk.TclError:
                pass
            self.check_animation_job = None
        try:
            if self.game_over_window is not None:
                self.game_over_window.destroy()
        except tk.TclError:
            pass
        try:
            if self.engine is not None:
                self.engine.quit()
        except Exception:
            pass
        if pygame is not None:
            try:
                if pygame.mixer.get_init():
                    pygame.mixer.fadeout(100)
                    pygame.mixer.quit()
            except Exception:
                pass
        self.root.destroy()


def main():
    root = tk.Tk()
    app = ChessAssistant(root)
    if not app.closing:
        root.mainloop()


if __name__ == "__main__":
    main()
