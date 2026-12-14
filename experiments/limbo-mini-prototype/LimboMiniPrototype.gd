extends Node3D

# THE SEVEN HELLGATES
# Experimental Limbo Mini-Prototype
# Godot 4 - Standalone project

const MOVE_SPEED := 5.0
const DODGE_SPEED := 11.0
const ATTACK_RANGE := 2.5
const GRAVITY := 18.0

var player: CharacterBody3D
var enemy: CharacterBody3D
var camera: Camera3D

var player_health := 100
var enemy_health := 100

var dodge_timer := 0.0
var enemy_attack_timer := 0.0

var attack_requested := false
var dodge_requested := false

var held := {
    "forward": false,
    "back": false,
    "left": false,
    "right": false
}

var hud: Label
var status: Label


func _ready() -> void:
    create_environment()
    create_level()
    create_player()
    create_enemy()
    create_camera()
    create_hud()


func create_environment() -> void:
    var world := WorldEnvironment.new()
    var env := Environment.new()

    env.background_mode = Environment.BG_COLOR
    env.background_color = Color(0.025, 0.025, 0.055)

    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color(0.35, 0.38, 0.52)
    env.ambient_light_energy = 0.8

    world.environment = env
    add_child(world)

    var light := DirectionalLight3D.new()
    light.rotation_degrees = Vector3(-50, -30, 0)
    light.light_energy = 1.4
    light.shadow_enabled = true
    add_child(light)


func create_level() -> void:
    # Ground
    var ground := StaticBody3D.new()
    ground.position.y = -0.5

    var ground_shape := CollisionShape3D.new()
    var ground_box := BoxShape3D.new()
    ground_box.size = Vector3(40, 1, 40)
    ground_shape.shape = ground_box
    ground.add_child(ground_shape)

    var ground_mesh := MeshInstance3D.new()
    var plane := BoxMesh.new()
    plane.size = Vector3(40, 1, 40)
    ground_mesh.mesh = plane

    var stone := StandardMaterial3D.new()
    stone.albedo_color = Color(0.12, 0.12, 0.16)
    stone.roughness = 0.95
    ground_mesh.material_override = stone

    ground.add_child(ground_mesh)
    add_child(ground)

    # Ruined Limbo pillars
    for pos in [
        Vector3(-7, 2, -5),
        Vector3(7, 2, -5),
        Vector3(-9, 2, 4),
        Vector3(9, 2, 4),
        Vector3(-4, 2, -10),
        Vector3(4, 2, -10)
    ]:
        add_pillar(pos)


func add_pillar(pos: Vector3) -> void:
    var pillar := MeshInstance3D.new()
    var mesh := BoxMesh.new()
    mesh.size = Vector3(1.3, 4, 1.3)
    pillar.mesh = mesh
    pillar.position = pos

    var material := StandardMaterial3D.new()
    material.albedo_color = Color(0.16, 0.14, 0.17)
    material.roughness = 1.0
    pillar.material_override = material

    add_child(pillar)


func create_player() -> void:
    player = CharacterBody3D.new()
    player.name = "Azrael"
    player.position = Vector3(0, 1, 4)

    var collision := CollisionShape3D.new()
    var capsule := CapsuleShape3D.new()
    capsule.radius = 0.4
    capsule.height = 1.8
    collision.shape = capsule
    player.add_child(collision)

    var body_mesh := MeshInstance3D.new()
    var body := CapsuleMesh.new()
    body.radius = 0.4
    body.height = 1.8
    body_mesh.mesh = body

    var armor := StandardMaterial3D.new()
    armor.albedo_color = Color(0.12, 0.13, 0.16)
    armor.metallic = 0.85
    armor.roughness = 0.3
    body_mesh.material_override = armor

    player.add_child(body_mesh)

    # Pale-blue eye detail
    var eyes := MeshInstance3D.new()
    var eye_mesh := BoxMesh.new()
    eye_mesh.size = Vector3(0.25, 0.06, 0.04)
    eyes.mesh = eye_mesh
    eyes.position = Vector3(0, 0.35, -0.38)

    var blue := StandardMaterial3D.new()
    blue.albedo_color = Color(0.15, 0.55, 1.0)
    blue.emission_enabled = true
    blue.emission = Color(0.15, 0.55, 1.0)
    blue.emission_energy_multiplier = 2.5
    eyes.material_override = blue

    player.add_child(eyes)

    # Sword
    var sword := MeshInstance3D.new()
    var blade := BoxMesh.new()
    blade.size = Vector3(0.12, 1.0, 0.16)
    sword.mesh = blade
    sword.position = Vector3(0.55, 0.0, -0.45)
    sword.rotation_degrees.z = 20

    var steel := StandardMaterial3D.new()
    steel.albedo_color = Color(0.38, 0.4, 0.45)
    steel.metallic = 0.9
    steel.roughness = 0.22
    sword.material_override = steel

    player.add_child(sword)

    add_child(player)


func create_enemy() -> void:
    enemy = CharacterBody3D.new()
    enemy.name = "Hollow Sentinel"
    enemy.position = Vector3(0, 1, -5)

    var collision := CollisionShape3D.new()
    var capsule := CapsuleShape3D.new()
    capsule.radius = 0.48
    capsule.height = 1.9
    collision.shape = capsule
    enemy.add_child(collision)

    var mesh_instance := MeshInstance3D.new()
    var mesh := CapsuleMesh.new()
    mesh.radius = 0.48
    mesh.height = 1.9
    mesh_instance.mesh = mesh

    var enemy_material := StandardMaterial3D.new()
    enemy_material.albedo_color = Color(0.3, 0.055, 0.06)
    enemy_material.roughness = 0.8
    mesh_instance.material_override = enemy_material

    enemy.add_child(mesh_instance)
    add_child(enemy)


func create_camera() -> void:
    camera = Camera3D.new()
    camera.position = Vector3(0, 5, 9)
    add_child(camera)
    camera.current = true
    camera.look_at(player.position + Vector3(0, 0.8, 0))


func create_hud() -> void:
    var layer := CanvasLayer.new()
    add_child(layer)

    var root := Control.new()
    root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    layer.add_child(root)

    hud = Label.new()
    hud.position = Vector2(18, 18)
    hud.add_theme_font_size_override("font_size", 18)
    root.add_child(hud)

    status = Label.new()
    status.position = Vector2(18, 48)
    status.add_theme_font_size_override("font_size", 15)
    status.text = "LIMBO - THE FALLEN REALM"
    root.add_child(status)

    var screen := get_viewport().get_visible_rect().size

    make_button(root, "↑", Vector2(92, screen.y - 215), "forward")
    make_button(root, "←", Vector2(20, screen.y - 145), "left")
    make_button(root, "↓", Vector2(92, screen.y - 145), "back")
    make_button(root, "→", Vector2(164, screen.y - 145), "right")

    make_action_button(
        root, "ATTACK",
        Vector2(screen.x - 155, screen.y - 145),
        "attack"
    )

    make_action_button(
        root, "DODGE",
        Vector2(screen.x - 85, screen.y - 225),
        "dodge"
    )

    update_hud()


func make_button(
    root: Control,
    label: String,
    pos: Vector2,
    action: String
) -> void:
    var button := Button.new()
    button.text = label
    button.position = pos
    button.size = Vector2(68, 68)
    button.focus_mode = Control.FOCUS_NONE
    button.add_theme_font_size_override("font_size", 24)

    button.button_down.connect(
        func(): held[action] = true
    )
    button.button_up.connect(
        func(): held[action] = false
    )

    root.add_child(button)


func make_action_button(
    root: Control,
    label: String,
    pos: Vector2,
    action: String
) -> void:
    var button := Button.new()
    button.text = label
    button.position = pos
    button.size = Vector2(78, 78)
    button.focus_mode = Control.FOCUS_NONE

    if action == "attack":
        button.button_down.connect(
            func(): attack_requested = true
        )
    else:
        button.button_down.connect(
            func(): dodge_requested = true
        )

    root.add_child(button)


func _process(delta: float) -> void:
    if is_instance_valid(player) and is_instance_valid(camera):
        var target := player.global_position + Vector3(0, 5, 8)
        camera.global_position = camera.global_position.lerp(
            target, 1.0 - exp(-5.0 * delta)
        )
        camera.look_at(
            player.global_position + Vector3(0, 0.8, 0)
        )

    update_hud()


func _physics_process(delta: float) -> void:
    if not is_instance_valid(player):
        return

    var direction_input := Vector2(
        float(held["right"]) - float(held["left"]),
        float(held["forward"]) - float(held["back"])
    )

    var forward := -camera.global_transform.basis.z
    var right := camera.global_transform.basis.x

    forward.y = 0
    right.y = 0
    forward = forward.normalized()
    right = right.normalized()

    var direction := (
        right * direction_input.x +
        forward * direction_input.y
    ).normalized()

    if not player.is_on_floor():
        player.velocity.y -= GRAVITY * delta
    else:
        player.velocity.y = 0

    if dodge_requested and dodge_timer <= 0:
        dodge_timer = 0.25
        dodge_requested = false

    if dodge_timer > 0:
        dodge_timer -= delta
        var dodge_direction := direction

        if dodge_direction.length() < 0.1:
            dodge_direction = -player.global_transform.basis.z

        player.velocity.x = dodge_direction.x * DODGE_SPEED
        player.velocity.z = dodge_direction.z * DODGE_SPEED
    else:
        player.velocity.x = direction.x * MOVE_SPEED
        player.velocity.z = direction.z * MOVE_SPEED

    if direction.length() > 0.1:
        player.rotation.y = lerp_angle(
            player.rotation.y,
            atan2(-direction.x, -direction.z),
            delta * 9.0
        )

    player.move_and_slide()

    if attack_requested:
        attack_requested = false
        try_attack()

    update_enemy(delta)


func try_attack() -> void:
    if not is_instance_valid(enemy):
        status.text = "NO ENEMY IN THE ARENA"
        return

    var offset := enemy.global_position - player.global_position
    var distance := offset.length()
    var facing := -player.global_transform.basis.z

    if distance <= ATTACK_RANGE and facing.dot(offset.normalized()) > 0.15:
        enemy_health -= 25
        status.text = "AZRAEL STRIKES THE SENTINEL!"

        if enemy_health <= 0:
            enemy.queue_free()
            enemy = null
            status.text = "HOLLOW SENTINEL DEFEATED!"
    else:
        status.text = "MOVE CLOSER AND FACE YOUR ENEMY"


func update_enemy(delta: float) -> void:
    if not is_instance_valid(enemy):
        return

    var offset := player.global_position - enemy.global_position
    var distance := offset.length()
    var direction := offset.normalized()

    if not enemy.is_on_floor():
        enemy.velocity.y -= GRAVITY * delta
    else:
        enemy.velocity.y = 0

    if distance > 1.5:
        enemy.velocity.x = direction.x * 1.7
        enemy.velocity.z = direction.z * 1.7
        enemy.rotation.y = atan2(-direction.x, -direction.z)
    else:
        enemy.velocity.x = 0
        enemy.velocity.z = 0
        enemy_attack_timer -= delta

        if enemy_attack_timer <= 0:
            player_health -= 10
            enemy_attack_timer = 1.5
            status.text = "THE SENTINEL STRIKES AZRAEL!"

    enemy.move_and_slide()


func update_hud() -> void:
    if not is_instance_valid(hud):
        return

    var enemy_text := "DEFEATED"

    if is_instance_valid(enemy):
        enemy_text = str(enemy_health)

    hud.text = (
        "AZRAEL  HP: " + str(player_health) +
        "     SENTINEL: " + enemy_text
    )


func _unhandled_key_input(event: InputEvent) -> void:
    if not event is InputEventKey:
        return

    var key := event as InputEventKey

    match key.keycode:
        KEY_W, KEY_UP:
            held["forward"] = key.pressed
        KEY_S, KEY_DOWN:
            held["back"] = key.pressed
        KEY_A, KEY_LEFT:
            held["left"] = key.pressed
        KEY_D, KEY_RIGHT:
            held["right"] = key.pressed
        KEY_SPACE:
            if key.pressed and not key.echo:
                attack_requested = true
        KEY_SHIFT:
            if key.pressed and not key.echo:
                dodge_requested = true
