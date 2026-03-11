import cv2
import numpy as np
from PIL import Image
import os
from kivy.utils import platform

def compute_shift_and_confidence(img1_gray, img2_gray):
    shift, conf = cv2.phaseCorrelate(np.float32(img1_gray), np.float32(img2_gray))
    return shift[1], conf

def save_groups_to_pdf(slice_groups, pdf_path, page_height_limit=2000, status_callback=None, progress_callback=None):
    if not slice_groups:
        if status_callback:
            status_callback("Warning: No slices to save.")
        return

    pdf_pages = []
    if status_callback:
        status_callback("Stitching done! Compressing PDF (may take 10-20s)...")
    if progress_callback:
        progress_callback(0.95)

    for group_idx, group in enumerate(slice_groups):
        if not group: continue

        # Combine slices vertically
        total_h = sum(im.height for im in group)
        w = group[0].width
        combined = Image.new("RGB", (w, total_h))
        y = 0
        for im in group:
            combined.paste(im, (0, y))
            y += im.height

        # Paginate
        for sy in range(0, total_h, page_height_limit):
            ey = min(sy + page_height_limit, total_h)
            page = combined.crop((0, sy, w, ey))
            if page.height < page_height_limit:
                padded = Image.new("RGB", (w, page_height_limit), (255, 255, 255))
                padded.paste(page, (0, 0))
                pdf_pages.append(padded)
            else:
                pdf_pages.append(page)

    pdf_pages[0].save(pdf_path, save_all=True, append_images=pdf_pages[1:], resolution=100.0)

    if progress_callback:
        progress_callback(1.0)
    if status_callback:
        status_callback("Done!")

def process_video(video_path, crop_box, out_pdf,
                  min_motion=2.0, micro_motion=5.0,
                  min_conf=0.15, patience_frames=3,
                  frame_skip=0, max_scroll_frac=0.9,
                  progress_callback=None, status_callback=None):
    """
    Memory-safe streaming video processor using V10 phase correlation logic.
    """

    if status_callback:
        status_callback("Initializing V10 phase correlation stream...")

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        if status_callback:
            status_callback(f"Error: Cannot open {video_path}")
        return

    # Try to get total frames for the progress bar
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total_frames <= 0:
        total_frames = 300

    y1, y2, x1, x2 = crop_box

    ret, prev_frame = cap.read()
    if not ret:
        if status_callback:
            status_callback("Error: Could not read first frame.")
        cap.release()
        return

    prev_frame = prev_frame[y1:y2, x1:x2]

    # --- ANDROID COLOR FIX HELPERS ---
    def to_gray(f):
        return cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) if platform == 'android' else cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)

    def to_rgb(f):
        return f if platform == 'android' else cv2.cvtColor(f, cv2.COLOR_BGR2RGB)

    prev_gray = to_gray(prev_frame)
    frame_h = prev_gray.shape[0]

    slice_groups = []
    current_group = [Image.fromarray(to_rgb(prev_frame))]
    low_conf_counter = 0
    current_frame_idx = 1

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        current_frame_idx += 1

        # Safely update the GUI progress bar (Cap video processing at 90%)
        if progress_callback:
            progress_callback(min(current_frame_idx / total_frames, 1.0) * 0.90)

        if frame_skip and (current_frame_idx % (frame_skip + 1) != 0):
            continue

        frame = frame[y1:y2, x1:x2]
        gray = to_gray(frame)
        shift_y, conf = compute_shift_and_confidence(prev_gray, gray)
        abs_shift = abs(shift_y)

        # --- Discontinuity logic ---
        if conf < min_conf or abs_shift > frame_h * max_scroll_frac:
            low_conf_counter += 1
        else:
            low_conf_counter = 0

        if low_conf_counter >= patience_frames:
            slice_groups.append(current_group)
            current_group = [Image.fromarray(to_rgb(frame))]
            low_conf_counter = 0
            prev_gray, prev_frame = gray, frame
            continue

        # --- Motion zone logic ---
        if abs_shift < min_motion:
            pass # still frame, ignore
        elif abs_shift < micro_motion:
            # slight drift — update base
            prev_gray, prev_frame = gray, frame
        else:
            # real scroll — stitch
            overlap = int(max(0, frame_h - abs_shift))
            slice_part = frame[overlap:, :]
            if slice_part.shape[0] > 0:
                current_group.append(Image.fromarray(to_rgb(slice_part)))
            prev_gray, prev_frame = gray, frame

    if current_group:
        slice_groups.append(current_group)

    cap.release()
    save_groups_to_pdf(slice_groups, out_pdf, status_callback=status_callback, progress_callback=progress_callback)
