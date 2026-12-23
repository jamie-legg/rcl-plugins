-- In a local game, shows how far away the nearest other cycle is.

function on_frame_hud()
    local cycles = practice.cycles()
    local me
    for _, cycle in ipairs(cycles) do
        if cycle.own and cycle.alive then
            me = cycle
        end
    end
    if not me then
        return
    end

    local nearest
    for _, cycle in ipairs(cycles) do
        if cycle.alive and not cycle.own then
            local dx, dy = cycle.x - me.x, cycle.y - me.y
            local away = math.sqrt(dx * dx + dy * dy)
            if not nearest or away < nearest then
                nearest = away
            end
        end
    end
    if nearest then
        draw.text(draw.width() / 2, draw.height() - 120,
                  string.format("%.0f m", nearest), 32, "#FFFFFF", 1, "centre")
    end
end
