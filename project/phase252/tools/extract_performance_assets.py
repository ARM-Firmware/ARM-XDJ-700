"""Bind Performance UI assets to exact resident ARM1.82 native pixels.

No firmware writes, new runtime font engine or duplicated bitmap payload.
--write creates the header and provenance once; --check verifies the current
header against independently decoded, hash-pinned native image descriptors.
"""
from pathlib import Path
import argparse,hashlib,json,struct

P=Path(__file__).resolve().parents[1]
RAW_SHA='08caca19deb3011826ede57b57cb9b1075b45675e9ccb263680422a223196327'
BASE=0x08000000
TABLE=0x08100000
KEY=0xf81f
SPEC=[('face_normal',273),('face_pressed',274),
      ('digit_1',833),('digit_2',834),('digit_4',836),
      ('hotcue_label',368),('jump_label',365)]
sha=lambda x:hashlib.sha256(x).hexdigest()

def asset(raw,index):
    assert 0<=index<1019
    at=TABLE-BASE+index*44
    desc=raw[at:at+44];assert len(desc)==44
    width,height=struct.unpack_from('<HH',desc,4)
    fmt=desc[24]
    offset=struct.unpack_from('<I',desc,32)[0]
    address=TABLE+offset;end=address+width*height*2
    assert fmt==2 and 0<width<=800 and 0<height<=480
    assert TABLE<=address<end<=BASE+len(raw) and address%2==0
    pixels=raw[address-BASE:end-BASE]
    return {'index':index,'descriptor_address':hex(TABLE+index*44),
            'descriptor_hex':desc.hex(),'descriptor_sha256':sha(desc),
            'address':address,'width':width,'height':height,'format':fmt,
            'pixels_sha256':sha(pixels),'pixels':pixels}

def generate(raw):
    assert sha(raw)==RAW_SHA,'Exact ARM1.82 reference required'
    values={name:asset(raw,index) for name,index in SPEC}
    for name in ['face_normal','face_pressed']:assert (values[name]['width'],values[name]['height'])==(80,63)
    for name in ['digit_1','digit_2','digit_4']:assert (values[name]['width'],values[name]['height'])==(16,20)
    for name in ['hotcue_label','jump_label']:assert (values[name]['width'],values[name]['height'])==(104,63)
    # Prove the four-column native texture reconstruction independently of UI
    # drawing: outside CALL's exact glyph box every tested interior pixel is
    # equal to the corresponding pixel of columns8..11 on the same source row.
    erase=(23,25,32,13);tile_x=8;period=4;face_proof={}
    for name in ['face_normal','face_pressed']:
        a=values[name];px=struct.unpack('<'+str(a['width']*a['height'])+'H',a['pixels'])
        assert all(px[y*80+x] not in (0,KEY) for y in range(3,60) for x in range(8,12)), 'PE11 opaque repeated texture'
        differing=[];background=0
        for y in range(3,60):
            for x in range(8,70):
                expected=px[y*80+tile_x+(x-tile_x)%period]
                inside=erase[0]<=x<erase[0]+erase[2] and erase[1]<=y<erase[1]+erase[3]
                if not inside:assert px[y*80+x]==expected,(name,x,y);background+=1
                elif px[y*80+x]!=expected:differing.append((x,y))
        assert differing
        bbox=[min(x for x,y in differing),min(y for x,y in differing),
              max(x for x,y in differing)+1,max(y for x,y in differing)+1]
        assert bbox==[23,25,55,38]
        face_proof[name]={'background_pixels_verified':background,
                          'CALL_pixels_removed':len(differing),'differing_bbox_exclusive':bbox}
    lines=['/* Generated from exact resident ARM1.82 native image descriptors.',
           ' * Run tools/extract_performance_assets.py --check before building.',
           ' * No bitmap payload is duplicated: these are validated ROM/RAM image addresses.',
           ' * Native format2 is RGB565;0xf81f is the original transparency key. */',
           '#ifndef PE_PERFORMANCE_NATIVE_ASSETS_H','#define PE_PERFORMANCE_NATIVE_ASSETS_H',
           '#include <stdint.h>',
           'typedef struct {uint32_t address;uint16_t width,height;} PeNativeAsset;',
           'typedef struct {uint16_t x,y,w,h;} PeNativeROI;',
           '#define PE_NATIVE_TRANSPARENT 0xf81fu']
    for name,a in values.items():
        lines.append('static const PeNativeAsset pe_asset_'+name+'={0x'+format(a['address'],'08x')+'u,'+str(a['width'])+'u,'+str(a['height'])+'u}; /* Native image '+str(a['index'])+' */')
    lines += [
      'static const PeNativeROI pe_face_erase_call={23u,25u,32u,13u};',
      'enum {PE_FACE_BACKGROUND_TILE_X=8u,PE_FACE_BACKGROUND_PERIOD=4u};',
      '/* The word ROIs omit the connector rule to the right. */',
      'static const PeNativeROI pe_asset_hotcue_label_roi={14u,27u,52u,8u};',
      'static const PeNativeROI pe_asset_jump_label_roi={7u,27u,60u,8u};',
      '#endif','']
    header='\n'.join(lines).encode()
    record={'passed':True,'reference_raw_sha256':RAW_SHA,
       'descriptor_contract':'08100000 +44*index, width/H+4/+6, format+24, pixel offset+32 relative08100000',
       'native_transparency_key':hex(KEY),'header_sha256':sha(header),
       'resident_pixels_only':True,'runtime_pixel_payload_bytes_added':0,
       'CALL_erase_roi':list(erase),'background_tile':{'x':tile_x,'period':period},
       'face_background_proof':face_proof,
       'assets':{n:{k:v for k,v in a.items() if k!='pixels'} for n,a in values.items()},
       'limits':'Reference pixels and file-level descriptor contract only; actual SDK/compositor lifecycle, font/display acceptance, audio and physical stability are not verified.'}
    return header,record

def main():
    ap=argparse.ArgumentParser();g=ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true')
    args=ap.parse_args();header,record=generate((P/'reference_182/candidate_application.bin').read_bytes())
    target=P/'source/performance_native_assets.h'
    if args.check:assert target.read_bytes()==header,'Native asset header differs from verified source'
    else:
        if target.exists():assert target.read_bytes()==header,'Refuse overwrite of changed header'
        else:target.write_bytes(header)
        out=P/'analysis/performance_native_assets';out.mkdir(parents=True,exist_ok=True)
        record['generator_sha256']=sha(Path(__file__).read_bytes())
        receipt=out/'PROVENANCE.json';encoded=(json.dumps(record,indent=2)+'\n').encode()
        if receipt.exists():assert receipt.read_bytes()==encoded,'Refuse provenance overwrite'
        else:receipt.write_bytes(encoded)
    print(json.dumps({'passed':True,'header_sha256':record['header_sha256'],'native_asset_count':len(SPEC),
                      'pixel_payload_bytes_added':0,'mode':'check' if args.check else 'write'},indent=2))

if __name__=='__main__':main()
