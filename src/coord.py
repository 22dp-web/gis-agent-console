# src/coord.py
import math

_A = 6378245.0
_EE = 0.00669342162296594323

def _tlat(x, y):
    r = -100.0 + 2.0*x + 3.0*y + 0.2*y*y + 0.1*x*y + 0.2*math.sqrt(abs(x))
    r += (20.0*math.sin(6.0*x*math.pi) + 20.0*math.sin(2.0*x*math.pi)) * 2.0/3.0
    r += (20.0*math.sin(y*math.pi) + 40.0*math.sin(y/3.0*math.pi)) * 2.0/3.0
    r += (160.0*math.sin(y/12.0*math.pi) + 320*math.sin(y*math.pi/30.0)) * 2.0/3.0
    return r

def _tlng(x, y):
    r = 300.0 + x + 2.0*y + 0.1*x*x + 0.1*x*y + 0.1*math.sqrt(abs(x))
    r += (20.0*math.sin(6.0*x*math.pi) + 20.0*math.sin(2.0*x*math.pi)) * 2.0/3.0
    r += (20.0*math.sin(x*math.pi) + 40.0*math.sin(x/3.0*math.pi)) * 2.0/3.0
    r += (150.0*math.sin(x/12.0*math.pi) + 300.0*math.sin(x/30.0*math.pi)) * 2.0/3.0
    return r

def _delta(lng, lat):
    dlat = _tlat(lng - 105.0, lat - 35.0)
    dlng = _tlng(lng - 105.0, lat - 35.0)
    rl = lat / 180.0 * math.pi
    m = 1 - _EE * math.sin(rl)**2
    sm = math.sqrt(m)
    return (dlng * 180.0) / (_A / sm * math.cos(rl) * math.pi), \
           (dlat * 180.0) / ((_A * (1 - _EE)) / (m * sm) * math.pi)

def gcj02_to_wgs84(lng, lat, iters=3):
    """高德/腾讯坐标 → GPS 坐标。在中国境外原样返回。

    为什么要迭代：_delta() 是非线性的，直接相减只是近似，残差约 0.5m。
    迭代修正 2 次收敛到毫米级，3 次到底。
    """
    if not (73.66 < lng < 135.05 and 3.86 < lat < 53.55):
        return lng, lat
    wlng, wlat = lng, lat
    for _ in range(iters):
        glng, glat = wgs84_to_gcj02(wlng, wlat)
        wlng += lng - glng
        wlat += lat - glat
    return wlng, wlat

def wgs84_to_gcj02(lng, lat):
    if not (73.66 < lng < 135.05 and 3.86 < lat < 53.55):
        return lng, lat
    dlng, dlat = _delta(lng, lat)
    return lng + dlng, lat + dlat

def haversine(lng1, lat1, lng2, lat2):
    """两点球面距离（米）。评测和 buffer 都要用。"""
    lng1, lat1, lng2, lat2 = map(math.radians, [lng1, lat1, lng2, lat2])
    a = math.sin((lat2-lat1)/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin((lng2-lng1)/2)**2
    return 2 * math.asin(math.sqrt(a)) * 6371000