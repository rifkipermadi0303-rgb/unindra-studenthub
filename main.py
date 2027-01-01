import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import sqlite3
from pathlib import Path
from datetime import datetime

# =========================================================
# CONFIGURATION
# =========================================================

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "unindra_studenthub.db"
LOGO_PATH = BASE_DIR / "logo_unindra.png"

NAVY = "#14243A"
NAVY2 = "#203A59"
BLUE = "#4778E8"
BLUE_DARK = "#315DC0"
BG = "#F3F6FC"
WHITE = "#FFFFFF"
TEXT = "#1E2B40"
MUTED = "#8995A8"
GREEN = "#18A57B"
ORANGE = "#EBA344"
PURPLE = "#8868D9"
RED = "#E05260"
BORDER = "#E7ECF4"
MINT = "#56C9B0"

FONT = "Segoe UI"


# =========================================================
# DATABASE
# =========================================================

class Database:

    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = sqlite3.Row
        self.setup()

    def setup(self):

        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS mahasiswa (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                npm TEXT UNIQUE NOT NULL,
                nama TEXT NOT NULL,
                prodi TEXT NOT NULL,
                kelas TEXT NOT NULL,
                tanggal_input TEXT NOT NULL,
                status TEXT DEFAULT 'Aktif'
            )
        """)

        self.conn.commit()

    def get_all(self, keyword=""):

        key = f"%{keyword}%"

        return self.conn.execute("""
            SELECT * FROM mahasiswa
            WHERE npm LIKE ?
            OR nama LIKE ?
            OR prodi LIKE ?
            OR kelas LIKE ?
            ORDER BY id DESC
        """, (key, key, key, key)).fetchall()

    def statistics(self):

        return self.conn.execute("""
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN status='Aktif' THEN 1 ELSE 0 END) AS aktif,
                SUM(CASE WHEN status='Cuti' THEN 1 ELSE 0 END) AS cuti,
                SUM(CASE WHEN status='Lulus' THEN 1 ELSE 0 END) AS lulus
            FROM mahasiswa
        """).fetchone()

    def prodi_statistics(self):

        return self.conn.execute("""
            SELECT prodi, COUNT(*) AS jumlah
            FROM mahasiswa
            GROUP BY prodi
            ORDER BY jumlah DESC
            LIMIT 6
        """).fetchall()

    def add(self, npm, nama, prodi, kelas, status):

        self.conn.execute("""
            INSERT INTO mahasiswa
            (npm, nama, prodi, kelas, status, tanggal_input)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            npm, nama, prodi, kelas, status,
            datetime.now().strftime("%d-%m-%Y")
        ))

        self.conn.commit()

    def update(self, sid, npm, nama, prodi, kelas, status):

        self.conn.execute("""
            UPDATE mahasiswa
            SET npm=?, nama=?, prodi=?, kelas=?, status=?
            WHERE id=?
        """, (npm, nama, prodi, kelas, status, sid))

        self.conn.commit()

    def delete(self, sid):

        self.conn.execute(
            "DELETE FROM mahasiswa WHERE id=?",
            (sid,)
        )

        self.conn.commit()

    def close(self):
        self.conn.close()


# =========================================================
# LOGIN SCREEN
# =========================================================

class LoginScreen:

    def __init__(self, root):

        self.root = root

        self.root.title("UNINDRA STUDENTHUB PRO")
        self.root.geometry("1100x700")
        self.root.minsize(850, 600)
        self.root.configure(fg_color=BG)

        self.show_password = False

        self.build()

    def build(self):

        for widget in self.root.winfo_children():
            widget.destroy()

        main = ctk.CTkFrame(
            self.root,
            fg_color=WHITE,
            corner_radius=0
        )
        main.pack(fill="both", expand=True)

        # LEFT PANEL

        left = ctk.CTkFrame(
            main,
            width=480,
            fg_color=NAVY,
            corner_radius=0
        )

        left.pack(side="left", fill="both")
        left.pack_propagate(False)

        # BRAND

        brand = ctk.CTkFrame(
            left,
            fg_color="transparent"
        )
        brand.pack(anchor="nw", padx=40, pady=40)

        logo_box = ctk.CTkFrame(
            brand,
            width=65,
            height=65,
            corner_radius=17,
            fg_color=WHITE
        )

        logo_box.pack(side="left")
        logo_box.pack_propagate(False)

        self.logo_image = None

        logo_label = ctk.CTkLabel(
            logo_box,
            text="U",
            text_color=BLUE,
            font=(FONT, 30, "bold")
        )
        logo_label.pack(expand=True)

        try:
            from PIL import Image

            if LOGO_PATH.exists():

                image = Image.open(LOGO_PATH)

                self.logo_image = ctk.CTkImage(
                    light_image=image,
                    dark_image=image,
                    size=(55, 55)
                )

                logo_label.configure(
                    image=self.logo_image,
                    text=""
                )

        except Exception:
            pass

        brand_text = ctk.CTkFrame(
            brand,
            fg_color="transparent"
        )
        brand_text.pack(side="left", padx=14)

        ctk.CTkLabel(
            brand_text,
            text="UNINDRA",
            font=(FONT, 21, "bold"),
            text_color=WHITE
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand_text,
            text="STUDENTHUB PRO",
            font=(FONT, 10, "bold"),
            text_color="#AFC2DC"
        ).pack(anchor="w")

        # HERO

        hero = ctk.CTkFrame(
            left,
            fg_color="transparent"
        )

        hero.pack(
            anchor="w",
            padx=45,
            pady=(95, 0)
        )

        ctk.CTkLabel(
            hero,
            text="ACADEMIC MANAGEMENT SYSTEM",
            font=(FONT, 10, "bold"),
            text_color=MINT
        ).pack(anchor="w")

        ctk.CTkLabel(
            hero,
            text="Manage Your\nAcademic Data",
            font=(FONT, 34, "bold"),
            text_color=WHITE,
            justify="left"
        ).pack(anchor="w", pady=15)

        ctk.CTkLabel(
            hero,
            text="Sistem informasi pengelolaan data\nmahasiswa Universitas Indraprasta PGRI.",
            font=(FONT, 13),
            text_color="#C0CDDF",
            justify="left"
        ).pack(anchor="w")

        # DECORATION

        decoration = ctk.CTkFrame(
            left,
            fg_color="#203C5D",
            corner_radius=22,
            width=360,
            height=75
        )

        decoration.pack(anchor="w", padx=45, pady=40)
        decoration.pack_propagate(False)

        ctk.CTkLabel(
            decoration,
            text="✦   SMART CAMPUS MANAGEMENT",
            font=(FONT, 11, "bold"),
            text_color=WHITE
        ).pack(expand=True)

        ctk.CTkLabel(
            left,
            text="UNIVERSITAS INDRAPRASTA PGRI",
            font=(FONT, 9, "bold"),
            text_color="#8DA3BF"
        ).pack(side="bottom", pady=30)

        # RIGHT PANEL

        right = ctk.CTkFrame(
            main,
            fg_color=WHITE,
            corner_radius=0
        )

        right.pack(side="left", fill="both", expand=True)

        form = ctk.CTkFrame(
            right,
            fg_color="transparent",
            width=380
        )

        form.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        ctk.CTkLabel(
            form,
            text="Welcome Back!",
            font=(FONT, 29, "bold"),
            text_color=NAVY
        ).pack(anchor="w")

        ctk.CTkLabel(
            form,
            text="Login untuk mengakses sistem administrator.",
            font=(FONT, 11),
            text_color=MUTED
        ).pack(anchor="w", pady=(5, 35))

        ctk.CTkLabel(
            form,
            text="USERNAME",
            font=(FONT, 10, "bold"),
            text_color=TEXT
        ).pack(anchor="w", pady=(0, 8))

        self.username = ctk.CTkEntry(
            form,
            width=370,
            height=50,
            corner_radius=12,
            border_color=BORDER,
            fg_color="#F8FAFD",
            placeholder_text="Masukkan username"
        )

        self.username.pack()

        ctk.CTkLabel(
            form,
            text="PASSWORD",
            font=(FONT, 10, "bold"),
            text_color=TEXT
        ).pack(anchor="w", pady=(22, 8))

        password_frame = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )

        password_frame.pack(fill="x")

        self.password = ctk.CTkEntry(
            password_frame,
            width=315,
            height=50,
            corner_radius=12,
            border_color=BORDER,
            fg_color="#F8FAFD",
            placeholder_text="Masukkan password",
            show="●"
        )

        self.password.pack(side="left")

        self.eye_button = ctk.CTkButton(
            password_frame,
            text="◉",
            width=45,
            height=50,
            corner_radius=10,
            fg_color="#EDF2FA",
            text_color=NAVY,
            hover_color="#DCE6F5",
            command=self.toggle_password
        )

        self.eye_button.pack(side="left", padx=7)

        self.login_button = ctk.CTkButton(
            form,
            text="MASUK KE DASHBOARD   →",
            width=370,
            height=52,
            corner_radius=12,
            fg_color=BLUE,
            hover_color=BLUE_DARK,
            font=(FONT, 12, "bold"),
            command=self.login
        )

        self.login_button.pack(pady=(30, 20))

        ctk.CTkLabel(
            form,
            text="UNINDRA STUDENTHUB PRO © 2026",
            font=(FONT, 9),
            text_color=MUTED
        ).pack()

        self.username.bind(
            "<Return>",
            lambda event: self.password.focus()
        )

        self.password.bind(
            "<Return>",
            lambda event: self.login()
        )

        self.username.focus()

    def toggle_password(self):

        self.show_password = not self.show_password

        self.password.configure(
            show="" if self.show_password else "●"
        )

    def login(self):

        username = self.username.get().strip()
        password = self.password.get()

        # DEFAULT ACCOUNT
        ADMIN_USERNAME = "admin"
        ADMIN_PASSWORD = "admin123"

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:

            for widget in self.root.winfo_children():
                widget.destroy()

            StudentHub(self.root)

        else:

            messagebox.showerror(
                "Login Gagal",
                "Username atau password salah!"
            )

            self.password.delete(0, "end")
            self.password.focus()


# =========================================================
# MAIN APPLICATION
# =========================================================

class StudentHub:

    def __init__(self, root):

        self.root = root
        self.db = Database()

        self.selected_id = None
        self.nav_buttons = {}
        self.current_page = None

        self.root.title("UNINDRA STUDENTHUB PRO")
        self.root.geometry("1350x850")
        self.root.minsize(1050, 700)

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close
        )

        self.build_layout()
        self.show_dashboard()

    # =====================================================
    # MAIN LAYOUT
    # =====================================================

    def build_layout(self):

        self.sidebar = ctk.CTkFrame(
            self.root,
            width=245,
            corner_radius=0,
            fg_color=NAVY
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        self.main_area = ctk.CTkFrame(
            self.root,
            fg_color=BG,
            corner_radius=0
        )

        self.main_area.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.build_sidebar()
        self.build_header()

        self.content = ctk.CTkFrame(
            self.main_area,
            fg_color=BG,
            corner_radius=0
        )

        self.content.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(15, 20)
        )

    # =====================================================
    # SIDEBAR
    # =====================================================

    def build_sidebar(self):

        brand = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )

        brand.pack(
            fill="x",
            padx=20,
            pady=28
        )

        logo_box = ctk.CTkFrame(
            brand,
            width=52,
            height=52,
            fg_color=WHITE,
            corner_radius=14
        )

        logo_box.pack(side="left")
        logo_box.pack_propagate(False)

        self.sidebar_logo = None

        logo_label = ctk.CTkLabel(
            logo_box,
            text="U",
            text_color=BLUE,
            font=(FONT, 25, "bold")
        )

        logo_label.pack(expand=True)

        try:
            from PIL import Image

            if LOGO_PATH.exists():

                image = Image.open(LOGO_PATH)

                self.sidebar_logo = ctk.CTkImage(
                    light_image=image,
                    dark_image=image,
                    size=(45, 45)
                )

                logo_label.configure(
                    image=self.sidebar_logo,
                    text=""
                )

        except Exception:
            pass

        brand_text = ctk.CTkFrame(
            brand,
            fg_color="transparent"
        )

        brand_text.pack(side="left", padx=10)

        ctk.CTkLabel(
            brand_text,
            text="UNINDRA",
            font=(FONT, 14, "bold"),
            text_color=WHITE
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand_text,
            text="STUDENTHUB PRO",
            font=(FONT, 8, "bold"),
            text_color="#AFC2DC"
        ).pack(anchor="w")

        ctk.CTkLabel(
            self.sidebar,
            text="MAIN MENU",
            font=(FONT, 9, "bold"),
            text_color="#8097B5"
        ).pack(anchor="w", padx=23, pady=(25, 12))

        self.nav_button(
            "▦",
            "Dashboard",
            self.show_dashboard
        )

        self.nav_button(
            "▤",
            "Data Mahasiswa",
            self.show_students
        )

        self.nav_button(
            "＋",
            "Tambah Mahasiswa",
            self.new_student
        )

        ctk.CTkFrame(
            self.sidebar,
            height=1,
            fg_color="#354A65"
        ).pack(fill="x", padx=20, pady=25)

        ctk.CTkLabel(
            self.sidebar,
            text="UNIVERSITAS\nINDRAPRASTA PGRI",
            font=(FONT, 10, "bold"),
            text_color="#D3DEED",
            justify="left"
        ).pack(anchor="w", padx=22)

        ctk.CTkLabel(
            self.sidebar,
            text="Academic Management System",
            font=(FONT, 8),
            text_color="#8299B7"
        ).pack(anchor="w", padx=22, pady=7)

        logout = ctk.CTkButton(
            self.sidebar,
            text="⇥   LOGOUT",
            height=43,
            corner_radius=10,
            fg_color="#263D5A",
            hover_color="#3D5270",
            text_color=WHITE,
            font=(FONT, 10, "bold"),
            command=self.logout
        )

        logout.pack(
            side="bottom",
            fill="x",
            padx=17,
            pady=(5, 25)
        )

        ctk.CTkLabel(
            self.sidebar,
            text="UNINDRA STUDENTHUB © 2026",
            font=(FONT, 8),
            text_color="#8299B7"
        ).pack(side="bottom", pady=12)

    def nav_button(self, icon, name, command):

        button = ctk.CTkButton(
            self.sidebar,
            text=f"{icon}    {name}",
            height=48,
            corner_radius=10,
            fg_color="transparent",
            hover_color=NAVY2,
            text_color="#D3DEED",
            font=(FONT, 11),
            anchor="w",
            command=lambda: self.navigate(name, command)
        )

        button.pack(
            fill="x",
            padx=12,
            pady=4
        )

        self.nav_buttons[name] = button

    def navigate(self, name, command):

        for menu, button in self.nav_buttons.items():

            button.configure(
                fg_color=BLUE if menu == name else "transparent",
                text_color=WHITE,
                font=(
                    FONT,
                    11,
                    "bold" if menu == name else "normal"
                )
            )

        command()

    # =====================================================
    # HEADER
    # =====================================================

    def build_header(self):

        header = ctk.CTkFrame(
            self.main_area,
            height=80,
            fg_color=WHITE,
            corner_radius=0
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        self.page_title = ctk.CTkLabel(
            header,
            text="Dashboard",
            font=(FONT, 21, "bold"),
            text_color=NAVY
        )

        self.page_title.pack(
            side="left",
            padx=28
        )

        right = ctk.CTkFrame(
            header,
            fg_color="transparent"
        )

        right.pack(side="right", padx=28)

        ctk.CTkLabel(
            right,
            text="ADMINISTRATOR",
            font=(FONT, 10, "bold"),
            text_color=BLUE
        ).pack(anchor="e")

        ctk.CTkLabel(
            right,
            text=datetime.now().strftime("%d %B %Y"),
            font=(FONT, 9),
            text_color=MUTED
        ).pack(anchor="e", pady=3)

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    # =====================================================
    # REUSABLE CARD
    # =====================================================

    def stat_card(self, parent, title, value, subtitle, color, icon):

        card = ctk.CTkFrame(
            parent,
            fg_color=WHITE,
            corner_radius=16,
            border_width=1,
            border_color=BORDER
        )

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=6
        )

        top = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )

        top.pack(
            fill="x",
            padx=16,
            pady=(17, 8)
        )

        icon_box = ctk.CTkFrame(
            top,
            width=43,
            height=43,
            corner_radius=12,
            fg_color=color
        )

        icon_box.pack(side="right")
        icon_box.pack_propagate(False)

        ctk.CTkLabel(
            icon_box,
            text=icon,
            font=(FONT, 19, "bold"),
            text_color=WHITE
        ).pack(expand=True)

        ctk.CTkLabel(
            card,
            text=title,
            font=(FONT, 10, "bold"),
            text_color=MUTED
        ).pack(anchor="w", padx=17)

        ctk.CTkLabel(
            card,
            text=str(value),
            font=(FONT, 30, "bold"),
            text_color=NAVY
        ).pack(anchor="w", padx=17, pady=3)

        ctk.CTkLabel(
            card,
            text=subtitle,
            font=(FONT, 9),
            text_color=color
        ).pack(anchor="w", padx=17, pady=(0, 17))

    # =====================================================
    # DASHBOARD
    # =====================================================

    def show_dashboard(self):

        self.current_page = "dashboard"
        self.page_title.configure(text="Dashboard")
        self.clear_content()

        stats = self.db.statistics()

        total = stats["total"] or 0
        aktif = stats["aktif"] or 0
        cuti = stats["cuti"] or 0
        lulus = stats["lulus"] or 0

        # WELCOME BANNER

        banner = ctk.CTkFrame(
            self.content,
            height=145,
            corner_radius=18,
            fg_color=BLUE
        )

        banner.pack(fill="x", pady=(0, 20))
        banner.pack_propagate(False)

        banner_text = ctk.CTkFrame(
            banner,
            fg_color="transparent"
        )

        banner_text.pack(
            side="left",
            padx=25,
            pady=22
        )

        ctk.CTkLabel(
            banner_text,
            text="WELCOME BACK, ADMINISTRATOR!",
            font=(FONT, 10, "bold"),
            text_color="#DCE7FF"
        ).pack(anchor="w")

        ctk.CTkLabel(
            banner_text,
            text="Kelola Data Mahasiswa\nDengan Lebih Mudah.",
            font=(FONT, 21, "bold"),
            text_color=WHITE,
            justify="left"
        ).pack(anchor="w", pady=5)

        ctk.CTkLabel(
            banner,
            text="UNINDRA\nSTUDENTHUB",
            font=(FONT, 24, "bold"),
            text_color="#DCE7FF",
            justify="center"
        ).pack(side="right", padx=35)

        # STATISTICS

        cards = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        cards.pack(fill="x", pady=(0, 20))

        self.stat_card(
            cards,
            "TOTAL MAHASISWA",
            total,
            "Seluruh mahasiswa",
            BLUE,
            "♙"
        )

        self.stat_card(
            cards,
            "MAHASISWA AKTIF",
            aktif,
            "Status aktif",
            GREEN,
            "✓"
        )

        self.stat_card(
            cards,
            "MAHASISWA CUTI",
            cuti,
            "Status cuti",
            ORANGE,
            "◷"
        )

        self.stat_card(
            cards,
            "MAHASISWA LULUS",
            lulus,
            "Status lulus",
            PURPLE,
            "★"
        )

        # CHART AREA

        chart_area = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        chart_area.pack(
            fill="both",
            expand=True
        )

        donut_box = ctk.CTkFrame(
            chart_area,
            fg_color=WHITE,
            corner_radius=16,
            border_width=1,
            border_color=BORDER
        )

        donut_box.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 8)
        )

        bar_box = ctk.CTkFrame(
            chart_area,
            fg_color=WHITE,
            corner_radius=16,
            border_width=1,
            border_color=BORDER
        )

        bar_box.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(8, 0)
        )

        ctk.CTkLabel(
            donut_box,
            text="Student Status Overview",
            font=(FONT, 13, "bold"),
            text_color=NAVY
        ).pack(anchor="w", padx=18, pady=15)

        self.draw_donut(
            donut_box,
            [aktif, cuti, lulus],
            total
        )

        legend = ctk.CTkFrame(
            donut_box,
            fg_color="transparent"
        )

        legend.pack(pady=10)

        for name, value, color in [
            ("Aktif", aktif, GREEN),
            ("Cuti", cuti, ORANGE),
            ("Lulus", lulus, PURPLE)
        ]:

            ctk.CTkLabel(
                legend,
                text=f"● {name}: {value}",
                text_color=color,
                font=(FONT, 9, "bold")
            ).pack(side="left", padx=8)

        ctk.CTkLabel(
            bar_box,
            text="Mahasiswa Berdasarkan Prodi",
            font=(FONT, 13, "bold"),
            text_color=NAVY
        ).pack(anchor="w", padx=18, pady=15)

        self.draw_bars(bar_box)

        # RECENT STUDENTS

        recent = ctk.CTkFrame(
            self.content,
            fg_color=WHITE,
            corner_radius=16,
            border_width=1,
            border_color=BORDER
        )

        recent.pack(fill="x", pady=(18, 0))

        ctk.CTkLabel(
            recent,
            text="Mahasiswa Terbaru",
            font=(FONT, 12, "bold"),
            text_color=NAVY
        ).pack(anchor="w", padx=18, pady=12)

        rows = self.db.get_all()[:3]

        if not rows:

            ctk.CTkLabel(
                recent,
                text="Belum ada data mahasiswa.",
                text_color=MUTED,
                font=(FONT, 10)
            ).pack(anchor="w", padx=18, pady=10)

        for row in rows:

            ctk.CTkLabel(
                recent,
                text=f'{row["npm"]}     •     {row["nama"]}     •     {row["prodi"]}',
                text_color=MUTED,
                font=(FONT, 10)
            ).pack(anchor="w", padx=18, pady=5)

    # =====================================================
    # DONUT CHART
    # =====================================================

    def draw_donut(self, parent, values, total):

        canvas = tk.Canvas(
            parent,
            width=260,
            height=195,
            bg=WHITE,
            highlightthickness=0
        )

        canvas.pack(pady=5)

        colors = [GREEN, ORANGE, PURPLE]

        if total == 0:

            canvas.create_oval(
                55, 10, 205, 160,
                outline="#E7ECF4",
                width=24
            )

        else:

            start = 90

            for value, color in zip(values, colors):

                if value <= 0:
                    continue

                extent = -360 * value / total

                canvas.create_arc(
                    55, 10, 205, 160,
                    start=start,
                    extent=extent,
                    style="arc",
                    outline=color,
                    width=24
                )

                start += extent

        canvas.create_text(
            130, 78,
            text=str(total),
            fill=NAVY,
            font=(FONT, 25, "bold")
        )

        canvas.create_text(
            130, 105,
            text="Mahasiswa",
            fill=MUTED,
            font=(FONT, 9)
        )

    # =====================================================
    # BAR CHART
    # =====================================================

    def draw_bars(self, parent):

        rows = self.db.prodi_statistics()

        canvas = tk.Canvas(
            parent,
            height=215,
            bg=WHITE,
            highlightthickness=0
        )

        canvas.pack(fill="x", padx=12, pady=5)

        if not rows:

            canvas.create_text(
                200, 100,
                text="Belum ada data mahasiswa",
                fill=MUTED,
                font=(FONT, 10)
            )

            return

        max_value = max(
            row["jumlah"] for row in rows
        ) or 1

        for i, row in enumerate(rows):

            y = 12 + i * 32

            canvas.create_text(
                5, y + 8,
                text=row["prodi"][:17],
                anchor="w",
                fill=MUTED,
                font=(FONT, 8)
            )

            width = 190 * row["jumlah"] / max_value

            canvas.create_rectangle(
                130, y,
                130 + width, y + 17,
                fill=BLUE,
                outline=""
            )

            canvas.create_text(
                135 + width,
                y + 8,
                text=str(row["jumlah"]),
                anchor="w",
                fill=NAVY,
                font=(FONT, 8, "bold")
            )

    # =====================================================
    # STUDENT MANAGEMENT
    # =====================================================

    def show_students(self):

        self.current_page = "students"
        self.page_title.configure(text="Data Mahasiswa")
        self.clear_content()

        self.selected_id = None

        # PAGE TITLE

        ctk.CTkLabel(
            self.content,
            text="Student Management",
            font=(FONT, 22, "bold"),
            text_color=NAVY
        ).pack(anchor="w")

        ctk.CTkLabel(
            self.content,
            text="Kelola seluruh informasi mahasiswa UNINDRA.",
            font=(FONT, 11),
            text_color=MUTED
        ).pack(anchor="w", pady=(4, 17))

        # FORM CARD

        form = ctk.CTkFrame(
            self.content,
            fg_color=WHITE,
            corner_radius=16,
            border_width=1,
            border_color=BORDER
        )

        form.pack(fill="x", pady=(0, 18))

        ctk.CTkLabel(
            form,
            text="✦   FORMULIR DATA MAHASISWA",
            font=(FONT, 13, "bold"),
            text_color=NAVY
        ).pack(anchor="w", padx=20, pady=(18, 14))

        grid = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )

        grid.pack(
            fill="x",
            padx=15
        )

        grid.grid_columnconfigure(
            (1, 3),
            weight=1
        )

        self.entries = {}

        fields = [
            ("NPM", "npm"),
            ("Nama Mahasiswa", "nama"),
            ("Program Studi", "prodi"),
            ("Kelas", "kelas")
        ]

        for i, (label, key) in enumerate(fields):

            row = i // 2
            col = (i % 2) * 2

            ctk.CTkLabel(
                grid,
                text=label,
                font=(FONT, 10, "bold"),
                text_color=MUTED
            ).grid(
                row=row,
                column=col,
                sticky="w",
                padx=8,
                pady=(8, 4)
            )

            entry = ctk.CTkEntry(
                grid,
                height=42,
                corner_radius=9,
                border_color=BORDER,
                fg_color="#F8FAFD",
                placeholder_text=f"Masukkan {label.lower()}"
            )

            entry.grid(
                row=row,
                column=col + 1,
                sticky="ew",
                padx=8,
                pady=(8, 4)
            )

            self.entries[key] = entry

        # STATUS

        ctk.CTkLabel(
            grid,
            text="Status Mahasiswa",
            font=(FONT, 10, "bold"),
            text_color=MUTED
        ).grid(
            row=2,
            column=0,
            sticky="w",
            padx=8,
            pady=(12, 8)
        )

        self.status_var = tk.StringVar(
            value="Aktif"
        )

        self.status_menu = ctk.CTkOptionMenu(
            grid,
            variable=self.status_var,
            values=["Aktif", "Cuti", "Lulus"],
            height=40,
            corner_radius=9,
            fg_color=BLUE,
            button_color=BLUE_DARK,
            button_hover_color=NAVY2,
            font=(FONT, 10)
        )

        self.status_menu.grid(
            row=2,
            column=1,
            sticky="ew",
            padx=8,
            pady=(12, 8)
        )

        # ACTION BUTTONS

        actions = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )

        actions.pack(
            fill="x",
            padx=15,
            pady=18
        )

        ctk.CTkButton(
            actions,
            text="＋ Tambah Data",
            width=135,
            height=40,
            corner_radius=9,
            fg_color=GREEN,
            hover_color="#12815F",
            font=(FONT, 10, "bold"),
            command=self.add_student
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions,
            text="✎ Simpan Perubahan",
            width=155,
            height=40,
            corner_radius=9,
            fg_color=BLUE,
            hover_color=BLUE_DARK,
            font=(FONT, 10, "bold"),
            command=self.update_student
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions,
            text="Hapus",
            width=85,
            height=40,
            corner_radius=9,
            fg_color=RED,
            hover_color="#B93B48",
            font=(FONT, 10, "bold"),
            command=self.delete_student
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions,
            text="Bersihkan",
            width=100,
            height=40,
            corner_radius=9,
            fg_color="#718096",
            hover_color="#536174",
            font=(FONT, 10, "bold"),
            command=self.clear_form
        ).pack(side="left", padx=5)

        # TABLE CARD

        table_card = ctk.CTkFrame(
            self.content,
            fg_color=WHITE,
            corner_radius=16,
            border_width=1,
            border_color=BORDER
        )

        table_card.pack(
            fill="both",
            expand=True
        )

        toolbar = ctk.CTkFrame(
            table_card,
            fg_color="transparent"
        )

        toolbar.pack(
            fill="x",
            padx=18,
            pady=15
        )

        ctk.CTkLabel(
            toolbar,
            text="Daftar Mahasiswa",
            font=(FONT, 13, "bold"),
            text_color=NAVY
        ).pack(side="left")

        self.search_var = tk.StringVar()

        self.search_entry = ctk.CTkEntry(
            toolbar,
            width=260,
            height=38,
            corner_radius=9,
            placeholder_text="⌕  Cari NPM / Nama / Prodi...",
            textvariable=self.search_var,
            border_color=BORDER
        )

        self.search_entry.pack(side="right")

        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.refresh_table()
        )

        # TABLE HEADER

        self.table = ctk.CTkScrollableFrame(
            table_card,
            fg_color="#FAFBFE",
            corner_radius=10
        )

        self.table.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(0, 12)
        )

        self.table.grid_columnconfigure(
            0, weight=1
        )

        self.refresh_table()

    # =====================================================
    # TABLE
    # =====================================================

    def refresh_table(self):

        if not hasattr(self, "table"):
            return

        for widget in self.table.winfo_children():
            widget.destroy()

        headers = [
            ("NPM", 0),
            ("NAMA MAHASISWA", 1),
            ("PROGRAM STUDI", 2),
            ("KELAS", 3),
            ("STATUS", 4),
            ("AKSI", 5)
        ]

        header = ctk.CTkFrame(
            self.table,
            fg_color="#EAF0FA",
            corner_radius=8
        )

        header.pack(fill="x", pady=(0, 7))

        for title, col in headers:

            ctk.CTkLabel(
                header,
                text=title,
                font=(FONT, 9, "bold"),
                text_color=NAVY,
                width=105
            ).grid(
                row=0,
                column=col,
                padx=3,
                pady=13,
                sticky="ew"
            )

            header.grid_columnconfigure(
                col,
                weight=1
            )

        keyword = self.search_var.get()

        rows = self.db.get_all(keyword)

        if not rows:

            ctk.CTkLabel(
                self.table,
                text="Belum ada data mahasiswa.",
                font=(FONT, 11),
                text_color=MUTED
            ).pack(pady=35)

            return

        for row in rows:

            self.create_table_row(row)

    def create_table_row(self, row):

        item = ctk.CTkFrame(
            self.table,
            fg_color=WHITE,
            corner_radius=8,
            border_width=1,
            border_color=BORDER
        )

        item.pack(
            fill="x",
            pady=3
        )

        for col in range(6):
            item.grid_columnconfigure(
                col,
                weight=1
            )

        values = [
            row["npm"],
            row["nama"],
            row["prodi"],
            row["kelas"]
        ]

        for col, value in enumerate(values):

            ctk.CTkLabel(
                item,
                text=str(value),
                font=(FONT, 9),
                text_color=TEXT,
                width=105,
                anchor="center"
            ).grid(
                row=0,
                column=col,
                padx=3,
                pady=13,
                sticky="ew"
            )

        status_colors = {
            "Aktif": GREEN,
            "Cuti": ORANGE,
            "Lulus": PURPLE
        }

        status = row["status"] or "Aktif"

        ctk.CTkLabel(
            item,
            text=status,
            font=(FONT, 9, "bold"),
            text_color=status_colors.get(status, MUTED),
            width=105
        ).grid(
            row=0,
            column=4,
            padx=3,
            pady=13
        )

        ctk.CTkButton(
            item,
            text="Pilih",
            width=65,
            height=30,
            corner_radius=7,
            fg_color=BLUE,
            hover_color=BLUE_DARK,
            font=(FONT, 9, "bold"),
            command=lambda sid=row["id"]: self.select_student(sid)
        ).grid(
            row=0,
            column=5,
            padx=5,
            pady=7
        )

    # =====================================================
    # SELECT STUDENT
    # =====================================================

    def select_student(self, sid):

        row = self.db.conn.execute(
            "SELECT * FROM mahasiswa WHERE id=?",
            (sid,)
        ).fetchone()

        if not row:
            return

        self.selected_id = sid

        for key in ["npm", "nama", "prodi", "kelas"]:

            self.entries[key].delete(0, "end")
            self.entries[key].insert(0, row[key])

        self.status_var.set(
            row["status"] or "Aktif"
        )

    # =====================================================
    # FORM DATA
    # =====================================================

    def get_form_data(self):

        data = {
            key: entry.get().strip()
            for key, entry in self.entries.items()
        }

        data["status"] = self.status_var.get()

        if not all(data.values()):

            messagebox.showwarning(
                "Data Belum Lengkap",
                "Silakan isi semua kolom terlebih dahulu."
            )

            return None

        return data

    # =====================================================
    # ADD
    # =====================================================

    def add_student(self):

        data = self.get_form_data()

        if not data:
            return

        try:

            self.db.add(
                data["npm"],
                data["nama"],
                data["prodi"],
                data["kelas"],
                data["status"]
            )

            messagebox.showinfo(
                "Berhasil",
                "Data mahasiswa berhasil ditambahkan."
            )

            self.clear_form()
            self.refresh_table()

        except sqlite3.IntegrityError:

            messagebox.showerror(
                "NPM Duplikat",
                "NPM tersebut sudah terdaftar."
            )

    # =====================================================
    # UPDATE
    # =====================================================

    def update_student(self):

        if not self.selected_id:

            messagebox.showwarning(
                "Pilih Data",
                "Silakan pilih mahasiswa melalui tombol Pilih."
            )

            return

        data = self.get_form_data()

        if not data:
            return

        try:

            self.db.update(
                self.selected_id,
                data["npm"],
                data["nama"],
                data["prodi"],
                data["kelas"],
                data["status"]
            )

            messagebox.showinfo(
                "Berhasil",
                "Data mahasiswa berhasil diperbarui."
            )

            self.clear_form()
            self.refresh_table()

        except sqlite3.IntegrityError:

            messagebox.showerror(
                "NPM Duplikat",
                "NPM sudah digunakan mahasiswa lain."
            )

    # =====================================================
    # DELETE
    # =====================================================

    def delete_student(self):

        if not self.selected_id:

            messagebox.showwarning(
                "Pilih Data",
                "Pilih mahasiswa yang ingin dihapus."
            )

            return

        confirm = messagebox.askyesno(
            "Konfirmasi Hapus",
            "Apakah kamu yakin ingin menghapus data ini?"
        )

        if confirm:

            self.db.delete(self.selected_id)

            self.clear_form()
            self.refresh_table()

            messagebox.showinfo(
                "Berhasil",
                "Data mahasiswa berhasil dihapus."
            )

    # =====================================================
    # CLEAR
    # =====================================================

    def clear_form(self):

        self.selected_id = None

        for entry in self.entries.values():
            entry.delete(0, "end")

        self.status_var.set("Aktif")

    # =====================================================
    # NEW STUDENT
    # =====================================================

    def new_student(self):

        self.navigate(
            "Data Mahasiswa",
            self.show_students
        )

        self.entries["npm"].focus()

    # =====================================================
    # LOGOUT
    # =====================================================

    def logout(self):

        confirm = messagebox.askyesno(
            "Logout",
            "Apakah kamu yakin ingin keluar?"
        )

        if confirm:

            self.db.close()

            LoginScreen(self.root)

            self.root.protocol(
                "WM_DELETE_WINDOW",
                self.root.destroy
            )

    # =====================================================
    # CLOSE
    # =====================================================

    def close(self):

        self.db.close()
        self.root.destroy()


# =========================================================
# RUN
# =========================================================

if __name__ == "__main__":

    root = ctk.CTk()

    app = LoginScreen(root)

    root.mainloop()
