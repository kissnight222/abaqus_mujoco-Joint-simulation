#include <winsock2.h>
#include <cstdlib>
#include <cstdio>
static SOCKET fd=INVALID_SOCKET;
static void fail(){fprintf(stderr,"Socket failure %d\n",WSAGetLastError());abort();}
extern "C" void exchange(double *t,double *rf,double *v){
 if(fd==INVALID_SOCKET){
  WSADATA w;
  if(WSAStartup(MAKEWORD(2,2),&w))fail();
  fd=socket(AF_INET,SOCK_STREAM,0);
  sockaddr_in a={};
  a.sin_family=AF_INET;
  a.sin_addr.s_addr=htonl(INADDR_LOOPBACK);
  a.sin_port=htons(PORTNUM);
  DWORD timeout=15000;
  setsockopt(fd,SOL_SOCKET,SO_RCVTIMEO,(char*)&timeout,sizeof(timeout));
  if(connect(fd,(sockaddr*)&a,sizeof(a)))fail();
 }
 double msg[7]={*t,rf[0],rf[1],rf[2],rf[3],rf[4],rf[5]};
 int n=0;
 while(n<56){int k=send(fd,(char*)msg+n,56-n,0);if(k<=0)fail();n+=k;}
 n=0;
 while(n<48){int k=recv(fd,(char*)v+n,48-n,0);if(k<=0)fail();n+=k;}
}

