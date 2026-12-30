import os
import sys

import webview

from text_cleaner_main import clean_names


class Api:
    def clean(self, raw: str) -> list[str]:
        return clean_names(raw)


def resource_path(relative):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative)
    return os.path.abspath(relative)


if __name__ == "__main__":
    window = webview.create_window(
        "Text Cleaner 2.0",
        resource_path("index.html"),
        js_api=Api(),
        width=560,
        height=640,
        min_size=(420, 500),
    )
    webview.start()
