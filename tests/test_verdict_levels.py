"""Four-level verdict (resqflood.detect.verdict_level) and the river-corridor statistic of decide()."""
import numpy as np

from resqflood.detect import decide, verdict_level

P = dict(t_high=0.4, t_low=0.2, seasonal_as_class=True, verdict_buffer_px=2, verdict_exclude_seasonal=True,
         min_blob_px=25, min_frac=0.04, min_km2=2.0)
PX_KM2 = 0.0004          # 20 m pixels


def test_levels_from_numbers():
    assert verdict_level(True, 40.0, 0.4, 0.0, 0.0, P)[0] == "FLOOD DETECTED"
    assert verdict_level(True, 2.3, 0.02, 0.0, 0.0, P)[0] == "SMALL FLOOD - CHECK"
    assert verdict_level(False, 1.5, 0.015, 8.0, 0.08, P)[0] == "RIVER IN HIGH FLOOD"
    assert verdict_level(False, 0.3, 0.003, 3.0, 0.03, P)[0] == "NO FLOOD DETECTED"     # corridor water below limit
    assert verdict_level(False, 0.0, 0.0, 0.0, 0.0, P)[0] == "NO FLOOD DETECTED"


def _scene(n=500):
    valid = np.ones((n, n), bool)
    prob = np.zeros((n, n), "float32")
    fb = np.zeros((n, n), bool)
    perm = np.zeros((n, n), bool)
    zone = np.zeros((n, n), bool)
    return valid, prob, fb, perm, zone


def test_flood_inside_corridor_is_not_counted_but_reported():
    valid, prob, fb, perm, zone = _scene()
    perm[:, 240:260] = True                      # river channel
    zone[:, 150:350] = True                      # monsoon corridor around it
    zone &= ~perm
    prob[:, 160:340] = 0.9                       # river spread over its corridor
    d = decide(prob, fb, valid, perm, zone, P, PX_KM2, verdict_zone=zone)
    assert not d["verdict"]
    zone_km2 = d["stats"]["zone_flood_px"] * PX_KM2
    level = verdict_level(d["verdict"], d["stats"]["verdict_px"] * PX_KM2, d["stats"]["verdict_px"] / valid.sum(),
                          zone_km2, d["stats"]["zone_flood_px"] / valid.sum(), P)[0]
    assert zone_km2 > 5 and level == "RIVER IN HIGH FLOOD"


def test_flood_outside_corridor_still_flood():
    valid, prob, fb, perm, zone = _scene()
    zone[:, 200:300] = True
    prob[:, 0:150] = 0.9
    d = decide(prob, fb, valid, perm, zone, P, PX_KM2, verdict_zone=zone)
    assert d["verdict"] and d["stats"]["zone_flood_px"] == 0
