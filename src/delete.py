import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from config import OLD_VERSION, NEW_VERSION, UPDATE_DIR
from config import BLACKLIST_DIRS, BLACKLIST_FILES, BLACKLIST_EXTS

DELETE_LIST_FILE = os.path.join(UPDATE_DIR, "deletefiles.txt")


SPECIAL_BLACKLIST_NAMES = {
    "config.json",
    "config.ini",
    "useless_sys_global.exe"
}

GAME_DATA_MARKERS = {
    "GenshinImpact_Data",
    "YuanShen_Data",
    "StarRail_Data",
    "ZenlessZoneZero_Data"
}


def has_game_data_marker(base_dir: str) -> bool:
    try:
        for name in os.listdir(base_dir):
            if name in GAME_DATA_MARKERS and os.path.isdir(os.path.join(base_dir, name)):
                return True
    except Exception:
        pass
    return False


def main():
    deleted_files = []

    game_marker_present = has_game_data_marker(NEW_VERSION)

    for root, dirs, files in os.walk(OLD_VERSION):
        dirs[:] = [d for d in dirs if d not in BLACKLIST_DIRS]

        for file_name in files:
            file_name_lower = file_name.lower()

            if file_name_lower in SPECIAL_BLACKLIST_NAMES:
                if game_marker_present:
                    continue

            elif file_name in BLACKLIST_FILES:
                continue

            ext = os.path.splitext(file_name)[1].lower()
            if ext in BLACKLIST_EXTS:
                continue

            old_file_path = os.path.join(root, file_name)
            rel_path = os.path.relpath(old_file_path, OLD_VERSION)
            rel_path = rel_path.replace(os.sep, "/")

            new_file_path = os.path.join(NEW_VERSION, rel_path)
            new_file_path = new_file_path.replace(os.sep, "/")

            if not os.path.exists(new_file_path):
                deleted_files.append(rel_path)
                print(f"[INFO] File obsolete detected: {rel_path} (will be removed in update)")

    if not deleted_files:
        print("[INFO] No obsolete files detected. Nothing to delete.")
        print("[DONE] Total obsolete files detected: 0")
        return

    os.makedirs(UPDATE_DIR, exist_ok=True)

    with open(DELETE_LIST_FILE, "w", encoding="utf-8") as f:
        for path in deleted_files:
            f.write(path + "\n")

    print(f"[DONE] Total obsolete files detected: {len(deleted_files)}")
    print(f"[INFO] Full list written to: {DELETE_LIST_FILE}")


if __name__ == "__main__":
    main()
