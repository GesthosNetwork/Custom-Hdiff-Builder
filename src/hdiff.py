import os
import hashlib
import json
import stat
import subprocess
import sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from config import OLD_VERSION, NEW_VERSION, UPDATE_DIR
from config import BLACKLIST_DIRS, BLACKLIST_FILES, BLACKLIST_EXTS
try:
    from config import HDIFF_MODE
except Exception:
    HDIFF_MODE = "normal"

HDIFF_LIST_FILE = os.path.join(UPDATE_DIR, "hdifffiles.txt")
HDIFFZ_EXE = os.path.abspath("./tool/hdiffz.exe")

HDIFF_SKIP_NAMES = {
    "pakchunk0-WindowsNoEditor.pak",
    "pakchunk47-WindowsNoEditor.pak"
}


def clear_readonly(path: str):
    if os.path.exists(path):
        try:
            os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
        except Exception:
            pass

def hash_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def get_hdiff_args():
    mode = (HDIFF_MODE or "normal").lower()
    if mode == "fast":
        return ["-m-2", "-block-1k", "-c-zstd-1"]
    if mode == "maximum":
        return ["-f", "-c-lzma2-9-256m"]
    return ["-m-5", "-block-256k", "-c-zstd-9"]

def make_patch(old_file, new_file, patch_file):
    os.makedirs(os.path.dirname(patch_file), exist_ok=True)
    clear_readonly(patch_file)
    cmd = [HDIFFZ_EXE] + get_hdiff_args() + [old_file, new_file, patch_file]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
    except Exception as e:
        if os.path.exists(patch_file):
            clear_readonly(patch_file)
            try:
                os.remove(patch_file)
            except Exception:
                pass
        print("[ERROR] Failed patch {} -> {} ({})".format(old_file, new_file, e))
        return False
    if result.returncode != 0:
        if os.path.exists(patch_file):
            clear_readonly(patch_file)
            try:
                os.remove(patch_file)
            except Exception:
                pass
        print("[ERROR] Failed patch {} -> {}".format(old_file, new_file))
        return False
    if not os.path.exists(patch_file) or os.path.getsize(patch_file) == 0:
        if os.path.exists(patch_file):
            clear_readonly(patch_file)
            try:
                os.remove(patch_file)
            except Exception:
                pass
        print("[ERROR] Empty patch generated: {}".format(patch_file))
        return False
    print("[PATCH] {}".format(patch_file))
    return True

def main():
    if not os.path.exists(UPDATE_DIR):
        raise FileNotFoundError("Update folder not found: {}".format(UPDATE_DIR))
    if not os.path.exists(HDIFFZ_EXE):
        raise FileNotFoundError("Missing hdiffz.exe: {}".format(HDIFFZ_EXE))
    clear_readonly(HDIFFZ_EXE)

    total_patches = 0
    hdiff_files = []

    for root, dirs, files in os.walk(UPDATE_DIR):
        dirs[:] = [d for d in dirs if d not in BLACKLIST_DIRS]
        for file_name in files:

            if file_name in HDIFF_SKIP_NAMES:
                print("[SKIP] Forced no-hdiff rule: {}".format(file_name))
                continue

            if file_name in BLACKLIST_FILES:
                continue
            ext = os.path.splitext(file_name)[1].lower()
            if ext in BLACKLIST_EXTS:
                continue

            rel_path = os.path.relpath(os.path.join(root, file_name), UPDATE_DIR)
            old_file = os.path.join(OLD_VERSION, rel_path)
            new_file = os.path.join(NEW_VERSION, rel_path)
            patch_file = os.path.join(UPDATE_DIR, rel_path + ".hdiff")
            os.makedirs(os.path.dirname(patch_file), exist_ok=True)

            if not os.path.exists(old_file):
                continue

            clear_readonly(old_file)
            clear_readonly(new_file)

            try:
                size_old = os.path.getsize(old_file)
            except Exception:
                size_old = -1
            try:
                size_new = os.path.getsize(new_file)
            except Exception:
                size_new = -1

            need_patch = size_old != size_new
            if not need_patch:
                try:
                    need_patch = hash_file(old_file) != hash_file(new_file)
                except Exception:
                    need_patch = True

            if need_patch:
                success = make_patch(old_file, new_file, patch_file)
                if success:
                    hdiff_files.append(rel_path)
                    total_patches += 1
                    delete_target = os.path.join(UPDATE_DIR, rel_path)
                    clear_readonly(delete_target)
                    try:
                        os.remove(delete_target)
                    except Exception:
                        pass
                    print("[DELETE] {} after patch".format(rel_path))

    ensure_dir = os.path.dirname(HDIFF_LIST_FILE)
    if ensure_dir:
        try:
            os.makedirs(ensure_dir, exist_ok=True)
        except Exception:
            pass

    with open(HDIFF_LIST_FILE, "w", encoding="utf-8") as f:
        for path in hdiff_files:
            json_line = json.dumps({"remoteName": path.replace("\\", "/")})
            f.write(json_line + "\n")

    print("[DONE] Total patched files: {}".format(total_patches))
    print("[DONE] Patch files stored in: {}".format(UPDATE_DIR))
    print("[DONE] Hdiff list written to: {}".format(HDIFF_LIST_FILE))

if __name__ == "__main__":
    main()
