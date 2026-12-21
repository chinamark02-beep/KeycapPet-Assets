// Carry the resting material coordinates into the other six real 3D poses.
// The authoritative alpha is the 3x3-sampled case-clipped mask in the original atlas.
using System;
using System.IO;
using System.Collections.Generic;
using System.Globalization;
class PhotoFlow {
    class Mesh { public float[] verts; public int[] faces; }
    struct Point { public double x,y,z,u,v,q; }
    static void Read(BinaryReader r,Array a) {
        int len=Buffer.ByteLength(a);
        var bytes=r.ReadBytes(len);
        if(bytes.Length!=len)throw new EndOfStreamException();
        Buffer.BlockCopy(bytes,0,a,0,len);
    }
    static void Raster(Mesh m,double horizon,double t,int X,int Y,int w,int h,double[] z,float[] map) {
        var g=m.verts;
        var pts=new Point[g.Length/6];
        for(int j=0,k=0;j<pts.Length;j++,k+=6) {
            double a=g[k+2],b=g[k+5],f=t,q=1;
            if(horizon!=0){
                double den=(1-t)*(horizon-b)+t*(horizon-a);
                f=t*(horizon-a)/den;
                q=(horizon-b)/den;
            }
            pts[j]=new Point{
                x=(1-f)*g[k]+f*g[k+3]-X-.5, y=(1-f)*g[k+1]+f*g[k+4]-Y-.5,
                z=(1-f)*a+f*b, u=(g[k]-.5)*q, v=(g[k+1]-.5)*q,q=q
            };
        }
        var ix=m.faces;
        for(int k=0;k<ix.Length;k+=3){
            Point a=pts[ix[k]],b=pts[ix[k+1]],c=pts[ix[k+2]];
            int x0=Math.Max(0,(int)Math.Ceiling(Math.Min(a.x,Math.Min(b.x,c.x))));
            int y0=Math.Max(0,(int)Math.Ceiling(Math.Min(a.y,Math.Min(b.y,c.y))));
            int x1=Math.Min(w-1,(int)Math.Floor(Math.Max(a.x,Math.Max(b.x,c.x))));
            int y1=Math.Min(h-1,(int)Math.Floor(Math.Max(a.y,Math.Max(b.y,c.y))));
            if(x0>x1||y0>y1)continue;
            double ux=b.x-a.x,uy=b.y-a.y,vx=c.x-a.x,vy=c.y-a.y,det=ux*vy-uy*vx;
            if(Math.Abs(det)<1e-10) continue;
            for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
                double p=((x-a.x)*vy-(y-a.y)*vx)/det, r=((y-a.y)*ux-(x-a.x)*uy)/det, s=1-p-r;
                if(Math.Min(s,Math.Min(p,r)) < -1e-7)continue;
                double depth=s*a.z+p*b.z+r*c.z;
                int idx=y*w+x;
                if(depth>=z[idx])continue;
                z[idx]=depth;
                double den=s*a.q+p*b.q+r*c.q;
                map[idx*2]=(float)((s*a.u+p*b.u+r*c.u)/den-X-x);
                map[idx*2+1]=(float)((s*a.v+p*b.v+r*c.v)/den-Y-y);
            }
        }
    }
    static void Main(string[] args){
        var dir=args[0];var dest=args[1];
        double horizon=double.Parse(File.ReadAllText(Path.Combine(dir,"zfar.txt")),CultureInfo.InvariantCulture);
        var keys=new List<Mesh>[88];
        for(int i=0;i<88;i++) keys[i]=new List<Mesh>();
        using(var input=new BinaryReader(File.OpenRead(Path.Combine(dir,"geom.bin")))){
            if(input.ReadInt32()!=1680||input.ReadInt32()!=720)throw new InvalidDataException();
            int n=input.ReadInt32();
            for(int i=0;i<n;i++){
                int key=input.ReadInt32();input.ReadInt32();int nv=input.ReadInt32(),nt=input.ReadInt32();
                if(key<0||key>88||nv<0||nt<0||nv>5000000||nt>5000000)throw new InvalidDataException();
                Mesh m=new Mesh{verts=new float[nv*6],faces=new int[nt*3]};
                Read(input,m.verts);Read(input,m.faces);
                if(key!=0)keys[key-1].Add(m);
            }
        }
        using(var output=new BinaryWriter(File.Create(dest))){
            for(int t=1;t<=6;t++)using(var pose=new BinaryReader(File.OpenRead(Path.Combine(dir,"pose"+t+".bin")))){
                for(int i=0;i<88;i++){
                    int x=pose.ReadInt32(),y=pose.ReadInt32(),w=pose.ReadInt32(),h=pose.ReadInt32();
                    if(w==0)continue;
                    pose.BaseStream.Seek(2*w*h,SeekOrigin.Current);
                    var z=new double[w*h];var uv=new float[w*h*2];
                    for(int k=0;k<z.Length;k++){z[k]=double.PositiveInfinity;uv[k*2]=uv[k*2+1]=float.NaN;}
                    foreach(var m in keys[i])Raster(m,horizon,t/6.0,x,y,w,h,z,uv);
                    var bytes=new byte[uv.Length*4];Buffer.BlockCopy(uv,0,bytes,0,bytes.Length);
                    output.Write(bytes);
                }
            }
        }
    }
}
