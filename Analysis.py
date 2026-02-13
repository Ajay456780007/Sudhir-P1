import base64
import json

import ipfshttpclient
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from Sub_Functions.Data_owner_verification import Data_owner_verify
from Sub_Functions.uploading_phase import RegistrationPhase
from Sub_Functions.User_Registration import User_Registration
from Crypto.Cipher import AES

class Analysis:

    def __init__(self):
        self.users = [50, 100, 150, 200, 250]
        self.user_data = []
        self.encrypted_keys = []
        self.userside_data = []
        self.requests = []
        self.server_verified = []
        self.verified_cid =[]
        self.temp_cid =[]
        self.new_encrypted_key =[]
        self.nonce_data =[]

    def Cloud_server_verify(self, data):

        # tag = data[1]["tag"]
        tag ="request"
        user_usernames = [self.userside_data[i]["username"] for i in range(len(self.userside_data))]
        user_passwords = [self.userside_data[i]["passwords"] for i in range(len(self.userside_data))]
        if tag == "request":
            for i in range(len(self.requests)):
                if self.requests[i]["username"] in user_usernames:
                    if self.requests[i]["password"] in user_passwords:
                        data_onwer_id = self.requests[i]["data_owner_id"]
                        print(f"[✅]User {i} verified by the Cloud Server!")
                        print(f"[💀]Request Send to the Data Owner {data_onwer_id} for Data..")
                        self.server_verified.append(i)
                else:
                    print(f"User {i} is not an Verified User ==> Registration Failed❌")
            print("Cloud Side Verification Completed for all Users Requested Data..")

    def User_Analysis(self,num_users,smart_contract):

        import time
        import os

        start_time = time.time()

        latency_list = []
        hash_operations = 0
        successful_requests = 0
        failed_requests = 0
        total_requests = len(self.requests)

        self.user_data = RegistrationPhase(no_users=num_users, stations=5, data_path="Data/data.csv")()

        for i in range(len(self.user_data)):
            new_dataset = {
                "username":self.user_data[i].username,
                "password":self.user_data[i].password,
                "device_id":self.user_data[i].deviceid,
                "location":self.user_data[i].location,
                "temperature":self.user_data[i].amb_temperature,
                "Pressure":self.user_data[i].amb_pressure,
                "Humidity": self.user_data[i].relative_amb_humidity
            }



        verify1 = Data_owner_verify(self.user_data)

        data_stored = verify1.getting_owners(smart_contract=smart_contract)

        verify1.upload_data()

        verify1.verify2(self.user_data, data_stored)

        self.nonce_data,self.encrypted_keys = verify1.UPLOAD_DATA_IPFS()

        Users = User_Registration()

        Users.get_user_details()

        Users.Registering_users()

        self.userside_data, self.requests = Users.send_request1(num_users)

        total_requests = len(self.requests)

        self.Cloud_server_verify(self.requests)

        for i in range(len(self.requests)):
            t0 = time.time()

            response = verify1.accept_user_request(self.user_data[i])

            if response is None:
                failed_requests += 1
                continue

            latency_list.append(time.time() - t0)
            hash_operations += 2
            successful_requests += 1

            self.temp_cid.append(response)

        new_encrypted_key =[]
        for i in range(len(self.temp_cid)):
            cid = self.temp_cid[i].get("cid")
            aes_key = self.temp_cid[i].get("aes_key")

            self.verified_cid.append(cid)
            # self.encrypted_keys.append(aes_key)
            new_encrypted_key.append(aes_key)

        import time

        latency_list = []
        successful_requests = 0
        failed_requests = 0
        hash_operations = 0

        ipfs_start_global = time.time()
        # total_requests = len(self.verified_cid)

        for cid, aes_key in zip(self.verified_cid, self.encrypted_keys):
            t0 = time.time()  # ⏱ per-request start

            try:
                ipfs = ipfshttpclient.connect()

                encrypted_data = ipfs.cat(cid)

                enc_dict = json.loads(encrypted_data.decode())

                ciphertext = base64.b64decode(enc_dict["ciphertext"])
                nonce = base64.b64decode(enc_dict["nonce"])
                tag = base64.b64decode(enc_dict["tag"])

                cipher = AES.new(aes_key, AES.MODE_GCM, nonce=nonce)

                decrypted_data = cipher.decrypt_and_verify(ciphertext, tag)

                original_data = json.loads(decrypted_data.decode())

                print("Decrypted Data:")
                print(original_data)
                print("------------------------------------------------")

                successful_requests += 1
                latency_list.append(time.time() - t0)
                hash_operations += 2

            except Exception as e:
                failed_requests += 1

        # end_time = time.time()
        # total_time = end_time - start_time

        total_time = time.time() - ipfs_start_global

        throughput = successful_requests / total_time if total_time > 0 else 0
        latency = np.mean(latency_list) if latency_list else 0
        hash_rate = hash_operations / total_time if total_time > 0 else 0
        resource_utilization = (successful_requests / total_requests) * 100 if total_requests > 0 else 0
        transaction_conflict_rate = failed_requests / total_requests if total_requests > 0 else 0

        results = {
            "users": self.users[0],
            "throughput": throughput,
            "latency": latency,
            "hash_rate": hash_rate,
            "resource_utilization": resource_utilization,
            "transaction_conflict_rate": transaction_conflict_rate
        }

        os.makedirs("Analysis", exist_ok=True)
        np.save(f"Analysis/results_{self.users[0]}.npy", results)

        print("[✔] Performance Metrics Saved Successfully")
        print(results)
