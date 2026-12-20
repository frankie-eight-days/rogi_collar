#include <queue>
#include <vector>
#include <utility>
#include <cmath>
#include <limits>
#include <algorithm>
using namespace std;
extern "C" void walk(int nx,int ny,unsigned char* mask,float* dist,int* src,int n,int* seeds,float* costs,int* refs){
    using item = pair<float,int>;
    priority_queue<item, vector<item>,greater<item>> q;
    fill(dist,dist+nx*ny,numeric_limits<float>::infinity());fill(src,src+nx*ny,-1);
    for(int j=0;j<n;++j){
        int i=seeds[j];
        if(mask[i] && costs[j]<dist[i]){dist[i]=costs[j];src[i]=refs[j];q.push({dist[i],i});}
    }
    while(!q.empty()){
        const auto [v,i]=q.top();q.pop();
        if(v>dist[i])continue;
        int x=i%nx,y=i/nx;
        for(int dx=-1;dx<=1;++dx)for(int dy=-1;dy<=1;++dy){
            if(x+dx<0||x+dx>=nx||y+dy<0||y+dy>=ny)continue;
            int w=i+nx*dy+dx;
            if(!mask[w])continue;
            if(dx&&dy&&(!mask[i+dx]||!mask[i+dy*nx]))continue;
            float d=v+(dx&&dy?1.41421356f:1.f);
            if(d>=dist[w])continue;
            dist[w]=d;src[w]=src[i];q.push({d,w});
        }
    }
}
