      subroutine vuamp(name,time,old,dt,np,props,ns,sv,flags,
     1 nsen,values,names,lookup,amp,defs,deriv,sec,integ)
      implicit none
      character*80 name,names(*)
      integer np,ns,flags(*),nsen,lookup(*),defs(*)
      real*8 time(*),old,dt,props(*),sv(*),values(*),amp,
     1 deriv,sec,integ
      real*8,save:: last=-1.d0,vel(6)
      real*8 force(6)
      integer i,j
      interface
        subroutine exchange(t,f,v) bind(C,name="exchange")
        real*8 t,f(*),v(*)
        end subroutine
      end interface
      read(name(2:2),*)j
      if(flags(1).eq.1)then
         vel=(/ .25d0,-.12d0,-1.d0,4.d0,-6.d0,3.d0 /)
         last=-1.d0
      else if(time(1).gt.last)then
         if(nsen.ne.6)call xplb_exit
         do i=1,6
            if(names(i)(1:1).ne.'S')call xplb_exit
            force(ichar(names(i)(2:2))-48)=values(i)
         enddo
         call exchange(time(1),force,vel)
         last=time(1)
      endif
      amp=vel(j)
      end
