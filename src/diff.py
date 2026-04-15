import os
import hashlib
import shutil
import sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from config import OLD_VERSION, NEW_VERSION, UPDATE_DIR
from config import BLACKLIST_DIRS, BLACKLIST_FILES, BLACKLIST_EXTS
from config import WHITELIST_FILES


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
    """Recursive detection of game data marker folders."""
    for root, dirs, _ in os.walk(base_dir):
        for d in dirs:
            if d in GAME_DATA_MARKERS:
                return True
    return False


def hash_file(path: str) -> str:
    """Calculate SHA256 hash of a file."""
    hasher = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def compare_file(old_path: str, new_path: str):
    """Compare two files and return (status, reason, old_hash, new_hash)"""
    new_hash = hash_file(new_path)

    if not os.path.exists(old_path):
        return "UPDATE", "File does not exist in old version", None, new_hash

    old_size = os.path.getsize(old_path)
    new_size = os.path.getsize(new_path)

    if old_size != new_size:
        old_hash = hash_file(old_path)
        return "UPDATE", f"File size differs (old={old_size}, new={new_size})", old_hash, new_hash

    old_hash = hash_file(old_path)
    if old_hash != new_hash:
        return "UPDATE", "Hash differs even though size is equal", old_hash, new_hash

    return "SKIP", "Identical file", old_hash, new_hash


def copy_file(src: str, dest: str):
    """Copy file to target folder, creating directories as needed."""
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    shutil.copy2(src, dest)


def main():
    total_updates = 0
    total_skips = 0

    game_marker_present = has_game_data_marker(NEW_VERSION)

    for root, dirs, files in os.walk(NEW_VERSION):
        dirs[:] = [d for d in dirs if d not in BLACKLIST_DIRS]

        for file_name in files:
            rel_dir = os.path.relpath(root, NEW_VERSION)
            new_file = os.path.join(root, file_name)
            rel_path = os.path.relpath(new_file, NEW_VERSION)

            if file_name in WHITELIST_FILES:
                old_file = os.path.join(OLD_VERSION, rel_path)
                update_file = os.path.join(UPDATE_DIR, rel_path)

                old_hash = hash_file(old_file) if os.path.exists(old_file) else None
                new_hash = hash_file(new_file)

                print(f"INFO  OLD {rel_path} => {old_hash if old_hash else '<not found>'}")
                print(f"INFO  NEW {rel_path} => {new_hash}")

                copy_file(new_file, update_file)
                total_updates += 1
                print(f"UPDATE {rel_path} : Forced by WHITELIST")
                print("-" * 60)
                continue

            if file_name in SPECIAL_BLACKLIST_NAMES:
                if game_marker_present:
                    print(f"SKIP  {os.path.join(rel_dir, file_name)} : Special blacklist + marker present")
                    total_skips += 1
                    print("-" * 60)
                    continue

            if file_name in BLACKLIST_FILES:
                print(f"SKIP  {os.path.join(rel_dir, file_name)} : Blacklisted file")
                total_skips += 1
                print("-" * 60)
                continue

            ext = os.path.splitext(file_name)[1].lower()
            if ext in BLACKLIST_EXTS:
                print(f"SKIP  {os.path.join(rel_dir, file_name)} : Blacklisted extension")
                total_skips += 1
                print("-" * 60)
                continue

            old_file = os.path.join(OLD_VERSION, rel_path)
            update_file = os.path.join(UPDATE_DIR, rel_path)

            status, reason, old_hash, new_hash = compare_file(old_file, new_file)

            if old_hash:
                print(f"INFO  OLD {rel_path} => {old_hash}")
            else:
                print(f"INFO  OLD {rel_path} => <not found>")

            print(f"INFO  NEW {rel_path} => {new_hash}")

            if status == "UPDATE":
                copy_file(new_file, update_file)
                total_updates += 1
                print(f"UPDATE {rel_path} : {reason}")
            else:
                total_skips += 1
                print(f"SKIP  {rel_path} : {reason}")

            print("-" * 60)

    print(f"[DONE] Total updated files: {total_updates}")
    print(f"[DONE] Total skipped files: {total_skips}")


if __name__ == "__main__":
    main()
