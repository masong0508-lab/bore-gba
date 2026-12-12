/* Breadth-first search for the next delivery. Confirm the entire
   district is connected, including streets outside this route. */
static int step(int start,int goal){
    int queue[28]={start},first[28]={0},head=0,tail=1;
    first[start]=-1;
    while(head<tail){
        int a=queue[head++];
        int next[]={a+1,a-1,a-7,a+7};
        int legal[]={a%7<6,a%7>0,mg_link(a%7,a/7-1),mg_link(a%7,a/7)};
        for(int k=0;k<4;k++)if(legal[k]&&!first[next[k]]){
            first[next[k]]=a==start?16<<k:first[a];
            queue[tail++]=next[k];
        }
    }
    assert(tail==28&&first[goal]>0);
    return first[goal];
}
