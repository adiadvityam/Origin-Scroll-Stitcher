import os
import threading
import cv2
import time


os.environ['KIVY_WINDOW_ICON'] = 'icon.png'
from kivy.config import Config
Config.set('kivy', 'window_icon', 'icon.png')

from kivy.lang import Builder
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, Line, Rectangle, Ellipse
from kivymd.app import MDApp
from kivymd.uix.button import MDFillRoundFlatButton, MDFlatButton
from kivymd.uix.filemanager import MDFileManager
from kivymd.uix.screen import MDScreen
from kivymd.uix.card import MDCard
from kivymd.uix.dialog import MDDialog
from kivymd.uix.label import MDLabel
from kivymd.uix.menu import MDDropdownMenu
from kivymd.toast import toast
from kivy.core.window import Window
from kivy.properties import ListProperty, BooleanProperty
from kivy.clock import Clock
from kivy.utils import platform

# Import logic
import stitcher_core

# Set window size for desktop testing
if platform != 'android':
    Window.size = (400, 750)

KV = '''
#:import HexColor kivy.utils.get_color_from_hex

<CommonLabel@MDLabel>:
    theme_text_color: "Custom"
    text_color: 0.9, 0.9, 0.9, 1

<HelpContent>:
    orientation: "vertical"
    size_hint_y: None
    height: "300dp"
    ScrollView:
        do_scroll_x: False
        MDLabel:
            id: help_text
            text: ""
            markup: True
            adaptive_height: True
            theme_text_color: "Custom"
            text_color: 0.8, 0.8, 0.8, 1
            padding: "10dp"

<InputCard@MDCard>:
    orientation: "vertical"
    padding: "15dp"
    spacing: "10dp"
    radius: [15]
    md_bg_color: 0.1, 0.1, 0.1, 1
    elevation: 2
    size_hint_y: None
    adaptive_height: True

ScreenManager:
    HomeScreen:
    CropScreen:

<HomeScreen>:
    name: 'home'
    md_bg_color: 0, 0, 0, 1

    BoxLayout:
        orientation: 'vertical'
        padding: "20dp"
        spacing: "10dp"

        # --- HEADER SECTION ---
        BoxLayout:
            orientation: 'vertical'
            size_hint_y: None
            height: "100dp"
            spacing: "5dp"

            # Top Row: Menu, Logo, Title
            BoxLayout:
                orientation: 'horizontal'
                size_hint_x: 1
                padding: ["5dp", 0, "10dp", 0]

                MDIconButton:
                    icon: "menu"
                    theme_text_color: "Custom"
                    text_color: 1, 1, 1, 1
                    pos_hint: {"center_y": .5}
                    size_hint_x: 0.15
                    on_release: app.open_menu(self)

                Image:
                    source: 'logo_header.png'
                    size_hint_x: 0.25
                    allow_stretch: True
                    keep_ratio: True
                    color: (1,1,1,1) if self.source else (0,0,0,0)

                MDLabel:
                    text: "SCROLL STITCHER"
                    halign: "left"
                    valign: "center"
                    font_style: "H5"
                    theme_text_color: "Custom"
                    text_color: 1, 1, 1, 1
                    bold: True
                    size_hint_x: 0.6
                    padding: ["10dp", 0]

            # Creator Badge
            MDLabel:
                text: "CREATED BY ADIV"
                halign: "center"
                font_style: "Overline"
                theme_text_color: "Custom"
                text_color: 0, 1, 0.8, 1
                size_hint_y: None
                height: "20dp"

        ScrollView:
            BoxLayout:
                orientation: 'vertical'
                spacing: "20dp"
                size_hint_y: None
                height: self.minimum_height
                padding: [0, 10, 0, 40]

                # --- STEP 1: FILE ---
                InputCard:
                    CommonLabel:
                        text: "1. SOURCE VIDEO"
                        bold: True
                        font_style: "Subtitle2"
                        size_hint_y: None
                        height: "30dp"

                    MDLabel:
                        id: file_label
                        text: "No file selected"
                        halign: "center"
                        theme_text_color: "Custom"
                        text_color: 0.6, 0.6, 0.6, 1
                        size_hint_y: None
                        height: "30dp"

                    MDFillRoundFlatButton:
                        text: "BROWSE FILES"
                        pos_hint: {"center_x": .5}
                        md_bg_color: 0.2, 0.2, 0.2, 1
                        on_release: root.open_file_manager()

                # --- STEP 2: PARAMETERS ---
                InputCard:
                    CommonLabel:
                        text: "2. CONFIGURATION"
                        bold: True
                        font_style: "Subtitle2"
                        size_hint_y: None
                        height: "30dp"

                    GridLayout:
                        cols: 2
                        spacing: "10dp"
                        size_hint_y: None
                        height: self.minimum_height
                        row_default_height: "80dp"
                        row_force_default: True

                        MDTextField:
                            id: min_motion
                            hint_text: "Min Motion"
                            text: "10.0"
                            helper_text: "Ignore < X px"
                            helper_text_mode: "persistent"
                            line_color_normal: 0.5, 0.5, 0.5, 1
                            line_color_focus: 0, 1, 0.8, 1
                            text_color_normal: 1, 1, 1, 1
                            hint_text_color_normal: 0.6, 0.6, 0.6, 1

                        MDTextField:
                            id: micro_motion
                            hint_text: "Micro Motion"
                            text: "0.0"
                            helper_text: "Drift < X px"
                            helper_text_mode: "persistent"
                            line_color_normal: 0.5, 0.5, 0.5, 1
                            line_color_focus: 0, 1, 0.8, 1
                            text_color_normal: 1, 1, 1, 1
                            hint_text_color_normal: 0.6, 0.6, 0.6, 1

                        MDTextField:
                            id: min_conf
                            hint_text: "Confidence"
                            text: "0.15"
                            helper_text: "0.0 - 1.0"
                            helper_text_mode: "persistent"
                            line_color_normal: 0.5, 0.5, 0.5, 1
                            line_color_focus: 0, 1, 0.8, 1
                            text_color_normal: 1, 1, 1, 1
                            hint_text_color_normal: 0.6, 0.6, 0.6, 1

                        MDTextField:
                            id: patience
                            hint_text: "Patience"
                            text: "3"
                            helper_text: "Frames"
                            helper_text_mode: "persistent"
                            line_color_normal: 0.5, 0.5, 0.5, 1
                            line_color_focus: 0, 1, 0.8, 1
                            text_color_normal: 1, 1, 1, 1
                            hint_text_color_normal: 0.6, 0.6, 0.6, 1

                        MDTextField:
                            id: frame_skip
                            hint_text: "Frame Skip"
                            text: "0"
                            helper_text: "Frames to skip"
                            helper_text_mode: "persistent"
                            line_color_normal: 0.5, 0.5, 0.5, 1
                            line_color_focus: 0, 1, 0.8, 1
                            text_color_normal: 1, 1, 1, 1
                            hint_text_color_normal: 0.6, 0.6, 0.6, 1

                        MDTextField:
                            id: max_scroll_frac
                            hint_text: "Max Scroll"
                            text: "0.9"
                            helper_text: "Max screen %"
                            helper_text_mode: "persistent"
                            line_color_normal: 0.5, 0.5, 0.5, 1
                            line_color_focus: 0, 1, 0.8, 1
                            text_color_normal: 1, 1, 1, 1
                            hint_text_color_normal: 0.6, 0.6, 0.6, 1

                # --- STEP 3: CROP ---
                MDFillRoundFlatButton:
                    id: btn_crop
                    text: "3. ADJUST CROP AREA"
                    disabled: True
                    pos_hint: {"center_x": .5}
                    size_hint_x: 0.9
                    md_bg_color: 0.3, 0.3, 0.8, 1
                    on_release: root.go_to_crop()

        # --- FOOTER ---
        BoxLayout:
            orientation: 'vertical'
            size_hint_y: None
            height: "100dp"
            padding: "10dp"
            spacing: "5dp"

            MDLabel:
                text: "Status:"
                theme_text_color: "Custom"
                text_color: 0.7, 0.7, 0.7, 1
                font_style: "Caption"

            MDLabel:
                id: status_label
                text: "Waiting for video..."
                theme_text_color: "Custom"
                text_color: 1, 1, 1, 1
                bold: True

            MDProgressBar:
                id: progress_bar
                value: 0
                color: 0, 1, 0.8, 1

            MDFillRoundFlatButton:
                id: btn_start
                text: "START PROCESSING"
                disabled: True
                pos_hint: {"center_x": .5}
                size_hint_x: 1
                md_bg_color: 0, 0.7, 0, 1
                on_release: root.start_processing()

<CropScreen>:
    name: 'crop'
    md_bg_color: 0, 0, 0, 1

    BoxLayout:
        orientation: 'vertical'

        # --- HEADER ---
        BoxLayout:
            size_hint_y: None
            height: "50dp"
            padding: "10dp"
            md_bg_color: 0.1, 0.1, 0.1, 1

            MDLabel:
                text: "ADJUST CROP BOX"
                bold: True
                theme_text_color: "Custom"
                text_color: 1, 1, 1, 1
                halign: "center"

        # --- CANVAS ---
        RelativeLayout:
            id: container

            Image:
                id: preview_img
                source: ''
                allow_stretch: True
                keep_ratio: True
                pos_hint: {'center_x': 0.5, 'center_y': 0.5}

            MDLabel:
                id: instruction_label
                text: "Drag edges to resize. Drag center to move."
                halign: "center"
                theme_text_color: "Custom"
                text_color: 1, 1, 1, 0.5
                font_style: "Caption"
                pos_hint: {'center_x': 0.5, 'y': 0.05}

        # --- FOOTER ---
        BoxLayout:
            size_hint_y: None
            height: "70dp"
            padding: "10dp"
            spacing: "20dp"
            md_bg_color: 0.1, 0.1, 0.1, 1

            MDFillRoundFlatButton:
                text: "RESET FULL"
                md_bg_color: 0.4, 0.4, 0.4, 1
                on_release: root.reset_crop_btn()

            MDFillRoundFlatButton:
                text: "DONE"
                size_hint_x: 0.7
                md_bg_color: 0, 0.7, 0, 1
                on_release: root.save_and_back()
'''

class HelpContent(BoxLayout):
    pass

class HomeScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.selected_video = None
        self.internal_pdf_to_save = None

        if platform != 'android':
            self.file_manager = MDFileManager(
                exit_manager=self.exit_manager,
                select_path=self.select_desktop_path,
                preview=False,
            )

    # ==========================================================
    # FILE PICKER LOGIC (ANDROID NATIVE vs DESKTOP)
    # ==========================================================
    def open_file_manager(self):
        if platform == 'android':
            self.open_android_picker()
        else:
            path = os.path.expanduser("~")
            self.file_manager.show(path)

    # -- DESKTOP --
    def select_desktop_path(self, path):
        self.exit_manager()
        if path.lower().endswith(('.mp4', '.mkv', '.avi', '.mov', '.webm', '.flv')):
            self.process_selected_file(path, os.path.basename(path))
        else:
            toast("Please select a video file")

    def exit_manager(self, *args):
        self.file_manager.close()

    # -- ANDROID (SAF PERMISSIONLESS) --
    def open_android_picker(self):
        from jnius import autoclass, cast
        from android import activity

        try:
            Intent = autoclass('android.content.Intent')
            intent = Intent(Intent.ACTION_GET_CONTENT)
            intent.setType("video/*")

            # Bind native result event
            activity.bind(on_activity_result=self.on_file_picked_result)

            # Launch intent
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            current_activity = cast('android.app.Activity', PythonActivity.mActivity)
            current_activity.startActivityForResult(intent, 1001)
        except Exception as e:
            self.update_status(f"Picker Error: {e}")

    def on_file_picked_result(self, requestCode, resultCode, intent):
        from android import activity
        activity.unbind(on_activity_result=self.on_file_picked_result)

        if requestCode == 1001 and resultCode == -1: # RESULT_OK
            uri = intent.getData()
            self.ids.status_label.text = "Copying video securely to memory..."
            # Run in thread so Kivy UI doesn't freeze
            threading.Thread(target=self.copy_android_uri_to_cache, args=(uri,)).start()

    def copy_android_uri_to_cache(self, uri):
        import os
        import shutil
        from jnius import autoclass, cast
        from android.storage import app_storage_path

        try:
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            current_activity = cast('android.app.Activity', PythonActivity.mActivity)
            resolver = current_activity.getContentResolver()

            # Get native Linux File Descriptor from Android's secure URI
            pfd = resolver.openFileDescriptor(uri, "r")
            fd = pfd.getFd()

            # Create an internal copy for OpenCV to read
            local_path = os.path.join(app_storage_path(), "temp_source.mp4")

            # Use pure Python C-backed shutil to copy
            # CRITICAL FIX: closefd=False prevents Android fdsan from crashing the app!
            with os.fdopen(fd, 'rb', closefd=False) as f_in:
                with open(local_path, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)

            # Now Java safely closes its own file descriptor
            pfd.close()

            # Pass back to UI safely
            Clock.schedule_once(lambda dt: self.process_selected_file(local_path, "Secured Video File"))
        except Exception as e:
            Clock.schedule_once(lambda dt: self.update_status(f"Import failed: {e}"))

    def process_selected_file(self, absolute_path, display_name):
        self.selected_video = absolute_path
        self.ids.file_label.text = display_name
        self.ids.file_label.text_color = (0, 1, 0.8, 1)
        self.ids.btn_crop.disabled = False
        self.ids.status_label.text = "Video loaded. Draw crop area."

    def go_to_crop(self):
        self.manager.current = 'crop'
        self.manager.get_screen('crop').load_video(self.selected_video)

    def enable_start(self):
        self.ids.btn_start.disabled = False

    def start_processing(self):
        crop_screen = self.manager.get_screen('crop')

        if not crop_screen.final_crop_box:
            if not self.selected_video:
                toast("No video selected")
                return
            cap = cv2.VideoCapture(self.selected_video)
            ret, frame = cap.read()
            cap.release()
            if ret:
                h, w, _ = frame.shape
                crop_screen.final_crop_box = (0, h, 0, w)
            else:
                toast("Could not read video")
                return

        try:
            p_min_motion = float(self.ids.min_motion.text)
            p_micro_motion = float(self.ids.micro_motion.text)
            p_min_conf = float(self.ids.min_conf.text)
            p_patience = int(self.ids.patience.text)
            p_frame_skip = int(self.ids.frame_skip.text)
            p_max_scroll = float(self.ids.max_scroll_frac.text)
        except ValueError:
            toast("Error: Parameters must be numbers!")
            return

        self.ids.status_label.text = "Processing... Do not close app."
        self.ids.progress_bar.value = 0
        self.ids.btn_start.disabled = True
        self.ids.btn_crop.disabled = True

        # Generate internal path for Android, normal path for Desktop
        if platform == 'android':
            from android.storage import app_storage_path
            out_pdf = os.path.join(app_storage_path(), "stitched_temp.pdf")
        else:
            out_pdf = self.selected_video.rsplit('.', 1)[0] + "_stitched.pdf"

        # Remove old temp if exists
        if os.path.exists(out_pdf):
            os.remove(out_pdf)

        box = crop_screen.final_crop_box

        t = threading.Thread(
            target=self.run_logic,
            args=(self.selected_video, box, out_pdf,
                  p_min_motion, p_micro_motion, p_min_conf, p_patience,
                  p_frame_skip, p_max_scroll)
        )
        t.start()

    def run_logic(self, vid, box, out_pdf, p_min, p_micro, p_conf, p_pat, p_skip, p_max):
        try:
            stitcher_core.process_video(
                vid, box, out_pdf,
                min_motion=p_min,
                micro_motion=p_micro,
                min_conf=p_conf,
                patience_frames=p_pat,
                frame_skip=p_skip,
                max_scroll_frac=p_max,
                progress_callback=self.update_progress,
                status_callback=self.update_status
            )

            # If on Android and PDF was generated, trigger native "Save As" menu
            if platform == 'android' and os.path.exists(out_pdf):
                Clock.schedule_once(lambda dt: self.save_android_pdf(out_pdf))

        except Exception as e:
            Clock.schedule_once(lambda dt: self.update_status(f"Error: {str(e)}"))

    def update_progress(self, val):
        # Safely update UI from thread
        Clock.schedule_once(lambda dt: setattr(self.ids.progress_bar, 'value', val * 100))

    def update_status(self, text):
        Clock.schedule_once(lambda dt: setattr(self.ids.status_label, 'text', text))

    # ==========================================================
    # ANDROID SAF EXPORT
    # ==========================================================
    def save_android_pdf(self, internal_pdf_path):
        from jnius import autoclass, cast
        from android import activity

        self.internal_pdf_to_save = internal_pdf_path

        Intent = autoclass('android.content.Intent')
        intent = Intent(Intent.ACTION_CREATE_DOCUMENT)
        intent.addCategory(Intent.CATEGORY_OPENABLE)
        intent.setType("application/pdf")
        intent.putExtra(Intent.EXTRA_TITLE, "Stitched_Scroll.pdf")

        activity.bind(on_activity_result=self.on_save_picked_result)
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        current_activity = cast('android.app.Activity', PythonActivity.mActivity)
        current_activity.startActivityForResult(intent, 1002)

    def on_save_picked_result(self, requestCode, resultCode, intent):
        from android import activity
        activity.unbind(on_activity_result=self.on_save_picked_result)

        if requestCode == 1002 and resultCode == -1: # RESULT_OK
            uri = intent.getData()
            self.update_status("Exporting to chosen folder...")
            threading.Thread(target=self.export_pdf_to_uri, args=(uri,)).start()

    def export_pdf_to_uri(self, target_uri):
        import os
        import shutil
        from jnius import autoclass, cast
        try:
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            current_activity = cast('android.app.Activity', PythonActivity.mActivity)
            resolver = current_activity.getContentResolver()

            # Get native Linux File Descriptor for the user's chosen save location
            pfd = resolver.openFileDescriptor(target_uri, "w")
            fd = pfd.getFd()

            # Use pure Python to copy the generated PDF out of the app
            # CRITICAL FIX: closefd=False
            with open(self.internal_pdf_to_save, 'rb') as f_in:
                with os.fdopen(fd, 'wb', closefd=False) as f_out:
                    shutil.copyfileobj(f_in, f_out)

            pfd.close()
            Clock.schedule_once(lambda dt: self.update_status("PDF successfully exported!"))
        except Exception as e:
            Clock.schedule_once(lambda dt: self.update_status(f"Export failed: {e}"))


class CropScreen(MDScreen):
    crop_rect = ListProperty([0, 0, 100, 100])
    final_crop_box = None

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.video_path = None
        self.frame_w = 0
        self.frame_h = 0
        self.temp_img = "temp_frame.jpg"
        self.active_handles = []
        self.last_touch = None
        self.check_event = None

    def on_enter(self):
        self.check_event = Clock.schedule_interval(self.check_layout_ready, 0.1)

    def on_leave(self):
        if self.check_event:
            self.check_event.cancel()

    def load_video(self, path):
        self.video_path = path
        cap = cv2.VideoCapture(path)
        ret, frame = cap.read()
        cap.release()

        if ret:
            self.frame_h, self.frame_w, _ = frame.shape

            # --- ANDROID OPENCV COLOR BUG FIX ---
            # OpenCV uses MediaCodec on Android, which returns RGB natively instead of BGR!
            if platform == 'android':
                frame_rgb = frame
            else:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # --- CACHE BYPASS FIX ---
            # Save temp frame (Using timestamp to bypass Kivy's aggressive image cache)
            if platform == 'android':
                from android.storage import app_storage_path
                self.temp_img = os.path.join(app_storage_path(), f"temp_frame_{int(time.time())}.jpg")
            else:
                self.temp_img = f"temp_frame_{int(time.time())}.jpg"

            from PIL import Image
            img = Image.fromarray(frame_rgb)
            img.save(self.temp_img)

            self.ids.preview_img.source = self.temp_img
            self.ids.preview_img.reload()

            self.ids.preview_img.canvas.after.clear()
            self.crop_rect = [0,0,0,0]

    def check_layout_ready(self, dt):
        params = self.get_image_params()
        if params:
            ox, oy, dw, dh, _ = params
            if dw > 10 and dh > 10:
                self.reset_crop_to_full(params)
                return False
        return True

    def get_image_params(self):
        img_widget = self.ids.preview_img
        if not img_widget.texture: return None

        iw, ih = img_widget.texture.size
        ww, wh = img_widget.size

        if ww < 10 or wh < 10: return None

        scale = min(ww / iw, wh / ih)
        display_w = iw * scale
        display_h = ih * scale

        # Center in the widget
        ox = img_widget.center_x - display_w / 2
        oy = img_widget.center_y - display_h / 2

        return (ox, oy, display_w, display_h, scale)

    def reset_crop_btn(self):
        params = self.get_image_params()
        if params:
            self.reset_crop_to_full(params)

    def reset_crop_to_full(self, params):
        ox, oy, dw, dh, _ = params
        self.crop_rect = [ox, oy, dw, dh]
        self.draw_rect()

    def on_touch_down(self, touch):
        if not self.ids.container.collide_point(*touch.pos):
            return super().on_touch_down(touch)

        local_pos = self.ids.container.to_local(*touch.pos)
        tx, ty = local_pos

        cx, cy, cw, ch = self.crop_rect
        tol = 30

        self.active_handles = []

        if abs(tx - cx) < tol: self.active_handles.append('L')
        elif abs(tx - (cx + cw)) < tol: self.active_handles.append('R')
        if abs(ty - cy) < tol: self.active_handles.append('B')
        elif abs(ty - (cy + ch)) < tol: self.active_handles.append('T')

        if not self.active_handles:
            if cx < tx < cx + cw and cy < ty < cy + ch:
                self.active_handles.append('M')

        if self.active_handles:
            self.last_touch = local_pos
            return True

        return super().on_touch_down(touch)

    def on_touch_move(self, touch):
        if self.active_handles and self.last_touch:
            local_pos = self.ids.container.to_local(*touch.pos)

            dx = local_pos[0] - self.last_touch[0]
            dy = local_pos[1] - self.last_touch[1]
            self.last_touch = local_pos

            cx, cy, cw, ch = self.crop_rect

            params = self.get_image_params()
            if not params: return True
            ox, oy, dw, dh, _ = params
            max_r = ox + dw
            max_t = oy + dh

            if 'M' in self.active_handles:
                new_x = cx + dx
                new_y = cy + dy

                if new_x < ox: new_x = ox
                if new_x + cw > max_r: new_x = max_r - cw
                if new_y < oy: new_y = oy
                if new_y + ch > max_t: new_y = max_t - ch

                cx, cy = new_x, new_y

            else:
                min_size = 20
                if 'L' in self.active_handles:
                    new_x = cx + dx
                    new_x = max(ox, min(new_x, (cx + cw) - min_size))
                    diff = cx - new_x
                    cx = new_x
                    cw += diff
                if 'R' in self.active_handles:
                    new_w = cw + dx
                    new_w = max(min_size, min(new_w, max_r - cx))
                    cw = new_w
                if 'B' in self.active_handles:
                    new_y = cy + dy
                    new_y = max(oy, min(new_y, (cy + ch) - min_size))
                    diff = cy - new_y
                    cy = new_y
                    ch += diff
                if 'T' in self.active_handles:
                    new_h = ch + dy
                    new_h = max(min_size, min(new_h, max_t - cy))
                    ch = new_h

            self.crop_rect = [cx, cy, cw, ch]
            self.draw_rect()
            return True

        return super().on_touch_move(touch)

    def draw_rect(self):
        img_widget = self.ids.preview_img
        x, y, w, h = self.crop_rect

        with img_widget.canvas.after:
            img_widget.canvas.after.clear()
            Color(1, 0, 0, 0.2)
            Rectangle(pos=(x, y), size=(w, h))
            Color(1, 0, 0, 1)
            Line(rectangle=(x, y, w, h), width=2)

            Color(1, 1, 1, 1)
            radius = 6
            Ellipse(pos=(x-radius, y-radius), size=(radius*2, radius*2))
            Ellipse(pos=(x+w-radius, y-radius), size=(radius*2, radius*2))
            Ellipse(pos=(x-radius, y+h-radius), size=(radius*2, radius*2))
            Ellipse(pos=(x+w-radius, y+h-radius), size=(radius*2, radius*2))

    def save_and_back(self):
        params = self.get_image_params()
        if not params: return

        ox, oy, dw, dh, scale = params
        cx, cy, cw, ch = self.crop_rect

        crop_x1 = int((cx - ox) / scale)
        crop_x2 = int((cx + cw - ox) / scale)
        crop_y1 = int(((oy + dh) - (cy + ch)) / scale)
        crop_y2 = int(((oy + dh) - cy) / scale)

        crop_x1 = max(0, crop_x1)
        crop_x2 = min(self.frame_w, crop_x2)
        crop_y1 = max(0, crop_y1)
        crop_y2 = min(self.frame_h, crop_y2)

        if crop_x2 <= crop_x1 or crop_y2 <= crop_y1:
            toast("Invalid Crop!")
            return

        self.final_crop_box = (crop_y1, crop_y2, crop_x1, crop_x2)

        self.manager.current = 'home'
        home = self.manager.get_screen('home')
        home.enable_start()
        home.update_status(f"Crop Set: {crop_x2 - crop_x1}x{crop_y2 - crop_y1}")

class ScrollApp(MDApp):
    dialog = None
    about_dialog = None
    menu = None

    def build(self):
        self.icon = 'icon.png'
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Teal"
        return Builder.load_string(KV)

    def on_start(self):
        # Shows help dialogue by default on open
        self.show_help()

    def open_menu(self, button_widget):
        if not self.menu:
            menu_items = [
                {
                    "text": "Help / Instructions",
                    "viewclass": "OneLineListItem",
                    "on_release": lambda x="Help": self.menu_callback(x),
                },
                {
                    "text": "About the App",
                    "viewclass": "OneLineListItem",
                    "on_release": lambda x="About": self.menu_callback(x),
                }
            ]
            self.menu = MDDropdownMenu(
                caller=button_widget,
                items=menu_items,
                width_mult=4,
                background_color=(0.2, 0.2, 0.2, 1)
            )
        self.menu.open()

    def menu_callback(self, text_item):
        self.menu.dismiss()
        if text_item == "Help":
            self.show_help()
        elif text_item == "About":
            self.show_about()

    def show_help(self):
        text = (
            "[b]1. Select Source:[/b] Choose a video recording of a [b]unidirectional[/b] scroll (only scroll in one direction).\n\n"
            "[b]2. CRITICAL - Crop Area:[/b] You MUST crop out static elements like clocks, battery bars, or footers. "
            "If these don't move, stitching will fail.\n\n"
            "[b]PARAMETERS:[/b]\n"
            "- [i]Motion[/i]: Ignore pixel movements smaller than this.\n"
            "- [i]Confidence[/i]: Lower values accept blurrier matches (0.15 is good).\n"
            "- [i]Frame Skip[/i]: Skip specific frames to speed up processing.\n"
            "- [i]Max Scroll[/i]: If scroll > this % of screen, force new page."
        )

        if not self.dialog:
            content = HelpContent()
            content.ids.help_text.text = text

            self.dialog = MDDialog(
                title="Instructions",
                type="custom",
                content_cls=content,
                buttons=[
                    MDFlatButton(
                        text="GOT IT",
                        theme_text_color="Custom",
                        text_color=self.theme_cls.primary_color,
                        on_release=lambda x: self.dialog.dismiss()
                    ),
                ],
            )
        self.dialog.open()

    def show_about(self):

        about_text = (
            "[b]Scroll Stitcher[/b]\n"
            "Version 1.1\n\n"
            "Created by ADIV.\n"
            "A memory-safe video-to-PDF stitching tool.\n\n"
            "Contact: adiadvityam@gmail.com"
        )

        if not self.about_dialog:
            content = HelpContent()
            # Adjusting height slightly so it fits the shorter text better
            content.height = "150dp"
            content.ids.help_text.text = about_text

            self.about_dialog = MDDialog(
                title="About",
                type="custom",
                content_cls=content,
                buttons=[
                    MDFlatButton(
                        text="CLOSE",
                        theme_text_color="Custom",
                        text_color=self.theme_cls.primary_color,
                        on_release=lambda x: self.about_dialog.dismiss()
                    ),
                ],
            )
        self.about_dialog.open()

if __name__ == '__main__':
    ScrollApp().run()
