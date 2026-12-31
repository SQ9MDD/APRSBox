from __future__ import annotations

from datetime import datetime, timedelta, timezone
from functools import lru_cache
import math
from time import monotonic
from statistics import median
from typing import Any

from app.config import settings
from app.db import connection_scope, fetch_all, fetch_one, get_connection, get_traffic_retention_minutes, utc_now
from app.services.content import get_station_settings, parse_tnc2_frame
from app.services.traffic_source import STATISTICS_TRAFFIC_SQL_PREDICATE


# ============================================================
# BAND CONDITION MODEL TUNING
# ============================================================
#
# All model knobs are intentionally kept in this section so the propagation
# model can be tuned without changing the implementation below.
#

# Interfaces / retention
MONITORED_BANDS = ("2m", "70cm")
BAND_CONDITION_HISTORY_DAYS = 370
BAND_CONDITION_STATION_HISTORY_DAYS = 35

# Baseline / model readiness
BAND_CONDITION_BASELINE_DAYS = 28
# Use complete UTC days; thresholds remain fixed during a day. Quantiles avoid
# the discontinuous iterative MAD clipping of a multimodal distance sample.
BAND_CONDITION_BASELINE_SMOOTH_DAYS = 7
BAND_CONDITION_FAR_PERCENTILE = 0.90
BAND_CONDITION_VERY_FAR_PERCENTILE = 0.97
BAND_CONDITION_DISTANCE_MARGIN = 1.10
BAND_CONDITION_VERY_FAR_MIN_RATIO = 1.25
BAND_CONDITION_RARE_DIRECT_FRACTION = 0.10
BAND_CONDITION_BASELINE_SAME_HOUR_BLEND_START_ROWS = 7
BAND_CONDITION_BASELINE_SAME_HOUR_FULL_ROWS = 14
BAND_CONDITION_MIN_MODEL_HOURS = 24
BAND_CONDITION_MIN_BASELINE_ROWS = 12
BAND_CONDITION_CURRENT_MIN_SEGMENTS = 3
BAND_CONDITION_STRONG_MIN_SEGMENTS = 6

# Packet eligibility
# Third-party frames MUST NOT be treated as RF propagation observations.
# The inner packet describes an encapsulated station, not the transmitter
# physically heard by this receiver.
BAND_CONDITION_IGNORE_THIRD_PARTY = True

# Station classification / persistence
BAND_CONDITION_MOBILE_HISTORY_MIN_HOURS = 2
BAND_CONDITION_PROFILE_REPEATABLE_MIN_HOURS = 2
BAND_CONDITION_CONFIRM_SEGMENTS = 3
BAND_CONDITION_CONFIRM_POSITION_SEGMENTS = 2
BAND_CONDITION_MODEL_VERSION = 2

# Distance model
#
# Far / very-far thresholds are learned automatically from baseline stations.
# The baseline sample contains one distance per unique station, so stations
# beaconing more often do not receive a larger statistical weight.
#
# Robust percentiles retain natural local and distant station populations.
# MAD is reported for diagnostics; it does not discard the distant group.
BAND_CONDITION_DISTANCE_PERCENTILE = 0.90
BAND_CONDITION_BASELINE_DISTANCE_MIN_STATIONS = 8
BAND_CONDITION_BASELINE_MAD_SCALE = 1.4826

# New geographic area detection
BAND_CONDITION_NEW_AREA_CELL_DEGREES = 0.5

# Level 3 - Moderate opening
BAND_CONDITION_LEVEL3_MIN_CONFIRMED_FAR = 1

# Level 4 - Strong opening
BAND_CONDITION_LEVEL4_MIN_CONFIRMED_VERY_FAR = 2
BAND_CONDITION_LEVEL4_MIN_CONFIRMED_FAR = 2

# Level 5 - Very strong opening
BAND_CONDITION_LEVEL5_MIN_VERY_FAR = 3
BAND_CONDITION_LEVEL5_MIN_CONFIRMED_VERY_FAR = 2
BAND_CONDITION_LEVEL5_MIN_NEW_AREAS = 2
BAND_CONDITION_LEVEL5_MIN_STATIONS = 3
BAND_CONDITION_LEVEL5_REACH_RATIO = 1.55

# Degraded conditions
BAND_CONDITION_SEVERELY_DEGRADED_RATIO = 0.25
BAND_CONDITION_DEGRADED_RATIO = 0.65
BAND_CONDITION_DEGRADED_MIN_NORMAL_COUNT = 1.0

# Stable station heuristic
BAND_CONDITION_STABLE_MIN_HOURS = 2
BAND_CONDITION_STABLE_MAX_HOURS = 12
BAND_CONDITION_STABLE_HISTORY_DIVISOR = 12

# Confidence model
BAND_CONDITION_CONFIDENCE_HISTORY_DAYS = 28.0
BAND_CONDITION_CONFIDENCE_COVERAGE_HOURS = 24.0 * 14.0
BAND_CONDITION_CONFIDENCE_BASELINE_ROWS = 14.0
BAND_CONDITION_CONFIDENCE_STABLE_STATIONS = 16.0
BAND_CONDITION_CONFIDENCE_CURRENT_SEGMENTS = 6.0
BAND_CONDITION_CONFIDENCE_CURRENT_STATIONS = 8.0
BAND_CONDITION_CONFIDENCE_CURRENT_SEGMENT_WEIGHT = 0.55
BAND_CONDITION_CONFIDENCE_CURRENT_STATION_WEIGHT = 0.45

BAND_CONDITION_CONFIDENCE_WEIGHT_HISTORY = 0.32
BAND_CONDITION_CONFIDENCE_WEIGHT_COVERAGE = 0.18
BAND_CONDITION_CONFIDENCE_WEIGHT_BASELINE = 0.16
BAND_CONDITION_CONFIDENCE_WEIGHT_STATIONS = 0.14
BAND_CONDITION_CONFIDENCE_WEIGHT_POSITION = 0.10
BAND_CONDITION_CONFIDENCE_WEIGHT_CURRENT = 0.10
BAND_CONDITION_CONFIDENCE_MAX = 0.97

# Assessment confidence gates
BAND_CONDITION_CONFIDENCE_W3_MIN = 0.40
BAND_CONDITION_CONFIDENCE_W4_MIN = 0.60
BAND_CONDITION_CONFIDENCE_W5_MIN = 0.75

# Confidence maturity curve
BAND_CONDITION_MATURITY_INITIAL_DAYS = 1.0
BAND_CONDITION_MATURITY_EARLY_DAYS = 7.0
BAND_CONDITION_MATURITY_FULL_DAYS = 30.0
BAND_CONDITION_MATURITY_FINAL_RAMP_DAYS = 60.0
BAND_CONDITION_MATURITY_INITIAL_CEILING = 0.30
BAND_CONDITION_MATURITY_EARLY_CEILING = 0.55
BAND_CONDITION_MATURITY_FULL_CEILING = 0.90
BAND_CONDITION_MATURITY_FINAL_CEILING = 0.97


CONDITION_LABELS = {
    0: "Severely degraded",
    1: "Degraded propagation",
    2: "Normal conditions",
    3: "Moderate opening",
    4: "Strong opening",
    5: "Very strong opening",
}
CONDITION_SUMMARIES = {
    0: "Usual fixed stations have largely disappeared despite continuing RF activity.",
    1: "Fewer usual fixed stations are audible, especially near the normal coverage edge.",
    2: "The audible fixed-station footprint is close to its learned normal range.",
    3: "A rarely heard distant station was confirmed directly.",
    4: "Multiple rarely heard distant stations were confirmed directly.",
    5: "Several rarely heard very distant stations were confirmed directly across multiple areas.",
}
CONDITION_TONES = {
    0: "bad",
    1: "caution",
    2: "neutral",
    3: "noticeable",
    4: "good",
    5: "excellent",
}


def normalize_band(value: Any) -> str:
    return str(value or "").strip().lower()


def format_band_label(value: Any) -> str:
    normalized = normalize_band(value)
    if normalized == "2m":
        return "2m"
    if normalized == "70cm":
        return "70cm"
    return normalized.upper() if normalized else "—"


def monitored_band_options() -> list[dict[str, str]]:
    return [
        {"value": "", "label": "No band condition assessment"},
        {"value": "2m", "label": "2m — assess propagation"},
        {"value": "70cm", "label": "70cm — assess propagation"},
    ]


def is_band_condition_enabled() -> bool:
    row = fetch_one(
        """
        SELECT 1
        FROM modems
        WHERE enabled = 1
          AND LOWER(TRIM(COALESCE(band, ''))) IN ('2m', '70cm')
          AND UPPER(TRIM(COALESCE(modem_type, ''))) <> 'APRSIS'
        LIMIT 1
        """
    )
    return row is not None


def _normalize_utc_datetime(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _floor_to_hour(value: datetime) -> datetime:
    return _normalize_utc_datetime(value).replace(minute=0, second=0, microsecond=0)


def _parse_iso_datetime(value: Any) -> datetime | None:
    normalized = str(value or "").strip()
    if not normalized:
        return None
    try:
        parsed = datetime.fromisoformat(normalized.replace("Z", "+00:00"))
    except ValueError:
        return None
    return _normalize_utc_datetime(parsed)


def _parse_coordinate(value: Any) -> float | None:
    if value in {None, ""}:
        return None
    try:
        parsed = float(str(value).strip())
    except (TypeError, ValueError):
        return None
    if not math.isfinite(parsed):
        return None
    return parsed


def _valid_position(latitude: float | None, longitude: float | None) -> bool:
    return (latitude is not None and longitude is not None
            and -90 <= latitude <= 90 and -180 <= longitude <= 180
            and (latitude != 0.0 or longitude != 0.0))


def _distance_km(
    latitude_a: float | None,
    longitude_a: float | None,
    latitude_b: float | None,
    longitude_b: float | None,
) -> float | None:
    if not _valid_position(latitude_a, longitude_a) or not _valid_position(latitude_b, longitude_b):
        return None
    earth_radius_km = 6371.0
    phi_1 = math.radians(float(latitude_a))
    phi_2 = math.radians(float(latitude_b))
    delta_phi = math.radians(float(latitude_b) - float(latitude_a))
    delta_lambda = math.radians(float(longitude_b) - float(longitude_a))
    haversine = (
        math.sin(delta_phi / 2.0) ** 2
        + math.cos(phi_1) * math.cos(phi_2) * math.sin(delta_lambda / 2.0) ** 2
    )
    arc = 2.0 * math.atan2(math.sqrt(haversine), math.sqrt(max(0.0, 1.0 - haversine)))
    return round(earth_radius_km * arc, 1)


def _percentile(values: list[float], percentile: float) -> float | None:
    ordered = sorted(float(value) for value in values if math.isfinite(float(value)))
    if not ordered:
        return None
    if len(ordered) == 1:
        return ordered[0]
    position = max(0.0, min(1.0, float(percentile))) * (len(ordered) - 1)
    lower_index = int(math.floor(position))
    upper_index = int(math.ceil(position))
    if lower_index == upper_index:
        return ordered[lower_index]
    fraction = position - lower_index
    return ordered[lower_index] + ((ordered[upper_index] - ordered[lower_index]) * fraction)


def _rounded(value: float | None, digits: int = 1) -> float | None:
    return round(float(value), digits) if value is not None else None


def _bit_count(value: Any) -> int:
    try:
        return int(value or 0).bit_count()
    except (TypeError, ValueError):
        return 0



def _robust_distance_spread(values: list[float]) -> tuple[float | None, float | None, float | None]:
    """Return median, MAD and robust sigma-equivalent spread for distances."""
    ordered = sorted(float(value) for value in values if math.isfinite(float(value)) and float(value) >= 0.0)
    if not ordered:
        return None, None, None

    center = float(median(ordered))
    deviations = [abs(value - center) for value in ordered]
    mad = float(median(deviations)) if deviations else 0.0
    spread = mad * BAND_CONDITION_BASELINE_MAD_SCALE

    # MAD can legitimately collapse to zero when many stations have nearly the
    # same distance.  Use the interquartile range as another robust estimate.
    if spread <= 0.0 and len(ordered) >= 4:
        q25 = _percentile(ordered, 0.25)
        q75 = _percentile(ordered, 0.75)
        if q25 is not None and q75 is not None and q75 > q25:
            spread = (q75 - q25) / 1.349

    return center, mad, spread if spread > 0.0 else None


def _geographic_cell(latitude: float | None, longitude: float | None) -> str:
    if latitude is None or longitude is None:
        return ""
    size = max(0.01, float(BAND_CONDITION_NEW_AREA_CELL_DEGREES))
    cell_latitude = math.floor(latitude / size) * size
    cell_longitude = math.floor(longitude / size) * size
    return f"{cell_latitude:.3f}:{cell_longitude:.3f}"


def _monitored_interfaces() -> list[dict[str, Any]]:
    rows = fetch_all(
        """
        SELECT id, name, band, updated_at
        FROM modems
        WHERE enabled = 1
          AND LOWER(TRIM(COALESCE(band, ''))) IN ('2m', '70cm')
          AND UPPER(TRIM(COALESCE(modem_type, ''))) <> 'APRSIS'
        ORDER BY id ASC
        """
    )
    return [dict(row) for row in rows]


def _path_is_direct(path: Any) -> bool:
    tokens = [token.strip() for token in str(path or "").split(",") if token.strip()]
    return not any(token.endswith("*") for token in tokens)


def aggregate_band_condition_bucket(
    *,
    bucket_start_utc: datetime,
    bucket_end_utc: datetime,
) -> dict[str, int]:
    """Aggregate one closed five-minute RF bucket into idempotent hourly station masks."""
    interfaces = _monitored_interfaces()
    interface_by_id = {int(item["id"]): item for item in interfaces}
    if not interface_by_id:
        return {"frames": 0, "stations": 0}
    placeholders = ", ".join("?" for _ in interface_by_id)
    frame_rows = fetch_all(
        f"""
        SELECT interface_id, line
        FROM traffic_frames
        WHERE created_at >= ?
          AND created_at < ?
          AND UPPER(COALESCE(direction, '')) = 'RX'
          AND UPPER(COALESCE(format, '')) = 'TNC2'
          AND interface_id IN ({placeholders})
          AND {STATISTICS_TRAFFIC_SQL_PREDICATE}
        ORDER BY id ASC
        """,
        (
            _normalize_utc_datetime(bucket_start_utc).isoformat(),
            _normalize_utc_datetime(bucket_end_utc).isoformat(),
            *interface_by_id.keys(),
        ),
    )
    parsed_frame_rows: list[dict[str, Any]] = []
    for row in frame_rows:
        parsed = parse_tnc2_frame(str(row["line"] or ""))
        if parsed is None:
            continue
        parsed_frame_rows.append(
            {
                "interface_id": row["interface_id"],
                "parsed": parsed,
            }
        )
    return aggregate_band_condition_parsed_bucket(
        bucket_start_utc=bucket_start_utc,
        parsed_frame_rows=parsed_frame_rows,
    )


def aggregate_band_condition_parsed_bucket(
    *,
    bucket_start_utc: datetime,
    parsed_frame_rows: list[dict[str, Any]],
) -> dict[str, int]:
    """Store band observations already parsed by the shared five-minute aggregator."""

    interfaces = _monitored_interfaces()
    interface_by_id = {int(item["id"]): item for item in interfaces}
    if not interface_by_id or not parsed_frame_rows:
        return {"frames": 0, "stations": 0}
    station_settings = get_station_settings()
    receiver_latitude = _parse_coordinate(station_settings.get("latitude"))
    receiver_longitude = _parse_coordinate(station_settings.get("longitude"))
    hour_start = _floor_to_hour(bucket_start_utc)
    segment_index = max(0, min(11, int((_normalize_utc_datetime(bucket_start_utc).minute // 5))))
    segment_mask = 1 << segment_index
    grouped: dict[tuple[int, str], dict[str, Any]] = {}
    parsed_frames = 0
    for row in parsed_frame_rows:
        try:
            interface_id = int(row["interface_id"])
        except (TypeError, ValueError):
            continue
        interface = interface_by_id.get(interface_id)
        if interface is None:
            continue
        parsed_value = row.get("parsed")
        if not isinstance(parsed_value, dict):
            continue
        parsed = parsed_value

        # A third-party inner frame is not the RF transmitter physically heard
        # by this receiver. Using its logical source, path or position would
        # create false DX observations and poison the learned station profile.
        if BAND_CONDITION_IGNORE_THIRD_PARTY and bool(parsed.get("is_third_party")):
            continue

        aprs_data = dict(parsed.get("aprs_data") or {})
        packet_group = str(aprs_data.get("packet_group") or "").strip().lower()
        if packet_group in {"object", "item"}:
            continue
        station_key = str(parsed.get("logical_source_key") or parsed.get("source_key") or "").strip().upper()
        if not station_key:
            continue
        parsed_frames += 1
        key = (interface_id, station_key)
        observation = grouped.setdefault(
            key,
            {
                "interface_id": interface_id,
                "interface_name": str(interface.get("name") or ""),
                "band": normalize_band(interface.get("band")),
                "station_key": station_key,
                "fixed_hint": 0,
                "mobile_hint": 0,
                "segment_mask": segment_mask,
                "direct_segment_mask": 0,
                "latitude": None,
                "longitude": None,
                "distance_km": None,
                "direct_latitude": None,
                "direct_longitude": None,
                "direct_distance_km": None,
                "direct_position_segment_mask": 0,
            },
        )
        classification = str(parsed.get("classification") or "").strip().lower()
        if classification == "mobile":
            observation["mobile_hint"] = 1
        elif classification == "fixed":
            observation["fixed_hint"] = 1
        is_direct = _path_is_direct(parsed.get("logical_path") or parsed.get("path"))
        if is_direct:
            observation["direct_segment_mask"] |= segment_mask
        latitude = _parse_coordinate(aprs_data.get("latitude"))
        longitude = _parse_coordinate(aprs_data.get("longitude"))
        if _valid_position(latitude, longitude):
            observation["latitude"] = latitude
            observation["longitude"] = longitude
            observation["distance_km"] = _distance_km(
                receiver_latitude,
                receiver_longitude,
                latitude,
                longitude,
            )
            if is_direct and observation["distance_km"] is not None:
                observation["direct_latitude"] = latitude
                observation["direct_longitude"] = longitude
                observation["direct_distance_km"] = observation["distance_km"]
                observation["direct_position_segment_mask"] |= segment_mask
    if not grouped:
        return {"frames": parsed_frames, "stations": 0}
    timestamp = utc_now()
    with get_connection() as connection:
        for observation in grouped.values():
            connection.execute(
                """
                INSERT INTO band_condition_station_hours (
                    hour_start_utc, interface_id, interface_name, band, station_key,
                    segment_mask, direct_segment_mask, fixed_hint, mobile_hint,
                    latitude, longitude, distance_km, direct_latitude, direct_longitude, direct_distance_km,
                    direct_position_segment_mask, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(hour_start_utc, interface_id, band, station_key) DO UPDATE SET
                    interface_name = excluded.interface_name,
                    segment_mask = band_condition_station_hours.segment_mask | excluded.segment_mask,
                    direct_segment_mask = band_condition_station_hours.direct_segment_mask | excluded.direct_segment_mask,
                    fixed_hint = MAX(band_condition_station_hours.fixed_hint, excluded.fixed_hint),
                    mobile_hint = MAX(band_condition_station_hours.mobile_hint, excluded.mobile_hint),
                    latitude = COALESCE(excluded.latitude, band_condition_station_hours.latitude),
                    longitude = COALESCE(excluded.longitude, band_condition_station_hours.longitude),
                    distance_km = COALESCE(excluded.distance_km, band_condition_station_hours.distance_km),
                    direct_latitude = COALESCE(excluded.direct_latitude, band_condition_station_hours.direct_latitude),
                    direct_longitude = COALESCE(excluded.direct_longitude, band_condition_station_hours.direct_longitude),
                    direct_distance_km = COALESCE(excluded.direct_distance_km, band_condition_station_hours.direct_distance_km),
                    direct_position_segment_mask = band_condition_station_hours.direct_position_segment_mask | excluded.direct_position_segment_mask,
                    updated_at = excluded.updated_at
                """,
                (
                    hour_start.isoformat(),
                    int(observation["interface_id"]),
                    str(observation["interface_name"]),
                    str(observation["band"]),
                    str(observation["station_key"]),
                    int(observation["segment_mask"]),
                    int(observation["direct_segment_mask"]),
                    int(observation["fixed_hint"]),
                    int(observation["mobile_hint"]),
                    observation["latitude"],
                    observation["longitude"],
                    observation["distance_km"],
                    observation["direct_latitude"],
                    observation["direct_longitude"],
                    observation["direct_distance_km"],
                    observation["direct_position_segment_mask"],
                    timestamp,
                ),
            )
    return {"frames": parsed_frames, "stations": len(grouped)}


def _station_rows_for_hour(interface_id: int, band: str, hour_start: datetime) -> list[dict[str, Any]]:
    rows = fetch_all(
        """
        SELECT
            current.station_key,
            current.segment_mask,
            current.direct_segment_mask,
            current.direct_latitude,
            current.direct_longitude,
            current.direct_distance_km,
            current.direct_position_segment_mask,
            current.fixed_hint,
            current.mobile_hint,
            COALESCE(current.latitude, profile.latitude) AS latitude,
            COALESCE(current.longitude, profile.longitude) AS longitude,
            COALESCE(current.distance_km, profile.distance_km) AS distance_km,
            COALESCE(profile.observed_hours, 0) AS historical_hours,
            COALESCE(profile.direct_hours, 0) AS historical_direct_hours,
            COALESCE(profile.fixed_hours, 0) AS historical_fixed_hours,
            COALESCE(profile.mobile_hours, 0) AS historical_mobile_hours
        FROM band_condition_station_hours AS current
        LEFT JOIN band_condition_station_profiles AS profile
          ON profile.interface_id = current.interface_id
         AND profile.band = current.band
         AND profile.station_key = current.station_key
        WHERE current.interface_id = ?
          AND current.band = ?
          AND current.hour_start_utc = ?
        ORDER BY current.station_key ASC
        """,
        (int(interface_id), normalize_band(band), _floor_to_hour(hour_start).isoformat()),
    )
    result: list[dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        historical_mobile = int(item.get("historical_mobile_hours") or 0)
        historical_fixed = int(item.get("historical_fixed_hours") or 0)
        explicitly_mobile = bool(item.get("mobile_hint"))
        if explicitly_mobile or (
            historical_mobile > historical_fixed
            and historical_mobile >= BAND_CONDITION_MOBILE_HISTORY_MIN_HOURS
        ):
            continue
        latitude = _parse_coordinate(item.get("latitude"))
        longitude = _parse_coordinate(item.get("longitude"))
        try:
            distance = float(item.get("distance_km"))
        except (TypeError, ValueError):
            distance = None
        if not _valid_position(latitude, longitude) or distance is None or not math.isfinite(distance) or distance < 0:
            item["latitude"] = item["longitude"] = item["distance_km"] = None
        result.append(item)
    return result


def _baseline_candidate_rows(interface_id: int, band: str, hour_start: datetime) -> list[dict[str, Any]]:
    cutoff = _floor_to_hour(hour_start) - timedelta(days=BAND_CONDITION_BASELINE_DAYS)
    # Keep the baseline independent from earlier assessments. Excluding hours
    # already labelled as openings lowers the learned norm and creates a
    # self-reinforcing stream of optimistic scores.
    rows = fetch_all(
        """
        SELECT *
        FROM band_condition_hourly
        WHERE interface_id = ?
          AND band = ?
          AND hour_start_utc >= ?
          AND hour_start_utc < ?
        ORDER BY hour_start_utc ASC
        """,
        (
            int(interface_id),
            normalize_band(band),
            cutoff.isoformat(),
            _floor_to_hour(hour_start).isoformat(),
        ),
    )
    return [dict(row) for row in rows]


def _same_hour_baseline_rows(
    candidate_rows: list[dict[str, Any]],
    hour_start: datetime,
) -> list[dict[str, Any]]:
    return [
        row
        for row in candidate_rows
        if (_parse_iso_datetime(row.get("hour_start_utc")) or hour_start).hour == _floor_to_hour(hour_start).hour
    ]


def _same_hour_baseline_weight(same_hour_rows: int) -> float:
    count = max(0, int(same_hour_rows))
    start = int(BAND_CONDITION_BASELINE_SAME_HOUR_BLEND_START_ROWS)
    full = max(start + 1, int(BAND_CONDITION_BASELINE_SAME_HOUR_FULL_ROWS))
    if count < start:
        return 0.0
    if count >= full:
        return 1.0
    return (count - (start - 1)) / float(full - (start - 1))


def _blend_optional_number(
    broad_value: float | None,
    same_hour_value: float | None,
    same_hour_weight: float,
) -> float | None:
    if broad_value is None:
        return same_hour_value
    if same_hour_value is None:
        return broad_value
    weight = max(0.0, min(1.0, float(same_hour_weight)))
    return (float(broad_value) * (1.0 - weight)) + (float(same_hour_value) * weight)



def _direct_distance_baseline(interface_id: int, band: str, hour_start: datetime) -> dict[str, Any]:
    """Cache the completed-day model briefly; late data can still update it."""
    end = _floor_to_hour(hour_start).replace(hour=0)
    return _direct_distance_baseline_cached(
        int(interface_id), normalize_band(band), end.isoformat(),
        str(settings.database_path.resolve()), int(monotonic() // 60),
    )


@lru_cache(maxsize=32)
def _direct_distance_baseline_cached(
    interface_id: int, band: str, end_iso: str, database_path: str, cache_minute: int,
) -> dict[str, Any]:
    """Use complete UTC days and one distance per station; legacy positions are estimates.

    Stored legacy coordinates have no packet provenance. They can seed a baseline,
    but never qualify a current observation as a confirmed direct position.
    The path and minute are part of the cache key for isolation and bounded staleness.
    """
    del database_path, cache_minute
    end = datetime.fromisoformat(end_iso)
    start = end - timedelta(days=BAND_CONDITION_BASELINE_DAYS)
    oldest = start - timedelta(days=BAND_CONDITION_BASELINE_SMOOTH_DAYS - 1)
    rows = fetch_all(
        """
        SELECT s.hour_start_utc, s.station_key, s.direct_segment_mask, s.mobile_hint,
               s.latitude, s.longitude, s.distance_km,
               s.direct_latitude, s.direct_longitude, s.direct_distance_km,
               COALESCE(p.fixed_hours, 0) AS fixed_hours,
               COALESCE(p.mobile_hours, 0) AS mobile_hours
        FROM band_condition_station_hours s
        LEFT JOIN band_condition_station_profiles p
          ON p.interface_id=s.interface_id AND p.band=s.band AND p.station_key=s.station_key
        WHERE s.interface_id=? AND s.band=? AND s.hour_start_utc>=? AND s.hour_start_utc<?
          AND s.direct_segment_mask > 0
        """, (int(interface_id), normalize_band(band), oldest.isoformat(), end.isoformat()),
    )
    observations: dict[str, list[tuple[str, float | None]]] = {}
    direct_hours: dict[str, int] = {}
    for row in rows:
        item = dict(row)
        if item['mobile_hint'] or (item['mobile_hours'] > item['fixed_hours']
                                  and item['mobile_hours'] >= BAND_CONDITION_MOBILE_HISTORY_MIN_HOURS):
            continue
        key = str(item['station_key'] or '').strip().upper()
        if not key:
            continue
        observed_at = str(item['hour_start_utc'])
        if observed_at >= start.isoformat():
            direct_hours[key] = direct_hours.get(key, 0) + 1
        if item['direct_distance_km'] is not None:
            lat, lon, distance = item['direct_latitude'], item['direct_longitude'], item['direct_distance_km']
        else:
            lat, lon, distance = item['latitude'], item['longitude'], item['distance_km']
        lat, lon = _parse_coordinate(lat), _parse_coordinate(lon)
        try:
            distance = float(distance)
        except (TypeError, ValueError):
            distance = None
        if distance is not None and (not _valid_position(lat, lon) or not math.isfinite(distance) or distance < 0):
            distance = None
        observations.setdefault(key, []).append((observed_at, distance))
    daily_models: list[tuple[float, float]] = []
    values: list[float] = []
    for offset in range(BAND_CONDITION_BASELINE_SMOOTH_DAYS):
        day_end = end - timedelta(days=offset)
        day_start = day_end - timedelta(days=BAND_CONDITION_BASELINE_DAYS)
        lo, hi = day_start.isoformat(), day_end.isoformat()
        sample = []
        for station_rows in observations.values():
            station_window = [value for stamp, value in station_rows if lo <= stamp < hi]
            positioned = [value for value in station_window if value is not None]
            if len(station_window) >= BAND_CONDITION_PROFILE_REPEATABLE_MIN_HOURS and positioned:
                sample.append(float(median(positioned)))
        if offset == 0:
            values = sample
        if len(sample) >= BAND_CONDITION_BASELINE_DISTANCE_MIN_STATIONS:
            p90 = _percentile(sample, BAND_CONDITION_FAR_PERCENTILE)
            p97 = _percentile(sample, BAND_CONDITION_VERY_FAR_PERCENTILE)
            if p90 is not None and p97 is not None:
                daily_models.append((p90, p97))
    smoothed_p90 = float(median([m[0] for m in daily_models])) if daily_models else None
    smoothed_p97 = float(median([m[1] for m in daily_models])) if daily_models else None
    data = fetch_one("""SELECT COUNT(*) AS total,
        SUM(CASE WHEN fixed_station_count>0 THEN 1 ELSE 0 END) AS n FROM band_condition_hourly
        WHERE interface_id=? AND band=? AND hour_start_utc>=? AND hour_start_utc<?""", (int(interface_id), normalize_band(band), start.isoformat(), end.isoformat()))
    return {'distances': values, 'direct_hours': direct_hours,
            'data_hours': int(data['n'] or 0) if data else 0,
            'hour_count': int(data['total'] or 0) if data else 0,
            'smoothed_p90': smoothed_p90, 'smoothed_p97': smoothed_p97,
            'start': start.isoformat(), 'end': end.isoformat()}


def _history_summary(interface_id: int, band: str, hour_start: datetime) -> dict[str, Any]:
    row = fetch_one(
        """
        SELECT
            COUNT(*) AS history_hours,
            SUM(CASE WHEN fixed_station_count > 0 THEN 1 ELSE 0 END) AS data_hours,
            MIN(hour_start_utc) AS first_hour,
            MAX(hour_start_utc) AS last_hour
        FROM band_condition_hourly
        WHERE interface_id = ?
          AND band = ?
          AND hour_start_utc < ?
        """,
        (int(interface_id), normalize_band(band), _floor_to_hour(hour_start).isoformat()),
    )
    return (
        dict(row)
        if row is not None
        else {"history_hours": 0, "data_hours": 0, "first_hour": None, "last_hour": None}
    )


def _profile_summary(interface_id: int, band: str, hour_start: datetime) -> dict[str, int]:
    cutoff = _floor_to_hour(hour_start) - timedelta(days=BAND_CONDITION_STATION_HISTORY_DAYS)
    row = fetch_one(
        """
        SELECT
            COUNT(*) AS learned_station_count,
            SUM(CASE WHEN positioned_hours > 0 THEN 1 ELSE 0 END) AS learned_positioned_station_count,
            SUM(CASE WHEN observed_hours >= ? THEN 1 ELSE 0 END) AS repeatable_station_count
        FROM band_condition_station_profiles
        WHERE interface_id = ?
          AND band = ?
          AND last_heard_at >= ?
          AND NOT (mobile_hours > fixed_hours AND mobile_hours >= ?)
        """,
        (
            int(BAND_CONDITION_PROFILE_REPEATABLE_MIN_HOURS),
            int(interface_id),
            normalize_band(band),
            cutoff.isoformat(),
            int(BAND_CONDITION_MOBILE_HISTORY_MIN_HOURS),
        ),
    )
    item = dict(row) if row is not None else {}
    return {
        "learned_station_count": int(item.get("learned_station_count") or 0),
        "learned_positioned_station_count": int(item.get("learned_positioned_station_count") or 0),
        "repeatable_station_count": int(item.get("repeatable_station_count") or 0),
    }


def _model_progress(interface_id: int, band: str, hour_start: datetime, *, model_ready: bool) -> dict[str, Any]:
    hour = _floor_to_hour(hour_start)
    history = _history_summary(interface_id, band, hour)
    profiles = _profile_summary(interface_id, band, hour)
    history_hours = int(history.get("history_hours") or 0)
    data_hours = int(history.get("data_hours") or 0)
    first_hour = _parse_iso_datetime(history.get("first_hour"))
    history_span_hours = (
        max(0.0, (hour - first_hour).total_seconds() / 3600.0)
        if first_hour is not None
        else 0.0
    )
    first_assessment_percent = int(
        round(min(1.0, history_span_hours / float(BAND_CONDITION_MIN_MODEL_HOURS)) * 100.0)
    )
    hours_to_first_assessment = max(
        0,
        int(math.ceil(BAND_CONDITION_MIN_MODEL_HOURS - history_span_hours)),
    )
    mature_hours = int(BAND_CONDITION_MATURITY_FULL_DAYS * 24)
    maturity_percent = int(round(min(1.0, history_span_hours / float(mature_hours)) * 100.0))
    days_to_mature = max(0, int(math.ceil((mature_hours - history_span_hours) / 24.0)))
    if not model_ready:
        stage_label = "Collecting data"
        stage_summary = (
            "The assessment requires history, enough reference stations, and direct RF reception."
        )
    elif history_span_hours < BAND_CONDITION_MATURITY_EARLY_DAYS * 24:
        stage_label = "Initial assessment"
        stage_summary = "The assessment is available, but the first days can still noticeably change the learned norm."
    elif history_span_hours < mature_hours:
        stage_label = "Building confidence"
        stage_summary = "Each regular day improves the comparison with the usual fixed-station footprint."
    else:
        stage_label = "Mature baseline"
        stage_summary = (
            "At least 30 days have been collected; confidence still depends on regular traffic and known positions."
        )
    return {
        "history_hours": history_hours,
        "data_hours": data_hours,
        "history_days": round(history_span_hours / 24.0, 1),
        "learned_station_count": profiles["learned_station_count"],
        "learned_positioned_station_count": profiles["learned_positioned_station_count"],
        "repeatable_station_count": profiles["repeatable_station_count"],
        "first_assessment_percent": first_assessment_percent,
        "hours_to_first_assessment": hours_to_first_assessment,
        "maturity_percent": maturity_percent,
        "days_to_mature": days_to_mature,
        "model_stage_label": stage_label,
        "model_stage_summary": stage_summary,
    }


def _hour_rx_total(interface_id: int, hour_start: datetime) -> int:
    hour = _floor_to_hour(hour_start)
    row = fetch_one(
        """
        SELECT COALESCE(SUM(rx_total), 0) AS total
        FROM radio_activity_5m
        WHERE interface_id = ?
          AND bucket_start_utc >= ?
          AND bucket_start_utc < ?
        """,
        (int(interface_id), hour.isoformat(), (hour + timedelta(hours=1)).isoformat()),
    )
    return int((dict(row) if row is not None else {}).get("total") or 0)


def _score_condition(
    *,
    fixed_station_count: int,
    normal_station_count: float,
    current_p90_distance_km: float | None,
    normal_p90_distance_km: float | None,
    far_station_count: int,
    confirmed_far_station_count: int,
    very_far_station_count: int,
    confirmed_very_far_station_count: int,
    new_area_count: int,
    rx_total: int,
) -> tuple[int | None, str]:
    if rx_total <= 0 and fixed_station_count <= 0:
        return None, "no_rf_activity"

    normal_count = max(0.0, float(normal_station_count))
    reach_ratio = 1.0
    if current_p90_distance_km is not None and normal_p90_distance_km and normal_p90_distance_km > 0:
        reach_ratio = current_p90_distance_km / normal_p90_distance_km

    if (
        very_far_station_count >= BAND_CONDITION_LEVEL5_MIN_VERY_FAR
        and confirmed_very_far_station_count >= BAND_CONDITION_LEVEL5_MIN_CONFIRMED_VERY_FAR
        and new_area_count >= BAND_CONDITION_LEVEL5_MIN_NEW_AREAS
        and fixed_station_count >= max(
            BAND_CONDITION_LEVEL5_MIN_STATIONS,
            int(math.ceil(normal_count)),
        )
        and reach_ratio >= BAND_CONDITION_LEVEL5_REACH_RATIO
    ):
        return 5, "very_strong_multi_area_opening"

    if confirmed_very_far_station_count >= BAND_CONDITION_LEVEL4_MIN_CONFIRMED_VERY_FAR:
        return 4, "confirmed_very_far"
    if confirmed_far_station_count >= BAND_CONDITION_LEVEL4_MIN_CONFIRMED_FAR:
        return 4, "multiple_confirmed_far"
    if confirmed_far_station_count >= BAND_CONDITION_LEVEL3_MIN_CONFIRMED_FAR:
        return 3, "confirmed_far"

    if (
        normal_count >= BAND_CONDITION_DEGRADED_MIN_NORMAL_COUNT
        and fixed_station_count <= max(0.0, normal_count * BAND_CONDITION_SEVERELY_DEGRADED_RATIO)
    ):
        return 0, "station_count_severely_degraded"
    if normal_count > 1 and fixed_station_count < normal_count * BAND_CONDITION_DEGRADED_RATIO:
        return 1, "station_count_degraded"
    return 2, "within_learned_normal"


def _limit_condition_by_confidence(condition_index: int | None, confidence: float) -> int | None:
    if condition_index is None:
        return None
    score = int(condition_index)
    confidence_value = max(0.0, min(1.0, float(confidence)))
    if confidence_value < BAND_CONDITION_CONFIDENCE_W3_MIN:
        return min(score, 2)
    if confidence_value < BAND_CONDITION_CONFIDENCE_W4_MIN:
        return min(score, 3)
    if confidence_value < BAND_CONDITION_CONFIDENCE_W5_MIN:
        return min(score, 4)
    return score


def _confidence_score(
    *,
    history_hours: int,
    history_span_hours: float,
    baseline_rows: int,
    stable_station_count: int,
    positioned_ratio: float,
    current_segment_count: int,
    fixed_station_count: int,
) -> float:
    history_days = max(0.0, history_span_hours / 24.0)
    history_factor = min(
        1.0,
        math.log1p(history_days) / math.log1p(BAND_CONDITION_CONFIDENCE_HISTORY_DAYS),
    )
    coverage_factor = min(1.0, history_hours / BAND_CONDITION_CONFIDENCE_COVERAGE_HOURS)
    baseline_factor = min(1.0, baseline_rows / BAND_CONDITION_CONFIDENCE_BASELINE_ROWS)
    station_factor = min(1.0, stable_station_count / BAND_CONDITION_CONFIDENCE_STABLE_STATIONS)
    position_factor = max(0.0, min(1.0, positioned_ratio))
    current_factor = min(
        1.0,
        (
            min(1.0, current_segment_count / BAND_CONDITION_CONFIDENCE_CURRENT_SEGMENTS)
            * BAND_CONDITION_CONFIDENCE_CURRENT_SEGMENT_WEIGHT
        )
        + (
            min(1.0, fixed_station_count / BAND_CONDITION_CONFIDENCE_CURRENT_STATIONS)
            * BAND_CONDITION_CONFIDENCE_CURRENT_STATION_WEIGHT
        ),
    )
    score = (
        (history_factor * BAND_CONDITION_CONFIDENCE_WEIGHT_HISTORY)
        + (coverage_factor * BAND_CONDITION_CONFIDENCE_WEIGHT_COVERAGE)
        + (baseline_factor * BAND_CONDITION_CONFIDENCE_WEIGHT_BASELINE)
        + (station_factor * BAND_CONDITION_CONFIDENCE_WEIGHT_STATIONS)
        + (position_factor * BAND_CONDITION_CONFIDENCE_WEIGHT_POSITION)
        + (current_factor * BAND_CONDITION_CONFIDENCE_WEIGHT_CURRENT)
    )
    maturity_ceiling = _confidence_maturity_ceiling(history_span_hours)
    return max(0.0, min(BAND_CONDITION_CONFIDENCE_MAX, maturity_ceiling, score))


def _confidence_maturity_ceiling(history_span_hours: float) -> float:
    history_days = max(0.0, float(history_span_hours) / 24.0)
    if history_days <= BAND_CONDITION_MATURITY_INITIAL_DAYS:
        return (
            history_days / BAND_CONDITION_MATURITY_INITIAL_DAYS
        ) * BAND_CONDITION_MATURITY_INITIAL_CEILING
    if history_days <= BAND_CONDITION_MATURITY_EARLY_DAYS:
        progress = (
            (history_days - BAND_CONDITION_MATURITY_INITIAL_DAYS)
            / (BAND_CONDITION_MATURITY_EARLY_DAYS - BAND_CONDITION_MATURITY_INITIAL_DAYS)
        )
        return BAND_CONDITION_MATURITY_INITIAL_CEILING + (
            progress
            * (BAND_CONDITION_MATURITY_EARLY_CEILING - BAND_CONDITION_MATURITY_INITIAL_CEILING)
        )
    if history_days <= BAND_CONDITION_MATURITY_FULL_DAYS:
        progress = (
            (history_days - BAND_CONDITION_MATURITY_EARLY_DAYS)
            / (BAND_CONDITION_MATURITY_FULL_DAYS - BAND_CONDITION_MATURITY_EARLY_DAYS)
        )
        return BAND_CONDITION_MATURITY_EARLY_CEILING + (
            progress
            * (BAND_CONDITION_MATURITY_FULL_CEILING - BAND_CONDITION_MATURITY_EARLY_CEILING)
        )
    progress = min(
        1.0,
        (history_days - BAND_CONDITION_MATURITY_FULL_DAYS)
        / BAND_CONDITION_MATURITY_FINAL_RAMP_DAYS,
    )
    return BAND_CONDITION_MATURITY_FULL_CEILING + (
        progress
        * (BAND_CONDITION_MATURITY_FINAL_CEILING - BAND_CONDITION_MATURITY_FULL_CEILING)
    )


def _evaluate_hour(
    *,
    interface_id: int,
    interface_name: str,
    band: str,
    hour_start: datetime,
) -> dict[str, Any]:
    normalized_band = normalize_band(band)
    hour = _floor_to_hour(hour_start)
    station_rows = _station_rows_for_hour(interface_id, normalized_band, hour)
    distances = [
        float(row["distance_km"])
        for row in station_rows
        if row.get("distance_km") is not None and float(row["distance_km"]) >= 0
    ]
    fixed_station_count = len(station_rows)
    positioned_station_count = len(distances)
    direct_station_count = sum(1 for row in station_rows if int(row.get("direct_segment_mask") or 0) > 0)
    current_median_distance = float(median(distances)) if distances else None
    current_p90_distance = _percentile(distances, BAND_CONDITION_DISTANCE_PERCENTILE)
    # Repeated packets describe the reach of the APRS digi network, not a path
    # heard directly by this receiver. They remain visible in service totals,
    # but cannot by themselves raise the propagation assessment.
    direct_distances = [
        float(row["direct_distance_km"])
        for row in station_rows
        if row.get("direct_distance_km") is not None
        and math.isfinite(float(row["direct_distance_km"]))
        and float(row["direct_distance_km"]) >= 0
        and _valid_position(_parse_coordinate(row.get("direct_latitude")), _parse_coordinate(row.get("direct_longitude")))
        and int(row.get("direct_position_segment_mask") or 0) > 0
    ]
    scoring_p90_distance = _percentile(direct_distances, BAND_CONDITION_DISTANCE_PERCENTILE)
    confirmed_distances = [
        float(row["direct_distance_km"])
        for row in station_rows
        if row.get("direct_distance_km") is not None
        and _valid_position(_parse_coordinate(row.get("direct_latitude")), _parse_coordinate(row.get("direct_longitude")))
        and _bit_count(row.get("direct_position_segment_mask")) >= BAND_CONDITION_CONFIRM_POSITION_SEGMENTS
        and _bit_count(row.get("direct_segment_mask")) >= BAND_CONDITION_CONFIRM_SEGMENTS
    ]
    max_confirmed_distance = max(confirmed_distances) if confirmed_distances else None
    baseline_candidates = _baseline_candidate_rows(interface_id, normalized_band, hour)
    same_hour_baseline = _same_hour_baseline_rows(baseline_candidates, hour)
    same_hour_weight = _same_hour_baseline_weight(len(same_hour_baseline))
    broad_baseline_counts = [float(row.get("fixed_station_count") or 0) for row in baseline_candidates]
    same_hour_baseline_counts = [float(row.get("fixed_station_count") or 0) for row in same_hour_baseline]
    broad_normal_station_count = float(median(broad_baseline_counts)) if broad_baseline_counts else 0.0
    same_hour_normal_station_count = (
        float(median(same_hour_baseline_counts))
        if same_hour_baseline_counts
        else broad_normal_station_count
    )
    normal_station_count = float(
        _blend_optional_number(
            broad_normal_station_count,
            same_hour_normal_station_count,
            same_hour_weight,
        )
        or 0.0
    )

    # Anchor to the previous complete UTC day: the same historical window is
    # used all day, preventing a time-of-day sample switch from moving thresholds.
    baseline = _direct_distance_baseline(interface_id, normalized_band, hour)
    baseline_distances = baseline['distances']
    baseline_center, baseline_mad, baseline_spread = _robust_distance_spread(baseline_distances)
    normal_p90_distance = baseline['smoothed_p90']
    baseline_p97 = baseline['smoothed_p97']
    if len(baseline_distances) >= BAND_CONDITION_BASELINE_DISTANCE_MIN_STATIONS and normal_p90_distance is not None and baseline_p97 is not None:
        moderate_far_threshold = normal_p90_distance * BAND_CONDITION_DISTANCE_MARGIN
        very_far_threshold = max(baseline_p97 * BAND_CONDITION_DISTANCE_MARGIN,
                                 moderate_far_threshold * BAND_CONDITION_VERY_FAR_MIN_RATIO)
    else:
        moderate_far_threshold = very_far_threshold = None
    baseline_distance_model = {'raw_count': len(baseline_distances), 'cleaned_count': len(baseline_distances),
                               'median_km': baseline_center, 'mad_km': baseline_mad,
                               'spread_km': baseline_spread}
    # Only coordinates from a directly received position in this hour can
    # establish new reach. Legacy rows remain useful for the baseline alone.
    far_rows = [row for row in station_rows
        if moderate_far_threshold is not None and row.get('direct_distance_km') is not None
        and _valid_position(_parse_coordinate(row.get('direct_latitude')), _parse_coordinate(row.get('direct_longitude')))
        and int(row.get('direct_position_segment_mask') or 0) > 0
        and math.isfinite(float(row['direct_distance_km']))
        and float(row['direct_distance_km']) >= moderate_far_threshold]
    very_far_rows = [row for row in far_rows
        if very_far_threshold is not None and float(row['direct_distance_km']) >= very_far_threshold]
    confirmed_far_rows = [row for row in far_rows
        if _bit_count(row.get('direct_segment_mask')) >= BAND_CONDITION_CONFIRM_SEGMENTS
        and _bit_count(row.get('direct_position_segment_mask')) >= BAND_CONDITION_CONFIRM_POSITION_SEGMENTS]
    confirmed_very_far_rows = [row for row in very_far_rows
        if _bit_count(row.get('direct_segment_mask')) >= BAND_CONDITION_CONFIRM_SEGMENTS
        and _bit_count(row.get('direct_position_segment_mask')) >= BAND_CONDITION_CONFIRM_POSITION_SEGMENTS]
    # A regularly heard station is part of the norm, not evidence of an opening.
    rarity_limit = max(1, int(baseline['data_hours'] * BAND_CONDITION_RARE_DIRECT_FRACTION))
    def is_rare(row: dict[str, Any]) -> bool:
        return baseline['direct_hours'].get(str(row['station_key']).strip().upper(), 0) <= rarity_limit
    rare_far_rows = [row for row in confirmed_far_rows if is_rare(row)]
    rare_very_far_rows = [row for row in confirmed_very_far_rows if is_rare(row)]
    new_cells = {_geographic_cell(_parse_coordinate(row.get('direct_latitude')),
                                  _parse_coordinate(row.get('direct_longitude')))
                 for row in rare_far_rows}
    new_cells.discard('')
    confirmed_far_count = len(confirmed_far_rows)
    confirmed_very_far_count = len(confirmed_very_far_rows)
    # Plot the same hour and thresholds as the displayed assessment. A
    # historical or relayed position must never look like verified direct DX.
    rare_keys = {str(row["station_key"]) for row in rare_far_rows}
    station_distribution = []
    for row in station_rows:
        direct_position = (
            row.get("direct_distance_km") is not None
            and _valid_position(_parse_coordinate(row.get("direct_latitude")), _parse_coordinate(row.get("direct_longitude")))
            and int(row.get("direct_position_segment_mask") or 0) > 0
            and math.isfinite(float(row["direct_distance_km"]))
            and float(row["direct_distance_km"]) >= 0
        )
        distance = row.get("direct_distance_km") if direct_position else row.get("distance_km")
        if distance is None:
            continue
        distance = float(distance)
        if not math.isfinite(distance) or distance < 0:
            continue
        station_distribution.append({
            "station_key": str(row["station_key"]),
            "distance_km": _rounded(distance),
            "direct_position": direct_position,
            "rare_confirmed": direct_position and str(row["station_key"]) in rare_keys,
        })
    station_distribution.sort(key=lambda item: (item["distance_km"], item["station_key"]))
    history = _history_summary(interface_id, normalized_band, hour)
    history_hours = int(history.get("history_hours") or 0)
    data_hours = int(history.get("data_hours") or 0)
    first_hour = _parse_iso_datetime(history.get("first_hour"))
    history_span_hours = (
        max(0.0, (hour - first_hour).total_seconds() / 3600.0)
        if first_hour is not None
        else 0.0
    )
    current_segment_mask = 0
    for row in station_rows:
        current_segment_mask |= int(row.get("segment_mask") or 0)
    current_segment_count = _bit_count(current_segment_mask)
    rx_total = _hour_rx_total(interface_id, hour)
    stable_threshold = max(
        BAND_CONDITION_STABLE_MIN_HOURS,
        min(
            BAND_CONDITION_STABLE_MAX_HOURS,
            history_hours // max(1, BAND_CONDITION_STABLE_HISTORY_DIVISOR),
        ),
    )
    stable_station_count = sum(
        1
        for row in station_rows
        if int(row.get("historical_hours") or 0) >= stable_threshold
    )
    positioned_ratio = positioned_station_count / float(max(1, fixed_station_count))
    confidence = _confidence_score(
        history_hours=data_hours,
        history_span_hours=history_span_hours,
        baseline_rows=len(baseline_candidates),
        stable_station_count=stable_station_count,
        positioned_ratio=positioned_ratio,
        current_segment_count=current_segment_count,
        fixed_station_count=fixed_station_count,
    )
    # Direct RF reception without a fresh position can support W0–W2 only.
    # Do not present a fully mature model score as evidence of current reach.
    position_evidence_limited = not direct_distances
    if position_evidence_limited:
        confidence = min(confidence, 0.5)
    # The time-of-day subset becomes useful after enough matching hours, but
    # readiness must use the full candidate pool. Otherwise readiness can
    # disappear when the same-hour subset starts being selected.
    model_ready = (
        history_hours >= BAND_CONDITION_MIN_MODEL_HOURS
        and history_span_hours >= BAND_CONDITION_MIN_MODEL_HOURS
        and len(baseline_candidates) >= BAND_CONDITION_MIN_BASELINE_ROWS
        and baseline['data_hours'] >= BAND_CONDITION_MIN_BASELINE_ROWS
        and moderate_far_threshold is not None
    )
    condition_index = None
    score_reason = "model_not_ready"
    if model_ready and direct_station_count == 0 and rx_total > 0:
        score_reason = "awaiting_direct_reception"
    elif model_ready:
        condition_index, score_reason = _score_condition(
            fixed_station_count=fixed_station_count,
            normal_station_count=normal_station_count,
            current_p90_distance_km=scoring_p90_distance,
            normal_p90_distance_km=normal_p90_distance,
            far_station_count=len(rare_far_rows),
            confirmed_far_station_count=len(rare_far_rows),
            very_far_station_count=len(rare_very_far_rows),
            confirmed_very_far_station_count=len(rare_very_far_rows),
            new_area_count=len(new_cells),
            rx_total=rx_total,
        )
        if (
            condition_index is not None
            and condition_index >= 4
            and current_segment_count < BAND_CONDITION_STRONG_MIN_SEGMENTS
        ):
            condition_index = 3
            score_reason = f"{score_reason}_segment_limited"
        limited_condition_index = _limit_condition_by_confidence(condition_index, confidence)
        if limited_condition_index != condition_index:
            score_reason = f"{score_reason}_confidence_limited"
        condition_index = limited_condition_index
        if condition_index is not None and position_evidence_limited:
            score_reason = f"{score_reason}_position_limited"
    label = CONDITION_LABELS.get(condition_index, "Collecting data")
    summary = CONDITION_SUMMARIES.get(
        condition_index,
        "The assessment requires history, enough reference stations, and direct RF reception.",
    )
    if condition_index is None and score_reason == "awaiting_direct_reception":
        label = "Awaiting direct RF reception"
        summary = "No directly received stations in this hour; an assessment is unavailable."
    elif condition_index is not None and position_evidence_limited:
        label = "Limited assessment"
        summary = "No direct position in this hour; opening detection is limited."
    if condition_index is None and model_ready and rx_total <= 0:
        label = "No current RF data"
        summary = "The model is ready, but there is not enough current RF activity for an assessment."
    return {
        "hour_start_utc": hour.isoformat(),
        "interface_id": int(interface_id),
        "interface_name": str(interface_name or f"Interface #{interface_id}"),
        "band": normalized_band,
        "band_label": format_band_label(normalized_band),
        "condition_index": condition_index,
        "label": label,
        "diagnosis_summary": summary,
        "diagnosis_tone": CONDITION_TONES.get(condition_index, "learning"),
        "score_reason": score_reason,
        "position_evidence_limited": position_evidence_limited,
        "confidence_score": round(confidence, 4),
        "confidence_percent": int(round(confidence * 100.0)),
        "history_hours": history_hours,
        "data_hours": data_hours,
        "history_days": round(history_span_hours / 24.0, 1),
        "model_ready": model_ready,
        "fixed_station_count": fixed_station_count,
        "positioned_station_count": positioned_station_count,
        "direct_station_count": direct_station_count,
        "median_distance_km": _rounded(current_median_distance),
        "p90_distance_km": _rounded(current_p90_distance),
        "max_confirmed_distance_km": _rounded(max_confirmed_distance),
        "normal_station_count": round(normal_station_count, 1),
        "normal_p90_distance_km": _rounded(normal_p90_distance),
        "baseline_hour_count": baseline['hour_count'],
        "baseline_distance_station_count": int(baseline_distance_model["raw_count"]),
        "baseline_distance_clean_station_count": int(baseline_distance_model["cleaned_count"]),
        "baseline_distance_median_km": _rounded(baseline_distance_model["median_km"]),
        "baseline_distance_mad_km": _rounded(baseline_distance_model["mad_km"]),
        "baseline_distance_spread_km": _rounded(baseline_distance_model["spread_km"]),
        "far_threshold_km": _rounded(moderate_far_threshold),
        "very_far_threshold_km": _rounded(very_far_threshold),
        "far_station_count": len(far_rows),
        "confirmed_far_station_count": confirmed_far_count,
        "rare_confirmed_far_station_count": len(rare_far_rows),
        "very_far_station_count": len(very_far_rows),
        "confirmed_very_far_station_count": confirmed_very_far_count,
        "rare_confirmed_very_far_station_count": len(rare_very_far_rows),
        "station_distribution": station_distribution,
        "rare_confirmed_stations": [
            {"station_key": str(row["station_key"]), "distance_km": _rounded(row["direct_distance_km"])}
            for row in sorted(rare_far_rows, key=lambda row: float(row["direct_distance_km"]), reverse=True)[:20]
        ],
        "distance_baseline_start_utc": baseline['start'],
        "distance_baseline_end_utc": baseline['end'],
        "new_area_count": len(new_cells),
        "current_segment_count": current_segment_count,
        "rx_total": rx_total,
    }


def _save_hourly_evaluation(evaluation: dict[str, Any]) -> bool:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT OR IGNORE INTO band_condition_hourly (
                hour_start_utc, interface_id, interface_name, band,
                condition_index, model_version, confidence_score,
                fixed_station_count, positioned_station_count, direct_station_count,
                median_distance_km, p90_distance_km, max_confirmed_distance_km,
                normal_station_count, normal_p90_distance_km,
                far_station_count, very_far_station_count, new_area_count,
                history_hours, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                evaluation["hour_start_utc"],
                evaluation["interface_id"],
                evaluation["interface_name"],
                evaluation["band"],
                evaluation["condition_index"],
                BAND_CONDITION_MODEL_VERSION,
                evaluation["confidence_score"],
                evaluation["fixed_station_count"],
                evaluation["positioned_station_count"],
                evaluation["direct_station_count"],
                evaluation["median_distance_km"],
                evaluation["p90_distance_km"],
                evaluation["max_confirmed_distance_km"],
                evaluation["normal_station_count"],
                evaluation["normal_p90_distance_km"],
                evaluation["far_station_count"],
                evaluation["very_far_station_count"],
                evaluation["new_area_count"],
                evaluation["history_hours"],
                utc_now(),
            ),
        )
        inserted = cursor.rowcount > 0
        if not inserted:
            return False
        station_rows = connection.execute(
            """
            SELECT station_key, segment_mask, direct_segment_mask, fixed_hint, mobile_hint,
                   latitude, longitude, distance_km
            FROM band_condition_station_hours
            WHERE hour_start_utc = ?
              AND interface_id = ?
              AND band = ?
            """,
            (
                evaluation["hour_start_utc"],
                evaluation["interface_id"],
                evaluation["band"],
            ),
        ).fetchall()
        timestamp = utc_now()
        for row in station_rows:
            connection.execute(
                """
                INSERT INTO band_condition_station_profiles (
                    interface_id, band, station_key, first_heard_at, last_heard_at,
                    observed_hours, direct_hours, positioned_hours, fixed_hours, mobile_hours,
                    latitude, longitude, distance_km, updated_at
                )
                VALUES (?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(interface_id, band, station_key) DO UPDATE SET
                    last_heard_at = excluded.last_heard_at,
                    observed_hours = observed_hours + 1,
                    direct_hours = direct_hours + excluded.direct_hours,
                    positioned_hours = positioned_hours + excluded.positioned_hours,
                    fixed_hours = fixed_hours + excluded.fixed_hours,
                    mobile_hours = mobile_hours + excluded.mobile_hours,
                    latitude = COALESCE(excluded.latitude, latitude),
                    longitude = COALESCE(excluded.longitude, longitude),
                    distance_km = COALESCE(excluded.distance_km, distance_km),
                    updated_at = excluded.updated_at
                """,
                (
                    evaluation["interface_id"],
                    evaluation["band"],
                    str(row["station_key"]),
                    evaluation["hour_start_utc"],
                    evaluation["hour_start_utc"],
                    1 if int(row["direct_segment_mask"] or 0) > 0 else 0,
                    1 if row["latitude"] is not None and row["longitude"] is not None else 0,
                    int(bool(row["fixed_hint"])),
                    int(bool(row["mobile_hint"])),
                    row["latitude"],
                    row["longitude"],
                    row["distance_km"],
                    timestamp,
                ),
            )
    return True


def _update_hourly_evaluation(evaluation: dict[str, Any]) -> bool:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE band_condition_hourly
            SET interface_name = ?,
                condition_index = ?,
                model_version = 2,
                confidence_score = ?,
                fixed_station_count = ?,
                positioned_station_count = ?,
                direct_station_count = ?,
                median_distance_km = ?,
                p90_distance_km = ?,
                max_confirmed_distance_km = ?,
                normal_station_count = ?,
                normal_p90_distance_km = ?,
                far_station_count = ?,
                very_far_station_count = ?,
                new_area_count = ?,
                history_hours = ?
            WHERE hour_start_utc = ?
              AND interface_id = ?
              AND band = ?
              AND condition_index IS NULL
            """,
            (
                evaluation["interface_name"],
                evaluation["condition_index"],
                evaluation["confidence_score"],
                evaluation["fixed_station_count"],
                evaluation["positioned_station_count"],
                evaluation["direct_station_count"],
                evaluation["median_distance_km"],
                evaluation["p90_distance_km"],
                evaluation["max_confirmed_distance_km"],
                evaluation["normal_station_count"],
                evaluation["normal_p90_distance_km"],
                evaluation["far_station_count"],
                evaluation["very_far_station_count"],
                evaluation["new_area_count"],
                evaluation["history_hours"],
                evaluation["hour_start_utc"],
                evaluation["interface_id"],
                evaluation["band"],
            ),
        )
        return cursor.rowcount > 0


def _repair_recent_unscored_hours(*, now_utc: datetime, limit: int = 72) -> int:
    cutoff = _normalize_utc_datetime(now_utc) - timedelta(days=BAND_CONDITION_STATION_HISTORY_DAYS)
    repaired = 0
    for interface in _monitored_interfaces():
        rows = fetch_all(
            """
            SELECT hour_start_utc
            FROM band_condition_hourly
            WHERE interface_id = ?
              AND band = ?
              AND hour_start_utc >= ?
              AND condition_index IS NULL
              AND model_version = 2
              AND history_hours >= ?
              AND fixed_station_count > 0
              AND EXISTS (SELECT 1 FROM band_condition_station_hours s
                  WHERE s.hour_start_utc = band_condition_hourly.hour_start_utc
                    AND s.interface_id = band_condition_hourly.interface_id
                    AND s.band = band_condition_hourly.band
                    AND s.direct_segment_mask > 0)
            ORDER BY hour_start_utc ASC
            LIMIT ?
            """,
            (
                int(interface["id"]),
                normalize_band(interface.get("band")),
                cutoff.isoformat(),
                BAND_CONDITION_MIN_MODEL_HOURS,
                max(1, int(limit)),
            ),
        )
        for row in rows:
            hour_start = _parse_iso_datetime(row["hour_start_utc"])
            if hour_start is None:
                continue
            evaluation = _evaluate_hour(
                interface_id=int(interface["id"]),
                interface_name=str(interface.get("name") or ""),
                band=normalize_band(interface.get("band")),
                hour_start=hour_start,
            )
            if evaluation["condition_index"] is None:
                continue
            if _update_hourly_evaluation(evaluation):
                repaired += 1
    return repaired


def finalize_band_condition_hours(*, now_utc: datetime | None = None) -> dict[str, int]:
    now = _normalize_utc_datetime(now_utc or datetime.now(timezone.utc))
    latest_closed_hour = _floor_to_hour(now) - timedelta(hours=1)
    processed = 0
    for interface in _monitored_interfaces():
        interface_id = int(interface["id"])
        band = normalize_band(interface.get("band"))
        latest_row = fetch_one(
            """
            SELECT MAX(hour_start_utc) AS latest_hour
            FROM band_condition_hourly
            WHERE interface_id = ? AND band = ?
            """,
            (interface_id, band),
        )
        latest_saved = _parse_iso_datetime((dict(latest_row) if latest_row is not None else {}).get("latest_hour"))
        if latest_saved is not None:
            next_hour = latest_saved + timedelta(hours=1)
        else:
            oldest_station_row = fetch_one(
                """
                SELECT MIN(hour_start_utc) AS oldest_hour
                FROM band_condition_station_hours
                WHERE interface_id = ? AND band = ?
                """,
                (interface_id, band),
            )
            oldest_station_hour = _parse_iso_datetime(
                (dict(oldest_station_row) if oldest_station_row is not None else {}).get("oldest_hour")
            )
            next_hour = oldest_station_hour or latest_closed_hour
        hours_guard = 0
        while next_hour <= latest_closed_hour and hours_guard < 72:
            evaluation = _evaluate_hour(
                interface_id=interface_id,
                interface_name=str(interface.get("name") or ""),
                band=band,
                hour_start=next_hour,
            )
            if _save_hourly_evaluation(evaluation):
                processed += 1
            next_hour += timedelta(hours=1)
            hours_guard += 1
    history_cutoff = (now - timedelta(days=BAND_CONDITION_HISTORY_DAYS)).isoformat()
    station_cutoff = (now - timedelta(days=BAND_CONDITION_STATION_HISTORY_DAYS)).isoformat()
    with get_connection() as connection:
        history_deleted = connection.execute(
            "DELETE FROM band_condition_hourly WHERE hour_start_utc < ?",
            (history_cutoff,),
        ).rowcount
        station_deleted = connection.execute(
            "DELETE FROM band_condition_station_hours WHERE hour_start_utc < ?",
            (station_cutoff,),
        ).rowcount
        profiles_deleted = connection.execute(
            "DELETE FROM band_condition_station_profiles WHERE last_heard_at < ?",
            (history_cutoff,),
        ).rowcount
    repaired = _repair_recent_unscored_hours(now_utc=now)
    return {
        "processed_hours": processed,
        "repaired_hours": repaired,
        "history_deleted": max(0, int(history_deleted or 0)),
        "station_hours_deleted": max(0, int(station_deleted or 0)),
        "profiles_deleted": max(0, int(profiles_deleted or 0)),
    }


def _latest_saved_snapshot(
    interface: dict[str, Any],
    *,
    evaluate_missing: bool = True,
) -> dict[str, Any] | None:
    row = fetch_one(
        """
        SELECT *
        FROM band_condition_hourly
        WHERE interface_id = ? AND band = ?
        ORDER BY hour_start_utc DESC
        LIMIT 1
        """,
        (int(interface["id"]), normalize_band(interface.get("band"))),
    )
    if row is None:
        return None
    item = dict(row)
    condition_index = item.get("condition_index")
    condition_index = int(condition_index) if condition_index is not None else None
    if (condition_index is None or int(item.get("model_version") or 1) < BAND_CONDITION_MODEL_VERSION) and evaluate_missing:
        # Older rows can contain NULL because an earlier readiness check used the
        # smaller time-of-day subset. Re-evaluate instead of treating every NULL
        # as proof that no RF traffic was present.
        return _evaluate_hour(
            interface_id=int(interface["id"]),
            interface_name=str(interface.get("name") or ""),
            band=normalize_band(interface.get("band")),
            hour_start=_parse_iso_datetime(item.get("hour_start_utc")) or datetime.now(timezone.utc),
        )
    model_ready = condition_index is not None
    label = CONDITION_LABELS.get(condition_index, "Collecting data")
    summary = CONDITION_SUMMARIES.get(
        condition_index,
        "The assessment requires history, enough reference stations, and direct RF reception.",
    )
    item.update(
        {
            "condition_index": condition_index,
            "band_label": format_band_label(item.get("band")),
            "label": label,
            "diagnosis_summary": summary,
            "diagnosis_tone": CONDITION_TONES.get(condition_index, "learning"),
            "score_reason": "saved_hour",
            "confidence_percent": int(round(float(item.get("confidence_score") or 0.0) * 100.0)),
            "history_days": round(float(item.get("history_hours") or 0) / 24.0, 1),
            "model_ready": model_ready,
        }
    )
    return item


def get_dashboard_band_condition_snapshot() -> dict[str, Any]:
    """Return the same current assessment shown on the Band Condition page."""
    return get_band_condition_snapshot()


def _interface_snapshot(interface: dict[str, Any], *, now_utc: datetime) -> dict[str, Any]:
    current_hour = _floor_to_hour(now_utc)
    interface_id = int(interface["id"])
    interface_name = str(interface.get("name") or "")
    band = normalize_band(interface.get("band"))
    current = _evaluate_hour(
        interface_id=interface_id,
        interface_name=interface_name,
        band=band,
        hour_start=current_hour,
    )
    selected = current
    service_sample = current
    if current["current_segment_count"] < BAND_CONDITION_CURRENT_MIN_SEGMENTS and current.get("score_reason") != "awaiting_direct_reception":
        saved = _latest_saved_snapshot(interface)
        saved_hour = _parse_iso_datetime((saved or {}).get("hour_start_utc"))
        previous_hour = current_hour - timedelta(hours=1)
        if saved is not None and saved_hour is not None and saved_hour >= previous_hour:
            selected = saved
            service_sample = _evaluate_hour(
                interface_id=interface_id,
                interface_name=interface_name,
                band=band,
                hour_start=saved_hour,
            )
        else:
            # The aggregator can run just before the hour changes, leaving the
            # newly closed hour unsaved until its next cycle. Evaluate that
            # already aggregated hour in memory so the dashboard does not
            # briefly fall back to "No current RF data" after every full hour.
            previous = _evaluate_hour(
                interface_id=interface_id,
                interface_name=interface_name,
                band=band,
                hour_start=previous_hour,
            )
            if previous.get("condition_index") is not None:
                selected = previous
                service_sample = previous
    # Saved hourly rows do not store the evidence warning; restore it from
    # the corresponding read-only evaluation when a saved result is displayed.
    if selected is not service_sample and service_sample.get("position_evidence_limited"):
        selected["position_evidence_limited"] = True
        if selected.get("condition_index") is not None:
            selected["label"] = "Limited assessment"
            selected["diagnosis_summary"] = "No direct position in this hour; opening detection is limited."
            selected["confidence_score"] = min(float(selected.get("confidence_score") or 0.0), 0.5)
    progress = _model_progress(
        interface_id,
        band,
        current_hour,
        model_ready=bool(selected.get("model_ready")),
    )
    selected.update(progress)
    displayed_confidence = min(
        float(selected.get("confidence_score") or 0.0),
        _confidence_maturity_ceiling(float(progress.get("history_days") or 0.0) * 24.0),
    )
    selected["confidence_score"] = round(displayed_confidence, 4)
    selected["confidence_percent"] = int(round(displayed_confidence * 100.0))
    service_data_keys = (
        "hour_start_utc",
        "baseline_hour_count",
        "baseline_distance_station_count",
        "baseline_distance_clean_station_count",
        "baseline_distance_median_km",
        "baseline_distance_mad_km",
        "baseline_distance_spread_km",
        "normal_station_count",
        "normal_p90_distance_km",
        "far_threshold_km",
        "very_far_threshold_km",
        "fixed_station_count",
        "positioned_station_count",
        "median_distance_km",
        "p90_distance_km",
        "max_confirmed_distance_km",
        "far_station_count",
        "confirmed_far_station_count",
        "rare_confirmed_far_station_count",
        "very_far_station_count",
        "confirmed_very_far_station_count",
        "rare_confirmed_very_far_station_count",
        "station_distribution",
        "rare_confirmed_stations",
        "distance_baseline_start_utc",
        "distance_baseline_end_utc",
        "score_reason",
        "new_area_count",
        "current_segment_count",
        "rx_total",
    )
    selected["service_data"] = {key: service_sample.get(key) for key in service_data_keys}
    return selected


def get_band_condition_snapshot(*, now_utc: datetime | None = None) -> dict[str, Any]:
    with connection_scope():
        now = _normalize_utc_datetime(now_utc or datetime.now(timezone.utc))
        interfaces = _monitored_interfaces()
        items = [_interface_snapshot(interface, now_utc=now) for interface in interfaces]
        return {
            "generated_at": utc_now(),
            "interfaces": items,
            # Retain the historical key for dashboard callers while the value is now interface-specific.
            "bands": items,
        }


def _frame_distance_cloud(
    interface_id: int, band: str, hour_start: datetime, *, end_utc: datetime | None = None,
) -> dict[str, Any]:
    """One observation per retained RF RX frame, with explicit position provenance.

    Historical coordinates are estimates, not direct-propagation evidence. Only
    positions known before the frame are used, and third-party/object positions
    are never attributed to the transmitting station.
    """
    start = _floor_to_hour(hour_start) if end_utc is None else _normalize_utc_datetime(hour_start)
    end = start + timedelta(hours=1) if end_utc is None else _normalize_utc_datetime(end_utc)
    frames = fetch_all(
        f"""SELECT id, created_at, line FROM traffic_frames
            WHERE interface_id = ? AND created_at >= ? AND created_at < ?
              AND UPPER(COALESCE(direction, '')) = 'RX'
              AND UPPER(COALESCE(format, '')) = 'TNC2'
              AND {STATISTICS_TRAFFIC_SQL_PREDICATE}
            ORDER BY created_at ASC, id ASC""",
        (int(interface_id), start.isoformat(), end.isoformat()),
    )
    parsed_frames = []
    station_keys = set()
    for row in frames:
        timestamp = _parse_iso_datetime(row['created_at'])
        try:
            parsed = parse_tnc2_frame(str(row['line'] or ''))
        except (ValueError, TypeError, IndexError, OverflowError):
            parsed = None
        key = str((parsed or {}).get('source_key') or '').strip().upper()
        if key:
            station_keys.add(key)
        parsed_frames.append((row, timestamp, parsed, key))

    # Seed from the hour before the first retained frame, never from the future.
    first_time = next((timestamp for _, timestamp, _, _ in parsed_frames if timestamp is not None), start)
    seed_hour = _floor_to_hour(first_time)
    known_positions: dict[str, tuple[float, float, str]] = {}
    keys = sorted(station_keys)
    for offset in range(0, len(keys), 800):
        chunk = keys[offset:offset + 800]
        placeholders = ', '.join('?' for _ in chunk)
        positions = fetch_all(
            f"""SELECT station_key, latitude, longitude, hour_start_utc
                FROM band_condition_station_hours
                WHERE interface_id = ? AND band = ? AND hour_start_utc >= ?
                  AND hour_start_utc < ? AND station_key IN ({placeholders})
                  AND latitude IS NOT NULL AND longitude IS NOT NULL
                ORDER BY station_key, hour_start_utc DESC""",
            (int(interface_id), normalize_band(band), (seed_hour - timedelta(hours=24)).isoformat(),
             seed_hour.isoformat(), *chunk),
        )
        for position in positions:
            key = str(position['station_key'] or '').strip().upper()
            lat = _parse_coordinate(position['latitude'])
            lon = _parse_coordinate(position['longitude'])
            if key not in known_positions and _valid_position(lat, lon):
                known_positions[key] = (lat, lon, str(position['hour_start_utc']))

    settings_row = get_station_settings(include_tx_runtime=False)
    receiver_lat = _parse_coordinate(settings_row.get('latitude'))
    receiver_lon = _parse_coordinate(settings_row.get('longitude'))
    points = []
    skipped_timestamps = 0
    missing_distance = 0
    for row, timestamp, parsed, key in parsed_frames:
        if timestamp is None or not start <= timestamp < end:
            skipped_timestamps += 1
            continue
        aprs_data = dict((parsed or {}).get('aprs_data') or {})
        group = str(aprs_data.get('packet_group') or '').strip().lower()
        is_station_position = bool(parsed) and not parsed.get('is_third_party') and group not in {'object', 'item'}
        lat = _parse_coordinate(aprs_data.get('latitude')) if is_station_position else None
        lon = _parse_coordinate(aprs_data.get('longitude')) if is_station_position else None
        position_source = 'unknown'
        position_at = None
        if key and _valid_position(lat, lon):
            position_source = 'frame'
            position_at = timestamp.isoformat()
            known_positions[key] = (lat, lon, position_at)
        elif key and key in known_positions and (
            (known_at := _parse_iso_datetime(known_positions[key][2])) is not None
            and timedelta(0) <= timestamp - known_at <= timedelta(hours=24)
        ):
            lat, lon, position_at = known_positions[key]
            position_source = 'history'
        else:
            lat = lon = None
        distance = _distance_km(receiver_lat, receiver_lon, lat, lon)
        if distance is None:
            missing_distance += 1
            position_source = 'unknown'
        path = 'unknown' if parsed is None else ('direct' if _path_is_direct(parsed.get('path')) else 'relayed')
        points.append({
            'id': int(row['id']), 'time_utc': timestamp.isoformat(),
            'minute': round((timestamp - start).total_seconds() / 60.0, 4),
            'station_key': key, 'distance_km': distance, 'path': path,
            'position_source': position_source, 'position_at': position_at,
        })
    return {
        'hour_start_utc': start.isoformat(), 'range_end_utc': end.isoformat(), 'frames': points,
        'frame_count': len(frames), 'missing_distance_count': missing_distance,
        'skipped_timestamp_count': skipped_timestamps,
    }


def get_band_condition_page_data(*, now_utc: datetime | None = None) -> dict[str, Any]:
    with connection_scope():
        now = _normalize_utc_datetime(now_utc or datetime.now(timezone.utc))
        snapshot = get_band_condition_snapshot(now_utc=now)
        retention_minutes = get_traffic_retention_minutes()
        current_second = now.replace(microsecond=0)
        retention_start = current_second - timedelta(minutes=retention_minutes)
        for item in snapshot["interfaces"]:
            item["frame_cloud"] = _frame_distance_cloud(
                int(item["interface_id"]), item["band"], retention_start,
                end_utc=current_second + timedelta(seconds=1),
            )
            item["frame_cloud"]["retention_minutes"] = retention_minutes
            item["frame_cloud"]["timeline_end_utc"] = (_floor_to_hour(now) + timedelta(hours=1)).isoformat()
        return {
            "summary": snapshot,
            "interfaces": snapshot["interfaces"],
            "bands": snapshot["interfaces"],
        }


def get_band_condition_history(*, days: int = 365) -> dict[str, Any]:
    normalized_days = max(1, min(BAND_CONDITION_HISTORY_DAYS, int(days)))
    end_hour = _floor_to_hour(datetime.now(timezone.utc))
    start_hour = end_hour - timedelta(days=normalized_days)
    bucket_count = normalized_days * 24
    labels = [(start_hour + timedelta(hours=index)).isoformat() for index in range(bucket_count)]
    label_index = {label: index for index, label in enumerate(labels)}
    interfaces = _monitored_interfaces()
    interface_ids = tuple(int(interface["id"]) for interface in interfaces)
    rows_by_interface_band: dict[tuple[int, str], list[dict[str, Any]]] = {}
    if interface_ids:
        placeholders = ", ".join("?" for _ in interface_ids)
        history_rows = fetch_all(
            f"""
            SELECT interface_id, band, hour_start_utc, condition_index, confidence_score
            FROM band_condition_hourly
            WHERE interface_id IN ({placeholders})
              AND hour_start_utc >= ?
              AND hour_start_utc < ?
            ORDER BY interface_id ASC, band ASC, hour_start_utc ASC
            """,
            (*interface_ids, start_hour.isoformat(), end_hour.isoformat()),
        )
        for row in history_rows:
            key = (int(row["interface_id"]), normalize_band(row["band"]))
            rows_by_interface_band.setdefault(key, []).append(dict(row))
    items: list[dict[str, Any]] = []
    for interface in interfaces:
        interface_id = int(interface["id"])
        band = normalize_band(interface.get("band"))
        rows = rows_by_interface_band.get((interface_id, band), [])
        indexes: list[int | None] = [None] * bucket_count
        confidence: list[int | None] = [None] * bucket_count
        for row in rows:
            index = label_index.get(str(row["hour_start_utc"]))
            if index is None:
                continue
            indexes[index] = int(row["condition_index"]) if row["condition_index"] is not None else None
            confidence[index] = int(round(float(row["confidence_score"] or 0.0) * 100.0))
        items.append(
            {
                "interface_id": interface_id,
                "interface_name": str(interface.get("name") or ""),
                "band": band,
                "band_label": format_band_label(band),
                "indexes": indexes,
                "confidence": confidence,
            }
        )
    return {
        "days": normalized_days,
        "resolution_minutes": 60,
        "start_utc": start_hour.isoformat(),
        "end_utc": end_hour.isoformat(),
        "labels": labels,
        "items": items,
    }
