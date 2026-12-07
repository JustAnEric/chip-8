
# chippymux, a chip 8 emulator

my shenanigans have led me to make my first ever emulator. probably the simplest 35-instruction one there is, a chip-8 emulator.

(the ways I did this in Python is really messy, please bear with me...)

---
## feature set

[Features are here](feature_set.md), I decided to copy the giant table from Wikipedia and just fill in the new blank **Supported?** column so it makes my life drastically easier and decreases wasted time.

---
## how to use?

### the executable way (convenient)

You can download the latest stable executable from GitHub Releases [here](https://github.com/JustAnEric/chippymux/releases/latest).
There are executables for Linux and Windows (amd64-based only!)

### the python script way

You can clone the repo and point `main.py` at the chip-8 bytecoded file you'd like to see in action:

```bash
pip install -r requirements.txt
python ./main.py './tests/Chip8 Picture.ch8'
```

A Pygame window will open showing the visual output of the chip-8 program.

---
## input guide (if you don't know CHIP-8)

### the hex keypad

If you run the [`Keypad Test [Hap, 2006].ch8` program](tests/Keypad%20Test%20[Hap,%202006].ch8) in the tests folder with the emulator, you'll see a keypad layout like this on your screen:

![](./images/readme/chip8%20keypad.png)

```python
1 2 3 C
4 5 6 D
7 8 9 E
A D B F
```

(You can see the letters are grouped around the edges of the keypad in this example!)

So, this keypad on a normal QWERTY keyboard (keeping the key positionings relatively the same) is formatted like this:

```python
1 2 3 4
 Q W E R
  A S D F
    Z X C V
```

---
## custom input this emulator implements

### debugging overlay

![](./images/readme/debugging%20overlay.png)

To see statistics at the bottom left corner of your screen (in the red text), you can hold the `Delete`/`Del` key on your keyboard. This is a sort of 'debugging overlay'.

It shows the process counter as `pc`, delta time as `dt`, whether the timers are blocked as `tb` (particularly useful information for instruction `FX0A` as part of my testing!), frames per second as `fps`, the entire V stack in hexadecimal as just `stack`, and the total amount of instructions ran as `total instructions`.

### pause overlay

![](./images/readme/pause%20game%20overlay.png)

That's right, you can pause the game just like a normal emulator off Retroarch or something. The spacebar key toggles the game's pause state so you can debug what's showing up inside the debugging overlay as you play or develop your game!

### game speed overlay

![](./images/readme/game%20speed%20overlay.png)

Now, maybe the funniest part... you can speed the game up and down via the arrow keys. The left arrow key makes the game move faster and the right arrow key makes the game move slower. Pong becomes basically unplayable at `timer * 0.0`. :)

---