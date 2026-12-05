
# chip 8 emulator

my shenanigans have led me to make my first ever emulator. probably the simplest 35-instruction one there is, a chip-8 emulator.

(the ways I did this in Python is really messy, please bear with me...)

---
## feature set

[Features are here](feature_set.md), I decided to copy the giant table from Wikipedia and just fill in the new blank **Supported?** column so it makes my life drastically easier and decreases wasted time.

---
## how to use?

You can clone the repo and point `main.py` at the chip-8 bytecoded file you'd like to see in action:

```bash
pip install -r requirements.txt
python ./main.py './tests/Chip8 Picture.ch8'
```

A Pygame window will open showing the visual output of the chip-8 program.

---
