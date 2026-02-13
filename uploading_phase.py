import configparser
import datetime
import random
import string
from glob import glob
from typing import Optional
import numpy as np
import pandas as pd
import hashlib
from ecdsa import SigningKey, SECP256k1
from pydantic import BaseModel as PydanticBaseModel
from termcolor import cprint
from geopy.geocoders import Nominatim
import geopandas as gpd
from shapely.geometry import Point
from geopy.distance import geodesic

from Sub_Functions.BlockChain import Blockchain

# from plot import main_Plot, Main_Plot

# read configuration files
config = configparser.ConfigParser()
config.read('config.conf')
india = gpd.read_file('Temp/India__State_Boundary_2021_/India%3A_State_Boundary_2021_.shp')


class BaseModel(PydanticBaseModel):
    # Pydantic for data validation
    # Inner Config class to customize Pydantic's behavior
    class Config:
        # Allow arbitrary types during model initialization
        arbitrary_types_allowed = True


class UserEquipmentData(BaseModel):
    deviceid: int
    username: str
    password: str
    location: list
    bio: Optional[bytes]
    relative_amb_humidity: int
    amb_pressure: float
    amb_temperature: float
    data: str
    key_pair: list
    index: Optional[int]
    enc: bool
    dec: bool
    privatekey: str
    address: str


class GetUserData:  # getting user data
    def __init__(self, no_users, stations, key_length):
        # Initialize the class with the number of users and the length of keys
        self.no_users = no_users
        self.key_length = key_length
        self.s = stations
        self.blockchain = Blockchain()

    def get_username(self):
        # Generate a random username consisting of lowercase letters and digits
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=self.key_length))

    def get_password(self):
        # Generate a random password consisting of uppercase letters and digits
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=self.key_length))

    @staticmethod
    def relative_humidity():
        return random.randint(30, 50)  # in percentage

    @staticmethod
    def Ambient_temperature():
        return random.uniform(60, 75)  # in fahrenheit

    @staticmethod
    def Ambient_pressure():
        return random.uniform(100, 1050)  # in kpa

    @staticmethod
    def loc():
        # Define the bounding box for India
        lat_min, lat_max = 8.0, 37.0
        lon_min, lon_max = 68.0, 97.0
        # Generate random latitude and longitude within the bounding box
        latitude = np.random.uniform(lat_min, lat_max)
        longitude = np.random.uniform(lon_min, lon_max)
        return [latitude, longitude]

    @staticmethod
    def BASE_STATION_COORDINATES():
        while True:
            lat = np.random.uniform(6.0, 35.0)  # Latitude range of India
            lon = np.random.uniform(68.0, 97.0)  # Longitude range of India
            point = Point(lon, lat)
            if india.contains(point).any():
                return lat, lon

    @staticmethod
    def UE_loc(bs__):
        while True:
            distance = np.random.uniform(0, 100)  # Distance up to 100 km
            angle = np.random.uniform(0, 360)  # Random direction
            origin = geodesic(kilometers=distance).destination(bs__, angle)
            point = Point(origin.longitude, origin.latitude)
            if india.contains(point).any():
                return (origin.latitude, origin.longitude), distance

    def location(self):
        # Generate random coordinates for nodes and assign labels
        nodes = []
        # Create 10 random base station coordinates within India
        base_stations = [self.BASE_STATION_COORDINATES() for _ in range(self.s)]
        for base_station in base_stations:
            for _ in range(self.no_users // len(base_stations)):
                node, distance = self.UE_loc(base_station)
                nodes.append([base_station, node])
        return nodes

    @staticmethod
    def generate_data(data_path):
        # Read data from a CSV file located at 'data_path'
        df = pd.read_csv(data_path)
        # Generate a random index to select a row from the DataFrame
        random_id = random.randint(0, len(df) - 1)
        # Return the data from the randomly selected row
        return str(df.values[random_id])

    @staticmethod
    def get_biometric(id):
        path = "SOCOFing/Real"
        bio = glob(path + '/*.BMP')
        file = bio[id]
        with open(file, "rb") as f:
            bio = f.read()
        return bio

    @staticmethod
    # Key Generation for particular user
    def key_pair():
        # public key is get by product of generation point and private_key
        private_key = SigningKey.generate(curve=SECP256k1)
        public_key = private_key.get_verifying_key()

        return [private_key, public_key]

    def get_data(self, user_id, data_path):
        # Create a UserData object with generated user information
        [address, prikey] = self.blockchain.Get_Acc_PKY_Details(random.randint(1, 9))
        x = UserEquipmentData(deviceid=user_id,
                              username=self.get_username(),
                              password=self.get_password(),
                              data=self.generate_data(data_path),
                              bio=self.get_biometric(user_id),
                              key_pair=self.key_pair(),
                              location=self.loc(),
                              relative_amb_humidity=self.relative_humidity(),
                              amb_pressure=self.Ambient_temperature(),
                              amb_temperature=self.Ambient_temperature(),
                              index=user_id,
                              privatekey=prikey,
                              address=address,
                              enc=False,
                              dec=False,
                              )
        return x


def XNOR(bin1, bin2):
    x__ = str(bin1)
    length = len(bin2)
    bin1 = x__.zfill(length)
    bin2 = bin2.zfill(length)
    # Perform XNOR (inverse of XOR)
    return ''.join(str(1 if bit1 == bit2 else 0) for bit1, bit2 in zip(bin1, bin2))


def get_country_from_coords(coordinates):
    geolocator = Nominatim(user_agent="geoapi")

    for coord in coordinates:
        location = geolocator.reverse(coord, exactly_one=True)
        if location:
            country = location.raw.get('address', {}).get('country', 'Unknown')
            # print(f"Coordinates: {coord} -> Country: {country}")
        else:
            # print(f"Coordinates: {coord} -> Country not found")
            pass
    return country


class IndexPhase:
    def __init__(self, data) -> None:
        # Initialize IndexPhase object with data
        self.index_data = None
        self.data = data

    def index_generator(self):
        # Generate index for each user data
        self.index_data = []

        for user in range(len(self.data)):
            dat = self.data[user]

            # Assign index to user data
            dat.index = user

            self.index_data.append(dat)

        return self.index_data

    # Allow object of this class to be called directly, invoking the index_generator method
    __call__ = index_generator


class OwnerData(BaseModel):
    deviceid: int
    username: str
    password: str
    location: list
    bio: Optional[bytes]
    relative_amb_humidity: int
    amb_pressure: float
    amb_temperature: float
    data: str
    key_pair: list
    enc: bool
    address: str
    index: Optional[int]


class DataOwner:
    def __init__(self, user_data):
        # Initialize DataOwner object with user data
        self.owner_data = None
        self.user_data = user_data

    def save_to_owner(self):
        # Save user data to owner format
        self.owner_data = []
        for data in range(len(self.user_data)):
            dat = self.user_data[data]

            # Create OwnerData object with encrypted data and relevant information
            self.owner_data.append(OwnerData(
                deviceid=dat.deviceid,
                username=dat.username,
                password=dat.password,
                location=dat.location,
                bio=dat.bio,
                relative_amb_humidity=dat.relative_amb_humidity,
                data=dat.data,
                key_pair=dat.key_pair,
                amb_pressure=dat.amb_pressure,
                amb_temperature=dat.amb_temperature,
                enc=True,
                address=dat.address,
                index=dat.index
            ))

        return self.owner_data

    # Allow object of this class to be called directly, invoking the save_to_owner method
    __call__ = save_to_owner


def Multifactor_Adaptive_Authendication(data, handover_det):
    # handover = [data if data == 1 for data in handover_det]
    handover_data = list()
    for detail in range(len(handover_det)):
        if handover_det[detail] == 1:
            handover_data.append(data[detail])

    loc = random.choice(data).location
    boundaries = get_country_from_coords(loc)
    for user in range(len(handover_data)):
        HO_user = handover_data[user]
        if HO_user.deviceid > len(data) and boundaries != 'India':
            cprint('-- Handover device is Invalid --', 'red')
        else:
            pass


class RegistrationPhase:  # Registration
    def __init__(self, no_users, stations, data_path):
        # Initialize RegistrationPhase object
        self.all_data = None
        self.BS = stations  # Totally nine base-stations
        self.n = no_users
        self.no_users = no_users * self.BS
        self.data_path = data_path
        self.UE_param = GetUserData(self.no_users, self.BS, key_length=24)

    @staticmethod
    def Verification_Hashing(data):
        x = data.username + data.password
        # binary format
        binary_rep = ''.join(format(ord(char), '08b') for char in x)
        # XOR operation between parameters
        xor_result = ''.join(str(int(bit) ^ int(data.deviceid)) for bit in binary_rep)
        hash_object = hashlib.sha256(xor_result.encode())
        H_1 = hash_object.hexdigest()
        # biometric Hash
        hash_object = hashlib.sha256(data.bio)
        H_B = hash_object.hexdigest()
        # perform with X-NOR operation
        y = H_1 + str(1)
        H = [XNOR(c, y) for c in data.location]
        return [H_B, H]

    def Single_valid_UE_verification(self, x, y, z, id, user):
        # # Check if the user is already registered
        # sel_models = list(filter(lambda model: model.username == user, self.all_data))
        if x[0] == y or x[1] == z:
            cprint(f"[✅] Data {id} is Submitted by user: {user}", 'magenta')
            cprint(f"[✅] User : {user} Registered Successfully ", 'magenta')
            return True
        else:
            return False

    def get_data_Aggregation(self):
        # Retrieve data for each user and perform registration verification
        self.all_data = []
        loc_details = self.UE_param.location()

        for user_id in range(self.no_users):

            #  user details sucha as deviceid, username, password, biometric of user, user location and
            #  environmental factor such as relative_humidity, Ambient_temperature, Ambient_temperature

            # also key pair is generated for particular user

            dat = self.UE_param.get_data(user_id, self.data_path)
            X = self.Verification_Hashing(dat)
            dat.location = loc_details[user_id]

            auth = 1
            id = dat.deviceid
            un = dat.username
            pw = dat.password
            bio = dat.bio
            loc = dat.location
            # XOR operation between parameters
            x = un + pw
            binary_rep = ''.join(format(ord(char), '08b') for char in x)
            xor_result = ''.join(str(int(bit) ^ int(id)) for bit in binary_rep)
            hash_object = hashlib.sha256(xor_result.encode())
            H_1 = hash_object.hexdigest()
            # biometric hash
            hash_object = hashlib.sha256(bio)
            H_B_ = hash_object.hexdigest()

            # X-NOR operation
            y = H_1 + str(auth)
            H_ = [XNOR(c, y) for c in loc]
            if self.Single_valid_UE_verification(X, H_B_, H_, id, un):
                cprint(f"[✅✅✅] Data {id} Submission Successfull and Registered Succesfully ", color='magenta')
                cprint("------------------------------------------------------------", 'green')
                self.all_data.append(dat)  # append
            else:  # if already UE is registered.
                cprint("[❌❌❌] Data Submission Failed ", color='red')
                cprint("[⚠️⚠️⚠️] If you are a registered User continue with login", color='red')
                cprint("----------------------------------------------------------", 'red')
        return self.all_data

    # Allow object of this class to be called directly, invoking the get_data method
    __call__ = get_data_Aggregation


def fake_message(userdata):
    choice = [0, 1]

    probabilities = [0.7, 0.3]

    results = random.choices(choice, weights=probabilities)[0]

    if results != 0:
        return hashlib.sha256(''.join(random.choices(string.ascii_lowercase, k=5)).encode("UTF-8")).hexdigest()

    else:
        return userdata
