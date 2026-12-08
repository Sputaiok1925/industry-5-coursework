"""Reproduce the capacity estimates for a three-cell inspection line."""

import json


CELLS = 3
CAMERAS_PER_CELL = 2
CAMERA_FPS = 20  # synchronized pairs of frames
FRAME_KB = 50
GPU_MS_PER_FRAME = 12
WIRE_MARGIN = 1.20
CAMERA_LINK_MBPS = 100
PLANT_LINK_MBPS = 20  # shared production reservation
WAN_MBPS = 3
ROLLUP_WAN_MBPS = 1  # priority slice of the WAN reservation
REPLAY_MBPS = 0.8
CAMERA_DEADLINE_MS = 50
DASHBOARD_DEADLINE_MS = 250
KPI_DEADLINE_MS = 60_000
HISTORIAN_RETENTION_DAYS = 7
HISTORIAN_STORAGE_GB = 1000  # usable, per replica
WAN_SPOOL_GB = 4  # per replica, on a separate quota


def rate_mbps(size_kb, messages_per_second):
    return size_kb * messages_per_second * 8 / 1000


def estimate(load, fog_nodes, defer_batch=False):
    camera_fps = CAMERA_FPS * load
    gpu_util = CAMERA_FPS * load * CAMERAS_PER_CELL * GPU_MS_PER_FRAME / 1000
    # One camera pair must finish service before the next pair arrives.
    # A full pair of processing time covers the last frame in the pair.
    camera_ms = (4 + FRAME_KB * 8 * WIRE_MARGIN / CAMERA_LINK_MBPS
                 + 0.4 + CAMERAS_PER_CELL * GPU_MS_PER_FRAME + 1.6)
    fog_ingest_ms = 12 + 5 + 25
    dashboard_ms = fog_ingest_ms + 45
    kpi_ms = (fog_ingest_ms + 1000
              + 25 * load * 8 * WIRE_MARGIN / ROLLUP_WAN_MBPS + 35 + 1900)

    raw_vision = rate_mbps(FRAME_KB, CAMERAS_PER_CELL * camera_fps)
    features = rate_mbps(2, 50 * load)
    quality_records = rate_mbps(1, CAMERAS_PER_CELL * camera_fps)
    job_state = rate_mbps(2, 10 * load)
    historian_payload = CELLS * (features + quality_records + job_state)
    selected_crops = rate_mbps(100, 1)  # plant-wide cap of one crop per second
    cloud_payload = rate_mbps(25 * load, 1) + selected_crops
    plant_traffic = (historian_payload + selected_crops) * WIRE_MARGIN
    wan_traffic = cloud_payload * WIRE_MARGIN

    edge_cpu = 0.45 + 1.25 * load
    batch_cpu = 0 if defer_batch else 1.2 * load
    fog_cpu = 0.8 + (3.6 * load + batch_cpu) / fog_nodes
    fog_has_headroom = fog_cpu / 8 <= 0.80
    cloud_cpu = 0.4 + 1.0 * load
    historian_gb = historian_payload * 86_400 * HISTORIAN_RETENTION_DAYS * 1.25 / 8000
    spool_gb = cloud_payload * 7200 * 1.20 / 8000
    replay_hours = spool_gb * 8000 / REPLAY_MBPS / 3600

    plan = {
        "vision_ms": camera_ms,
        "bearing_alert_ms": 1 + 5 + 6,  # frame hand-off, filter, alert
        "dashboard_ms": dashboard_ms if fog_has_headroom else None,
        "cloud_kpi_ms": kpi_ms if fog_has_headroom else None,
        "camera_pair_period_ms": 1000 / camera_fps,
        "camera_mbps_per_cell": raw_vision * WIRE_MARGIN,
        "plant_mbps": plant_traffic,
        "wan_mbps": wan_traffic,
        "wan_mbps_with_replay": wan_traffic + REPLAY_MBPS,
        "edge_cpu_pct": edge_cpu / 4 * 100,
        "edge_gpu_worker_pct": gpu_util * 100,
        "fog_cpu_pct_per_active_node": fog_cpu / 8 * 100,
        "cloud_cpu_pct": cloud_cpu / 4 * 100,
        "historian_gb_per_replica": historian_gb,
        "two_hour_spool_gb_per_replica": spool_gb,
        "two_hour_spool_replay_hours": replay_hours,
    }
    result = {name: round(value, 3) if value is not None else None
              for name, value in plan.items()}
    result["within_planning_limits"] = all((
        camera_ms <= CAMERA_DEADLINE_MS,
        dashboard_ms <= DASHBOARD_DEADLINE_MS,
        kpi_ms <= KPI_DEADLINE_MS,
        raw_vision * WIRE_MARGIN <= CAMERA_LINK_MBPS,
        plant_traffic <= PLANT_LINK_MBPS,
        wan_traffic + REPLAY_MBPS <= WAN_MBPS,
        historian_gb <= HISTORIAN_STORAGE_GB,
        spool_gb <= WAN_SPOOL_GB,
        gpu_util < 1,
        edge_cpu <= 4,
        fog_has_headroom,
        cloud_cpu <= 4,
    ))
    return result


def main():
    cases = {
        "nominal": estimate(1, 2),
        "peak": estimate(1.5, 2),
        "nominal_single_fog": estimate(1, 1),
        "peak_single_fog": estimate(1.5, 1),
        "peak_single_fog_batch_paused": estimate(1.5, 1, defer_batch=True),
    }
    print(json.dumps(cases, indent=2))


if __name__ == "__main__":
    main()
