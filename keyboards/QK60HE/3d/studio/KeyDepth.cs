// Projected triangles from capture.py. Pixel centres are x+.5, y+.5.
// A sample can belong to multiple isolated keys, but only one frontmost key.
using System;
using System.IO;
using System.Globalization;
using System.Collections.Generic;
using System.Diagnostics;

class KeyDepth
{
    const int Count=61, Stops=6, SS=3;
    const int Samples=SS*SS;
    sealed class Mesh {
        internal byte Kind;
        internal float[] Endpoints;
        internal int[] Faces;
    }
    struct Point { internal double X,Y,Z; }
    sealed class Tile {
        internal int X,Y,W,H;
        internal byte[] Solo;
    }

    readonly List<Mesh>[] objects=new List<Mesh>[Count+1];
    readonly int w,h,stride,rows;
    readonly double asymptote;
    readonly string dir;
    // A depth in normalized device coordinates is affine in screen space.
    readonly float[] fixedZ,nearest;
    readonly byte[] owner,seen;
    int left,right,top,bottom;

    static void Load(BinaryReader reader, Array dst) {
        int n=Buffer.ByteLength(dst);
        byte[] bytes=reader.ReadBytes(n);
        if(bytes.Length!=n) throw new EndOfStreamException();
        Buffer.BlockCopy(bytes,0,dst,0,n);
    }

    KeyDepth(string folder) {
        dir=folder;
        asymptote=double.Parse(File.ReadAllText(Path.Combine(dir,"zfar.txt")),CultureInfo.InvariantCulture);
        for(int k=0;k<=Count;k++) objects[k]=new List<Mesh>();
        using(var reader=new BinaryReader(File.OpenRead(Path.Combine(dir,"geom.bin")))) {
            w=reader.ReadInt32(); h=reader.ReadInt32();
            int count=reader.ReadInt32();
            if(w<=0 || h<=0 || (long)w*h>8000000 || count<1) throw new InvalidDataException("Geometry header");
            for(int i=0;i<count;i++){
                int k=reader.ReadInt32(), kind=reader.ReadInt32(), nv=reader.ReadInt32(), nf=reader.ReadInt32();
                if(k<0||k>Count||kind<1||kind>255||nv<0||nf<0||nv>5000000||nf>5000000) throw new InvalidDataException("Mesh header");
                Mesh m=new Mesh { Kind=(byte)kind, Endpoints=new float[6*nv], Faces=new int[3*nf] };
                Load(reader,m.Endpoints); Load(reader,m.Faces);
                objects[k].Add(m);
            }
            if(reader.BaseStream.Position!=reader.BaseStream.Length) throw new InvalidDataException("Geometry length");
        }
        stride=w*SS; rows=h*SS;
        fixedZ=new float[stride*rows]; nearest=new float[fixedZ.Length];
        seen=new byte[fixedZ.Length]; owner=new byte[fixedZ.Length];
    }

    void Draw(Mesh mesh,int key,int pose) {
        double t=pose/(double)Stops;
        float[] v=mesh.Endpoints;
        Point[] p=new Point[v.Length/6];
        for(int n=0,i=0;n<p.Length;n++,i+=6) {
            double z=v[i+2], z1=v[i+5], f=t;
            // In a perspective view the homogeneous w is proportional to
            // 1/(asymptote-z). Interpolate in 3D before projecting each pose.
            if(asymptote!=0 && pose>0 && pose<Stops)
                f=t*(asymptote-z)/((1-t)*(asymptote-z1)+t*(asymptote-z));
            p[n].X=((1-f)*v[i]+f*v[i+3])*SS-.5;
            p[n].Y=((1-f)*v[i+1]+f*v[i+4])*SS-.5;
            p[n].Z=(1-f)*z+f*z1;
        }
        int[] faces=mesh.Faces;
        for(int i=0;i<faces.Length;i+=3){
            Point a=p[faces[i]], b=p[faces[i+1]], c=p[faces[i+2]];
            int x0=Math.Max(0,(int)Math.Ceiling(Math.Min(a.X,Math.Min(b.X,c.X))));
            int x1=Math.Min(stride-1,(int)Math.Floor(Math.Max(a.X,Math.Max(b.X,c.X))));
            int y0=Math.Max(0,(int)Math.Ceiling(Math.Min(a.Y,Math.Min(b.Y,c.Y))));
            int y1=Math.Min(rows-1,(int)Math.Floor(Math.Max(a.Y,Math.Max(b.Y,c.Y))));
            if(x1<x0||y1<y0)continue;
            double ux=b.X-a.X,uy=b.Y-a.Y,vx=c.X-a.X,vy=c.Y-a.Y;
            double det=ux*vy-uy*vx;
            if(Math.Abs(det)<1e-10)continue;
            double s=vy/det, q=-vx/det, r=-uy/det, l=ux/det;
            for(int y=y0;y<=y1;y++){
                int j=y*stride+x0;
                double u=(x0-a.X)*s+(y-a.Y)*q, b2=(x0-a.X)*r+(y-a.Y)*l;
                for(int x=x0;x<=x1;x++,j++,u+=s,b2+=r){
                    if(u < -1e-8 || b2 < -1e-8 || u+b2>1.00000001) continue;
                    float depth=(float)(a.Z+u*(b.Z-a.Z)+b2*(c.Z-a.Z));
                    if(depth>=fixedZ[j])continue;
                    if(key==0){
                        fixedZ[j]=depth; owner[j]=mesh.Kind;
                    }else{
                        seen[j]=(byte)key;
                        if(x<left)left=x;
                        if(x>right)right=x;
                        if(y<top)top=y;
                        if(y>bottom)bottom=y;
                        if(depth<nearest[j]){nearest[j]=depth;owner[j]=(byte)key;}
                    }
                }
            }
        }
    }

    void Atomic(string file,Action<BinaryWriter> export) {
        string path=Path.Combine(dir,file),temp=path+"."+Guid.NewGuid().ToString("N")+".partial";
        using(var stream=File.Open(temp,FileMode.CreateNew,FileAccess.Write,FileShare.None))
        using(var writer=new BinaryWriter(stream))export(writer);
        if(File.Exists(path))File.Replace(temp,path,null);
        else File.Move(temp,path);
    }

    void Fixed() {
        for(int i=0;i<fixedZ.Length;i++)fixedZ[i]=float.PositiveInfinity;
        foreach(Mesh m in objects[0])Draw(m,0,0);
        byte[] types=new byte[w*h];
        int[] freq=new int[256];
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            int at=(y*stride+x)*SS;
            byte center=owner[at+(SS/2)*(stride+1)], best=center;
            int score=0;
            for(int dy=0;dy<SS;dy++)for(int dx=0;dx<SS;dx++){
                byte kind=owner[at+dy*stride+dx];
                int n=++freq[kind];
                if(n>score||(n==score&&kind==center)){best=kind;score=n;}
            }
            types[y*w+x]=best;
            for(int dy=0;dy<SS;dy++)for(int dx=0;dx<SS;dx++)freq[owner[at+dy*stride+dx]]=0;
        }
        Atomic("static.bin",writer=>writer.Write(types));
    }

    byte[] Coverage(Tile t,byte[] sample,int key) {
        byte[] output=new byte[t.W*t.H];
        for(int y=0;y<t.H;y++)for(int x=0;x<t.W;x++){
            int at=((t.Y+y)*stride+t.X+x)*SS,n=0;
            for(int dy=0;dy<SS;dy++)for(int dx=0;dx<SS;dx++)if(sample[at+dy*stride+dx]==key)n++;
            output[y*t.W+x]=(byte)((n*255+Samples/2)/Samples);
        }
        return output;
    }

    void Pose(int index) {
        Array.Clear(seen,0,seen.Length); Array.Clear(owner,0,owner.Length);
        Array.Copy(fixedZ,nearest,fixedZ.Length);
        var tiles=new Tile[Count+1];
        for(int k=1;k<=Count;k++){
            left=stride; right=-1; top=rows; bottom=-1;
            foreach(Mesh m in objects[k])Draw(m,k,index);
            Tile t=tiles[k]=new Tile();
            if(right<left)continue;
            t.X=left/SS; t.Y=top/SS;
            t.W=right/SS-t.X+1; t.H=bottom/SS-t.Y+1;
            t.Solo=Coverage(t,seen,k);
        }
        Atomic("pose"+index+".bin",writer=>{
            for(int k=1;k<=Count;k++){
                Tile t=tiles[k];
                writer.Write(t.X);writer.Write(t.Y);writer.Write(t.W);writer.Write(t.H);
                if(t.W>0) {writer.Write(t.Solo);writer.Write(Coverage(t,owner,k));}
            }
        });
    }

    public static void Main(string[] folders){
        if(folders.Length==0)throw new ArgumentException("Expected camera folders containing geom.bin and zfar.txt");
        foreach(string folder in folders){
            var timer=Stopwatch.StartNew();
            var pass=new KeyDepth(folder);
            pass.Fixed();
            for(int i=0;i<=Stops;i++)pass.Pose(i);
            Console.WriteLine("Depth {0} {1:F2}s",folder,timer.Elapsed.TotalSeconds);
        }
    }
}
