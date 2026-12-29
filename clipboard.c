/* Native clipboard text writer for NOKK Bacheche.
 *
 * Blood's `ui` package copies selected text inside its own fields, but the app also copies
 * selected agent output rows. This helper writes UTF-8 text as CF_UNICODETEXT on Windows.
 * On other targets the symbol exists and reports failure so headless tests and builds link.
 */
#include <stddef.h>

#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <windows.h>

static HWND nokk_clipboard_owner(void) {
    HWND hwnd = GetActiveWindow();
    if (hwnd) return hwnd;
    hwnd = GetForegroundWindow();
    if (hwnd) return hwnd;
    static HWND hidden = NULL;
    if (!hidden) {
        hidden = CreateWindowExW(0, L"STATIC", L"nokk-clipboard", 0, 0, 0, 0, 0,
                                 HWND_MESSAGE, NULL, NULL, NULL);
    }
    return hidden;
}

int nokk_clipboard_write_text(const char *utf8, size_t len) {
    if (!utf8 && len > 0u) return 0;
    if (len > 0x7fffffffu) return 0;
    int wide_len = 0;
    if (len > 0u) {
        wide_len = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, utf8, (int)len, NULL, 0);
        if (wide_len <= 0) return 0;
    }
    size_t bytes = ((size_t)wide_len + 1u) * sizeof(wchar_t);
    HGLOBAL mem = GlobalAlloc(GMEM_MOVEABLE, bytes);
    if (!mem) return 0;
    wchar_t *wide = (wchar_t *)GlobalLock(mem);
    if (!wide) {
        GlobalFree(mem);
        return 0;
    }
    if (wide_len > 0) {
        MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, utf8, (int)len, wide, wide_len);
    }
    wide[wide_len] = L'\0';
    GlobalUnlock(mem);

    HWND owner = nokk_clipboard_owner();
    int opened = 0;
    for (int attempt = 0; attempt < 6; attempt++) {
        if (OpenClipboard(owner)) {
            opened = 1;
            break;
        }
        Sleep(5);
    }
    if (!opened) {
        GlobalFree(mem);
        return 0;
    }
    EmptyClipboard();
    int ok = SetClipboardData(CF_UNICODETEXT, mem) != NULL;
    CloseClipboard();
    if (!ok) GlobalFree(mem);
    return ok ? 1 : 0;
}
#else
int nokk_clipboard_write_text(const char *utf8, size_t len) {
    (void)utf8;
    (void)len;
    return 0;
}
#endif
