// Small nonuniform Cartesian Yee solver for an independent antenna sensitivity check.
// E in V/mm, magnetic fields scaled by Z0, time step in light-travel mm.
// Python supplies averaged material coefficients and source locations. No external libraries.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
using Arr=std::vector<float>;
static void readblock(void* p, size_t size, size_t number) {
    if(fread(p,size,number,stdin)!=number) std::abort();
}
struct Face {
    int o, i, stride, n, a, b;
    float k;
    Arr old;
    Face(int base,int inward,int inc,int count,int d,float h,float dt):
        o(base),i(base+inward),stride(inc),n(count),a((d+1)%3),b((d+2)%3),
        k((dt-h)/(dt+h)),old(count*2,0) {}
    void apply(Arr* e) {
        for(int c:{a,b}) {
            float* v=e[c].data();
            float* last=old.data()+((c==a)?0:n);
            for(int m=0;m<n;m++) {
                int out=o+m*stride;
                float val=v[i+m*stride];
                v[out]=last[m]+k*(val-v[out]);
                last[m]=val;
            }
        }
    }
};
int main() {
    int header[6];readblock(header,sizeof(int),6);
    int nx=header[0],ny=header[1],nz=header[2],nt=header[3],plane=nx*ny,N=plane*nz;
    float dt,src;readblock(&dt,4,1);readblock(&src,4,1);
    Arr dh[3],de[3],E[3],H[3],A[3],B[3],pulse(nt);
    int dims[3]={nx,ny,nz},strides[3]={1,nx,plane};
    std::vector<Face> faces;
    for (int d=0;d<3;d++) {
        const int n=dims[d];
        dh[d].resize(n);de[d].resize(n);
        readblock(dh[d].data(),4,n);
        for(int i=1;i<n;i++) de[d][i]=2/(dh[d][i-1]+dh[d][i]);
        for(int sign:{1,-1}) {
            int dir=(d+1)%3, row=(d+2)%3;
            for (int q=1;q<dims[row]-1;q++)
                faces.emplace_back((sign>0?0:n-1)*strides[d]+strides[dir]+q*strides[row],
                   sign*strides[d],strides[dir],dims[dir]-2,d,dh[d][sign>0?0:n-2],dt);
        }
        for(float& v:dh[d])v=dt/v;
        E[d].assign(N,0);H[d].assign(N,0);
        A[d].resize(N);B[d].resize(N);
        readblock(A[d].data(),4,N);readblock(B[d].data(),4,N);
    }
    readblock(pulse.data(),4,nt);
    // Optional single-frequency voltage phasors at conductive dielectric edges.
    // Read a sparse list to avoid storing the volume over all time steps.
    int counts[3];readblock(counts,4,3);
    std::vector<int> probe[3];std::vector<double> re[3],im[3];
    for(int d=0;d<3;d++){
        probe[d].resize(counts[d]);re[d].resize(counts[d]);im[d].resize(counts[d]);
        readblock(probe[d].data(),4,counts[d]);
    }
    std::vector<double> cost(nt),sint(nt);
    readblock(cost.data(),8,nt);readblock(sint.data(),8,nt);
    float * __restrict ex=E[0].data(), * __restrict ey=E[1].data(), * __restrict ez=E[2].data();
    float * __restrict hx=H[0].data(), * __restrict hy=H[1].data(), * __restrict hz=H[2].data();
    const float * __restrict x1=dh[0].data(),* __restrict x2=de[0].data();
    // Negative source index selects the extended port and via monitor protocol.
    // Keep the original two-channel stream byte-compatible.
    int p=header[4],q=header[5],r=0,nvia=0;
    bool extended=p<0;
    if(extended){
        p=-p;
        readblock(&r,4,1);
        readblock(&nvia,4,1);
        if(r<0 || r>=N || nvia<0 || nvia>N) std::abort();
    }
    int channels=extended?3:2;
    std::vector<int> via(nvia);
    if(nvia) readblock(via.data(),4,nvia);
    for(int i:via) {
        // The H circulation uses both backward transverse neighbours.
        if(i<nx || i>=N || i%nx==0 || (i/nx)%ny==0) std::abort();
    }
    Arr output(nt*channels),current(nt*nvia);
    // Optional read-only tap at the port's x column and an XY plane above the board.
    // Omit the environment variable to leave the legacy interface unchanged.
    const char* target=std::getenv("ROGI_MOVIE_RAW");
    FILE* film=target ? std::fopen(target,"wb") : nullptr;
    if (target && !film) std::abort();
    int zview=film ? std::atoi(std::getenv("ROGI_MOVIE_Z")) : 0;
    int xview=film ? std::atoi(std::getenv("ROGI_MOVIE_X")) : 0;
    int every=film ? std::atoi(std::getenv("ROGI_MOVIE_INTERVAL")) : 1;
    if (every<1 || zview<0 || zview>=nz || xview<0 || xview>=nx) std::abort();
    Arr side(film ? ny*nz : 0);
    for(int t=0;t<nt;t++) {
        for(int z=0;z<nz-1;z++) for(int y=0;y<ny-1;y++) {
            float dy=dh[1][y],dz=dh[2][z];
            int row=z*plane+y*nx;
            for(int x=0;x<nx-1;x++) {
                int i=row+x;
                hx[i]+=(ey[i+plane]-ey[i])*dz-(ez[i+nx]-ez[i])*dy;
                hy[i]+=(ez[i+1]-ez[i])*x1[x]-(ex[i+plane]-ex[i])*dz;
                hz[i]+=(ex[i+nx]-ex[i])*dy-(ey[i+1]-ey[i])*x1[x];
            }
        }
        float ep=ez[p],eq=ez[q],er=ez[r];
        // H is half-step staggered, simultaneous with the impressed waveform.
        // Integrate H around the dual face of each selected vertical PEC edge.
        for(int j=0;j<nvia;j++){
            int i=via[j];
            current[t*nvia+j]=(hy[i]-hy[i-1])/de[1][(i/nx)%ny]
                              -(hx[i]-hx[i-nx])/de[0][i%nx];
        }
        for(int z=1;z<nz-1;z++) for(int y=1;y<ny-1;y++) {
            float dy=de[1][y],dz=de[2][z];
            int row=z*plane+y*nx;
            for(int x=1;x<nx-1;x++) {
                int i=row+x;
                ex[i]=A[0][i]*ex[i]+B[0][i]*((hz[i]-hz[i-nx])*dy-(hy[i]-hy[i-plane])*dz);
                ey[i]=A[1][i]*ey[i]+B[1][i]*((hx[i]-hx[i-plane])*dz-(hz[i]-hz[i-1])*x2[x]);
                ez[i]=A[2][i]*ez[i]+B[2][i]*((hy[i]-hy[i-1])*x2[x]-(hx[i]-hx[i-nx])*dy);
            }
        }
        ez[p]+=src*pulse[t];
        for(auto& f:faces) f.apply(E);
        for(int d=0;d<3;d++)for(int k=0;k<counts[d];k++){
            double v=E[d][probe[d][k]];
            re[d][k]+=v*cost[t]; im[d][k]+=v*sint[t];
        }
        output[channels*t]=(ez[p]+ep)*.5f;
        output[channels*t+1]=(ez[q]+eq)*.5f;
        if(extended) output[channels*t+2]=(ez[r]+er)*.5f;
        if(film && (t+1)%every==0){
            for(int m=0;m<ny*nz;m++) side[m]=ez[m*nx+xview];
            if(std::fwrite(ez+plane*zview,4,plane,film)!=size_t(plane)) std::abort();
            if(std::fwrite(side.data(),4,side.size(),film)!=side.size()) std::abort();
        }
    }
    if(film && std::fclose(film)!=0) std::abort();
    fwrite(output.data(),4,output.size(),stdout);
    if(nvia) fwrite(current.data(),4,current.size(),stdout);
    for(int d=0;d<3;d++){
        fwrite(re[d].data(),8,counts[d],stdout);
        fwrite(im[d].data(),8,counts[d],stdout);
    }
}
