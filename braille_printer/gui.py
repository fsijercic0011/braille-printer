"""The window: type text, press Print, wait for the page."""

import queue
import threading
import tkinter as tk

from .text import BrailleTextError

READY = "Send text to the Braille printer"


class PrinterWindow:
    def __init__(self, print_text):
        """``print_text(text)`` does the printing; it runs on a worker thread so
        the window stays responsive."""
        self.print_text = print_text
        self.events = queue.Queue()

        self.root = tk.Tk()
        self.root.title("Braille Printer")

        self.text_box = tk.Text(self.root, height=20, width=60)
        self.text_box.pack(padx=10, pady=10)

        self.print_button = tk.Button(self.root, text="Print", command=self.on_print)
        self.print_button.pack(pady=10)

        self.status = tk.Label(self.root, text=READY)
        self.status.pack(pady=10)

    def run(self):
        self.root.after(100, self.poll)
        self.root.mainloop()

    def on_print(self):
        text = self.text_box.get("1.0", tk.END).strip()
        self.set_busy(True)
        self.status.config(text="Printing...")
        threading.Thread(target=self.work, args=(text,), daemon=True).start()

    def work(self, text):
        # Runs on the worker thread: Tk may only be touched from the main
        # thread, so the outcome goes through the queue.
        try:
            self.print_text(text)
            self.events.put(("done", None))
        except BrailleTextError as error:
            self.events.put(("refused", str(error)))
        except Exception as error:
            self.events.put(("failed", "Printing stopped: {}".format(error)))

    def poll(self):
        try:
            outcome, message = self.events.get_nowait()
        except queue.Empty:
            pass
        else:
            self.set_busy(False)
            if outcome == "done":
                self.text_box.delete("1.0", tk.END)
                self.status.config(text=READY)
            else:
                self.status.config(text=message)
        self.root.after(100, self.poll)

    def set_busy(self, busy):
        state = tk.DISABLED if busy else tk.NORMAL
        self.print_button.config(state=state)
        self.text_box.config(state=state)
