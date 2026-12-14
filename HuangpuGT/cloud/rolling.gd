extends "master.gd"
## Replacement for the four-second portrait. The base recorder samples the car,
## traffic, sun and weather before this camera override, including on warm-up.
func light_and_focus():
    if g.prev_shot != 1:
        fail("Rolling insert requires the second shot")
        return
    var u := clampf((g.drive_time - 5.0) / 4.0, 0.0, 1.0)
    u = lerpf(u, smoothstep(0.0, 1.0, u), .45)
    var tx: Transform3D = g.vehicle.global_transform
    var eye := Vector3(-2.32, .87, -2.35).lerp(Vector3(-2.49, .72, -.61), u)
    eye.x -= .18 * sin(PI * u)
    var aim := Vector3(-.85, .372, -1.405).lerp(Vector3(-.87, .364, -1.20), u)
    g.camera.position = tx * eye
    g.camera.look_at(tx * aim)
    g.camera.fov = 31.0
    super.light_and_focus()
    rim.light_energy = .092
    lens.dof_blur_far_distance = 2.65
    lens.dof_blur_far_transition = 9.0
    lens.dof_blur_amount = .055
