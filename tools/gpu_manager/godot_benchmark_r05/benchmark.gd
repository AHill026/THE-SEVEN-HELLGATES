extends Node3D

const OBJECT_COUNT := 240
const PHYSICS_BODY_COUNT := 48

var frame_samples: Array[float] = []
var process_samples: Array[float] = []
var physics_samples: Array[float] = []
var frame_target := 300
var warmup_target := 60
var frame_index := 0
var report_path := ""

func _ready() -> void:
    frame_target = int(OS.get_environment("SHG_GODOT_BENCHMARK_FRAMES")) if OS.has_environment("SHG_GODOT_BENCHMARK_FRAMES") else 300
    warmup_target = int(OS.get_environment("SHG_GODOT_BENCHMARK_WARMUP")) if OS.has_environment("SHG_GODOT_BENCHMARK_WARMUP") else 60
    report_path = OS.get_environment("SHG_GODOT_BENCHMARK_REPORT")
    _build_synthetic_scene()

func _build_synthetic_scene() -> void:
    var shared_mesh := SphereMesh.new()
    shared_mesh.radial_segments = 16
    shared_mesh.rings = 8
    shared_mesh.radius = 0.35
    var shared_material := StandardMaterial3D.new()
    shared_material.albedo_color = Color(0.35, 0.025, 0.045)
    shared_material.metallic = 0.15
    shared_material.roughness = 0.4

    for i in range(OBJECT_COUNT):
        var mesh_instance := MeshInstance3D.new()
        mesh_instance.name = "SyntheticMesh_%04d" % i
        mesh_instance.mesh = shared_mesh
        mesh_instance.material_override = shared_material
        var angle := TAU * float(i) / float(OBJECT_COUNT)
        mesh_instance.position = Vector3(cos(angle) * 7.0, float(i % 11) * 0.18, sin(angle) * 7.0)
        add_child(mesh_instance)

    var floor_body := StaticBody3D.new()
    floor_body.name = "SyntheticFloor"
    var floor_shape := CollisionShape3D.new()
    var box := BoxShape3D.new()
    box.size = Vector3(24.0, 1.0, 24.0)
    floor_shape.shape = box
    floor_shape.position.y = -1.0
    floor_body.add_child(floor_shape)
    add_child(floor_body)

    for i in range(PHYSICS_BODY_COUNT):
        var body := RigidBody3D.new()
        body.name = "SyntheticRigidBody_%03d" % i
        body.position = Vector3(float(i % 8) - 4.0, 1.0 + float(i / 8) * 0.8, float(i / 8) - 3.0)
        body.mass = 1.0
        var collision := CollisionShape3D.new()
        var sphere_shape := SphereShape3D.new()
        sphere_shape.radius = 0.28
        collision.shape = sphere_shape
        body.add_child(collision)
        add_child(body)

    var camera := Camera3D.new()
    camera.position = Vector3(0.0, 9.0, 17.0)
    camera.look_at(Vector3.ZERO)
    add_child(camera)
    camera.current = true

    var light := DirectionalLight3D.new()
    light.rotation_degrees = Vector3(-55.0, -25.0, 0.0)
    light.light_energy = 1.2
    add_child(light)

func _process(delta: float) -> void:
    frame_index += 1
    if frame_index > warmup_target:
        frame_samples.append(delta)
        process_samples.append(Performance.get_monitor(Performance.TIME_PROCESS))
        physics_samples.append(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS))
    if frame_index >= frame_target:
        _write_report()
        get_tree().quit()

func _average(values: Array[float]) -> float:
    if values.is_empty():
        return 0.0
    var total := 0.0
    for value in values:
        total += value
    return total / float(values.size())

func _max_value(values: Array[float]) -> float:
    var result := 0.0
    for value in values:
        result = maxf(result, value)
    return result

func _adapter_info() -> Dictionary:
    var info := {
        "vendor": "unavailable",
        "name": "unavailable",
        "api_version": "unavailable",
        "rendering_method": "unavailable",
        "rendering_driver": "unavailable"
    }
    if RenderingServer.has_method("get_video_adapter_vendor"):
        info.vendor = RenderingServer.get_video_adapter_vendor()
    if RenderingServer.has_method("get_video_adapter_name"):
        info.name = RenderingServer.get_video_adapter_name()
    if RenderingServer.has_method("get_video_adapter_api_version"):
        info.api_version = RenderingServer.get_video_adapter_api_version()
    if RenderingServer.has_method("get_current_rendering_method"):
        info.rendering_method = RenderingServer.get_current_rendering_method()
    if RenderingServer.has_method("get_current_rendering_driver_name"):
        info.rendering_driver = RenderingServer.get_current_rendering_driver_name()
    return info

func _write_report() -> void:
    var avg_frame := _average(frame_samples)
    var avg_process := _average(process_samples)
    var avg_physics := _average(physics_samples)
    var report := {
        "schema": "shg.godot-performance-benchmark.r05",
        "generated_at_utc": Time.get_datetime_string_from_system(true, true),
        "status": "PASS" if frame_samples.size() > 0 else "FAIL",
        "runtime": {
            "godot_version": Engine.get_version_info(),
            "os_name": OS.get_name(),
            "headless": DisplayServer.get_name() == "headless",
            "display_server": DisplayServer.get_name(),
            "render_adapter": _adapter_info()
        },
        "workload": {
            "synthetic_mesh_instances": OBJECT_COUNT,
            "synthetic_rigid_bodies": PHYSICS_BODY_COUNT,
            "requested_frames": frame_target,
            "warmup_frames": warmup_target,
            "measured_frames": frame_samples.size()
        },
        "metrics": {
            "average_frame_ms": avg_frame * 1000.0,
            "p95_frame_ms_approx": _percentile_approx(frame_samples, 0.95) * 1000.0,
            "max_frame_ms": _max_value(frame_samples) * 1000.0,
            "average_process_ms": avg_process * 1000.0,
            "average_physics_process_ms": avg_physics * 1000.0,
            "average_fps_from_frame_time": 1.0 / avg_frame if avg_frame > 0.0 else 0.0,
            "object_count": Performance.get_monitor(Performance.OBJECT_COUNT),
            "node_count": Performance.get_monitor(Performance.OBJECT_NODE_COUNT),
            "render_objects_last_frame": Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME),
            "render_draw_calls_last_frame": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
        },
        "safety": {
            "existing_game_project_opened": false,
            "existing_game_project_modified": false,
            "source_assets_modified": false,
            "git_operations": false,
            "driver_or_system_changes": false,
            "network_operations": false
        },
        "interpretation": "Headless runs measure engine/CPU/physics and do not measure GPU rendering throughput. Windowed runs report the active rendering adapter and frame timings, but are not a calibrated GPU benchmark."
    }
    var file := FileAccess.open(report_path, FileAccess.WRITE)
    if file == null:
        push_error("Could not write benchmark report: " + report_path)
        return
    file.store_string(JSON.stringify(report, "\t"))
    file.close()
    print("SHG_R05_REPORT=" + report_path)

func _percentile_approx(values: Array[float], fraction: float) -> float:
    if values.is_empty():
        return 0.0
    var sorted_values := values.duplicate()
    sorted_values.sort()
    var index := clampi(int(ceil(float(sorted_values.size() - 1) * fraction)), 0, sorted_values.size() - 1)
    return sorted_values[index]
