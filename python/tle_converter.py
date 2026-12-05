# This function will pull a TLE from SpaceTrack and convert the TLE to 
# a ECI position and velocity and save this to a file
import os
import spacetrack.operators as op
from spacetrack import SpaceTrackClient
from sgp4.api import Satrec, jday
from dotenv import load_dotenv
from datetime import datetime, timezone

# Load the ISS TLE from SpaceTrack
load_dotenv()
with SpaceTrackClient(identity=os.getenv("SpaceTrack_USRNAME"), password=os.getenv("SpaceTrack_PASSWORD")) as st:
    data = st.gp(norad_cat_id=25544, orderby='epoch desc', limit=1, format='tle')

# Ues the sgp4 package to calculate position and velocity in the ECI frame
lines = data.splitlines()
satellite = Satrec.twoline2rv(lines[0], lines[1])

# Specify that we want to propoagte to the current time
now = datetime.now(timezone.utc)
jd, fr = jday(now.year, now.month, now.day, now.hour, now.minute, now.second + now.microsecond * 1e-6)

# Get the position and velocity at the current time
e, r, v = satellite.sgp4(jd, fr)

# Saves the rci data to a .txt file
os.chdir("files/")
seperator = ","
with open("rv_eci.txt", mode="w") as file:
    file.write(f"{jd},")
    file.write(seperator.join(map(str, r)))
    file.write(',')
    file.write(seperator.join(map(str, v)))