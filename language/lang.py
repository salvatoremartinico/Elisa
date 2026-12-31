
import ctypes
import locale
import os
import sys

class Lang:
    @staticmethod
    def _get_windows_ui_language() -> str | None:
        """Restituisce la lingua UI dell'utente su Windows (es. 'it-IT')."""
        try:
            # 1) Lingua UI preferita dall'utente (più aderente alla lingua dell'interfaccia)
            buf_len = ctypes.c_ulong(0)
            kernel32 = ctypes.windll.kernel32
            # MUI_LANGUAGE_NAME = 0x8
            if kernel32.GetUserPreferredUILanguages(0x8, ctypes.c_ulong(0), None, ctypes.byref(buf_len)):
                buf = ctypes.create_unicode_buffer(buf_len.value)
                num_langs = ctypes.c_ulong(0)
                if kernel32.GetUserPreferredUILanguages(0x8, ctypes.byref(num_langs), buf, ctypes.byref(buf_len)):
                    # Il buffer è una multi-stringa separata da \0; la prima è la principale
                    raw = ctypes.wstring_at(buf, buf_len.value)
                    first = raw.split("\x00", 1)[0].strip()
                    if first:
                        return first

            # 2) Fallback: locale di sistema/utente in formato BCP-47
            name = ctypes.create_unicode_buffer(85)
            if kernel32.GetUserDefaultLocaleName(name, len(name)) > 0 and name.value:
                return name.value
        except Exception:
            pass
        return None

    @staticmethod
    def get_system_language(short: bool = False) -> str | None:
        lang: str | None = None

        if sys.platform == "win32":
            lang = Lang._get_windows_ui_language()
        else:
            for var in ("LC_ALL", "LC_MESSAGES", "LANG", "LANGUAGE"):
                val = os.environ.get(var)
                if val:
                    lang = val.split(":")[0].split(".")[0]
                    break

        if not lang:
            try:
                locale.setlocale(locale.LC_ALL, "")
                lang = locale.getlocale()[0]
            except locale.Error:
                lang = None

        if not lang:
            return None

        lang = lang.replace("_", "-")
        return lang.split("-")[0].lower() if short else lang

    