-- Shows your speed near the bottom of the screen.

function on_frame_hud()
    local me = game.me()
    if not me or not me.alive then
        return
    end
    draw.text(draw.width() / 2, draw.height() - 120,
              string.format("%.0f", me.speed), 32, "#FFFFFF", 1, "centre")
end
