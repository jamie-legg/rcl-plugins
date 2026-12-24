-- Decorative recorded artwork only; never live positions or game information.
local replay=REPLAY_DATA
local replay_clock=6
local seconds,frames,last=0,0,nil
function on_tick() seconds=seconds+1 frames=0 end

function on_frame_menu()
  if game.time() then last=nil return end
  draw.rect(0,0,draw.width(),1080,"#070808")
  frames=frames+1
  local now=seconds+math.min(.99,frames/math.max(30,game.fps()))
  if not last or not settings.get("motion",true) then last=now
  elseif now>last then
    replay_clock=(replay_clock+math.min(.1,now-last)*.55)%(replay.duration+3)
    last=now
  end
  local width=draw.width()
  local zoom,cx,cy=math.min(864,width*.5)/100,width*.70,626.4
  local opacity=math.max(0,math.min(1,replay_clock/1.2,(replay.duration+3-replay_clock)/1.5))
  local radius=math.max(0,replay.zone.radius-math.min(replay_clock,replay.duration)*replay.zone.shrink)*zoom
  if radius>0 then draw.image("images/replay-ring.png",cx-radius,cy-radius,radius*2,radius*2,.20*opacity) end
  local phase=replay_clock/(replay.duration+3)*128
  local first=math.floor(phase)
  local blend=phase-first
  local side=zoom*100
  for offset=0,1 do
    draw.image(string.format("images/replay-%03d.png",(first+offset)%128),
      cx-side/2,cy-side/2,side,side,opacity*(offset==0 and 1-blend or blend))
  end
  -- Interpolate each recorded rider directly, including its original breaks.
  local time=math.min(replay_clock,replay.duration)
  for _,rider in ipairs(replay.riders) do
    local p,death=rider.points,rider.death
    if #p>0 and time>=p[1][1] and (not death or time<death) then
      local lo,hi=1,#p+1
      while lo<hi do
        local mid=math.floor((lo+hi)/2)
        if mid<=#p and p[mid][1]<=time then lo=mid+1 else hi=mid end
      end
      local i=lo-1
      local xx,yy=p[i][2],p[i][3]
      if i<#p and p[i+1][4]==0 and p[i+1][1]>p[i][1] then
        local f=(time-p[i][1])/(p[i+1][1]-p[i][1])
        xx,yy=xx+(p[i+1][2]-xx)*f,yy+(p[i+1][3]-yy)*f
      end
      draw.rect(cx+(xx-replay.zone.x)*zoom-2,cy-(yy-replay.zone.y)*zoom-2,
        4,4,rider.team==3 and "#EEFF41" or "#737B80",.68*opacity)
    end
  end
end
