      subroutine vuamp(name,time,old,dt,np,props,ns,sv,flags,
     1 nsen,values,names,lookup,amp,defs,deriv,sec,integ)
      implicit none
      character*80 name,names(*)
      integer np,ns,flags(*),nsen,lookup(*),defs(*)
      real*8 time(*),old,dt,props(*),sv(*),values(*),amp,
     1 deriv,sec,integ
      interface
        subroutine exchange(t,f,v) bind(C,name="exchange")
        real*8 t,f,v
        end subroutine
      end interface
      amp=-1.d0
      if(flags(1).eq.1)return
      if(nsen.ne.1)then
         write(6,*) 'Unexpected number of sensors',nsen
         call xplb_exit
      endif
      call exchange(time(1),values(1),amp)
      end
