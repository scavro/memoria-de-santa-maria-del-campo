// Remuestreo subpíxel separable de cuatro puntos. C++17 estándar con vectores
// de GCC/Clang, usando la representación RGBA de 8 bits de Pillow.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <cmath>

using byte = unsigned char;
using real4 = float __attribute__((vector_size(16)));
using i4 = int __attribute__((vector_size(16)));
using rgba = byte __attribute__((vector_size(4)));

inline real4 f4(rgba p) {return __builtin_convertvector(p,real4);}
inline rgba u8(real4 x) {
    constexpr real4 lo={0,0,0,0},hi={255,255,255,255};
    x=(x<lo)?lo:x;
    x=(x>hi)?hi:x;
    return __builtin_convertvector(x+.5f,rgba);
}

struct Muestra {
    int pos;
    float a,b,c,d;
    Muestra(double x,int n) {
        x=std::clamp(x,1.00001,n-2.00001);
        pos=int(x)-1;
        float t=x-(pos+1);
        // Catmull-Rom. Los pesos suman uno incluso entre dos píxeles.
        a=-.5f*t*(1-t)*(1-t);
        d=-.5f*t*t*(1-t);
        b=1-t*t*(2.5f-1.5f*t);
        c=1-a-b-d;
    }
    inline real4 rgb(real4 x,real4 y,real4 z,real4 w) const {
        return a*x+b*y+c*z+d*w;
    }
};

extern "C" void encuadre(const rgba* img,int iw,int ih,rgba* dst,int w,int h,
                         double x0,double y0,double paso) {
    std::vector<Muestra> mx;
    mx.reserve(w);
    for(int x=0;x<w;x++) mx.emplace_back(x0+(x+.5)*paso-.5,iw);
    std::vector<real4> filas(4*w);
    int fin=-1;
    for(int y=0;y<h;y++) {
        const Muestra m(y0+(y+.5)*paso-.5,ih);
        const int iy=m.pos;
        for(int k=std::max(iy,fin+1);k<iy+4;k++) {
            real4* fila=filas.data()+(k%4)*w;
            const rgba* linea=img+k*iw;
            for(int x=0;x<w;x++){
                const auto& t=mx[x];
                const rgba* s=linea+t.pos;
                fila[x]=t.rgb(f4(s[0]),f4(s[1]),f4(s[2]),f4(s[3]));
            }
        }
        fin=iy+3;
        const real4* p=filas.data()+(iy%4)*w;
        const real4* q=filas.data()+((iy+1)%4)*w;
        const real4* r=filas.data()+((iy+2)%4)*w;
        const real4* s=filas.data()+((iy+3)%4)*w;
        for(int x=0;x<w;x++)dst[y*w+x]=u8(m.rgb(p[x],q[x],r[x],s[x]));
    }
}

extern "C" void fundir(rgba* dst,const rgba* src,int n,float t) {
    if(t<=0)return;
    for(int i=0;i<n;i++) {
        auto a=f4(dst[i]);
        dst[i]=u8(a+(f4(src[i])-a)*t);
    }
}

extern "C" void sobre(rgba* dst,const rgba* src,int n,float intensidad) {
    float k=intensidad/255.f;
    for(int i=0;i<n;i++) if(src[i][3]) {
        auto a=f4(dst[i]);
        dst[i]=u8(a+(f4(src[i])-a)*(k*src[i][3]));
    }
}

// Un rotulador de lectura acompaña al texto en sus coordenadas originales.
// Se multiplica la tinta para que las cifras negras conserven todo su contraste.
extern "C" void marcar(rgba* dst,int w,int h,double x,double y,double r,double b,float fuerza) {
    for(int j=std::max(0,int(y));j<std::min(h,int(b+1));j++) {
        const float k=std::min({1.,j+1.-y,b-j})*fuerza;
        for(int i=std::max(0,int(x));i<std::min(w,int(r+1));i++) {
            const float m=std::clamp(std::min(i+1.-x,r-i),0.,1.)*k;
            const real4 c={.0f,.227f,.614f,0.f};
            dst[w*j+i]=u8(f4(dst[w*j+i])*(1.f-c*m));
        }
    }
}
