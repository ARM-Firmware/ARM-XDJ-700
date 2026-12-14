/* Appended to the existing touch fixture and executed against the actual SH4 ROM. */
 static const U column[]={11,12,13,14,15,16,17,18,19,51,52,80,81,82,83,84,85,86,87,88,89,90,115};
 static const U row[]={204,205,217,230,231,232,233,234,248,260,261,262,263,264,265,266,281,293,294,295,296,297};
 for(U mode=0;mode<2;mode++){
  fresh();W(0x080f7f10u)=mode?23:7;tick();
  C(create_geometry[0],72u|(64u<<16));C(create_x[0],ORIGIN);C(create_y[0],232);
  if(mode){C(create_x[1],116);C(create_y[1],232);C(create_geometry[1],504u|(68u<<16));}
  for(U y=0;y<64;y++){
   for(U x=0;x<72;x++)raster[mode][72*y+x]=image[0].pixels[y*80+x];
   for(U x=72;x<80;x++)C(image[0].pixels[y*80+x],0x1234);
  }
  for(U idle=0;idle<100;idle++)tick();
  C(maps,1+mode);C(creates,1+mode);C(maps,commits);canaries();
  close_ui();C(creates,destroys);
 }
 for(U yy=0;yy<sizeof row/sizeof(*row);yy++){
  U y=row[yy];
  fresh();W(0x080f7f10u)=(y<264?23:7);tick();
  for(U xx=0;xx<sizeof column/sizeof(*column);xx++){
   U x=column[xx],inside=x>=ORIGIN && x<ORIGIN+72 && y>=232 && y<296;
   U n=maps,was=W(0x080f7f10u);
   sample(1,x,y);C(native_active,!inside);C(maps,n);
   sample(1,x,y);C(native_active,!inside);C(maps,n);
   sample(0,0,0);C(native_active,0);cycle();
   C(W(0x080f7f10u),inside?(y<264?7:23):was);C(jump_count,0);
   points++;
  }
  canaries();close_ui();C(creates,destroys);
 }
 ready();
 say("GATE304 points=");hex(points);say(" checks=");hex(checks);say(" failures=");hex(failures);say("\n");
 return failures?1:0;
}
