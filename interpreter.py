# https://en.wikipedia.org/wiki/CHIP-8#Virtual_machine_description
START_ADDR = 0x200 # also known as 512 in decimal
SKIP = 0x2 # also known as 2 in decimal

import threading, time, random
from font import CHAR_SPRITE_CONCAT
from display import Display
from events import EventDispatcher

def prep_mem(fn: str):
    MEM = bytearray(4096)
    MEM[0x050 : 0x0A0] = CHAR_SPRITE_CONCAT
    with open(fn, 'rb') as fp:
        rom = fp.read()
        MEM[0x200 : 0x200 + len(rom)] = rom
    return MEM

def handle_opcode(op: int) -> tuple:
    if op == 0x00E0:
        return ("clear_display",)
    if op == 0x00EE:
        # return from subroutine
        return ("return_subrout",)
    if (op & 0xF000) == 0xA000:
        return ("set_i", op & 0x0FFF)
    if (op & 0xF000) == 0x6000:
        print('---')
        print(f'code {hex(op)}')
        print(hex((op & 0x0F00) >> 8), hex(op & 0x00FF))
        return ("set_vx", (op & 0x0F00) >> 8, op & 0x00FF)
    if (op & 0xF000) == 0xD000:
        print('---')
        print(f'code {hex(op)}')
        print(hex((op & 0x0F00) >> 8), hex((op & 0x00F0) >> 4), hex(op & 0x000F))
        return ("set_display_drw", (op & 0x0F00) >> 8, (op & 0x00F0) >> 4, op & 0x000F) # t, x, y, n
    if (op & 0xF000) == 0x7000:
        # Adds NN to VX (carry flag is not changed) 
        # aka, maximum is 255!!! (VF can't be modified)
        # 7XNN
        print('---')
        print(f'code {hex(op)}')
        print(hex((op & 0x0F00) >> 8), hex(op & 0x00FF))
        return ("add_nn->vx", (op & 0x0F00) >> 8, op & 0x00FF)
    if (op & 0xF00F) == 0x8000:
        # Sets VX to the value of VY
        # 8XY0
        print('---')
        print(f'code {hex(op)}')
        return ("assign_vy->vx", (op & 0x0F00) >> 8, (op & 0x00F0) >> 4)
    if (op & 0xF00F) == 0x8001:
        # Sets VX to VX or VY. (bitwise OR operation)
        # 8XY1
        print('---')
        print(f'code {hex(op)}')
        return ("bit_or->vx", (op & 0x0F00) >> 8, (op & 0x00F0) >> 4)
    if (op & 0xF00F) == 0x8002:
        # Sets VX to VX and VY. (bitwise AND operation)
        # 8XY2
        print('---')
        print(f'code {hex(op)}')
        print(hex((op & 0x0F00) >> 8), hex((op & 0x00F0) >> 4))
        return ("bit_and->vx", (op & 0x0F00) >> 8, (op & 0x00F0) >> 4)
    if (op & 0xF00F) == 0x8003:
        # Sets VX to VX xor VY
        # 8XY3
        print('---')
        print(f'code {hex(op)}')
        return ("bit_xor->vx", (op & 0x0F00) >> 8, (op & 0x00F0) >> 4)
    if (op & 0xF00F) == 0x8004:
        # Adds VY to VX. VF is set to 1 when there's an overflow, and to 0 when there is not
        # 8XY4
        print('---')
        print(f'code {hex(op)}')
        return ("add_vy->vx", (op & 0x0F00) >> 8, (op & 0x00F0) >> 4)
    if (op & 0xF00F) == 0x8005:
        # VY is subtracted from VX. VF is set to 0 when there's an underflow, and 1 when there is not.
        # (i.e. VF set to 1 if VX >= VY and 0 if not)
        # 8XY5
        print('---')
        print(f'code {hex(op)}')
        return ("sub_vy->vx", (op & 0x0F00) >> 8, (op & 0x00F0) >> 4)
    if (op & 0xF00F) == 0x8006:
        # TODO!
        # Shifts VX to the right by 1, then stores the least significant bit of VX prior to the shift into VF
        # 8XY6
        return ("bitshift_vx+1", (op & 0x0F00) >> 8, (op & 0x00F0) >> 4)
    if (op & 0xF00F) == 0x8007:
        # Sets VX to VY minus VX. VF is set to 0 when there's an underflow, and 1 when there is not.
        # (i.e. VF set to 1 if VY >= VX)
        # 8XY7
        return ("revsub_vy->vx", (op & 0x0F00) >> 8, (op & 0x00F0) >> 4)
    if (op & 0xF00F) == 0x800E:
        # TODO!
        # Shifts VX to the left by 1, then sets VF to 1 if the most significant bit of VX prior to that shift was set, or to 0 if it was unset
        # 8XYE
        return ("bitshift_vx-1", (op & 0x0F00) >> 8, (op & 0x00F0) >> 4)
    if (op & 0xF000) == 0xB000:
        # Jumps to the address NNN plus V0
        # BNNN
        return ("jump_nnn_v0", op & 0x0FFF)
    if (op & 0xF000) == 0xC000:
        # Sets VX to the result of a bitwise and operation on a random number (Typically: 0 to 255) and NN
        # CXNN
        return ("bit_rand->vx", (op & 0x0F00) >> 8, op & 0x00FF)
    if (op & 0xF0FF) == 0xF01E:
        # Adds VX to I. VF is not affected
        # FX1E
        return ("add_vx->i", (op & 0x0F00) >> 8)
    if (op & 0xF000) == 0x1000:
        # Goto command
        return ("goto", op & 0x0FFF)
    if (op & 0xF000) == 0x2000:
        # call subroutine
        return ("call_subrout", op & 0x0FFF)
    if (op & 0xF000) == 0x3000:
        # Skips the next instruction if VX equals NN (usually the next instruction is a jump to skip a code block)
        # 3XNN
        return ("cond_eq", (op & 0x0F00) >> 8, op & 0x00FF)
    if (op & 0xF000) == 0x4000:
        # 4XNN
        return ("cond_neq", (op & 0x0F00) >> 8, op & 0x00FF)
    if (op & 0xF00F) == 0x5000:
        # 5XY0
        return ("cond_xyeq", (op & 0x0F00) >> 8, (op & 0x00F0) >> 4)
    if (op & 0xF00F) == 0x9000:
        # 9XY0
        return ("cond_xyneq", (op & 0x0F00) >> 8, (op & 0x00F0) >> 4)
    if (op & 0xF0FF) == 0xE09E:
        # EX9E
        return ("if_key_pressed", (op & 0x0F00) >> 8)
    if (op & 0xF0FF) == 0xE0A1:
        # EXA1
        return ("ifn_key_pressed", (op & 0x0F00) >> 8)
    if (op & 0xF0FF) == 0xF007:
        # FX07
        return ("delay_timer->vx", (op & 0x0F00) >> 8)
    if (op & 0xF0FF) == 0xF00A:
        # FX0A
        return ("key_press_await->vx", (op & 0x0F00) >> 8)
    if (op & 0xF0FF) == 0xF015:
        # FX15
        return ("set_delay_timer<-vx", (op & 0x0F00) >> 8)
    if (op & 0xF0FF) == 0xF018:
        # FX18
        return ("set_sound_timer<-vx", (op & 0x0F00) >> 8)
    if (op & 0xF0FF) == 0xF029:
        # FX29
        return ("mem_29", (op & 0x0F00) >> 8)
    if (op & 0xF0FF) == 0xF033:
        # FX33
        return ("mem_33", (op & 0x0F00) >> 8)
    if (op & 0xF0FF) == 0xF055:
        # FX55
        return ("mem_55", (op & 0x0F00) >> 8)
    if (op & 0xF0FF) == 0xF065:
        # FX65
        return ("mem_65", (op & 0x0F00) >> 8)
    
    return ("unrecognized",)

def be16_run(mem: bytearray, display: Display, events: EventDispatcher):
    running = threading.Event()
    pc = START_ADDR
    subrout_pc_stack = []
    i = 0
    Vx = [0x0 for i in range(16)]
    yield {"th_event":running}
    while not running.is_set():
        while display.game_paused:
            pass
        #print('-----new')
        opcode = int.from_bytes(mem[pc : pc + 2], "big")
        #print(hex(opcode), opcode)
        op = handle_opcode(opcode)
        #print(op[0], op[1:])
        if op[0] == "unrecognized":
            raise Exception(f"Unrecognized operation code {hex(opcode)}: position {pc} or {hex(pc)}")
        if op[0] == "set_i":
            i = op[1]
            print(f"**i: {i}")
        if op[0] == "set_vx":
            reg = op[1]
            x = op[2]
            Vx[reg] = x
            print(f"**vx: {Vx}")
        if op[0] == "set_display_drw":
            print(f"**display: {op}")
            yield {
                "op": op,
                "i": i, "vx": Vx, "pc": pc, "mem": mem
            }
        if op[0] == "add_nn->vx":
            reg = op[1]
            addition = op[2]
            if reg == 0xF:
                # NO!
                raise Exception(f"You can't add to VF: position {pc} or {hex(pc)}")
            if (Vx[reg] + addition) > 0xFF:
                # sum exceeds 255?
                # modulo!
                Vx[reg] = (Vx[reg] + addition) % 256
            else:
                Vx[reg] += addition
        if op[0] == "assign_vy->vx":
            reg1 = op[1]
            reg2 = op[2]
            Vx[reg1] = Vx[reg2]
        if op[0] == "bit_or->vx":
            reg1 = op[1]
            reg2 = op[2]
            Vx[reg1] |= Vx[reg2]
        if op[0] == "bit_and->vx":
            reg1 = op[1]
            reg2 = op[2]
            Vx[reg1] &= Vx[reg2]
        if op[0] == "bit_xor->vx":
            reg1 = op[1]
            reg2 = op[2]
            Vx[reg1] ^= Vx[reg2]
        if op[0] == "add_vy->vx":
            reg1 = op[1]
            reg2 = op[2]
            if (Vx[reg1] + Vx[reg2]) > 0xFF:
                # overflow
                Vx[reg1] = (Vx[reg1] + Vx[reg2]) % 256
                Vx[0xF] = 1
            else:
                Vx[reg1] += Vx[reg2]
                Vx[0xF] = 0
        if op[0] == "sub_vy->vx":
            reg1 = op[1]
            reg2 = op[2]
            if Vx[reg1] < Vx[reg2]:
                Vx[reg1] = (Vx[reg1] - Vx[reg2]) % 256
                Vx[0xF] = 0
            else:
                Vx[reg1] -= Vx[reg2]
                Vx[0xF] = 1
        if op[0] == "bitshift_vx+1":
            reg1 = op[1]
            # reg2 = op[2] 
            # reg2 is ignored because apparently modern doesn't need it
            lsb = Vx[reg1] & 1
            Vx[reg1] >>= 1
            Vx[0xF] = lsb
        if op[0] == "revsub_vy->vx":
            reg1 = op[1]
            reg2 = op[2]
            if Vx[reg2] < Vx[reg1]:
                Vx[reg1] = (Vx[reg2] - Vx[reg1]) % 256
                Vx[0xF] = 0
            else:
                Vx[reg1] = Vx[reg2] - Vx[reg1]
                Vx[0xF] = 1
        if op[0] == "bitshift_vx-1":
            reg1 = op[1]
            msb = (Vx[reg1] >> 7) & 1
            if (Vx[reg1] << 1) > 0xFF:
                Vx[reg1] = (Vx[reg1] << 1) % 256
            else:
                Vx[reg1] <<= 1
            Vx[0xF] = msb
        if op[0] == "jump_nnn_v0":
            pc += (Vx[0x0] + op[1]) - SKIP
        if op[0] == "bit_rand->vx":
            reg = op[1]
            bit_and = op[2]
            Vx[reg] = random.randint(0, 255) & bit_and
        if op[0] == "add_vx->i":
            reg = op[1]
            # reminder for myself; vf stays untouched
            if (Vx[reg] + i) > 0xFFFF:
                i = (Vx[reg] + i) % 65536
            else:
                i += Vx[reg]
        if op[0] == "goto":
            pc = op[1] - SKIP
        if op[0] == "return_subrout":
            if len(subrout_pc_stack) == 0:
                #? we aren't inside a subroutine
                raise Exception(f"We're not inside a subroutine: position {pc} or {hex(pc)}")
            addr = subrout_pc_stack.pop()
            pc = addr
        if op[0] == "call_subrout":
            subrout_pc_stack.append(pc)
            pc = op[1] - SKIP
        if op[0] == "cond_eq":
            reg = op[1]
            nn = op[2]
            if Vx[reg] == nn:
                pc += SKIP
        if op[0] == "cond_neq":
            reg = op[1]
            nn = op[2]
            if Vx[reg] != nn:
                pc += SKIP
        if op[0] == "cond_xyeq":
            x, y = op[1:]
            if Vx[x] == Vx[y]:
                pc += SKIP
        if op[0] == "cond_xyneq":
            x, y = op[1:]
            if Vx[x] != Vx[y]:
                pc += SKIP
        if op[0] == "if_key_pressed":
            reg = op[1]
            key = display.keys_held[Vx[reg] & 0x0F]
            if key:
                pc += SKIP
        if op[0] == "ifn_key_pressed":
            reg = op[1]
            key = display.keys_held[Vx[reg] & 0x0F]
            if not key:
                pc += SKIP
        if op[0] == "delay_timer->vx":
            reg = op[1]
            Vx[reg] = display.delay_timer
        if op[0] == "key_press_await->vx":
            reg = op[1]
            display.timers_blocked = True
            key_pressed = events.wait_for('key_press', stop_on=running)
            if len(key_pressed[0]) > 0:
                Vx[reg] = key_pressed[0][0]
                print(key_pressed)
            else:
                pass
            display.timers_blocked = False
        if op[0] == "set_delay_timer<-vx":
            reg = op[1]
            display.delay_timer = Vx[reg]
        if op[0] == "set_sound_timer<-vx":
            reg = op[1]
            display.sound_timer = Vx[reg]
        if op[0] == "mem_29":
            reg = op[1]
            i = (Vx[reg] & 0x0F) * 5 + 80
            print(i)
        if op[0] == "mem_33":
            reg = op[1]
            mem[i] = Vx[reg] // 100
            mem[i + 1] = (Vx[reg] // 10) % 10
            mem[i + 2] = Vx[reg] % 10
        if op[0] == "mem_55":
            reg = op[1]
            for idx in range(reg + 1):
                mem[i + idx] = Vx[idx]
        if op[0] == "mem_65":
            reg = op[1]
            for idx in range(reg + 1):
                Vx[idx] = mem[i + idx]
            
        pc += SKIP
        display.pc = pc
        display.stack = Vx
        display.total_instructions += 1

        time.sleep(0.0015 * display.game_speed_multiplier)