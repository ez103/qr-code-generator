import tkinter as tk
from tkinter import filedialog, messagebox
from urllib.parse import urlsplit

import qrcode
from PIL import Image, ImageTk
from qrcode.exceptions import DataOverflowError


def normalize_link(text):
    url = text.strip()
    if not url or any(char.isspace() or not char.isprintable() for char in url):
        raise ValueError
    if "://" not in url:
        url = "https://" + url.removeprefix("//")

    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError
    if parts.username is not None or "\\" in parts.netloc:
        raise ValueError
    if "." not in parts.hostname and ":" not in parts.hostname and parts.hostname != "localhost":
        raise ValueError
    if parts.port == 0 or parts.hostname.startswith(".") or ".." in parts.hostname:
        raise ValueError
    return url


def make_code(url):
    if len(url.encode()) > 2331:
        raise DataOverflowError
    code = qrcode.QRCode(box_size=12, border=4)
    code.add_data(url)
    code.make(fit=True)
    return code.make_image().convert("RGB")


class Generator:
    def __init__(self, root):
        root.title("QR Code Generator")
        root.configure(bg="white")
        root.resizable(False, False)
        panel = tk.Frame(root, bg="white", padx=26, pady=26)
        panel.pack()
        self.link = tk.StringVar()
        entry = tk.Entry(panel, textvariable=self.link, width=33, font=("Segoe UI", 12),
                         relief="flat", bg="#eff2f7", fg="#192234")
        entry.pack(fill="x", ipady=8)
        entry.focus_set()
        entry.bind("<Return>", self.generate)

        style = dict(font=("Segoe UI", 11, "bold"), relief="flat", bd=0,
                     cursor="hand2", pady=8, activebackground="#dbe5ff")
        tk.Button(panel, text="Generate", command=self.generate, bg="#284fd1",
                  fg="white", **style).pack(fill="x", pady=(12, 0))
        self.preview = tk.Label(panel, bg="white", fg="#a12a32", font=("Segoe UI", 10))
        self.save_button = tk.Button(panel, text="Save PNG", command=self.save,
                                     bg="#eff2f7", fg="#192234", **style)
        self.link.trace_add("write", self.clear)
        self.clear()

    def clear(self, *_):
        self.image = None
        self.preview.pack_forget()
        self.save_button.pack_forget()

    def generate(self, event=None):
        self.clear()
        try:
            url = normalize_link(self.link.get())
            self.image = make_code(url)
        except ValueError:
            self.preview.configure(image="", text="Enter a valid web link.")
        except DataOverflowError:
            self.preview.configure(image="", text="Link is too long.")
        else:
            # Keep each QR module aligned to whole screen pixels.
            modules = self.image.width // 12
            size = modules * max(1, 320 // modules)
            self.photo = ImageTk.PhotoImage(self.image.resize((size, size), Image.Resampling.NEAREST))
            self.preview.configure(image=self.photo, text="")
        self.preview.pack(pady=(12, 0))
        if self.image is not None:
            self.save_button.pack(fill="x", pady=(12, 0))

    def save(self):
        path = filedialog.asksaveasfilename(initialfile="qr-code.png", defaultextension=".png",
                                            filetypes=[("PNG", "*.png")])
        if path:
            try:
                self.image.save(path, "PNG")
            except OSError as error:
                messagebox.showerror("Could not save PNG", str(error))


if __name__ == "__main__":
    window = tk.Tk()
    Generator(window)
    window.mainloop()

