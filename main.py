from interpreter import *
from display import *
from events import EventDispatcher

import sys, threading, json, tkinter.filedialog, tkinter.messagebox, os

if __name__ == "__main__":
    filepath = None
    if len(sys.argv) <= 1:
        filepath = tkinter.filedialog.askopenfilename(
            filetypes=(("CHIP-8 game files", "*.ch8"),("All files", "*.*")),
            title="Please select a CHIP-8 file to emulate..."
        )
        if not filepath or len(filepath) == 0:
            # nothing was opened
            tkinter.messagebox.showinfo("[Chippymux] info", "Chippymux's CHIP-8 systems have nothing to open; quitting!")
            sys.exit(1)
    else:
        filepath = sys.argv[1]

    events = EventDispatcher()
    display = Display(events)
    hook: threading.Event | None = None

    def threaded():
        global hook, filepath
        if not filepath or not os.path.exists(filepath):
            tkinter.messagebox.showerror("[Chippymux] error", f"ERR  Unknown file or directory: {filepath}")
            return sys.exit(1)
        memory = prep_mem(filepath)
        for job in be16_run(memory, display, events):
            if "th_event" in job and isinstance(job["th_event"], threading.Event):
                hook = job["th_event"]
                print("hook SET!!!")
            elif "op" in job and isinstance(job["op"], tuple) and "vx" in job and isinstance(job["vx"], list) and "i" in job and isinstance(job["i"], int) and "mem" in job and isinstance(job["mem"], bytearray):
                if job["op"][0] == "set_display_drw":
                    x, y, n = job["op"][1:]
                    start_x, start_y = job["vx"][x], job["vx"][y]
                    job["vx"][0xF] = 0x0
                    for row in range(n):
                        bitcol = job["mem"][job["i"] + row]
                        for col in range(SPRITE_WIDTH):
                            sprite_bit = (bitcol >> (7 - col)) & 1
                            current_state = display.get_pixel_state(start_x + col, start_y + row)
                            new = current_state ^ sprite_bit
                            if current_state and not new:
                                job["vx"][0xF] = 0x1
                            display.draw_pixel(start_x + col, start_y + row, bool(new))
                if job["op"][0] == "clear_display":
                    display.clear_display()

            else:
                print("unknown!!")
                print(job)

    t1 = threading.Thread(target=threaded, daemon=True)
    t1.start()

    display.display_loop()

    if hook: hook.set()

    t1.join()