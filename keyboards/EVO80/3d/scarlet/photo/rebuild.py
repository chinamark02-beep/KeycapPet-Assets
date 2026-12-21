"""Build the EVO80 Banana assets using local source plates only. Windows, Python 3.12."""
import argparse,hashlib,json,os,subprocess,shutil,tempfile
from pathlib import Path
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for opt in ('studio','cache','base','output'):ap.add_argument('--'+opt,type=Path,required=True)
    args=ap.parse_args()
    if args.output.exists():ap.error('Use a new output folder')
    source=Path(__file__).resolve().parent
    records=json.loads((source/'manifest.json').read_text(encoding='utf8'))
    compiler=Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    with tempfile.TemporaryDirectory(prefix='evo80-photos-') as temp:
        scratch=Path(temp)
        os.environ.update(EVO_PHOTO_BASE=str(args.base.resolve()),EVO_PHOTO_CACHE=str(args.cache.resolve()),
                          EVO_PHOTO_STUDIO=str(args.studio.resolve()),EVO_PHOTO_TEMP=temp)
        from common import paths,styles,read
        from transfer import bake
        from align import align
        shutil.copyfile(source/'PhotoFlow.cs',scratch/'PhotoFlow.cs')
        subprocess.run([compiler,'/nologo','/platform:x64','/optimize+','/out:PhotoFlow.exe','PhotoFlow.cs'],cwd=temp,check=True)
        for ed in ('Owner','Ancore'):
            for v in ('left','typing','top','front','rear'):
                d,photo,ref,case=paths(ed,v)
                entry=records[ed+'/'+v]
                for p,field in ((photo,'sha256'),(ref,'studio'),(case/'case.png','sourceCase'),(case/'atlas.png','sourceAtlas')):
                    if digest(p)!=entry[field]:raise ValueError('Wrong input for '+field+': '+str(p))
                cache=args.cache/ed/v
                subprocess.run([scratch/'PhotoFlow.exe',cache,d/'flow.bin'],check=True)
                align(ed,v)
                bake(ed,v)
                result=read(d/'transfer.json')
                if result['improvement']<.70 or result['restToCAD']<.75 or result['tiles']!=entry['tiles']:
                    raise ValueError((ed,v,result))
        shutil.copytree(scratch/'candidate',args.output)
if __name__=='__main__':main()
