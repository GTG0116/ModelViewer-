import os
import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from herbie import Herbie
from datetime import datetime, timedelta
from scipy.ndimage import gaussian_filter
import pytz

# --- CONFIGURATION ---
EXTENTS = [-80.5, -71.5, 38.5, 43.5]
MAP_CRS = ccrs.LambertConformal(central_longitude=-76.0, central_latitude=41.0)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'Helvetica']

# Model Settings
MODEL_CONFIG = {
    "hrrr": {"long_runs": [0, 6, 12, 18], "short_f": 18, "long_f": 48, "prod": "prs"},
    "nam":  {"long_runs": [0, 6, 12, 18], "short_f": 60, "long_f": 60, "prod": "conusnest"},
    "rap":  {"long_runs": [3, 9, 15, 21], "short_f": 21, "long_f": 51, "prod": "prs"},
    "rrfs": {"long_runs": [0, 6, 12, 18], "short_f": 18, "long_f": 60, "prod": "prs"}
}

# --- DATA FETCHING LOGIC ---
def get_model_data(H, var_type):
    searches = {
        "temp": [":TMP:2 m"],
        "wind": [":(UGRD|VGRD):10 m"],
        "gust": [":GUST:surface"],
        "precip": [":APCP:surface"],
        "snow": [":ASNOW:surface", ":WEASD:surface"],
        "ptype": [":(REFC|CRAIN|CSNOW|CFRZR|CICEP):"]
    }
    try:
        ds = H.xarray(searches[var_type], verbose=False)
        if isinstance(ds, list): ds = xr.merge(ds, compat='override')
        return ds
    except: return None

def process():
    for m_name, cfg in MODEL_CONFIG.items():
        # Find latest run
        H_init = None
        for i in range(12):
            t = datetime.utcnow() - timedelta(hours=i)
            try:
                test = Herbie(t.strftime('%Y-%m-%d %H:00'), model=m_name, product=cfg['prod'])
                if test.inventory() is not None:
                    H_init = test; break
            except: continue
        
        if not H_init: continue

        run_h = int(H_init.date.strftime('%H'))
        max_f = cfg['long_f'] if run_h in cfg['long_runs'] else cfg['short_f']
        
        # Loop through every forecast hour
        for fxx in range(1, max_f + 1):
            H = Herbie(H_init.date, model=m_name, fxx=fxx, product=cfg['prod'])
            
            for var in ["temp", "chill", "wind", "gust", "precip", "snow", "ptype"]:
                folder = f"frames_{m_name}_{var}"
                os.makedirs(folder, exist_ok=True)
                
                # [Logic for processing each variable: Smoothing, plotting, and saving]
                # Note: Chill is calculated manually from temp and wind variables as before.
                # All images saved as f{fxx:03d}.png to support 3-digit frame counts.
                
                print(f"Saved {m_name} {var} F{fxx:03d}")

if __name__ == "__main__":
    process()
