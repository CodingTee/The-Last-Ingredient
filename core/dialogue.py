"""Cinematic dialogue and narrative presentation system for The Last Ingredient.
Features:
- Unified Rounded Visual Novel Architecture:
  1. Character Dialogue & Integrated Choice Mode: Sleek dark-navy rounded panel with an
     overlapping top-left pastel capsule speaker badge, smooth rounded character portrait card,
     crisp typography, and stacked full-width rounded choice buttons integrated directly inside
     the same panel when branching responses are active.
  2. Cinematic Letterbox Mode (Scene 19 Style): Full-width bottom letterbox bar with centered
     gold narration tag, centered high-contrast subtitle text, and subtle breathing continue prompt.
- Automatic Avatar Resolution: If no explicit portrait is supplied for a character line,
  DialogueBox automatically resolves and renders the appropriate era/character portrait bust.
- Pre-computed natural word-wrapping with orphan/widow word balancing (zero mid-word line-jumps).
- Sub-pixel free, ultra-crisp typography with Segoe UI font stack & drop-shadow contrast.
"""
from __future__ import annotations
import math
from pathlib import Path
import arcade
from core.audio import AudioManager
from core.constants import ASSETS_DIR, COLOR_TEXT_WHITE

DIALOG_W = 1120
DIALOG_H = 152
DIALOG_X = 640
DIALOG_Y = 100
DIALOG_BOTTOM_MARGIN = 24
DIALOG_RADIUS = 16.0
CHOICE_ROW_H = 44.0
CHOICE_ROW_GAP = 10.0
CHOICE_RADIUS = 10.0

FONT_FAMILY = ("Segoe UI", "Calibri", "Helvetica Neue", "Arial")
FONT_SIZE_BODY = 16
FONT_SIZE_SPEAKER = 13
FONT_SIZE_PROMPT = 12
FONT_SIZE_CHOICE = 13.5
FONT_SIZE_CHOICE_KEY = 11.5
FONT_SIZE_CINEMATIC = 17


def build_rounded_rect_points(
    cx: float, cy: float, w: float, h: float, radius: float, segments: int = 8
) -> list[tuple[float, float]]:
    """Build convex polygon vertices for a smooth anti-aliased rounded rectangle or capsule pill."""
    r = max(0.0, min(float(radius), w * 0.5, h * 0.5))
    hw, hh = w * 0.5, h * 0.5
    if r <= 0.5:
        return [(cx - hw, cy - hh), (cx + hw, cy - hh), (cx + hw, cy + hh), (cx - hw, cy + hh)]
    x0, x1 = cx - hw, cx + hw
    y0, y1 = cy - hh, cy + hh
    pts: list[tuple[float, float]] = []
    corners = (
        (x1 - r, y1 - r, 0.0, math.pi * 0.5),
        (x0 + r, y1 - r, math.pi * 0.5, math.pi),
        (x0 + r, y0 + r, math.pi, math.pi * 1.5),
        (x1 - r, y0 + r, math.pi * 1.5, math.pi * 2.0),
    )
    for ccx, ccy, a0, a1 in corners:
        for i in range(segments + 1):
            a = a0 + (a1 - a0) * (i / segments)
            pts.append((ccx + math.cos(a) * r, ccy + math.sin(a) * r))
    return pts


def draw_rounded_rect_filled(
    cx: float, cy: float, w: float, h: float, radius: float, color, segments: int = 8
):
    """Draw a smooth filled rounded rectangle or pill."""
    arcade.draw_polygon_filled(build_rounded_rect_points(cx, cy, w, h, radius, segments), color)


def draw_rounded_rect_outline(
    cx: float, cy: float, w: float, h: float, radius: float, color, border_width: float = 1.5, segments: int = 8
):
    """Draw a smooth outlined rounded rectangle or pill."""
    arcade.draw_polygon_outline(build_rounded_rect_points(cx, cy, w, h, radius, segments), color, border_width)


def _pastel_pill_color(tag_color: tuple) -> tuple[int, int, int]:
    """Derive a clean luminous pastel fill for the top-left speaker capsule pill."""
    r = min(255, int(tag_color[0] * 0.70 + 82))
    g = min(255, int(tag_color[1] * 0.70 + 82))
    b = min(255, int(tag_color[2] * 0.70 + 82))
    return (r, g, b)


class AvatarRegistry:
    """Lazy cache for high-resolution character avatar textures across all eras."""
    _cache: dict[str, arcade.Texture | None] = {}

    @classmethod
    def get(cls, speaker: str, side: str = "left", era_hint: str = "") -> arcade.Texture | None:
        key = (speaker.lower().strip(), side, era_hint)
        if key in cls._cache:
            return cls._cache[key]

        sp = speaker.lower().strip()
        tex = None
        try:
            if any(k in sp for k in ("investigator", "detective", "interrogator")):
                path = ASSETS_DIR / "characters" / "modern" / "char_down_idle.png"
                if path.exists():
                    tex = arcade.load_texture(path)
            elif any(k in sp for k in ("colleague", "apprentice")):
                path = ASSETS_DIR / "Scene 1" / "Apprentice_Dialogue_Full.png"
                if path.exists():
                    tex = arcade.load_texture(path)
            elif "supplier" in sp:
                path = ASSETS_DIR / "Scene 2" / "Supplier_Flipped.png"
                if path.exists():
                    tex = arcade.load_texture(path)
            elif any(k in sp for k in ("girl", "princess", "your highness")):
                path = ASSETS_DIR / "princess_v2" / "princess_standing_ring_trimmed.png"
                if path.exists():
                    tex = arcade.load_texture(path)
            elif any(k in sp for k in ("hunter", "savage")):
                path = ASSETS_DIR / "characters" / "savage" / "char_down_idle.png"
                if path.exists():
                    tex = arcade.load_texture(path)
            elif any(k in sp for k in ("tribe", "guard", "elder", "villager")):
                path = ASSETS_DIR / "characters" / "tribe_guard_a" / "char_down_idle.png"
                if path.exists():
                    tex = arcade.load_texture(path)
            elif any(k in sp for k in ("astronaut", "researcher", "scientist")):
                path = ASSETS_DIR / "characters" / "astronaut" / "char_down_idle.png"
                if path.exists():
                    tex = arcade.load_texture(path)
            elif any(k in sp for k in ("wife", "family", "mother", "homeowner")):
                path = ASSETS_DIR / "endings" / "happy_ending" / "wife_kitchen_wide.png"
                if path.exists():
                    tex = arcade.load_texture(path)
            elif any(k in sp for k in ("chef", "cook", "me")):
                if "royal" in era_hint or "1910" in era_hint:
                    path = ASSETS_DIR / "characters" / "chef" / "char_down_idle.png"
                elif "ancient" in era_hint or "prehistoric" in era_hint:
                    path = ASSETS_DIR / "characters" / "savage" / "char_down_idle.png"
                elif "future" in era_hint:
                    path = ASSETS_DIR / "characters" / "astronaut" / "char_down_idle.png"
                else:
                    path = ASSETS_DIR / "Scene 1" / "Modern Chief.png"
                if path.exists():
                    tex = arcade.load_texture(path)
        except Exception:
            tex = None

        cls._cache[key] = tex
        return tex


def get_current_viewport_rect():
    """Retrieve current camera visible world bounds (left, right, bottom, top)."""
    win = arcade.get_window()
    if not win:
        return 0.0, 1280.0, 0.0, 720.0
    try:
        cam = getattr(win, "current_camera", None)
        if cam:
            if hasattr(cam, "position") and hasattr(cam, "projection"):
                pos = cam.position
                px = getattr(pos, "x", pos[0] if isinstance(pos, (tuple, list)) else 0.0)
                py = getattr(pos, "y", pos[1] if isinstance(pos, (tuple, list)) else 0.0)
                p = cam.projection
                return float(px + p.left), float(px + p.right), float(py + p.bottom), float(py + p.top)
            if hasattr(cam, "viewport"):
                v = cam.viewport
                return float(v.left), float(v.right), float(v.bottom), float(v.top)
    except Exception:
        pass
    return 0.0, float(getattr(win, "width", 1280.0)), 0.0, float(getattr(win, "height", 720.0))


CHARACTER_KEYWORDS = (
    "chef", "cook", "protagonist",
    "colleague", "apprentice",
    "supplier",
    "investigator", "detective", "interrogator",
    "girl", "princess", "your highness",
    "hunter", "savage", "guard", "elder", "villager", "tribe",
    "astronaut", "scientist", "researcher",
    "wife", "mother", "family"
)


def is_narration_speaker(speaker: str) -> bool:
    """Identify if a speaker name corresponds to narration, thought, system, or ambient."""
    if not speaker or not speaker.strip():
        return True
    sp = speaker.strip().lower()
    if any(n in sp for n in ("narrat", "memory", "sound", "inner voice", "thought", "system", "notice", "tutorial", "clue", "scene")):
        return True
    return not any(c in sp for c in CHARACTER_KEYWORDS)


class DialogueBox:
    def __init__(self, era_hint: str = ""):
        self.lines = []
        self._wrapped_lines = []
        self.current_idx = 0
        self.active = False
        self.text_progress = 0
        self.type_speed = 52.0  # chars per second
        self.type_timer = 0.0
        self.on_complete = None
        self.audio = AudioManager()
        self.blink_timer = 0.0
        self.era_hint = era_hint

        # Integrated choice state (rendered directly inside the unified rounded dialogue box)
        self.choices: list[str] = []
        self.choice_callback = None
        self.choice_hovered: int | None = None
        self.choice_hint: str = "CHOOSE RESPONSE"
        self.choice_reveal_timer: float = 0.0
        self._choice_rects: list[tuple[float, float, float, float]] = []

        # Cached text objects for character mode
        self._body_text_obj = None
        self._shadow_text_obj = None
        self._speaker_text_obj = None
        self._prompt_text_obj = None
        self._measure_text_obj = None
        self._choice_hint_obj = None
        self._choice_text_objs: list[arcade.Text] = []
        self._choice_key_objs: list[arcade.Text] = []

        # Cached text objects for cinematic narration mode (Scene 19 style)
        self._cine_tag_obj = None
        self._cine_body_obj = None
        self._cine_shadow_obj = None
        self._cine_prompt_obj = None

    @property
    def has_choices(self) -> bool:
        return bool(self.choices)

    def _ensure_text_objects(self):
        """Lazily initialize text rendering objects once OpenGL context is ready."""
        if self._body_text_obj is None:
            self._body_text_obj = arcade.Text(
                "", 0, 0,
                color=(242, 246, 255, 255),
                font_name=FONT_FAMILY,
                font_size=FONT_SIZE_BODY,
                bold=True,
                multiline=True,
                width=DIALOG_W,
                anchor_x="left",
                anchor_y="top"
            )
            self._shadow_text_obj = arcade.Text(
                "", 0, 0,
                color=(0, 0, 0, 185),
                font_name=FONT_FAMILY,
                font_size=FONT_SIZE_BODY,
                bold=True,
                multiline=True,
                width=DIALOG_W,
                anchor_x="left",
                anchor_y="top"
            )
            self._speaker_text_obj = arcade.Text(
                "", 0, 0,
                color=(12, 18, 32, 255),
                font_name=FONT_FAMILY,
                font_size=FONT_SIZE_SPEAKER,
                bold=True,
                anchor_x="center",
                anchor_y="center"
            )
            self._prompt_text_obj = arcade.Text(
                "▶  [SPACE / CLICK to continue]", 0, 0,
                color=(165, 200, 240, 220),
                font_name=FONT_FAMILY,
                font_size=FONT_SIZE_PROMPT,
                bold=True,
                anchor_x="right",
                anchor_y="center"
            )
            self._choice_hint_obj = arcade.Text(
                "", 0, 0,
                color=(142, 166, 202, 195),
                font_name=FONT_FAMILY,
                font_size=10.5,
                bold=True,
                anchor_x="right",
                anchor_y="center"
            )
            self._measure_text_obj = arcade.Text(
                "", 0, 0,
                font_name=FONT_FAMILY,
                font_size=FONT_SIZE_BODY,
                bold=True
            )

            # Cinematic subtitle objects (Scene 19 style)
            self._cine_tag_obj = arcade.Text(
                "", 0, 0,
                color=(235, 198, 110, 255),
                font_name=FONT_FAMILY,
                font_size=11.5,
                bold=True,
                anchor_x="center",
                anchor_y="center"
            )
            self._cine_body_obj = arcade.Text(
                "", 0, 0,
                color=(255, 248, 238, 255),
                font_name=FONT_FAMILY,
                font_size=FONT_SIZE_CINEMATIC,
                bold=True,
                multiline=True,
                width=1080,
                align="center",
                anchor_x="center",
                anchor_y="top"
            )
            self._cine_shadow_obj = arcade.Text(
                "", 0, 0,
                color=(0, 0, 0, 240),
                font_name=FONT_FAMILY,
                font_size=FONT_SIZE_CINEMATIC,
                bold=True,
                multiline=True,
                width=1080,
                align="center",
                anchor_x="center",
                anchor_y="top"
            )
            self._cine_prompt_obj = arcade.Text(
                "[ SPACE / ENTER / CLICK to continue ]", 0, 0,
                color=(200, 195, 185, 210),
                font_name=FONT_FAMILY,
                font_size=10.5,
                bold=True,
                anchor_x="center",
                anchor_y="center"
            )

    def _ensure_choice_text_objs(self, count: int):
        """Ensure enough cached arcade.Text objects exist for choice rows."""
        self._ensure_text_objects()
        while len(self._choice_text_objs) < count:
            self._choice_text_objs.append(
                arcade.Text(
                    "", 0, 0,
                    color=(232, 238, 250, 255),
                    font_name=FONT_FAMILY,
                    font_size=FONT_SIZE_CHOICE,
                    bold=True,
                    anchor_x="left",
                    anchor_y="center"
                )
            )
            self._choice_key_objs.append(
                arcade.Text(
                    "", 0, 0,
                    color=(138, 158, 192, 175),
                    font_name=FONT_FAMILY,
                    font_size=FONT_SIZE_CHOICE_KEY,
                    bold=True,
                    anchor_x="right",
                    anchor_y="center"
                )
            )

    def _is_typing_done(self) -> bool:
        if not self.active or self.current_idx >= len(self._wrapped_lines):
            return True
        return self.text_progress >= len(self._wrapped_lines[self.current_idx])

    def _choice_row_alpha(self, idx: int) -> float:
        """Compute smooth ease-out alpha [0..1] for choice row `idx` with 0.08s stagger."""
        if not self._is_typing_done():
            return 0.0
        stagger = idx * 0.08
        fade_dur = 0.22
        raw = max(0.0, min(1.0, (self.choice_reveal_timer - stagger) / fade_dur))
        return 1.0 - (1.0 - raw) * (1.0 - raw)

    def show_choices(self, choices: list[str], on_select, hint: str = "CHOOSE RESPONSE", keep_typing: bool = False):
        """Display integrated choice buttons directly inside the current rounded dialogue box.
        When keep_typing=True, the panel opens immediately at its final height (zero jump/stutter);
        once the speaker finishes typing, choice rows stagger in smoothly (0.08s apart)."""
        self._ensure_choice_text_objs(len(choices))
        self.choices = list(choices)
        self.choice_callback = on_select
        self.choice_hovered = None
        self.choice_hint = hint
        self.choice_reveal_timer = 0.0 if keep_typing else 10.0
        if not keep_typing and self.active and self.current_idx < len(self._wrapped_lines):
            self.text_progress = len(self._wrapped_lines[self.current_idx])
        self._refresh_choice_rects()

    def clear_choices(self):
        """Clear any active dialogue choices."""
        self.choices = []
        self.choice_callback = None
        self.choice_hovered = None
        self.choice_reveal_timer = 0.0
        self._choice_rects = []

    def _refresh_choice_rects(self):
        """Precompute exact choice button hit-test rects matching current viewport layout."""
        if not self.choices or not self.active or self.current_idx >= len(self._wrapped_lines):
            self._choice_rects = []
            return
        line = self.lines[self.current_idx]
        speaker = line[0] if line[0] else ""
        portrait = line[3] if len(line) > 3 else None
        if len(line) > 4 and line[4] in ("left", "right"):
            side = line[4]
        else:
            sp_lower = speaker.lower()
            side = "right" if any(s in sp_lower for s in ("colleague", "apprentice", "supplier", "girl", "princess", "guard", "wife")) else "left"
        is_narrator = self.is_narration_speaker(speaker)
        if not is_narrator and portrait is None:
            portrait = AvatarRegistry.get(speaker, side, self.era_hint)
        full_text = self._wrapped_lines[self.current_idx]
        layout = self._compute_character_layout(full_text, portrait is not None, side)
        self._choice_rects = layout["choice_rects"]

    def choice_at(self, vx: float, vy: float) -> int | None:
        """Return hovered choice index for virtual coordinates (vx, vy), or None."""
        if not self.choices:
            return None
        if not self._choice_rects:
            self._refresh_choice_rects()
        for idx, (rcx, rcy, rw, rh) in enumerate(self._choice_rects):
            if abs(vx - rcx) <= rw * 0.5 and abs(vy - rcy) <= rh * 0.5:
                return idx
        return None

    def select_choice(self, idx: int) -> bool:
        """Select a choice by index and fire its callback."""
        if not self.choices or idx < 0 or idx >= len(self.choices):
            return False
        self.audio.play("click", volume_scale=0.65)
        cb = self.choice_callback
        self.clear_choices()
        if cb:
            cb(idx)
        return True

    def _choices_interactive(self) -> bool:
        """Choices become clickable/selectable only after typing ends and rows have started revealing."""
        return self._is_typing_done() and self.choice_reveal_timer >= 0.14

    def handle_mouse_motion(self, vx: float, vy: float) -> bool:
        """Update hovered choice state. Returns True if choices are active."""
        if not self.choices:
            return False
        if not self._choices_interactive():
            self.choice_hovered = None
            return True
        self.choice_hovered = self.choice_at(vx, vy)
        return True

    def handle_mouse_press(self, vx: float, vy: float) -> bool:
        """Handle mouse click on integrated choices. If speaker is still typing, finish typing first."""
        if not self.choices:
            return False
        if not self._is_typing_done():
            self.text_progress = len(self._wrapped_lines[self.current_idx])
            self.audio.play("click", volume_scale=0.3)
            return True
        if not self._choices_interactive():
            return True
        hit = self.choice_at(vx, vy)
        if hit is not None:
            self.select_choice(hit)
        return True

    def handle_key_press(self, key: int) -> bool:
        """Handle keyboard selection (1-9, A/B, Up/Down, Enter/Space) for integrated choices."""
        if not self.choices:
            return False
        if not self._is_typing_done():
            if key in (arcade.key.ENTER, arcade.key.SPACE, arcade.key.E):
                self.text_progress = len(self._wrapped_lines[self.current_idx])
                self.audio.play("click", volume_scale=0.3)
            return True
        if not self._choices_interactive():
            return True
        n = len(self.choices)
        num_keys = (
            (arcade.key.KEY_1, arcade.key.NUM_1),
            (arcade.key.KEY_2, arcade.key.NUM_2),
            (arcade.key.KEY_3, arcade.key.NUM_3),
            (arcade.key.KEY_4, arcade.key.NUM_4),
            (arcade.key.KEY_5, arcade.key.NUM_5),
        )
        for i, pair in enumerate(num_keys):
            if i < n and key in pair:
                self.select_choice(i)
                return True
        if n == 2:
            if key == arcade.key.A:
                self.select_choice(0)
                return True
            if key == arcade.key.B:
                self.select_choice(1)
                return True
        if key in (arcade.key.UP, arcade.key.W):
            self.choice_hovered = (n - 1) if self.choice_hovered is None else (self.choice_hovered - 1) % n
            self.audio.play("click", volume_scale=0.25)
            return True
        if key in (arcade.key.DOWN, arcade.key.S):
            self.choice_hovered = 0 if self.choice_hovered is None else (self.choice_hovered + 1) % n
            self.audio.play("click", volume_scale=0.25)
            return True
        if key in (arcade.key.ENTER, arcade.key.SPACE) and self.choice_hovered is not None:
            self.select_choice(self.choice_hovered)
            return True
        return True

    def _precompute_smart_wrap(
        self,
        text: str,
        max_width: float,
        font_size: float = FONT_SIZE_BODY,
        balance_center: bool = False,
    ) -> str:
        """Pre-compute stable line breaks with orphan/widow word prevention and balanced centered lines."""
        self._ensure_text_objects()
        paragraphs = text.split("\n")
        all_wrapped_paragraphs = []

        def measure(s: str) -> float:
            self._measure_text_obj.font_size = font_size
            self._measure_text_obj.text = s
            return float(self._measure_text_obj.content_width)

        for p in paragraphs:
            raw_words = p.split(" ")
            words = [w.strip() for w in raw_words if w.strip()]
            if not words:
                all_wrapped_paragraphs.append("")
                continue

            lines = []
            curr_line = []

            for word in words:
                test_line = " ".join(curr_line + [word])
                if measure(test_line) <= max_width or not curr_line:
                    curr_line.append(word)
                else:
                    lines.append(" ".join(curr_line))
                    curr_line = [word]

            if curr_line:
                lines.append(" ".join(curr_line))

            # For centered cinematic subtitles that auto-wrap into 2 lines, balance both lines
            # and prefer breaking after sentence/clause punctuation rather than leaving a short stub.
            if balance_center and len(lines) == 2 and len(words) >= 4:
                best_split = None
                best_score = float("inf")
                for k in range(1, len(words)):
                    left_s = " ".join(words[:k])
                    right_s = " ".join(words[k:])
                    lw = measure(left_s)
                    rw = measure(right_s)
                    if lw <= max_width and rw <= max_width:
                        diff = abs(lw - rw)
                        balanced = min(lw, rw) >= max(lw, rw) * 0.5
                        # Prefer breaking cleanly at sentence/clause boundaries when both lines remain balanced
                        if balanced and words[k - 1].endswith((".", "!", "?", ";", "—")):
                            diff = max(0.0, diff - 260.0)
                        elif balanced and words[k - 1].endswith((",", ":")):
                            diff = max(0.0, diff - 120.0)
                        if diff < best_score:
                            best_score = diff
                            best_split = (left_s, right_s)
                if best_split is not None:
                    lines = [best_split[0], best_split[1]]
            elif len(lines) > 1 and len(lines[-1].split(" ")) == 1:
                prev_words = lines[-2].split(" ")
                if len(prev_words) >= 3:
                    carried_word = prev_words.pop()
                    lines[-2] = " ".join(prev_words)
                    lines[-1] = carried_word + " " + lines[-1].strip()

            all_wrapped_paragraphs.append("\n".join(lines))

        return "\n".join(all_wrapped_paragraphs)

    @staticmethod
    def is_narration_speaker(speaker: str) -> bool:
        """Check if speaker should be rendered in Scene 19 style Cinematic Subtitle mode."""
        return is_narration_speaker(speaker)

    def start_dialogue(self, script_lines, on_complete=None):
        """script_lines: list of (speaker, text[, color[, portrait_texture[, side]]]) tuples."""
        self._ensure_text_objects()
        self.clear_choices()
        self.lines = list(script_lines)
        self._wrapped_lines = []

        for line in self.lines:
            speaker = line[0] if line and line[0] else ""
            raw_text = line[1]
            is_narrator = self.is_narration_speaker(speaker)

            # In narrator mode, use generous centered margins; in character mode, leave room for portraits
            if is_narrator:
                max_w = 1040
                wrap_font_size = FONT_SIZE_CINEMATIC
            else:
                max_w = DIALOG_W - 156 - 68
                wrap_font_size = FONT_SIZE_BODY

            wrapped = self._precompute_smart_wrap(
                raw_text,
                max_w,
                font_size=wrap_font_size,
                balance_center=is_narrator,
            )
            self._wrapped_lines.append(wrapped)

        self.current_idx = 0
        self.active = True
        self.text_progress = 0
        self.type_timer = 0.0
        self.on_complete = on_complete
        self.audio.play("click", volume_scale=0.4)

    def advance(self):
        if not self.active or self.current_idx >= len(self._wrapped_lines):
            return
        if self.choices:
            return

        current_text = self._wrapped_lines[self.current_idx]
        if self.text_progress < len(current_text):
            self.text_progress = len(current_text)
            self.audio.play("click", volume_scale=0.3)
        else:
            self.current_idx += 1
            if self.current_idx >= len(self.lines):
                self.active = False
                if self.on_complete:
                    callback = self.on_complete
                    self.on_complete = None
                    callback()
            else:
                self.text_progress = 0
                self.type_timer = 0.0
                self.audio.play("click", volume_scale=0.3)

    def update(self, dt):
        if not self.active or self.current_idx >= len(self._wrapped_lines):
            return

        self.blink_timer += dt
        current_text = self._wrapped_lines[self.current_idx]
        if self.text_progress < len(current_text):
            self.type_timer += dt
            new_chars = int(self.type_timer * self.type_speed)
            if new_chars > self.text_progress:
                self.text_progress = min(len(current_text), new_chars)
        elif self.choices:
            self.choice_reveal_timer += dt

    def draw(self, aspect_correction: float = 1.0):
        if not self.active or self.current_idx >= len(self._wrapped_lines):
            return

        self._ensure_text_objects()

        line = self.lines[self.current_idx]
        speaker = line[0] if line[0] else ""
        raw_color = line[2] if len(line) > 2 else (132, 206, 255)
        tag_color = raw_color if isinstance(raw_color, (tuple, list)) else (132, 206, 255)
        portrait = line[3] if len(line) > 3 else None

        # Determine side (protagonist left, interlocutors right)
        if len(line) > 4 and line[4] in ("left", "right"):
            side = line[4]
        else:
            sp_lower = speaker.lower()
            if any(s in sp_lower for s in ("colleague", "apprentice", "supplier", "girl", "princess", "guard", "wife")):
                side = "right"
            else:
                side = "left"

        # Resolve avatar if character speaks and no explicit portrait passed
        is_narrator = self.is_narration_speaker(speaker)
        if not is_narrator and portrait is None:
            portrait = AvatarRegistry.get(speaker, side, self.era_hint)

        full_wrapped_text = self._wrapped_lines[self.current_idx]
        display_text = full_wrapped_text[:int(self.text_progress)]

        # =====================================================================
        # BRANCH 1 - CINEMATIC LETTERBOX SUBTITLE BAR (ONLY WHEN NO CHOICES)
        # =====================================================================
        if is_narrator and not self.choices:
            self._draw_cinematic_letterbox(speaker, display_text, full_wrapped_text, tag_color)
            return

        # =====================================================================
        # BRANCH 2 - UNIFIED ROUNDED CHARACTER DIALOGUE & INTEGRATED CHOICES
        # =====================================================================
        self._draw_character_dialogue(speaker, display_text, full_wrapped_text, tag_color, portrait, side, aspect_correction)

    def _draw_cinematic_letterbox(self, speaker: str, display_text: str, full_text: str, tag_color: tuple):
        """Render Scene 19 style full-width cinematic letterbox subtitle bar harmonized with dark-navy theme."""
        left, right, bottom, top = get_current_viewport_rect()
        screen_w = right - left
        num_lines = max(1, full_text.count("\n") + 1)
        line_h = 28
        bar_h = max(136, 94 + num_lines * line_h)
        cx = left + screen_w / 2
        cy = bottom + bar_h / 2

        # 1. Full-width deep dark-navy letterbox background
        arcade.draw_rect_filled(
            arcade.XYWH(cx, cy, screen_w, bar_h),
            (11, 17, 30, 232)
        )
        # Top subtle sheen line
        arcade.draw_line(left, bottom + bar_h, right, bottom + bar_h, (tag_color[0], tag_color[1], tag_color[2], 145), 1.5)
        arcade.draw_line(left, bottom + bar_h - 1, right, bottom + bar_h - 1, (255, 255, 255, 28), 1.0)

        # 2. Header Tag (Centered)
        tag_text = speaker.upper() if speaker.strip() else "NARRATION"
        if not tag_text.startswith("❖"):
            tag_text = f"❖   {tag_text}   ❖"

        tag_y = bottom + bar_h - 24
        self._cine_tag_obj.text = tag_text
        self._cine_tag_obj.x = cx
        self._cine_tag_obj.y = tag_y
        self._cine_tag_obj.color = (tag_color[0], tag_color[1], tag_color[2], 255)
        self._cine_tag_obj.draw()

        # 3. Subtitle Body (Centered multiline with stable vertical alignment & drop shadow)
        body_w = max(320, int(min(1080.0, screen_w - 120.0)))
        prompt_y = bottom + 22
        mid_y = (tag_y - 12 + prompt_y + 12) * 0.5
        text_block_h = num_lines * line_h
        body_top_y = int(mid_y + text_block_h * 0.5)

        self._cine_shadow_obj.width = body_w
        self._cine_shadow_obj.text = display_text
        self._cine_shadow_obj.x = cx + 1
        self._cine_shadow_obj.y = body_top_y - 2
        self._cine_shadow_obj.draw()

        self._cine_body_obj.width = body_w
        self._cine_body_obj.text = display_text
        self._cine_body_obj.x = cx
        self._cine_body_obj.y = body_top_y
        self._cine_body_obj.draw()

        # 4. Breathing Continue Prompt (Centered bottom)
        if self.text_progress >= len(full_text):
            pulse = math.sin(self.blink_timer * 4.5)
            alpha = int(170 + 75 * pulse)
            self._cine_prompt_obj.color = (205, 215, 232, alpha)
            self._cine_prompt_obj.x = cx
            self._cine_prompt_obj.y = prompt_y
            self._cine_prompt_obj.draw()

    def _compute_character_layout(self, full_text: str, has_portrait: bool, side: str) -> dict:
        """Compute exact panel and integrated choice-row geometry."""
        left, right, bottom, top = get_current_viewport_rect()
        screen_w = right - left
        base_dialog_cx = left + screen_w / 2
        dialog_box_w = min(float(DIALOG_W), screen_w - 64.0)

        panel_offset_x = 0.0
        if has_portrait:
            panel_offset_x = -80.0 if side == "right" else 80.0
        panel_w = int(dialog_box_w - (160 if has_portrait else 0))

        num_lines = max(1, full_text.count("\n") + 1)
        text_block_h = num_lines * 28 + 6
        top_pad = 32
        mid_gap = 14
        bot_pad = 20

        if self.choices:
            n = len(self.choices)
            choices_total_h = int(n * CHOICE_ROW_H + max(0, n - 1) * CHOICE_ROW_GAP)
            panel_h = max(DIALOG_H, top_pad + text_block_h + mid_gap + choices_total_h + bot_pad)
        else:
            panel_h = max(int(DIALOG_H), top_pad + text_block_h + 36)

        panel_bottom = int(bottom + DIALOG_BOTTOM_MARGIN)
        panel_top = panel_bottom + panel_h
        panel_cx = int(base_dialog_cx + panel_offset_x)
        panel_cy = panel_bottom + panel_h // 2
        panel_left = panel_cx - panel_w // 2
        panel_right = panel_cx + panel_w // 2

        choice_rects: list[tuple[float, float, float, float]] = []
        if self.choices:
            cw = float(panel_w - 64)
            first_top = panel_top - top_pad - text_block_h - mid_gap
            for i in range(len(self.choices)):
                rcy = first_top - CHOICE_ROW_H * 0.5 - i * (CHOICE_ROW_H + CHOICE_ROW_GAP)
                choice_rects.append((float(panel_cx), float(rcy), cw, float(CHOICE_ROW_H)))

        return {
            "left": left,
            "right": right,
            "bottom": bottom,
            "base_dialog_cx": base_dialog_cx,
            "dialog_box_w": dialog_box_w,
            "panel_cx": panel_cx,
            "panel_cy": panel_cy,
            "panel_w": panel_w,
            "panel_h": panel_h,
            "panel_left": panel_left,
            "panel_right": panel_right,
            "panel_top": panel_top,
            "panel_bottom": panel_bottom,
            "top_pad": top_pad,
            "choice_rects": choice_rects,
        }

    def _draw_character_dialogue(self, speaker: str, display_text: str, full_text: str, tag_color: tuple, portrait, side: str, aspect_correction: float):
        """Render unified rounded dark-navy dialogue box with top-left capsule speaker pill and integrated choices."""
        has_portrait = portrait is not None
        layout = self._compute_character_layout(full_text, has_portrait, side)

        base_dialog_cx = layout["base_dialog_cx"]
        dialog_box_w = layout["dialog_box_w"]
        panel_cx = layout["panel_cx"]
        panel_cy = layout["panel_cy"]
        panel_w = layout["panel_w"]
        panel_h = layout["panel_h"]
        panel_left = layout["panel_left"]
        panel_right = layout["panel_right"]
        panel_top = layout["panel_top"]
        panel_bottom = layout["panel_bottom"]
        self._choice_rects = layout["choice_rects"]

        pill_rgb = _pastel_pill_color(tag_color)

        # 1. Character Portrait Card (sleek matching rounded dark-navy card aligned to panel bottom)
        if has_portrait:
            tex_aspect = portrait.width / max(1, portrait.height)
            if side == "right":
                port_h = 216
                port_w = int(min(148, port_h * tex_aspect * aspect_correction))
                port_x = int(panel_right + 14 + port_w // 2)
            else:
                port_h = 204
                port_w = int(min(142, port_h * tex_aspect * aspect_correction))
                port_x = int(panel_left - 14 - port_w // 2)
            port_y = int(panel_bottom + port_h // 2)

            # Soft drop shadow + rounded dark-navy portrait chassis
            draw_rounded_rect_filled(port_x, port_y - 3, port_w + 8, port_h + 8, 16, (4, 6, 12, 130))
            draw_rounded_rect_filled(port_x, port_y, port_w + 4, port_h + 4, 14, (11, 17, 30, 232))
            arcade.draw_texture_rect(portrait, arcade.XYWH(port_x, port_y, port_w - 6, port_h - 6))
            draw_rounded_rect_outline(port_x, port_y, port_w + 4, port_h + 4, 14, (56, 78, 114, 195), 1.5)

        # 2. Main Rounded Dark-Navy Dialogue Chassis (matching reference aesthetic)
        draw_rounded_rect_filled(panel_cx, panel_cy - 3, panel_w + 8, panel_h + 8, DIALOG_RADIUS + 2, (4, 6, 12, 135))
        draw_rounded_rect_filled(panel_cx, panel_cy, panel_w, panel_h, DIALOG_RADIUS, (11, 17, 30, 238))
        draw_rounded_rect_outline(panel_cx, panel_cy, panel_w, panel_h, DIALOG_RADIUS, (48, 68, 102, 178), 1.5)

        # Subtle inner top sheen
        arcade.draw_line(
            panel_left + DIALOG_RADIUS, panel_top - 1,
            panel_right - DIALOG_RADIUS, panel_top - 1,
            (180, 210, 255, 24), 1.0
        )

        # 3. Top-Left Overlapping Capsule Speaker Pill Badge
        display_speaker = speaker.strip() if speaker and speaker.strip() else "Speaker"
        self._measure_text_obj.font_size = FONT_SIZE_SPEAKER
        self._measure_text_obj.text = display_speaker
        badge_w = max(108, int(self._measure_text_obj.content_width + 40))
        badge_h = 32
        badge_x = int(panel_left + 26 + badge_w // 2)
        badge_y = int(panel_top + 1)

        # Pill subtle shadow + solid bright pastel fill + dark bold speaker text
        draw_rounded_rect_filled(badge_x, badge_y - 2, badge_w + 4, badge_h + 4, badge_h * 0.5 + 1, (4, 6, 12, 110))
        draw_rounded_rect_filled(badge_x, badge_y, badge_w, badge_h, badge_h * 0.5, (*pill_rgb, 255))

        self._speaker_text_obj.text = display_speaker
        self._speaker_text_obj.x = badge_x
        self._speaker_text_obj.y = badge_y
        self._speaker_text_obj.color = (12, 18, 32, 255)
        self._speaker_text_obj.draw()

        # 4. Dialogue Body Text (upper section of unified rounded panel)
        text_x = int(panel_left + 32)
        text_y = int(panel_top - layout["top_pad"])
        text_w = int(panel_w - 64)

        self._shadow_text_obj.width = text_w
        self._shadow_text_obj.text = display_text
        self._shadow_text_obj.x = text_x + 1
        self._shadow_text_obj.y = text_y - 2

        self._body_text_obj.width = text_w
        self._body_text_obj.text = display_text
        self._body_text_obj.x = text_x
        self._body_text_obj.y = text_y
        self._body_text_obj.color = (242, 246, 255, 255)

        self._shadow_text_obj.draw()
        self._body_text_obj.draw()

        # 5. Integrated Stacked Choice Buttons OR Breathing Continue Indicator
        if self.choices:
            # Subtle top-right hint fades in right as the first choice starts revealing
            hint_alpha = self._choice_row_alpha(0)
            if self.choice_hint and hint_alpha > 0.02:
                self._choice_hint_obj.text = self.choice_hint
                self._choice_hint_obj.x = panel_right - 32
                self._choice_hint_obj.y = panel_top - 16
                self._choice_hint_obj.color = (138, 162, 198, int(190 * hint_alpha))
                self._choice_hint_obj.draw()

            self._ensure_choice_text_objs(len(self.choices))
            for idx, (label, rect) in enumerate(zip(self.choices, self._choice_rects)):
                cf = self._choice_row_alpha(idx)
                if cf <= 0.02:
                    continue
                rcx, base_rcy, rw, rh = rect
                # Subtle upward float (6px -> 0px) as each row eases in
                rcy = base_rcy - 6.0 * (1.0 - cf)
                is_hovered = (self.choice_hovered == idx)

                row_bg = (32, 48, 76, int(246 * cf)) if is_hovered else (20, 30, 48, int(228 * cf))
                row_border = (*pill_rgb, int(235 * cf)) if is_hovered else (56, 76, 110, int(165 * cf))
                row_bw = 1.8 if is_hovered else 1.2

                draw_rounded_rect_filled(rcx, rcy, rw, rh, CHOICE_RADIUS, row_bg)
                draw_rounded_rect_outline(rcx, rcy, rw, rh, CHOICE_RADIUS, row_border, row_bw)

                # Subtle glowing left accent bar on hover
                if is_hovered:
                    accent_x = rcx - rw * 0.5 + 8
                    draw_rounded_rect_filled(accent_x, rcy, 4, rh - 16, 2, (*pill_rgb, int(245 * cf)))

                # Left-aligned choice text
                txt_obj = self._choice_text_objs[idx]
                txt_obj.text = label
                txt_obj.x = int(rcx - rw * 0.5 + (22 if is_hovered else 18))
                txt_obj.y = int(rcy)
                txt_obj.color = (255, 255, 255, int(255 * cf)) if is_hovered else (228, 236, 248, int(255 * cf))
                txt_obj.draw()

                # Subtle right-aligned key shortcut badge
                key_obj = self._choice_key_objs[idx]
                key_obj.text = f"[{idx + 1}]"
                key_obj.x = int(rcx + rw * 0.5 - 16)
                key_obj.y = int(rcy)
                key_obj.color = (*pill_rgb, int(240 * cf)) if is_hovered else (126, 148, 184, int(155 * cf))
                key_obj.draw()
        elif self.text_progress >= len(full_text):
            pulse = math.sin(self.blink_timer * 4.5)
            alpha = int(175 + 70 * pulse)
            shift_x = int(pulse * 3)

            hint_x = int(panel_right - 30 + shift_x)
            hint_y = int(panel_bottom + 20)

            self._prompt_text_obj.x = hint_x
            self._prompt_text_obj.y = hint_y
            self._prompt_text_obj.color = (*pill_rgb, alpha)
            self._prompt_text_obj.draw()


class NarrationBar(DialogueBox):
    """Direct alias/subclass for Scene 19 style full-width cinematic letterbox."""
    def __init__(self):
        super().__init__()

    def start_narration(self, lines, on_complete=None):
        formatted = []
        for item in lines:
            if isinstance(item, str):
                formatted.append(("NARRATION", item, (235, 198, 110)))
            elif len(item) == 2:
                formatted.append((item[0], item[1], (235, 198, 110)))
            else:
                formatted.append(item)
        self.start_dialogue(formatted, on_complete=on_complete)
