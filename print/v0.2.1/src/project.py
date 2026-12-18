"""Update only the turret payloads and face counts. No print-profile changes."""
from pathlib import Path
import hashlib, json, re, zipfile as zf, xml.etree.ElementTree as et
import numpy as np
CFG='Metadata/model_settings.config'
MODEL='3D/3dmodel.model'
def getmesh(path):
    block=np.fromfile(path,dtype=[('n','<f4',(3,)),('v','<f4',(3,3)),('attr','<u2')],offset=84)
    return block['v'].astype('float64')
def read_model(buf):
    obj=et.fromstring(buf)
    vs=np.array([[float(v.get(i)) for i in 'xyz'] for v in obj.findall('.//{*}vertex')])
    ids=np.array([[int(v.get(i)) for i in ('v1','v2','v3')] for v in obj.findall('.//{*}triangle')])
    return vs[ids]+[0.,0.,29.9]
def meshxml(data):
    v,idx=np.unique(data.reshape(-1,3),axis=0,return_inverse=True)
    v[:,2]-=29.9
    vs=''.join('     <vertex x="%.10g" y="%.10g" z="%.10g"/>\n'%tuple(x) for x in v)
    fs=''.join('     <triangle v1="%d" v2="%d" v3="%d"/>\n'%tuple(x) for x in idx.reshape(-1,3))
    return ('<vertices>\n'+vs+'    </vertices>\n    <triangles>\n'+fs+'    </triangles>').encode()
def resolve(z,code):
    config=et.fromstring(z.read(CFG))
    obj,=[k for k in config.findall('object') if k.find('metadata').get('value','')==code+' - Turret']
    oid=obj.get('id')
    inst,=[e for e in et.fromstring(z.read(MODEL)).findall('.//{*}object') if e.get('id')==oid]
    child,=inst.findall('.//{*}component')
    name=next(v for k,v in child.attrib.items() if k.endswith('}path')).lstrip('/')
    pid,=[int(a.find('metadata').get('value')) for a in config.findall('plate') for h in a.findall('model_instance')
          if any(r.get('key')=='object_id' and r.get('value')==oid for r in h.findall('metadata'))]
    return oid,name,pid
def patch(original,output,codes,base,changed):
    with zf.ZipFile(original) as z:
        cfg=z.read(CFG)
        edits={}
        assert not any(t.lower().endswith('.gcode') for t in z.namelist())
        for code in codes:
            i,k,plate=resolve(z,code)
            buf=z.read(k)
            assert np.max(abs(read_model(buf)-getmesh(next((base/'04_cad/STL').glob('*/'+code+' - Turret.stl')))))<1e-5
            data=getmesh(changed/(code+' - Turret.stl'))
            edits[k]=buf[:buf.index(b'<vertices>')]+meshxml(data)+buf[buf.index(b'</triangles>')+12:]
            assert np.max(abs(read_model(edits[k])-data))<1e-6
            start=cfg.index(('<object id="%s">'%i).encode())
            end=cfg.index(b'</object>',start)
            part=cfg[start:end]
            assert part.count(b'face_count="129848"')==2
            cfg=cfg[:start]+part.replace(b'face_count="129848"',b'face_count="%d"'%len(data))+cfg[end:]
            print(code,'plate',plate,'triangles',len(data))
        edits[CFG]=cfg
        output.parent.mkdir(exist_ok=True,parents=True)
        with zf.ZipFile(output,'w',compression=zf.ZIP_DEFLATED,compresslevel=6) as new:
            for key in z.namelist():new.writestr(key,edits[key] if key in edits else z.read(key))
def reprint(inputfile,output,code):
    """Make a centred single-object seed for Bambu Studio's 3MF exporter."""
    with zf.ZipFile(inputfile) as z:
        i,k,plate=resolve(z,code)
        mo=z.read(MODEL).decode()
        obj=re.search(r'<object id="'+i+r'".*?</object>',mo,re.S)[0]
        item=re.search(r'<item objectid="'+i+r'"[^>]+/>',mo)[0]
        assert 'transform="1 0 0 0 1 0 0 0 1 ' in item
        item=re.sub('transform="[^"]+"','transform="1 0 0 0 1 0 0 0 1 128 128 29.9"',item)
        mo=re.sub('<resources>.*?</resources>','<resources>\n  '+obj+'\n </resources>',mo,flags=re.S)
        mo=re.sub('(<build [^>]*>).*?</build>',r'\g<1>'+'\n  '+item+'\n </build>',mo,flags=re.S)
        mo=re.sub('<metadata name="Title">.*?</metadata>','<metadata name="Title">'+code+' turret only | UH02H | v0.2.1</metadata>',mo)
        config=et.fromstring(z.read(CFG))
        for cell in list(config):
            if cell.tag=='object' and cell.get('id')==i:continue
            if cell.tag=='plate' and cell.find('metadata').get('value')==str(plate):
                for meta in cell.findall('metadata'):
                    key=meta.get('key')
                    if key=='plater_name':meta.set('value',code+' - Turret')
                    elif key=='plater_id':meta.set('value','1')
                    elif meta.get('value','').endswith('.png'):meta.set('value',meta.get('value').replace('_'+str(plate),'_1'))
                for x in cell.findall('model_instance'):
                    if not any(r.get('key')=='object_id' and r.get('value')==i for r in x):cell.remove(x)
                continue
            config.remove(cell)
        rel='3D/_rels/3dmodel.model.rels'
        refs='\n'.join(s for s in z.read(rel).decode().splitlines() if '<Relationship ' not in s or k in s)
        seq={'plate_1':json.loads(z.read('Metadata/filament_sequence.json'))['plate_'+str(plate)]}
        output.parent.mkdir(exist_ok=True,parents=True)
        with zf.ZipFile(output,'w',compression=zf.ZIP_DEFLATED) as new:
            for name in ['[Content_Types].xml','_rels/.rels',k,'Metadata/project_settings.config','Metadata/slice_info.config']:
                new.writestr(name,z.read(name))
            new.writestr(rel,refs)
            new.writestr(CFG,et.tostring(config,encoding='UTF-8',xml_declaration=True))
            new.writestr(MODEL,mo)
            new.writestr('Metadata/filament_sequence.json',json.dumps(seq))
