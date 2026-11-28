import struct, os, ndspy.lz10, ndspy.rom
r=ndspy.rom.NintendoDSRom.fromFile('../Bokura no Taiyou - Django & Sabata (Japan) (Rev 1).nds')
t=r.files[76]; d=r.files[78]
os.makedirs('fd',exist_ok=True)
for i in range(len(t)//16):
    h,o,c,s=struct.unpack_from('<4I',t,i*16)
    b=d[o:o+c]
    if c!=s: b=ndspy.lz10.decompress(b[4:])
    open(f'fd/{i:04d}{"_c" if c!=s else ""}.bin','wb').write(b)
