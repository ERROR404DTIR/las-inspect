#!/usr/bin/env python3
"""Inspect LAS point-cloud headers without loading point records."""
import argparse, json, struct, sys
from pathlib import Path

def inspect(path):
    data=Path(path).read_bytes()
    if len(data)<227 or data[:4]!=b"LASF": raise ValueError("not a LAS file or truncated public header")
    major,minor=data[24],data[25]
    if major!=1 or minor>4: raise ValueError(f"unsupported LAS version {major}.{minor}")
    header_size=struct.unpack_from("<H",data,94)[0]
    point_offset=struct.unpack_from("<I",data,96)[0]
    vlrs=struct.unpack_from("<I",data,100)[0]
    point_format=data[104]&0x3f
    record_length=struct.unpack_from("<H",data,105)[0]
    legacy_count=struct.unpack_from("<I",data,107)[0]
    if header_size<227 or header_size>len(data): raise ValueError("invalid header size")
    if point_offset<header_size or point_offset>len(data): raise ValueError("invalid point-data offset")
    if record_length==0: raise ValueError("point record length is zero")
    count=legacy_count
    if (major,minor)==(1,4):
        if header_size<375: raise ValueError("LAS 1.4 header is shorter than 375 bytes")
        extended=struct.unpack_from("<Q",data,247)[0]
        if extended: count=extended
    if point_offset+count*record_length>len(data): raise ValueError("declared point records extend beyond end of file")
    scale=struct.unpack_from("<3d",data,131); offset=struct.unpack_from("<3d",data,155)
    maxx,minx,maxy,miny,maxz,minz=struct.unpack_from("<6d",data,179)
    return {"version":f"{major}.{minor}","header_size":header_size,"point_data_offset":point_offset,
            "vlr_count":vlrs,"point_format":point_format,"record_length":record_length,"point_count":count,
            "scale":scale,"offset":offset,"bounds":{"min_x":minx,"max_x":maxx,"min_y":miny,"max_y":maxy,"min_z":minz,"max_z":maxz}}

def self_test():
    h=bytearray(227); h[:4]=b"LASF"; h[24]=1; h[25]=2
    struct.pack_into("<H",h,94,227); struct.pack_into("<I",h,96,227)
    struct.pack_into("<I",h,100,0); h[104]=0; struct.pack_into("<H",h,105,20); struct.pack_into("<I",h,107,0)
    struct.pack_into("<3d",h,131,0.01,0.01,0.01); struct.pack_into("<3d",h,155,0,0,0)
    struct.pack_into("<6d",h,179,0,0,0,0,0,0)
    import tempfile
    with tempfile.NamedTemporaryFile() as f:
        f.write(h); f.flush(); r=inspect(f.name)
    assert r["version"]=="1.2" and r["point_format"]==0 and r["point_count"]==0
    print("self-test: PASS")

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("file",nargs="?"); ap.add_argument("--json",action="store_true"); ap.add_argument("--self-test",action="store_true"); a=ap.parse_args()
    if a.self_test: self_test(); return
    if not a.file: ap.error("provide a .las file or use --self-test")
    try: r=inspect(a.file)
    except (OSError,ValueError,struct.error) as e: print(f"las-inspect: error: {e}",file=sys.stderr); raise SystemExit(2)
    if a.json: print(json.dumps(r,indent=2))
    else:
        print(f"LAS {r['version']} · format {r['point_format']} · {r['point_count']:,} points")
        print(f"record length: {r['record_length']} bytes · VLRs: {r['vlr_count']}")
        print("bounds:",r["bounds"])
if __name__=="__main__": main()
