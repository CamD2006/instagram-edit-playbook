"""Paths shared by every tool in this folder.

Each value can be overridden with an environment variable of the same name, for example

    export FOOTAGE_ROOT=/Volumes/MyDrive
    export FACE_PRINT=~/faceprint/michael_ref.npy

Defaults follow the folder layout the edits were first built in (projects under ~, masters on an external
drive). Nothing here is secret; keep tokens and rclone config out of this file.
"""
import os


def _env(name, default):
    return os.path.expanduser(os.environ.get(name, default))


HOME = os.path.expanduser("~")

# External drive with the UFCR masters (UFCR_BACK) and the shared b-roll libraries.
FOOTAGE_ROOT = _env("FOOTAGE_ROOT", "/Volumes/FOOTAGE")
UFCR_BACK = _env("UFCR_BACK", f"{FOOTAGE_ROOT}/Editor/UFCR_BACK")
TOWNHALL = _env("TOWNHALL", f"{UFCR_BACK}/source/townhall.mp4")
LOGO = _env("UFCR_LOGO", f"{UFCR_BACK}/assets/logo/ufcr_shield_real.png")

# Local stock library and the UFCR social footage library.
STOCK = _env("UFCR_STOCK", "~/UFCR_STOCK")
SOCIAL_DIR = _env("SOCIAL_DIR", f"{STOCK}/ufcr_social")
CRAWL_DIR = _env("CRAWL_DIR", f"{SOCIAL_DIR}/crawl")          # xlist.txt, tt_list.txt, ig_list.txt, xmeta/
PROJECTS_GLOB = _env("PROJECTS_GLOB", "~/UFCR_*")             # edit project folders (for usage counts)
LOCAL_VIDS = _env("LOCAL_VIDS", f"{CRAWL_DIR}/local_vids.txt")  # one local video path per line (for dedupe)

# Face models. YuNet + SFace from the OpenCV Zoo; MediaPipe task files from Google's model bucket.
FACE_MODELS = _env("FACE_MODELS", "~/UFCR_CHARTER_EDIT/src")   # yunet.onnx, sface.onnx
MP_MODELS = _env("MP_MODELS", "~/UFCR_ANDRE_SWAP/models")       # face_landmarker.task, hand_landmarker.task

# Michael's face print and the clean-run measurements. The face print is biometric: it never goes in git.
MICHAEL_WORK = _env("MICHAEL_WORK", "~/UFCR_ANDRE_SWAP/work")
FACE_PRINT = _env("FACE_PRINT", f"{MICHAEL_WORK}/michael_ref.npy")
CLEAN_DIR = _env("CLEAN_DIR", f"{MICHAEL_WORK}/clean")
CLEAN_RUNS = _env("CLEAN_RUNS", f"{MICHAEL_WORK}/michael_clean_runs.json")

# Queue file and fonts used on review sheets.
QUEUE = _env("UFCR_QUEUE", "~/UFCR_QUEUE.md")
FONT = _env("SHEET_FONT", "/System/Library/Fonts/Supplemental/Arial.ttf")
FONT_BOLD = _env("SHEET_FONT_BOLD", "/System/Library/Fonts/Supplemental/Arial Bold.ttf")


def font(size, bold=False):
    """A PIL font for labels, falling back to the default bitmap font when the TTF is missing."""
    from PIL import ImageFont
    try:
        return ImageFont.truetype(FONT_BOLD if bold else FONT, size)
    except OSError:
        return ImageFont.load_default()
