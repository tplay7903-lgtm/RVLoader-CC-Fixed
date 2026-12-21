#!/usr/bin/env python3
"""Patch do Classic Controller no GC2Wiimote (RVLoader v2.1, bt.bin).

Uso:
  python3 gc2wiimote-classic-fix.py <bt.bin original> <saida.bin> [--id-only]

Modo completo (padrao): corrige o ID da extensao Classic e adiciona, numa
code cave no fim do segmento de texto (expandido em 0x200 bytes), o gerador
do relatorio de 6 bytes do Classic Controller a partir do mapeamento CC.
O arquivo cresce 512 bytes (23980 -> 24492); todos os enderecos virtuais
originais sao preservados.

Modo --id-only: apenas corrige o ID (mesmo tamanho). NAO faz os botoes
funcionarem; serve so para o jogo reconhecer a extensao.
"""
import hashlib, struct, sys

ORIG_SHA256 = "1e8c732777859d35a6793c565befc0f10830ea22da989eb345dfd08e5b9fb8e7"
# Cave Thumb-1 big-endian montada para VA 0x138b3608 (328 bytes).
CAVE = bytes.fromhex(
    "2901d0022902d102e0084b0247184b024718bf00138b21a1138b2199b4f0b088"
    "4c479f1025003d01950423009305930626002e0fd21e00b32069008018c05820"
    "9000337458e2339858e346389911f7fefc482800d00ca33200705a1b439d2e08"
    "d102231f9306e0032e09d101231f93053601e7de23b058e22352009b58e32078"
    "008058209000a80390013001900246389911f7fefc6b23b458e22353009b58e3"
    "2079008058209000a803300290013001900246389911f7fefc594f229e030a31"
    "23ff401908c9460a08d201920e30088043107038460a08522303401a01920c30"
    "23ff4018088043107078460a2301401a01d2980508c001404302463023ff4018"
    "08c0430270ba98052307401801409a06431070f80a287138717db008bcf0e776"
    "0001400080000002001000400008002002002000020420800400100008000000"
    "138b805c138b8360"
)
CAVE_PAD = 0x200
TEXT_END_OFF = 0x3710          # fim do segmento de texto no arquivo
ID_LITERAL_OFF = 0x2010 + 0x108  # VA 0x138b2010 -> file offset
HOOK_OFF = 0x219c + 0x108        # VA 0x138b219c -> file offset
HOOK_BL = bytes.fromhex("f001fa34")  # bl 0x138b3608

def main():
    if len(sys.argv) < 3:
        print(__doc__); return 2
    src, dst = sys.argv[1], sys.argv[2]
    id_only = "--id-only" in sys.argv[3:]
    data = bytearray(open(src, "rb").read())
    sha = hashlib.sha256(bytes(data)).hexdigest()
    if sha != ORIG_SHA256:
        print(f"AVISO: sha256 {sha} != original conhecido; abortando.")
        return 1
    # 1) ID da extensao Classic: a4201010 -> a4200101
    assert data[ID_LITERAL_OFF:ID_LITERAL_OFF+4] == bytes.fromhex("a4201010")
    data[ID_LITERAL_OFF:ID_LITERAL_OFF+4] = bytes.fromhex("a4200101")
    if id_only:
        open(dst, "wb").write(bytes(data))
        print(f"ID-only: {dst} ({len(data)} bytes)")
        return 0
    # 2) Hook no construtor do relatorio da extensao (VA 0x138b219c):
    #    cmp r1,#1 ; bne exit  ->  bl cave
    assert data[HOOK_OFF:HOOK_OFF+4] == bytes.fromhex("2901d1fb"), data[HOOK_OFF:HOOK_OFF+4].hex()
    data[HOOK_OFF:HOOK_OFF+4] = HOOK_BL
    # 3) Insere a cave no fim do texto e desloca o resto do arquivo.
    cave = CAVE + b"\x00" * (CAVE_PAD - len(CAVE))
    out = bytearray(data[:TEXT_END_OFF] + cave + data[TEXT_END_OFF:])
    # 4) ELF: phdr[3] (texto) filesz/memsz += 0x200; phdr[4] (dados) offset += 0x200
    ph = 52
    for idx, field, delta in ((3, 16, CAVE_PAD), (3, 20, CAVE_PAD), (4, 4, CAVE_PAD)):
        off = ph + idx * 32 + field
        val = struct.unpack(">I", out[off:off+4])[0]
        out[off:off+4] = struct.pack(">I", val + delta)
    open(dst, "wb").write(bytes(out))
    print(f"Completo: {dst} ({len(out)} bytes, sha256 {hashlib.sha256(bytes(out)).hexdigest()})")
    return 0

if __name__ == "__main__":
    sys.exit(main())
