// Diffuse sky visibility at vertices using a fixed spherical Fibonacci grid.
#include "scene.h"
int main(){
    init(false);
    V dir[40];int q=0;
    for(V &d:dir){
        float z=(q+.5f)/20.f-1,a=2.399963f*q++,r=sqrtf(1-z*z);
        d=V(cosf(a)*r,sinf(a)*r,z);
    }
    FILE *out=fopen("ao","wb");
    size_t total=0;
    for(auto &m:meshes){
        int n=m.n.size();
        #pragma omp parallel for schedule(dynamic,256)
        for(int i=0;i<n;i++){
            V N=m.n[i], p=m.p[i]+N*(m.layer==14?.0006f:.003f);
            float ex=0,w=0;
            for(V d:dir){
                float c=dot(N,d);
                if(c<=.08f)continue;
                float r=(m.layer==14?.65f:(m.layer>20?11.f:4.7f));
                c*=1+.42f*d.z;
                w+=c;
                if(!shadow(p,d,r))ex+=c;
            }
            m.openness[i]=w>0?ex/w:.63f;
        }
        if((total+n)/1000000>total/1000000)cerr<<total+n<<" vertices "<<omp_get_wtime()-start<<"s\n";
        total+=n;
        fwrite(m.openness.data(),4,n,out);
    }
    fclose(out);
    cerr<<"Baked "<<total<<" vertices "<<omp_get_wtime()-start<<"s\n";
}
