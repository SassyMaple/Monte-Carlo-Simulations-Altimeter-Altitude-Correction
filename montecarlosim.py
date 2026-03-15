from rocketpy import Environment, SolidMotor, Rocket, Flight, Function, NoseCone, Tail, TrapezoidalFins, RailButtons, AirBrakes, Parachute
import pandas as pd
import numpy as np
import math
import rocketpy
import csv
import os

#MOTOR

MOTOR_MASS = 16.783 #kg
PROPELANT_MASS = 9.779 #kg

GRAIN_VOLUME = (np.pi * ((0.085598/2)**2) * 0.18415) - (np.pi * ((0.083058/2)**2) * 0.18415)

O5500 = SolidMotor(
    thrust_source="C:/Users/sidak/Downloads/AeroTech_O5500X-PS.eng", 
    dry_mass=MOTOR_MASS - PROPELANT_MASS, 
    dry_inertia=(0.0071, 0.0071, 1.33), 
    nozzle_radius=0.098/2, 
    grain_number=7, 
    grain_density=(9.779/7)/GRAIN_VOLUME,
    grain_outer_radius=0.085598/2, 
    grain_initial_inner_radius=0.083058/2, 
    grain_initial_height=0.18415, 
    grain_separation=0, 
    grains_center_of_mass_position=1.507 / 2, 
    center_of_dry_mass_position=(1.507 / 2), 
    nozzle_position=-0, 
    burn_time=None, 
    throat_radius=0.098/2, 
    reshape_thrust_curve=False, 
    interpolation_method='linear', 
    coordinate_system_orientation='nozzle_to_combustion_chamber'
)




#Environment


ENVIRONMENT = Environment(
    latitude=32.939377,
    longitude=-106.911986,
    elevation=1383.3
)
 
ENVIRONMENT.set_date(
    date=(2024,6,22,15),
    timezone="America/Denver",
)

def pressure_func(h):
    """
    Calculate the pressure at a given altitude using the provided formula.
    
    Parameters:
    h (float): Height at which pressure is calculated (meters)
    Pb (float): Reference pressure (default is 101325 Pa, standard atmospheric pressure)
    TM_b (float): Reference temperature (default is 288.15 K, standard temperature at sea level)
    LM_b (float): Temperature lapse rate (default is 0.0065 K/m, standard lapse rate in ISA)
    hb (float): Height of reference level b (default is 0 m, can be adjusted if needed)
    
    Returns:
    float: Calculated pressure at altitude h
    """
    Pb = 101325
    TM_b=288.15 
    LM_b=0.0065 
    hb=0
    # Constants
    R_star = 8.3144598  # J/(mol·K)
    g0 = 9.80665  # m/s^2
    M = 0.0289644  # kg/mol

    # Calculate the exponent part of the formula
    exponent = (-g0 * M * (h - hb)) / (R_star * TM_b)
    
    # Calculate the pressure
    P = Pb * math.exp(exponent)
    
    pressure_uncertainity = np.random.normal(1,0.04) #uncertainity within around 10 percent

    return P*pressure_uncertainity

def temp_func(h):
    """
    Temperature as a function of height, teperature lapse rate is 3.6-9.8 C/km so I just used 5 C/km
    """
    temp_uncertainity = np.random.normal(1,0.04) #uncertainity within around 10 percent
    return (303 - 5*(h/1000))*temp_uncertainity


ECMWF = {
    "time": "valid_time",           # Time-related data
    "longitude": "longitude",       # Longitude data
    "latitude": "latitude",         # Latitude data
    "level": "pressure_level",   # Pressure level data
    "temperature": "t",             # Temperature data
    "ensemble": "number",
    "temperature": "t",
    "surface_geopotential_height": None,
    "geopotential_height": None,
    "geopotential": "z",            # Geopotential data
    "u_wind": "u",                  # U component of wind
    "v_wind": "v"                   # V component of wind
}

ENVIRONMENT.set_atmospheric_model(
    type = "Reanalysis",
    file = "C:/Users/sidak/Downloads/ReanalysisSAC.nc",
    dictionary=ECMWF,
)



ENVIRONMENT.all_info()



#ROCKET
XMOS = Rocket(
    radius=0.145/2, 
    mass=17.393, 
    inertia=(17.952, 17.952, 0.066), 
    power_off_drag="C:/Users/sidak/Desktop/space/dragcoefficientxmos.csv", 
    power_on_drag="C:/Users/sidak/Desktop/space/dragcoefficientxmos.csv", 
    center_of_mass_without_motor=1.31, 
    coordinate_system_orientation='tail_to_nose'
)




#AERO SURFACES


# NOSE_CONE = NoseCone(
#     length=0.8, 
#     kind="lvhaack", 
#     base_radius=None, 
#     bluffness=None, 
#     rocket_radius=None, 
#     power=None, 
#     name='Nose Cone'
# )

XMOS.add_nose(
    length=0.8, 
    kind="lvhaack", 
    base_radius=None, 
    bluffness=None, 
    power=None, 
    name='Nose Cone',
    position=2.94
)



# BOAT_TAIL = Tail(
#     top_radius=0.145/2, 
#     bottom_radius=0.0964/2, 
#     length=0.2, 
#     rocket_radius=0.145/2, 
#     name='Tail'
# )

XMOS.add_tail(
    top_radius=0.145/2, 
    bottom_radius=0.0964/2, 
    length=0.2, 
    position=0,
    name='Tail'
)


# FINS = TrapezoidalFins(
#     n=4, 
#     root_chord=0.35, 
#     tip_chord=0.075, 
#     span=0.12, 
#     rocket_radius=0.145/2, 
#     cant_angle=0, 
#     sweep_length=0.275, 
#     sweep_angle=66.4, 
#     name='Fins'
# )

XMOS.add_trapezoidal_fins(
    n=4, 
    root_chord=0.35, 
    tip_chord=0.075, 
    span=0.12, 
    cant_angle=0, 
    sweep_angle=66.4, 
    name='Fins',
    position=0.2
)


XMOS.add_motor(O5500, -0.2)
XMOS.all_info()

#FLIGHT


FLIGHT = Flight(
    rocket=XMOS, 
    environment=ENVIRONMENT, 
    rail_length=3.94, 
    inclination=84.0, 
    heading=90.0, 
    time_overshoot=False
)

FLIGHT.all_info()


simamt = 10

apogeelist = []

for _ in range(simamt):

    randomincline = np.random.normal(loc = 84, scale = 0.5)
    
    # adding possible variances to the reanalysis windspeeds
    Originalreanalysiswindspeed = ENVIRONMENT.wind_speed
    ENVIRONMENT.wind_speed = lambda alt: Originalreanalysiswindspeed(alt) + np.random.normal(0, 8)

    # adding uncertainity to compensate for changes in drag coefficient
    # Randomize wind speed and drag coefficient

    # drag_variation = np.random.uniform(0., 0.08)  # Random drag in range
    # originalpoweron = XMOS.power_on_drag
    # originalpoweroff = XMOS.power_off_drag

    # XMOS.power_off_drag = lambda mach, time: XMOS.originalpoweroff(mach, time) + drag_variation
    # XMOS.power_on_drag = lambda mach, time: XMOS.originalpoweron(mach, time) + drag_variation

    # adding possibility of some variance to rocket thrust curve
    # thrust_variation = np.random.uniform(1,0.04) #check how accurate it is later
    # original_thrust = O5500.thrust_source
    # thrust_source = lambda time: original_thrust(time) * thrust_variation


    test  = Flight(rocket = XMOS, environment = ENVIRONMENT,
    rail_length=3.94, 
    inclination=randomincline, 
    heading=90.0, 
    time_overshoot=False)

    apogeelist.append((test.apogee).item())

print(apogeelist)

mean = sum(apogeelist)/simamt

if simamt % 2 == 0:
    median = (apogeelist[simamt//2]+apogeelist[simamt//2 -1])/2

else:
    median = apogeelist[simamt//2]


outputfile = open("simulation_analysis.csv", "w")
writer = csv.writer(outputfile)
inputdata = []
inputdata.append(["Sim Num", "Apogee(m)"])

for i in range(simamt):
    inputdata.append([i+1, apogeelist[i]])


inputdata.append(["Mean", mean])
inputdata.append(["Median", median])

writer.writerows(inputdata)
outputfile.close()


print(os.path.abspath("simulation_analysis.csv"))

