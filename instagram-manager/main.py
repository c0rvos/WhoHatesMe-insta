"""
Instagram Follower Manager — Desktop Application
Built with CustomTkinter for a premium native experience.
"""

import customtkinter as ctk
import threading
import sys
import os
from tkinter import messagebox

# Ensure the project root is in the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.instagram_service import instagram_service


# ──────────────────────────────────────────────
#  Theme & Design Tokens
# ──────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Curated colour palette
COLORS = {
    "bg_dark":           "#0d0f1a",
    "bg_card":           "#161929",
    "bg_card_hover":     "#1c2038",
    "bg_input":          "#1e2235",
    "accent":            "#7c5bf5",
    "accent_hover":      "#9478ff",
    "accent_dim":        "#4a3a8a",
    "success":           "#22c997",
    "success_dim":       "#17805f",
    "danger":            "#f44369",
    "danger_dim":        "#a22e48",
    "warning":           "#f5a623",
    "text_primary":      "#eef0ff",
    "text_secondary":    "#8a8fb5",
    "text_muted":        "#565b7e",
    "border":            "#2a2e4a",
    "selected":          "#7c5bf5",
    "protected":         "#22c997",
    "scrollbar":         "#3a3f65",
    "stat_bg":           "#1e2240",
}

FONT_FAMILY = "Segoe UI"
TITLE_FONT  = (FONT_FAMILY, 28, "bold")
SUB_FONT    = (FONT_FAMILY, 14)
LABEL_FONT  = (FONT_FAMILY, 13)
BODY_FONT   = (FONT_FAMILY, 12)
SMALL_FONT  = (FONT_FAMILY, 11)
STAT_VALUE_FONT = (FONT_FAMILY, 26, "bold")
STAT_LABEL_FONT = (FONT_FAMILY, 11)


class GlassCard(ctk.CTkFrame):
    """A glassmorphism-styled card container."""

    def __init__(self, master, **kwargs):
        # setdefault keeps the styling defaults overridable by callers
        # without raising 'got multiple values for keyword argument'.
        kwargs.setdefault("fg_color", COLORS["bg_card"])
        kwargs.setdefault("corner_radius", 16)
        kwargs.setdefault("border_width", 1)
        kwargs.setdefault("border_color", COLORS["border"])
        super().__init__(master, **kwargs)


class AnimatedButton(ctk.CTkButton):
    """Button with hover colour shift for a lively feel."""

    def __init__(self, master, normal_color, hover_color, **kwargs):
        kwargs.setdefault("fg_color", normal_color)
        kwargs.setdefault("hover_color", hover_color)
        kwargs.setdefault("corner_radius", 12)
        kwargs.setdefault("height", 42)
        kwargs.setdefault("font", (FONT_FAMILY, 13, "bold"))
        super().__init__(master, **kwargs)


# ──────────────────────────────────────────────
#  Main Application Window
# ──────────────────────────────────────────────

class InstagramManagerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # ── Window setup ──
        self.title("Instagram Manager")
        self.geometry("1100x780")
        self.minsize(900, 650)
        self.configure(fg_color=COLORS["bg_dark"])

        # Try to set the window icon
        icon_path = os.path.join(os.path.dirname(__file__), "assets", "icon.ico")
        if os.path.exists(icon_path):
            self.iconbitmap(icon_path)

        # ── State ──
        self.current_username = ""
        self.current_password = ""
        self.selected_users: dict = {}   # pk -> username
        self.non_followers_data: list = []

        # ── Build UI ──
        self._build_container()
        self._build_login_view()
        self._build_twofa_view()
        self._build_main_view()

        # Start on login
        self._show_frame("login")

    # ─────────────── Container ───────────────
    def _build_container(self):
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.frames: dict = {}

    def _register_frame(self, name: str, frame: ctk.CTkFrame):
        self.frames[name] = frame
        frame.grid(row=0, column=0, sticky="nsew")

    def _show_frame(self, name: str):
        self.frames[name].tkraise()

    # ─────────────── Login View ───────────────
    def _build_login_view(self):
        frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self._register_frame("login", frame)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        center = ctk.CTkFrame(frame, fg_color="transparent")
        center.grid(row=0, column=0)

        # Brand header
        brand_frame = ctk.CTkFrame(center, fg_color="transparent")
        brand_frame.pack(pady=(0, 30))

        # Instagram-style gradient text effect (simulate with coloured label)
        ctk.CTkLabel(
            brand_frame,
            text="📱  Instagram Manager",
            font=(FONT_FAMILY, 32, "bold"),
            text_color=COLORS["accent"],
        ).pack()
        ctk.CTkLabel(
            brand_frame,
            text="Gérez vos abonnements Instagram facilement",
            font=SUB_FONT,
            text_color=COLORS["text_secondary"],
        ).pack(pady=(6, 0))

        # Login card
        card = GlassCard(center)
        card.pack(padx=40, ipadx=30, ipady=25)

        ctk.CTkLabel(
            card, text="🔐  Connexion", font=(FONT_FAMILY, 20, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=25, pady=(20, 15))

        # Username
        ctk.CTkLabel(
            card, text="Nom d'utilisateur", font=LABEL_FONT,
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", padx=25)
        self.login_username = ctk.CTkEntry(
            card, placeholder_text="@username", width=340, height=42,
            corner_radius=10, fg_color=COLORS["bg_input"],
            border_color=COLORS["border"], text_color=COLORS["text_primary"],
            font=BODY_FONT,
        )
        self.login_username.pack(padx=25, pady=(4, 12))

        # Password
        ctk.CTkLabel(
            card, text="Mot de passe", font=LABEL_FONT,
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", padx=25)
        self.login_password = ctk.CTkEntry(
            card, placeholder_text="••••••••", show="•", width=340, height=42,
            corner_radius=10, fg_color=COLORS["bg_input"],
            border_color=COLORS["border"], text_color=COLORS["text_primary"],
            font=BODY_FONT,
        )
        self.login_password.pack(padx=25, pady=(4, 20))
        self.login_password.bind("<Return>", lambda e: self._on_login())

        # Login button
        self.login_btn = AnimatedButton(
            card, text="Se connecter", width=340,
            normal_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            command=self._on_login,
        )
        self.login_btn.pack(padx=25, pady=(0, 8))

        # Status
        self.login_status = ctk.CTkLabel(
            card, text="", font=SMALL_FONT, text_color=COLORS["text_muted"],
            wraplength=320,
        )
        self.login_status.pack(padx=25, pady=(0, 15))

        # Alternative : connexion par sessionid (contourne les blocages de login)
        AnimatedButton(
            card, text="🔑  Connexion par sessionid (alternative)", width=340,
            normal_color=COLORS["bg_card_hover"], hover_color=COLORS["border"],
            command=self._open_sessionid_dialog,
        ).pack(padx=25, pady=(0, 15))

    # ─────────────── 2FA View ───────────────
    def _build_twofa_view(self):
        frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self._register_frame("twofa", frame)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        center = ctk.CTkFrame(frame, fg_color="transparent")
        center.grid(row=0, column=0)

        card = GlassCard(center)
        card.pack(padx=40, ipadx=30, ipady=25)

        ctk.CTkLabel(
            card, text="🛡️  Authentification 2FA",
            font=(FONT_FAMILY, 20, "bold"), text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=25, pady=(20, 6))
        ctk.CTkLabel(
            card,
            text="Entrez le code à 6 chiffres de votre\napplication d'authentification",
            font=BODY_FONT, text_color=COLORS["text_secondary"], justify="left",
        ).pack(anchor="w", padx=25, pady=(0, 18))

        self.twofa_entry = ctk.CTkEntry(
            card, placeholder_text="000000", width=340, height=52,
            corner_radius=10, fg_color=COLORS["bg_input"],
            border_color=COLORS["border"], text_color=COLORS["text_primary"],
            font=(FONT_FAMILY, 28, "bold"), justify="center",
        )
        self.twofa_entry.pack(padx=25, pady=(0, 18))
        self.twofa_entry.bind("<Return>", lambda e: self._on_verify_2fa())

        AnimatedButton(
            card, text="Vérifier", width=340,
            normal_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            command=self._on_verify_2fa,
        ).pack(padx=25, pady=(0, 8))

        self.twofa_status = ctk.CTkLabel(
            card, text="", font=SMALL_FONT, text_color=COLORS["text_muted"],
            wraplength=320,
        )
        self.twofa_status.pack(padx=25, pady=(0, 15))

    # ─────────────── Main Dashboard View ───────────────
    def _build_main_view(self):
        frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self._register_frame("main", frame)
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_columnconfigure(1, weight=1)
        frame.grid_rowconfigure(1, weight=1)

        # ── Top bar ──
        topbar = ctk.CTkFrame(frame, fg_color="transparent", height=60)
        topbar.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=(15, 5))
        topbar.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            topbar, text="📱  Instagram Manager",
            font=(FONT_FAMILY, 22, "bold"), text_color=COLORS["accent"],
        ).grid(row=0, column=0, sticky="w")

        self.user_label = ctk.CTkLabel(
            topbar, text="", font=BODY_FONT, text_color=COLORS["text_secondary"],
        )
        self.user_label.grid(row=0, column=1, sticky="e", padx=(0, 10))

        AnimatedButton(
            topbar, text="Déconnexion", width=120, height=34,
            normal_color=COLORS["danger_dim"], hover_color=COLORS["danger"],
            command=self._on_logout,
        ).grid(row=0, column=2, sticky="e")

        # Separator
        sep = ctk.CTkFrame(frame, fg_color=COLORS["border"], height=1)
        sep.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=(55, 0))

        # ── Left column ──
        left = ctk.CTkFrame(frame, fg_color="transparent")
        left.grid(row=1, column=0, sticky="nsew", padx=(20, 10), pady=10)
        left.grid_rowconfigure(1, weight=1)
        left.grid_columnconfigure(0, weight=1)

        # Stats card
        stats_card = GlassCard(left)
        stats_card.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        stats_card.grid_columnconfigure(0, weight=1)

        stats_header = ctk.CTkFrame(stats_card, fg_color="transparent")
        stats_header.pack(fill="x", padx=18, pady=(16, 10))
        stats_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            stats_header, text="📊  Statistiques",
            font=(FONT_FAMILY, 16, "bold"), text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, sticky="w")

        self.analyze_btn = AnimatedButton(
            stats_header, text="🔄  Analyser", width=130, height=34,
            normal_color=COLORS["success_dim"], hover_color=COLORS["success"],
            command=self._on_analyze,
        )
        self.analyze_btn.grid(row=0, column=1, sticky="e")

        # Stats grid
        self.stats_frame = ctk.CTkFrame(stats_card, fg_color="transparent")
        self.stats_frame.pack(fill="x", padx=18, pady=(0, 16))

        self._build_stat_tiles()

        # Protected accounts card
        prot_card = GlassCard(left)
        prot_card.grid(row=1, column=0, sticky="nsew")

        prot_header = ctk.CTkFrame(prot_card, fg_color="transparent")
        prot_header.pack(fill="x", padx=18, pady=(16, 10))
        prot_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            prot_header, text="🛡️  Comptes Protégés",
            font=(FONT_FAMILY, 16, "bold"), text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, sticky="w")

        AnimatedButton(
            prot_header, text="Rafraîchir", width=100, height=30,
            normal_color=COLORS["accent_dim"], hover_color=COLORS["accent"],
            command=self._on_view_protected,
        ).grid(row=0, column=1, sticky="e")

        self.protected_scroll = ctk.CTkScrollableFrame(
            prot_card, fg_color="transparent",
            scrollbar_button_color=COLORS["scrollbar"],
        )
        self.protected_scroll.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        # ── Right column ──
        right = ctk.CTkFrame(frame, fg_color="transparent")
        right.grid(row=1, column=1, sticky="nsew", padx=(10, 20), pady=10)
        right.grid_rowconfigure(0, weight=1)
        right.grid_columnconfigure(0, weight=1)

        nf_card = GlassCard(right)
        nf_card.grid(row=0, column=0, sticky="nsew")

        nf_header = ctk.CTkFrame(nf_card, fg_color="transparent")
        nf_header.pack(fill="x", padx=18, pady=(16, 10))
        nf_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            nf_header, text="👤  Non-Abonnés",
            font=(FONT_FAMILY, 16, "bold"), text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, sticky="w")

        self.selected_label = ctk.CTkLabel(
            nf_header, text="0 sélectionné(s)", font=SMALL_FONT,
            text_color=COLORS["text_muted"],
        )
        self.selected_label.grid(row=0, column=1, sticky="e")

        # Non-followers scrollable list
        self.nf_scroll = ctk.CTkScrollableFrame(
            nf_card, fg_color="transparent",
            scrollbar_button_color=COLORS["scrollbar"],
        )
        self.nf_scroll.pack(fill="both", expand=True, padx=12, pady=(0, 8))

        # Placeholder message
        self.nf_placeholder = ctk.CTkLabel(
            self.nf_scroll,
            text="Cliquez sur « Analyser » pour voir\nles comptes qui ne vous suivent pas.",
            font=BODY_FONT, text_color=COLORS["text_muted"], justify="center",
        )
        self.nf_placeholder.pack(pady=60)

        # Action bar
        action_bar = ctk.CTkFrame(nf_card, fg_color="transparent")
        action_bar.pack(fill="x", padx=14, pady=(0, 14))

        self.unfollow_btn = AnimatedButton(
            action_bar, text="🗑  Désabonner", width=160,
            normal_color=COLORS["danger_dim"], hover_color=COLORS["danger"],
            command=self._on_unfollow,
        )
        self.unfollow_btn.pack(side="left", padx=(0, 8))

        self.protect_btn = AnimatedButton(
            action_bar, text="🛡  Protéger", width=140,
            normal_color=COLORS["warning"], hover_color="#d48e1c",
            text_color="#1a1a2e",
            command=self._on_protect_selected,
        )
        self.protect_btn.pack(side="left", padx=(0, 8))

        AnimatedButton(
            action_bar, text="✕  Annuler", width=120,
            normal_color=COLORS["bg_card_hover"], hover_color=COLORS["border"],
            command=self._clear_selection,
        ).pack(side="left")

        # Progress bar (hidden by default)
        self.progress_frame = ctk.CTkFrame(nf_card, fg_color="transparent")
        self.progress_bar = ctk.CTkProgressBar(
            self.progress_frame, width=400,
            progress_color=COLORS["accent"], fg_color=COLORS["bg_input"],
        )
        self.progress_bar.pack(fill="x", padx=18, pady=4)
        self.progress_bar.set(0)
        self.progress_label = ctk.CTkLabel(
            self.progress_frame, text="", font=SMALL_FONT,
            text_color=COLORS["text_secondary"],
        )
        self.progress_label.pack()

    def _build_stat_tiles(self):
        """Create the three stat tiles."""
        for w in self.stats_frame.winfo_children():
            w.destroy()

        self.stats_frame.grid_columnconfigure((0, 1, 2), weight=1)

        tiles_data = [
            ("Abonnés",     "0", COLORS["accent"]),
            ("Abonnements", "0", COLORS["success"]),
            ("Non-abonnés", "0", COLORS["danger"]),
        ]
        self.stat_value_labels = []

        for col, (label, value, color) in enumerate(tiles_data):
            tile = ctk.CTkFrame(
                self.stats_frame, fg_color=COLORS["stat_bg"],
                corner_radius=12, height=80,
            )
            tile.grid(row=0, column=col, sticky="ew", padx=4, pady=4)
            tile.grid_propagate(False)
            tile.grid_rowconfigure(0, weight=1)
            tile.grid_columnconfigure(0, weight=1)

            inner = ctk.CTkFrame(tile, fg_color="transparent")
            inner.grid(row=0, column=0)

            val_lbl = ctk.CTkLabel(
                inner, text=value, font=STAT_VALUE_FONT, text_color=color,
            )
            val_lbl.pack()
            ctk.CTkLabel(
                inner, text=label, font=STAT_LABEL_FONT,
                text_color=COLORS["text_muted"],
            ).pack()

            self.stat_value_labels.append(val_lbl)

    def _update_stats(self, followers: int, following: int, non_followers: int):
        colors = [COLORS["accent"], COLORS["success"], COLORS["danger"]]
        values = [followers, following, non_followers]
        for lbl, val, clr in zip(self.stat_value_labels, values, colors):
            lbl.configure(text=f"{val:,}".replace(",", " "))

    # ─────────────── User item widget ───────────────
    def _create_user_row(self, parent, user_data: dict) -> ctk.CTkFrame:
        pk = user_data["pk"]
        username = user_data["username"]
        full_name = user_data.get("full_name", "")
        is_protected = user_data.get("is_protected", False)

        row_color = COLORS["protected"] if is_protected else COLORS["bg_card_hover"]

        row = ctk.CTkFrame(parent, fg_color=row_color, corner_radius=10, height=48)
        row.pack(fill="x", pady=3)
        row.pack_propagate(False)
        row.grid_columnconfigure(1, weight=1)

        icon = "🛡" if is_protected else "👤"
        ctk.CTkLabel(
            row, text=icon, font=(FONT_FAMILY, 14), width=30,
        ).grid(row=0, column=0, padx=(12, 4), sticky="w")

        name_frame = ctk.CTkFrame(row, fg_color="transparent")
        name_frame.grid(row=0, column=1, sticky="w", padx=4)

        ctk.CTkLabel(
            name_frame, text=f"@{username}", font=(FONT_FAMILY, 12, "bold"),
            text_color="#ffffff" if is_protected else COLORS["text_primary"],
        ).pack(anchor="w")
        if full_name:
            ctk.CTkLabel(
                name_frame, text=full_name, font=SMALL_FONT,
                text_color="#eafff5" if is_protected else COLORS["text_muted"],
            ).pack(anchor="w")

        if is_protected:
            ctk.CTkLabel(
                row, text="Protégé", font=(FONT_FAMILY, 10, "bold"),
                text_color="#ffffff", fg_color=COLORS["success_dim"],
                corner_radius=6, padx=8, pady=2,
            ).grid(row=0, column=2, padx=(0, 12), sticky="e")
        else:
            # Make row clickable for selection
            row._pk = pk
            row._username = username
            row._is_selected = False

            def toggle(event, r=row, p=pk, u=username):
                self._toggle_user_selection(r, p, u)

            row.bind("<Button-1>", toggle)
            for child in row.winfo_children():
                child.bind("<Button-1>", toggle)
                for sub in child.winfo_children():
                    sub.bind("<Button-1>", toggle)

        return row

    def _toggle_user_selection(self, row, pk, username):
        if row._is_selected:
            row._is_selected = False
            row.configure(fg_color=COLORS["bg_card_hover"])
            self.selected_users.pop(pk, None)
        else:
            row._is_selected = True
            row.configure(fg_color=COLORS["selected"])
            self.selected_users[pk] = username
        self._update_selection_count()

    def _update_selection_count(self):
        n = len(self.selected_users)
        self.selected_label.configure(text=f"{n} sélectionné(s)")

    def _clear_selection(self):
        self.selected_users.clear()
        self._update_selection_count()
        # Reset visual state
        for child in self.nf_scroll.winfo_children():
            if hasattr(child, "_is_selected") and child._is_selected:
                child._is_selected = False
                child.configure(fg_color=COLORS["bg_card_hover"])

    # ─────────────── Protected list widget ───────────────
    def _create_protected_row(self, parent, username: str):
        row = ctk.CTkFrame(parent, fg_color=COLORS["bg_card_hover"], corner_radius=10, height=40)
        row.pack(fill="x", pady=2)
        row.pack_propagate(False)
        row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            row, text="🛡", font=(FONT_FAMILY, 13), width=28,
        ).grid(row=0, column=0, padx=(10, 4), sticky="w")

        ctk.CTkLabel(
            row, text=f"@{username}", font=(FONT_FAMILY, 12, "bold"),
            text_color=COLORS["success"],
        ).grid(row=0, column=1, sticky="w")

        ctk.CTkButton(
            row, text="✕", width=28, height=28, corner_radius=8,
            fg_color=COLORS["danger_dim"], hover_color=COLORS["danger"],
            font=(FONT_FAMILY, 12, "bold"), text_color="#fff",
            command=lambda u=username: self._on_remove_protection(u),
        ).grid(row=0, column=2, padx=(0, 10), sticky="e")

    # ──────────────────────────────────────────────
    #  Event Handlers (run blocking work on threads)
    # ──────────────────────────────────────────────

    def _on_login(self):
        username = self.login_username.get().strip()
        password = self.login_password.get()
        if not username or not password:
            self.login_status.configure(
                text="⚠️  Veuillez remplir tous les champs",
                text_color=COLORS["danger"],
            )
            return

        self.current_username = username
        self.current_password = password

        self.login_btn.configure(state="disabled", text="⏳  Connexion…")
        self.login_status.configure(text="Connexion en cours…", text_color=COLORS["text_muted"])

        def task():
            try:
                result = instagram_service.login(username, password)
                self.after(0, lambda: self._handle_login_result(result))
            except Exception as e:
                self.after(0, self._handle_login_error, str(e))

        threading.Thread(target=task, daemon=True).start()

    def _handle_login_result(self, result: dict):
        self.login_btn.configure(state="normal", text="Se connecter")
        if result.get("requires_2fa"):
            self.login_status.configure(text="")
            self._show_frame("twofa")
            self.twofa_entry.focus()
        elif result.get("success"):
            self.login_status.configure(text="")
            self._enter_dashboard()
        else:
            self.login_status.configure(
                text=result.get("message", "Erreur de connexion"),
                text_color=COLORS["danger"],
            )

    def _handle_login_error(self, msg: str):
        self.login_btn.configure(state="normal", text="Se connecter")
        self.login_status.configure(text=f"❌  {msg}", text_color=COLORS["danger"])

    # ─────────────── Sessionid login dialog ───────────────
    def _open_sessionid_dialog(self):
        win = ctk.CTkToplevel(self)
        win.title("Connexion par sessionid")
        win.geometry("500x480")
        win.configure(fg_color=COLORS["bg_dark"])
        win.transient(self)
        win.after(250, lambda: win.grab_set())

        card = GlassCard(win)
        card.pack(padx=20, pady=20, fill="both", expand=True)

        ctk.CTkLabel(
            card, text="🔑  Connexion par sessionid",
            font=(FONT_FAMILY, 18, "bold"), text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=20, pady=(18, 4))

        ctk.CTkLabel(
            card,
            text="Si Instagram bloque la connexion par mot de passe\n"
                 "(« version obsolète »), réutilisez la session ouverte\n"
                 "dans votre navigateur :\n"
                 "instagram.com → F12 → Application → Cookies →\n"
                 "instagram.com → copier la valeur « sessionid ».",
            font=SMALL_FONT, text_color=COLORS["text_secondary"], justify="left",
        ).pack(anchor="w", padx=20, pady=(0, 12))

        ctk.CTkLabel(
            card, text="Nom d'utilisateur", font=LABEL_FONT,
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", padx=20)
        user_entry = ctk.CTkEntry(
            card, width=340, height=40, corner_radius=10,
            fg_color=COLORS["bg_input"], border_color=COLORS["border"],
            text_color=COLORS["text_primary"],
        )
        user_entry.insert(0, self.current_username or "")
        user_entry.pack(padx=20, pady=(4, 10))

        ctk.CTkLabel(
            card, text="Cookie sessionid", font=LABEL_FONT,
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", padx=20)
        sid_entry = ctk.CTkEntry(
            card, width=340, height=40, corner_radius=10,
            fg_color=COLORS["bg_input"], border_color=COLORS["border"],
            text_color=COLORS["text_primary"],
        )
        sid_entry.pack(padx=20, pady=(4, 12))

        status = ctk.CTkLabel(
            card, text="", font=SMALL_FONT, text_color=COLORS["text_muted"],
            wraplength=340, justify="left",
        )
        status.pack(padx=20)

        connect_btn = AnimatedButton(
            card, text="Se connecter", width=340,
            normal_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
        )

        def do_login():
            username = user_entry.get().strip()
            sessionid = sid_entry.get().strip()
            if not sessionid:
                status.configure(
                    text="⚠️  Collez la valeur du cookie sessionid",
                    text_color=COLORS["danger"],
                )
                return
            connect_btn.configure(state="disabled", text="⏳  Connexion…")
            status.configure(text="Vérification de la session…", text_color=COLORS["text_muted"])

            def task():
                try:
                    result = instagram_service.login_with_sessionid(username, sessionid)
                    uname = result.get("username") or username
                    self.after(0, lambda: self._on_session_login_success(uname, win))
                except Exception as e:
                    self.after(0, self._on_session_login_error, str(e), connect_btn, status)

            threading.Thread(target=task, daemon=True).start()

        connect_btn.configure(command=do_login)
        connect_btn.pack(padx=20, pady=(8, 18))

    def _on_session_login_success(self, username: str, win):
        self.current_username = username
        self.current_password = ""
        try:
            win.destroy()
        except Exception:
            pass
        self._enter_dashboard()

    def _on_session_login_error(self, msg: str, btn, status):
        btn.configure(state="normal", text="Se connecter")
        status.configure(text=f"❌  {msg}", text_color=COLORS["danger"])

    def _on_verify_2fa(self):
        code = self.twofa_entry.get().strip()
        if len(code) != 6:
            self.twofa_status.configure(
                text="⚠️  Code 2FA invalide (6 chiffres requis)",
                text_color=COLORS["danger"],
            )
            return

        self.twofa_status.configure(text="Vérification…", text_color=COLORS["text_muted"])

        def task():
            try:
                result = instagram_service.verify_2fa(
                    self.current_username, self.current_password, code
                )
                self.after(0, lambda: self._handle_2fa_result(result))
            except Exception as e:
                self.after(0, lambda: self.twofa_status.configure(
                    text=f"❌  {e}", text_color=COLORS["danger"]
                ))

        threading.Thread(target=task, daemon=True).start()

    def _handle_2fa_result(self, result: dict):
        if result.get("success"):
            self._enter_dashboard()
        else:
            self.twofa_status.configure(
                text=result.get("message", "Échec de vérification"),
                text_color=COLORS["danger"],
            )

    def _enter_dashboard(self):
        self.user_label.configure(text=f"Connecté en tant que  @{self.current_username}")
        self._show_frame("main")
        self._on_view_protected()

    def _on_logout(self):
        self.current_username = ""
        self.current_password = ""
        self.selected_users.clear()
        self.non_followers_data.clear()
        self.login_username.delete(0, "end")
        self.login_password.delete(0, "end")
        self.login_status.configure(text="")
        self._update_stats(0, 0, 0)
        self._clear_nf_list()
        self._show_frame("login")

    # ── Analysis ──
    def _on_analyze(self):
        self.analyze_btn.configure(state="disabled", text="⏳  Analyse…")
        self._clear_nf_list()

        loading_lbl = ctk.CTkLabel(
            self.nf_scroll,
            text="⏳  Analyse en cours…\nCela peut prendre un moment.",
            font=BODY_FONT, text_color=COLORS["text_secondary"], justify="center",
        )
        loading_lbl.pack(pady=60)

        def task():
            try:
                result = instagram_service.analyze_followers(self.current_username)
                self.after(0, lambda: self._handle_analysis_result(result))
            except Exception as e:
                self.after(0, lambda: self._handle_analysis_error(str(e)))

        threading.Thread(target=task, daemon=True).start()

    def _handle_analysis_result(self, data: dict):
        self.analyze_btn.configure(state="normal", text="🔄  Analyser")
        self._update_stats(
            data["followers_count"],
            data["following_count"],
            data["non_followers_count"],
        )

        self._clear_nf_list()
        self.non_followers_data = data["non_followers"]
        self.selected_users.clear()
        self._update_selection_count()

        if not data["non_followers"]:
            ctk.CTkLabel(
                self.nf_scroll,
                text="🎉  Tous vos abonnements vous suivent en retour !",
                font=BODY_FONT, text_color=COLORS["success"], justify="center",
            ).pack(pady=60)
        else:
            for user in data["non_followers"]:
                self._create_user_row(self.nf_scroll, user)

    def _handle_analysis_error(self, msg: str):
        self.analyze_btn.configure(state="normal", text="🔄  Analyser")
        self._clear_nf_list()
        ctk.CTkLabel(
            self.nf_scroll,
            text=f"❌  {msg}",
            font=BODY_FONT, text_color=COLORS["danger"], wraplength=350,
        ).pack(pady=60)

    def _clear_nf_list(self):
        for child in self.nf_scroll.winfo_children():
            child.destroy()

    # ── Unfollow ──
    def _on_unfollow(self):
        if not self.selected_users:
            messagebox.showwarning("Aucune sélection", "Veuillez sélectionner des utilisateurs.")
            return

        count = len(self.selected_users)
        if not messagebox.askyesno(
            "Confirmer",
            f"Êtes-vous sûr de vouloir désabonner {count} utilisateur(s) ?\n\n⚠️ Cette action est irréversible !",
        ):
            return

        pks = list(self.selected_users.keys())
        self.unfollow_btn.configure(state="disabled")
        self.protect_btn.configure(state="disabled")

        # Show progress
        self.progress_frame.pack(fill="x", padx=14, pady=(0, 10))
        self.progress_bar.set(0)
        self.progress_label.configure(text=f"0/{count}")

        def progress_cb(current, total, uname, success, error):
            self.after(0, lambda: self._update_progress(current, total, uname, success))

        def task():
            try:
                instagram_service.unfollow_users(
                    self.current_username, pks, progress_callback=progress_cb
                )
                self.after(0, self._unfollow_complete)
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Erreur", str(e)))
                self.after(0, self._unfollow_complete)

        threading.Thread(target=task, daemon=True).start()

    def _update_progress(self, current, total, username, success):
        self.progress_bar.set(current / total)
        status = "✅" if success else "⚠️"
        self.progress_label.configure(text=f"{status} @{username}  ({current}/{total})")

    def _unfollow_complete(self):
        self.unfollow_btn.configure(state="normal")
        self.protect_btn.configure(state="normal")
        self.progress_frame.pack_forget()
        self.selected_users.clear()
        self._update_selection_count()
        messagebox.showinfo("Terminé", "Tâche de désabonnement terminée !")
        # Auto-refresh
        self._on_analyze()

    # ── Protect selected ──
    def _on_protect_selected(self):
        if not self.selected_users:
            messagebox.showwarning("Aucune sélection", "Veuillez sélectionner des utilisateurs.")
            return

        for pk, username in list(self.selected_users.items()):
            instagram_service.add_exception(username)

        count = len(self.selected_users)
        messagebox.showinfo("Protégé", f"✅  {count} utilisateur(s) ajouté(s) à la liste de protection.")
        self._clear_selection()
        self._on_analyze()
        self._on_view_protected()

    # ── Protected list ──
    def _on_view_protected(self):
        for child in self.protected_scroll.winfo_children():
            child.destroy()

        protected = instagram_service.get_exceptions()
        if not protected:
            ctk.CTkLabel(
                self.protected_scroll,
                text="Aucun compte protégé",
                font=BODY_FONT, text_color=COLORS["text_muted"],
            ).pack(pady=20)
        else:
            ctk.CTkLabel(
                self.protected_scroll,
                text=f"{len(protected)} compte(s)", font=SMALL_FONT,
                text_color=COLORS["text_muted"],
            ).pack(anchor="w", pady=(4, 6))
            for username in protected:
                self._create_protected_row(self.protected_scroll, username)

    def _on_remove_protection(self, username: str):
        if not messagebox.askyesno("Confirmer", f"Retirer la protection de @{username} ?"):
            return
        instagram_service.remove_exception(username)
        self._on_view_protected()
        # Refresh analysis if data is loaded
        if self.non_followers_data:
            self._on_analyze()


# ──────────────────────────────────────────────
#  Entry point
# ──────────────────────────────────────────────
def main():
    app = InstagramManagerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
