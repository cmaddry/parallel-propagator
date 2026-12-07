import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import pymap3d as pm
from pathlib import Path
import astropy.units as u
from astropy.time import Time
from astropy.coordinates import TEME, ITRS, CartesianRepresentation

# Function that will allow me to create a sphere to act as the globe
def spherical_shell_mesh(radius=6.371e6, resolution=100):
    theta = np.linspace(0, 2*np.pi, resolution)
    phi = np.linspace(0, np.pi, resolution)
    
    theta, phi = np.meshgrid(theta, phi)
    
    x = radius * np.sin(phi) * np.cos(theta)
    y = radius * np.sin(phi) * np.sin(theta)
    z = radius * np.cos(phi)
    
    return x.flatten(), y.flatten(), z.flatten()

# Function that will convert TEME coordinates to ECEF coordinates
def teme_to_ecef(x, y, z, timestamp):
    # Get the current time
    t = Time(timestamp, scale="utc")

    # Get the TEME frame from our position data
    teme = TEME(CartesianRepresentation(x=x * u.km, y=y * u.km, z=z * u.km), obstime=t    )

    # Convert TEME frame to the ITRS (ECEF) frame
    itrs = teme.transform_to(ITRS(obstime=t))

    # Put into array and return new array
    ecef_data = np.column_stack((
        itrs.x.to_value(u.km),
        itrs.y.to_value(u.km),
        itrs.z.to_value(u.km)
        ))
    return(ecef_data)

# Specify the output folder where the files are located
folder = Path('output/')

# Loop through each file and plot the output
for file_name in folder.glob("*.txt"):
    # Loads in the data from the output file
    teme_data = pd.read_csv(file_name, names=["time","x","y","z"])
    time = pd.to_datetime(teme_data["time"], unit="D", origin="julian", utc=True)
    time = time.dt.to_pydatetime()

    # Call TEME_to_ECEF function and convert it to a DataFrame
    ecf_data = teme_to_ecef(teme_data['x'].values, teme_data['y'].values, teme_data['z'].values, time)
    ecf_data = pd.DataFrame(ecf_data, columns=["x", "y", "z"])

    # Plotting of the propogator output
    fig = px.scatter_3d(ecf_data, x = "x", y = "y", z = "z", color="z")
    fig.update_traces(marker=dict(size = 1, color = "#990066"))
    fig.update_layout(title=str(file_name))

    # Make the spherical Earth mesh (globe)
    x, y, z = spherical_shell_mesh()
    fig.add_trace(go.Scatter3d(
        x=x,
        y=y,
        z=z,
        name="Earth Outline",
        mode="markers",
        marker=dict(size=0.4, color="#80b3ff"),
    ))
    fig.show()