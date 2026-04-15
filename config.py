OLD_VERSION = "./GameClient_1.0.0"
NEW_VERSION = "./GameClient_1.1.0"
UPDATE_DIR  = "./Update_1.0.0-1.1.0_hdiff"

# option: fast, normal, or maximum
HDIFF_MODE = "maximum"

BLACKLIST_DIRS  = {
    "SDKCaches", "webCaches", "Persistent", "blob_storage", "Rp", "DecodedBanks", "Log", "LauncherPlugins", "ldiff",
    "kr_game_cache", "launcherDownload", ".quality", "quality", "CrashSightLog", "pipe_client", "TQM64", "wesight", "Saved",
    "cef_cache_0", "cache", "temp", "tmp", "launcher_tmp", "mmkv", "HGEventLog_Encrypted", "sdklogs"
}

BLACKLIST_FILES = {
}

BLACKLIST_EXTS  = {
    ".log", ".bak", ".dmp", ".temp", ".tmp", ".backup", ".patch", ".bat", ".zip", ".rar", ".7z"
}

WHITELIST_FILES = {
   "plugindelayed.config", "win_debug.zip"
}
