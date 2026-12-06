"""Scene 0: Main Menu and Prologue Hub for The Last Ingredient."""
import math
from textwrap import wrap

import arcade
from core.constants import SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_GOLD, START_FULLSCREEN, ASSETS_DIR
from core.achievements import get_all_unlocked_achievements
from core.audio import AudioManager
from core.base_view import BaseGameView


class MenuView(BaseGameView):

    def __init__(self):
        super().__init__()
        self.audio = AudioManager()
        art = ASSETS_DIR / "menu"
        self.background = arcade.load_texture(art / "kitchen-layered.png")
        ui = art / "ui-premium-v1"
        self.title_art = arcade.load_texture(ui / "title.png")
        self.button_art = {
            name: arcade.load_texture(ui / f"{name}.png")
            for name in ("primary-normal", "primary-hover", "secondary-normal", "secondary-hover")
        }
        self.ambient_time = 0.0
        self.time_flow = 0.0
        self.energy_time = 0.0
        self.energy_mote = arcade.load_texture(art / "native-cyan-mote.png")
        self.flow_frames = [
            arcade.load_texture(art / "letter-strokes-clean-edge" / f"{index:02}.png")
            for index in range(72)
        ]
        self.branch = arcade.load_texture(art / "flower-branch.png")
        self.petal = arcade.load_texture(art / "flower-petal.png")
        self.props = {
            name: arcade.load_texture(art / f"{name}.png")
            for name in ("bowl", "ring", "beast", "crown", "gear")
        }
        self.steam_frames = [
            arcade.load_texture(art / "steam-moving-fixed-height" / f"{index:02}.png")
            for index in range(48)
        ]
        self.bowl_cast_shadow = arcade.make_soft_circle_texture(
            256, (19, 10, 6, 255), center_alpha=180, outer_alpha=0,
        )
        self.bowl_contact_shadow = arcade.make_soft_circle_texture(
            128, (10, 6, 4, 255), center_alpha=225, outer_alpha=0,
        )
        self.buttons = [
            ("start", "Start Journey", 270, 389, 362, 57),
            ("story", "Story Synopsis", 270, 321, 362, 48),
            ("achievements", "Achievements", 270, 262, 362, 48),
            ("exit", "Exit Game", 270, 203, 362, 48),
        ]
        self.hovered_btn = None
        self.show_story_modal = False
        self.show_achievements_modal = False
        self.unlocked_achievements = set()

    def on_show_view(self):
        super().on_show_view()
        self.audio.play_bgm("02_modern_rainy_sad_trio", volume=0.20)

    def on_update(self, dt):
        self.ambient_time = (self.ambient_time + dt) % 6
        self.time_flow = (self.time_flow + dt) % 6
        self.energy_time = (self.energy_time + dt) % 12

    def _draw_prop(self, name, x, y, width, angle=0):
        texture = self.props[name]
        height = width * texture.height / texture.width
        arcade.draw_texture_rect(texture, arcade.XYWH(x, y, width, height), angle=angle)

    def _draw_time_background(self, width, height, scale):
        image_width = self.background.width * scale
        image_height = self.background.height * scale
        left = (width - image_width) / 2
        top = (height + image_height) / 2
        scene = self.flow_frames[int(self.time_flow * 12) % len(self.flow_frames)]
        arcade.draw_texture_rect(
            self.background, arcade.XYWH(width / 2, height / 2, image_width, image_height),
        )
        patch_width = scene.width * scale
        patch_height = scene.height * scale
        arcade.draw_texture_rect(
            scene,
            arcade.XYWH(left + image_width - patch_width / 2,
                        top - patch_height / 2, patch_width, patch_height),
        )

    def _draw_energy_streams(self, left, top, image_width, image_height):
        """Carry visible motes and short trails along the painted cyan ribbons."""
        # Cubic paths are measured in the original 1672 x 941 painting.
        paths = (
            ((1596, 5), (1745, 119), (1618, 217), (1510, 293)),
            ((1657, 164), (1618, 274), (1390, 318), (1420, 493)),
            ((1661, 329), (1524, 357), (1467, 462), (1518, 524)),
        )
        def point_at(points, t):
            inverse = 1.0 - t
            weights = (inverse ** 3, 3 * inverse ** 2 * t,
                       3 * inverse * t ** 2, t ** 3)
            x = sum(point[0] * weight for point, weight in zip(points, weights))
            y = sum(point[1] * weight for point, weight in zip(points, weights))
            return left + image_width * x / 1672, top - image_height * y / 941

        pixel_scale = image_width / 1672
        for path_index, points in enumerate(paths):
            for index in range(12):
                speed = (2 + index % 2) / 12
                phase = (self.energy_time * speed + index / 12 + path_index * 0.19) % 1
                fade = math.sin(math.pi * phase) ** 2
                x, y = point_at(points, phase)
                # Reuse a particle extracted from the original painting.
                size = pixel_scale * (8 + index % 3 * 2)
                arcade.draw_texture_rect(
                    self.energy_mote, arcade.XYWH(x, y, size, size),
                    alpha=int(255 * fade),
                )
                for step in range(1, 4):
                    tail = max(0.0, phase - step * 0.006)
                    tail_x, tail_y = point_at(points, tail)
                    arcade.draw_texture_rect(
                        self.energy_mote,
                        arcade.XYWH(tail_x, tail_y, size * 0.7, size * 0.7),
                        alpha=int(65 * fade * (1 - step / 4)),
                    )

    def on_draw(self):
        self.clear(color=(19, 17, 17))

        # Cover the physical viewport at the texture's native aspect ratio.
        self.window.default_camera.use()
        width, height = self.window.get_size()
        texture = self.background
        scale = max(width / texture.width, height / texture.height)
        self._draw_time_background(width, height, scale)

        image_width = texture.width * scale
        image_height = texture.height * scale
        left = (width - image_width) / 2
        top = (height + image_height) / 2
        angle = math.sin(self.ambient_time * math.tau / 6) * 1.3
        radians = math.radians(angle)
        branch_width = image_width * (440 / 836)
        branch_height = branch_width * self.branch.height / self.branch.width
        # Rotate the branch around its root at the upper-right edge.
        offset_x = -branch_width * (210 / 440)
        offset_y = -branch_height / 2
        root_x = left + image_width * (780 / 836)
        root_y = top + image_height * (12 / 470)
        branch_x = root_x + offset_x * math.cos(radians) - offset_y * math.sin(radians)
        branch_y = root_y + offset_x * math.sin(radians) + offset_y * math.cos(radians)
        arcade.draw_texture_rect(
            self.branch, arcade.XYWH(branch_x, branch_y, branch_width, branch_height),
            angle=angle,
        )
        for index in range(4):
            phase = (self.ambient_time / 6 + index / 4) % 1
            x = (680 - index * 30 - phase * 65 + math.sin(phase * math.tau) * 14) / 836
            y = (75 + phase * 220) / 470
            size = image_width * (8 / 836)
            arcade.draw_texture_rect(
                self.petal,
                arcade.XYWH(left + image_width * x, top - image_height * y, size, size),
                angle=phase * 360, alpha=int(255 * math.sin(math.pi * phase)),
            )

        self._draw_energy_streams(left, top, image_width, image_height)

        # Use a centered, uniformly scaled design area for props and text.
        self.use_game_camera()
        # Broad cast shadow and tight contact shadow anchor the bowl to the tabletop.
        arcade.draw_texture_rect(
            self.bowl_cast_shadow, arcade.XYWH(909, 143, 272, 50), angle=-4,
        )
        arcade.draw_texture_rect(
            self.bowl_contact_shadow, arcade.XYWH(936, 148, 143, 21),
        )
        self._draw_prop("bowl", 937, 267, 344)
        # Baked ImageGen steam frames: playback only, with no procedural smoke drawing.
        steam = self.steam_frames[int(self.energy_time * 12) % len(self.steam_frames)]
        steam_width = 194
        steam_height = steam_width * steam.height / steam.width
        arcade.draw_texture_rect(
            steam, arcade.XYWH(929, 310 + steam_height / 2, steam_width, steam_height),
            alpha=150,
        )
        arcade.draw_ellipse_filled(1147, 181, 72, 15, (33, 16, 8, 115))
        self._draw_prop("ring", 1151, 211, 84, 8)
        self._draw_prop("beast", 661, 191, 73, 15)
        self._draw_prop("crown", 724, 180, 73, 2)
        self._draw_prop("gear", 790, 163, 73, -12)

        cream = (253, 235, 200)
        serif = ("Georgia", "Times New Roman")
        title_width = 500
        title_height = title_width * self.title_art.height / self.title_art.width
        arcade.draw_texture_rect(
            self.title_art, arcade.XYWH(335, 592, title_width, title_height),
        )
        arcade.draw_text("One Chance to Begin Again", 335, 480, (235, 205, 159), 18,
                         font_name=serif, italic=True, anchor_x="center")

        for btn_id, label, x, y, width, height in self.buttons:
            active = self.hovered_btn == btn_id
            kind = "primary" if btn_id == "start" else "secondary"
            state = "hover" if active else "normal"
            texture = self.button_art[f"{kind}-{state}"]
            arcade.draw_texture_rect(texture, arcade.XYWH(x, y, width, height))
            color = (255, 237, 198) if active else (238, 216, 177)
            arcade.draw_text(label, x, y + 1, color, 18,
                             font_name=serif, anchor_x="center", anchor_y="center")

        arcade.draw_text("WASD / Arrows   Move     ·     E   Interact     ·     Space / Click   Advance Dialogue",
                         89, 49, (232, 215, 194), 12)

        if self.show_story_modal:
            self._draw_story_modal()
        elif self.show_achievements_modal:
            self._draw_achievements_modal()

    def update_camera(self):
        if self.camera and self.window:
            width, height = self.window.get_size()
            scale = min(width / SCREEN_WIDTH, height / SCREEN_HEIGHT)
            half_width, half_height = width / (2 * scale), height / (2 * scale)
            self.camera.viewport = arcade.LRBT(0, width, 0, height)
            self.camera.projection = arcade.LRBT(-half_width, half_width, -half_height, half_height)
            self.camera.position = (SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)

    def to_virtual_coords(self, x, y):
        width, height = self.window.get_size()
        scale = min(width / SCREEN_WIDTH, height / SCREEN_HEIGHT)
        return ((x - width / 2) / scale + SCREEN_WIDTH / 2,
                (y - height / 2) / scale + SCREEN_HEIGHT / 2)

    def _button_at(self, x, y):
        for button_id, _, cx, cy, width, height in self.buttons:
            if abs(x - cx) <= width / 2 and abs(y - cy) <= height / 2:
                return button_id
        return None

    def _draw_story_modal(self):
        cx, cy = SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2
        arcade.draw_rect_filled(
            arcade.XYWH(cx, cy, SCREEN_WIDTH * 2, SCREEN_HEIGHT * 2), (0, 0, 0, 205)
        )
        panel = arcade.XYWH(cx, cy, 860, 526)
        arcade.draw_rect_filled(panel, (27, 24, 23, 252))
        arcade.draw_rect_outline(panel, (164, 121, 73), 1.5)

        left, right = cx - 370, cx + 370
        gold = (235, 193, 131)
        cream = (240, 225, 207)
        arcade.draw_text("Story Synopsis", left, 547, cream, 32,
                         font_name=("Georgia", "Times New Roman"))
        arcade.draw_line(left, 526, right, 526, (116, 85, 56), 1)

        if not hasattr(self, "_synopsis_text"):
            sections = (
                (
                    "Midnight Soup",
                    "After a food poisoning incident costs him his restaurant and home, a chef "
                    "returns on a rainy night to cook a bowl of egg noodles. At midnight, three "
                    "cards carry him into prehistory, a royal court, and the future.",
                ),
                (
                    "The Revelation",
                    "In a future laboratory, he learns that his attempts to change the past "
                    "caused the very tragedies he hoped to prevent.",
                ),
                (
                    "The Final Choice",
                    "Launching another jump repeats the cycle. If he lets the past rest, "
                    "he wakes to a quiet morning and shares two bowls of noodles with his wife.",
                ),
            )
            self._synopsis_text = []
            y = 502
            for heading, paragraph in sections:
                title = arcade.Text(heading, left, y, gold, 16, bold=True, anchor_y="top")
                self._synopsis_text.append(title)
                y -= 30
                for line in wrap(paragraph, width=82):
                    self._synopsis_text.append(
                        arcade.Text(line, left, y, cream, 15, anchor_y="top")
                    )
                    y -= 25
                y -= 18
        for label in self._synopsis_text:
            label.draw()

        arcade.draw_line(left, 158, right, 158, (116, 85, 56), 1)
        arcade.draw_text("Click anywhere or press Esc to close", cx, 126,
                         (195, 181, 168), 12, anchor_x="center")

    def _draw_achievements_modal(self):
        cx = SCREEN_WIDTH / 2
        cy = SCREEN_HEIGHT / 2
        arcade.draw_rect_filled(arcade.XYWH(cx, cy, SCREEN_WIDTH * 2, SCREEN_HEIGHT * 2), (0, 0, 0, 205))
        panel = arcade.XYWH(cx, cy, 580, 320)
        arcade.draw_rect_filled(panel, (27, 24, 23, 250))
        arcade.draw_rect_outline(panel, COLOR_GOLD, 1.5)
        arcade.draw_text("Achievements", cx, cy + 112, COLOR_GOLD, 26,
                         font_name=("Georgia", "Times New Roman"), anchor_x="center")
        for name, y in (("A Fate of My Own Making", cy + 38), ("One More Tomorrow", cy - 26)):
            unlocked = name in self.unlocked_achievements
            arcade.draw_rect_filled(arcade.XYWH(cx, y, 500, 50), (48, 39, 32))
            arcade.draw_text(name, cx - 232, y, (253, 235, 200), 15, anchor_y="center")
            arcade.draw_text("Unlocked" if unlocked else "Locked", cx + 232, y,
                             COLOR_GOLD if unlocked else (195, 181, 168), 13,
                             anchor_x="right", anchor_y="center")
        arcade.draw_text("Click anywhere or press Esc to close", cx, cy - 113,
                         (195, 181, 168), 12, anchor_x="center")

    def on_mouse_motion(self, x, y, dx, dy):
        vx, vy = self.to_virtual_coords(x, y)
        if self.show_story_modal or self.show_achievements_modal:
            return
        self.hovered_btn = self._button_at(vx, vy)

    def on_mouse_press(self, x, y, button, modifiers):
        if button != arcade.MOUSE_BUTTON_LEFT:
            return
        vx, vy = self.to_virtual_coords(x, y)
        self.audio.play("click")
        if self.show_story_modal:
            self.show_story_modal = False
            return
        if self.show_achievements_modal:
            self.show_achievements_modal = False
            return

        selected = self._button_at(vx, vy)
        if selected == "start":
            from scenes.modern_view import ModernKitchenView
            self.window.show_view(ModernKitchenView())
        elif selected == "achievements":
            self.unlocked_achievements = get_all_unlocked_achievements()
            self.show_achievements_modal = True
        elif selected == "story":
            self.show_story_modal = True
        elif selected == "exit":
            self.window.close()

    def on_key_press(self, key, modifiers):
        if key == arcade.key.F11:
            self.toggle_fullscreen()
        elif key == arcade.key.ESCAPE:
            if self.show_story_modal:
                self.show_story_modal = False
            elif self.show_achievements_modal:
                self.show_achievements_modal = False
            else:
                self.window.close()



if __name__ == "__main__":
    import sys
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    window = arcade.Window(SCREEN_WIDTH, SCREEN_HEIGHT, "The Last Ingredient - Main Menu", resizable=False, fullscreen=START_FULLSCREEN)
    if START_FULLSCREEN:
        window.set_fullscreen(True)
    view = MenuView()
    window.show_view(view)
    arcade.run()

