// Display-referred photographic finishing on untouched native Cycles frames.
// Per-texel colour, atmosphere, lens response, and shutter integration.
#include <cmath>
#include <cstdint>
#include <algorithm>
using namespace std;
namespace {
inline float clampf(float f){ return min(1.f,max(0.f,f));}
inline float sqr(float x){return x*x;}
inline float lin(float a,float b,float c){return a+c*(b-a);}
inline float smooth(float f){f=clampf(f);return sqr(f)*(3.f-2.f*f);}
inline float fastbell(float r2){float q=1.f/(1.f+r2*.25f);return sqr(q*q);}
inline uint32_t next(uint32_t& x){x^=x<<13;x^=x>>17;x^=x<<5;return x;}
inline float rand01(uint32_t& x){return (next(x)&65535)*1.52587890625e-5f;}
inline float gather(const float*src,int w,int h,float x,float y,int c){
    x=min(float(w-1.001),max(x,0.f));y=min(float(h-1.001),max(y,0.f));
    int i=int(x),j=int(y);const auto* a=src+(j*w+i)*3+c;
    const auto* b=a+w*3;
    return lin(lin(a[0],a[3],x-i),lin(b[0],b[3],x-i),y-j);
}
inline float at(const float*src,int w,int h,float x,float y){
    x=min(float(w-1.001),max(x,0.f));y=min(float(h-1.001),max(y,0.f));
    int i=int(x),j=int(y);const auto* a=src+j*w+i;
    const auto* b=a+w;
    return lin(lin(a[0],a[1],x-i),lin(b[0],b[1],x-i),y-j);
}
}
extern "C" void grade(int w,int h,const float* pix,const float* local,const float* bright,const float* bloom,const float* params,const float* curves,const float* motion,float shutter,float fade,int frame,uint16_t*out){
    const int n=w*h, w4=w/4,h4=h/4;
    const float trim=params[0],sat=params[2],warm=params[3],fall=params[4],glow=params[5],clarity=params[6];
    const float hx=params[7],hy=params[8],hstrength=params[9],grain=params[10];
    uint32_t random=uint32_t(0x8a7d1f37u+frame*0x4e750d55u);
    for(int y=0;y<h;++y)for(int x=0;x<w;++x){
        int p=y*w+x;float u=x/float(w),v=y/float(h);
        float xx=u*2-1,yy=v*2-1,r2=.63f*xx*xx+.37f*yy*yy;
        float radial=clampf(r2*r2);
        float aperture=1-fall*(r2+.14f*radial);
        float halo=hstrength*fastbell((sqr(u-hx)*2.27f+sqr(v-hy)) *5.25f);
        float base=pix[p*3],g=pix[p*3+1],r=pix[p*3+2];
        float b=base;
        const float ca=.395f*radial;
        if(ca>.038f){
            r=gather(pix,w,h,x+xx*ca,y+yy*.56f*ca,2);
            b=gather(pix,w,h,x-xx*ca,y-yy*.56f*ca,0);
        }
        if(shutter>.0001f&&motion){
            float dx=at(motion,w4,h4,(x-1.5f)*.25f,(y-1.5f)*.25f)*shutter;
            float dy=at(motion+w4*h4,w4,h4,(x-1.5f)*.25f,(y-1.5f)*.25f)*shutter;
            float q=dx*dx+dy*dy;
            if(q>.225f){
                float span=sqrtf(q),lim=min(1.f,23.f/span);
                dx*=lim;dy*=lim;span*=lim;
                int taps=min(11,int(span*.71f)+1);
                float den=1.43f;
                float bv=b*den,gv=g*den,rv=r*den;
                for(int k=1;k<=taps;k++){
                    float z=.5f*k/(taps+.35f);float alpha=1.f-.59f*z;
                    for(int sign:{-1,1}){
                        float a=x+sign*z*dx,c=y+sign*z*dy;
                        rv+=alpha*gather(pix,w,h,a+xx*ca,c+yy*.56f*ca,2);
                        gv+=alpha*gather(pix,w,h,a,c,1);
                        bv+=alpha*gather(pix,w,h,a-xx*ca,c-yy*.56f*ca,0);
                    }
                    den+=alpha*2.f;
                }
                b=bv/den;g=gv/den;r=rv/den;
            }
        }
        float orig=.2225f*r+.7068f*g+.0707f*b;
        float l=local[p],luma=orig+clamp((orig-l)*clarity,-15.f,15.f);
        float tc=clamp(luma*16.f,0.f,4080.f);
        int ti=min(4079,(int)tc);
        float target=lin(curves[ti],curves[ti+1],tc-ti);
        float toe=1-smooth((target-.055f)*2.7f);
        float peak=smooth((target-.345f)*1.6f);
        float lift=1.f-smooth((target-.825f)*5.712f);
        float gain=sat*(1.f+.0036f*trim)*min(1.13f,.737f+.4f*smooth(target*3.17f));
        gain*= (.822f+.178f*lift);
        float color_b=(b-orig)*gain/255.f, color_r=(r-orig)*gain/255.f,color_g=(g-orig)*gain/255.f;
        float orange=clampf(6.f*(color_r-color_b));
        float green=clampf(9.f*(color_g-color_r));
        float shade=toe*clampf(target*8.7f+.164f);
        float light=warm*peak*.94f;
        float edge=bright[p]*(.905f+.19f*orange);float spread=bloom[p];
        float diffusion=glow*(.75f*spread+.61f*edge);
        float ambient=halo*(.58f+target*.69f);
        float stronger=(target-.082f)*.06f;
        float R=target+color_r-.015f*shade+.044f*light-.007f*green+.007f*orange;
        float G=target+color_g+.005f*shade+.009f*light+.008f*green+.005f*orange;
        float B=target+color_b+.025f*shade-.031f*light+.014f*green-.008f*orange;
        R=R*aperture+(ambient*1.18f+diffusion*1.23f)*(1.f-.36f*R);
        G=G*aperture+(ambient*.729f+diffusion*.941f)*(1.f-.46f*G);
        B=B*aperture+(ambient*.391f+diffusion*.777f)*(1.f-.48f*B);
        float noise=(rand01(random)+rand01(random)+rand01(random)-1.5f)*1.94f*grain*(1.14f-.69f*peak);
        auto print=[&](float c){
            c=max(0.f,c);
            if(c>.91f){float d=c-.91f;c=.91f+.090f*d/(d+.090f);}
            return uint16_t(65535.f*clampf((c+noise+(rand01(random)-.5f)*.00131f)*fade)+.5f);
        };
        out[3*p]=print(B);out[3*p+1]=print(G);out[3*p+2]=print(R);
    }
}
