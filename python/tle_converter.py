# This function will pull a TLE from SpaceTrack and convert the TLE to 
# a ECI position and velocity and save this to a file
import os
import spacetrack.operators as op
from spacetrack import SpaceTrackClient
from sgp4.api import Satrec, jday
from dotenv import load_dotenv
from datetime import datetime, timezone

# List of Norad Ids to pull from SpaceTrack
# [ISS, Hubble, Icesat-2, SWOT]
norad_ids = [25544, 20580, 43613, 54754]

# Load the ISS TLE from SpaceTrack
load_dotenv()
st = SpaceTrackClient(identity=os.getenv("SpaceTrack_USRNAME"), password=os.getenv("SpaceTrack_PASSWORD"))
data = st.gp(norad_cat_id=norad_ids, orderby='norad_cat_id', format='tle')
print(data)

# Specify that we want to propoagte to the current time
now = datetime.now(timezone.utc)
jd, fr = jday(now.year, now.month, now.day, now.hour, now.minute, now.second + now.microsecond * 1e-6)

# Initial file stuff
os.chdir("files/")
seperator = ","

# Loop through each line of the file and convert the TLE to ECI
lines = data.splitlines()
for i in range(len(norad_ids)):
    # Ues the sgp4 package to calculate position and velocity in the ECI frame
    satellite = Satrec.twoline2rv(lines[2*i], lines[2*i + 1])

    # Get the position and velocity at the current time
    e, r, v = satellite.sgp4(jd, fr)

    # Only overwrite the file on the first loop
    if i == 0:
        mode = "w"; 
    else:
        mode = "a"; 

    # Saves the rci data to a .txt file
    with open("rv_eci.txt", mode=mode) as file:
        if i == 0:
            norad_ids_str = ",".join(map(str,norad_ids))
            file.write(str(norad_ids_str))
            file.write('\n')
        file.write(f"{jd},")
        file.write(seperator.join(map(str, r)))
        file.write(',')
        file.write(seperator.join(map(str, v)))
        file.write('\n')