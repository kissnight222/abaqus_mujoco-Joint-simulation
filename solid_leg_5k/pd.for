      subroutine vuamp(name,time,old,dt,np,props,ns,sv,flags,
     1 nsen,values,names,lookup,amp,defs,deriv,sec,integ)
      implicit none
      character*80 name,names(*)
      integer np,ns,flags(*),nsen,lookup(*),defs(*)
      real*8 time(*),old,dt,props(*),sv(*),values(*),amp,
     1 deriv,sec,integ
      real*8,save:: last=-1.d0,cmd(3),tr(3)
      real*8 x(6),kp(3),kd(3),lim(3),damp(3),sc,u
      integer i,j
      read(name(2:2),*)j
      if(flags(1).eq.1)then
         last=-1.d0
         cmd=0.d0
         tr=0.d0
      else if(time(1).gt.last)then
         if(nsen.ne.6)call xplb_exit
         do i=1,6
            x(ichar(names(i)(2:2))-48)=values(i)
         enddo
         x(3)=x(3)-x(2)
         x(2)=x(2)-x(1)
         x(6)=x(6)-x(5)
         x(5)=x(5)-x(4)
         kp=(/160.d0,120.d0,60.d0/)
         kd=(/5.d0,4.d0,1.6d0/)
         lim=(/40.d0,40.d0,20.d0/)
         damp=(/.08d0,.06d0,.04d0/)
         sc=SCALEVAL
         if(mod(nint(time(1)/2.d-6)-1,100).eq.0)then
            do i=1,3
               u=-sc*kp(i)*x(i)-sqrt(sc)*kd(i)*x(i+3)
               cmd(i)=max(-lim(i),min(lim(i),u))
            enddo
         endif
         tr=cmd-damp*x(4:6)
         tr(1)=tr(1)-tr(2)
         tr(2)=tr(2)-tr(3)
         last=time(1)
      endif
      amp=tr(j)
      end

