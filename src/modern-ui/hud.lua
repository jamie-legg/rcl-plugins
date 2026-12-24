-- Presentation adapted from Ellis's client, reference 8a573fb0.
-- Only the standard API 2 data is required. The host owns match scores.
local WHITE, MUTED, DARK = "#E6EDFA", "#ABBACF", "#26303F"
local function text(x, y, size, value, side, colour)
  -- API 2 sizes the whole atlas cell, including Manrope's vertical padding.
  -- Keep the visible labels legible at 800x600 as well as larger windows.
  local height=math.max(54,size*1620)
  draw.text((x+1)*draw.width()/2, (1-y)*540-height/2,
    tostring(value), height, colour or WHITE, 1, side or "left")
end
local function rect(x, y, w, h, colour)
  draw.rect((x+1)*draw.width()/2, (1-y-h)*540, w*draw.width()/2, h*540, colour)
end
local function bar(x, y, w, value, colour)
  value=math.max(0,math.min(1,value))
  rect(x,y,w,.009,DARK)
  if value>0 then rect(x,y,w*value,.009,colour) end
end
local function two(n) return (string.format("%.2f",n):gsub("%.?0+$","")) end

function on_load() on_settings() end
function on_settings()
  draw.replace("hud",not settings.get("original_hud",false))
  -- API 2 has no authoritative team score table; retain the game's scoreboard.
  draw.replace("scores",false)
end
function on_frame_hud()
  if settings.get("original_hud",false) or not game.shows("hud") or game.scores() then return end
  local me=game.me()
  if not me then return end
  local watched=game.watched and game.watched() or me
  local ink=draw.ink() and "#1C2430" or WHITE
  local size=({small=.75,normal=1,large=1.5})[settings.get("meter_size","normal")] or 1
  if game.shows("speed") and watched.speed then text(-.90,-.86,.049,math.floor(watched.speed).." m/s","left",ink) end
  local net={}
  if game.shows("ping") then net[#net+1]=math.floor(me.ping).." ms" end
  if game.shows("fps") then net[#net+1]=game.fps().." fps" end
  text(-.90,-.923,.028,table.concat(net,"  /  "),"left",ink)
  -- Missing spectator resources stay absent, rather than being shown as zero.
  local width,y=.18*size,-.923+.043*size
  if game.shows("rubber") and watched.rubber then
    local x,left=-.02-width,1-watched.rubber
    bar(x,y,width,left,"#48D185")
    text(x,-.923,.028*size,"rubber","left",ink)
    if settings.get("rubber_value",false) and watched.rubber_max then
      text(x+width,y+.034*size,.030*size,two(left*watched.rubber_max).." / "..two(watched.rubber_max),"right",ink)
    end
  end
  if game.shows("brake") and watched.brakes then
    bar(.06,y,width,watched.brakes,"#6B91FF")
    text(.06,-.923,.028*size,"brake","left",ink)
    if settings.get("brake_value",false) then text(.06+width,y+.034*size,.030*size,two(watched.brakes).." / 1","right",ink) end
  end
  if game.shows("score") then
    text(.91,-.86,.049,me.score,"right",ink)
    text(.91,-.923,.028,"score","right",ink)
  end
  if game.shows("fastest") then
    local fastest=game.fastest()
    if fastest then
      local name=fastest.name:sub(1,24)
      text(.93,-.693,.027,"fastest: "..name.."  "..math.floor(fastest.speed).." m/s","right",ink)
    end
  end
  if game.shows("alive") then
    local friends,enemies,team=0,0,nil
    local players=game.players()
    for _,p in ipairs(players) do if p.own then team=p.team end end
    for _,p in ipairs(players) do if p.alive then
      if p.own or team and team~="" and p.team==team then friends=friends+1 else enemies=enemies+1 end
    end end
    text(.93,-.745,.027,"enemies: "..enemies.."  friends: "..friends,"right",ink)
  end
  if game.shows("time") then
    local c=game.clock()
    local value=game.shows("time_24") and string.format("%02d:%02d",c.hour,c.minute)
      or string.format("%d:%02d %s",(c.hour+11)%12+1,c.minute,c.hour>=12 and "pm" or "am")
    text(.93,.93,.030,value,"right",ink)
  end
  if settings.get("hint",true) then text(.93,.875,.030,"esc / menu","right",ink) end
end

function on_menu(page)
  if page=="help" then
    menu.page("speed and control","speed")
    menu.page("turn timing","turns")
    menu.page("rubber","rubber")
  elseif page=="speed" then
    menu.text("Ride parallel to a trail to gain speed.")
    menu.text("Hold brake to slow down. Limited brakes recharge when released.")
    menu.text("More speed means less time to react; keep room to turn.")
  elseif page=="turns" then
    menu.text("The server sets the minimum delay between turns.")
    menu.text("At higher speeds you cover more distance during that delay.")
    menu.text("Practise r-r-r-l or l-l-l-r to reverse alongside your trail.")
  elseif page=="rubber" then
    menu.text("Rubber can slow your bike near a collision, buying time to turn.")
    menu.text("Turn away before it runs out, then let it recover.")
    menu.text("Available rubber and recovery depend on the server.")
  else
    menu.toggle("original HUD","original_hud",false)
    menu.toggle("rubber value","rubber_value",false)
    menu.toggle("brake value","brake_value",false)
    menu.choice("meter size","meter_size","normal",{"small","normal","large"})
    menu.toggle("menu hint","hint",true)
    menu.toggle("menu animation","motion",true)
    menu.text("Back returns to the menu. Use This Plugin switches the skin on or off.")
  end
end
