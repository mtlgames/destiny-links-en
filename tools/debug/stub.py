"""stub.py: assemble the ARM stub warp.lua plants in the script loader, and print it as the Lua table warp.lua holds.

    python -X utf8 tools/debug/stub.py        needs: pip install keystone-engine

luaL_loadbuffer(L, buf, size, name) is at 0x0202DF00. The stub walks a table of {name, src, len} pointers and, when
the chunk name matches, loads src/len instead of the archive's bytes. Unlike an exec hook it can't be missed by the JIT.
"""
from keystone import KS_ARCH_ARM, KS_MODE_ARM, Ks

HOOK, STUB, TABLE = 0x0202DF00, 0x023FE000, 0x023FE100
ASM = f"""
    push {{r4, r5, r6, r7}}
    ldr r4, ={TABLE:#x}
next:
    ldr r5, [r4], #4
    cmp r5, #0
    beq done
    ldr r6, [r4], #4
    ldr r7, [r4], #4
    mov r12, r3
    push {{r8}}
compare:
    ldrb r8, [r5], #1
    ldrb lr, [r12], #1
    cmp r8, lr
    bne differ
    cmp r8, #0
    bne compare
    pop {{r8}}
    mov r1, r6
    mov r2, r7
    b done
differ:
    pop {{r8}}
    b next
done:
    pop {{r4, r5, r6, r7}}
    sub sp, sp, #8
    b {HOOK + 8:#x}
"""

if __name__ == "__main__":
    ks = Ks(KS_ARCH_ARM, KS_MODE_ARM)
    # `push {r3, lr}` at HOOK stays, so lr is free; the jump replaces the next one, `sub sp, sp, #8`.
    code = bytes(ks.asm(ASM, STUB)[0])
    jump = bytes(ks.asm(f"b {STUB:#x}", HOOK + 4)[0])
    print("hook word at", hex(HOOK + 4), hex(int.from_bytes(jump, "little")))
    print(", ".join(hex(int.from_bytes(code[i:i + 4], "little")) for i in range(0, len(code), 4)))
