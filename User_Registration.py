import base64
import hashlib
import json
import secrets
import string
import random
import time
from glob import glob

import ipfshttpclient
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from Crypto.Cipher import AES
from pycoin.ecdsa import sign, generator_secp256k1

from Sub_Functions.BlockChain import Blockchain


class User_Registration:
    def __init__(self):
        self.no_of_users = 250
        self.key_length = 24
        self.user_names = []
        self.passwords = []
        self.address = []
        self.biometric = []
        self.user_data = []
        self.biometric_key = []

    def get_username(self):
        # Generate a random username consisting of lowercase letters and digits
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=self.key_length))

    def get_password(self):
        # Generate a random password consisting of uppercase letters and digits
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=self.key_length))

    def get_address(self):
        # Generate a random 40-character hexadecimal string
        return '0x' + ''.join(random.choices('0123456789abcdef', k=40))

    def get_user_details(self):

        for i in range(self.no_of_users):
            user1 = self.get_username()
            password1 = self.get_password()
            address1 = self.get_address()
            biometric = self.get_biometric(i)

            self.user_names.append(user1)
            self.passwords.append(password1)
            self.address.append(address1)
            self.biometric.append(biometric)

    def get_biometric(self, id):
        path = "SOCOFing/Real"
        bio = glob(path + '/*.BMP')
        file = bio[id]
        with open(file, "rb") as f:
            bio = f.read()
        return bio

    def sha3_256Hash(self, msg):
        hashBytes = hashlib.sha3_256(msg.encode("utf8")).digest()
        return int.from_bytes(hashBytes, byteorder="big")

    def signECDSAsecp256k1(self, msg, privKey):
        msgHash = self.sha3_256Hash(msg)
        signature = sign(generator_secp256k1, privKey, msgHash)
        return signature

    def hash_biometric(self, data, id):

        # Directly hash biometric bytes (no conversion needed)
        H_1 = hashlib.sha256(data).hexdigest()

        private_key = secrets.randbelow(generator_secp256k1.order())
        signature1 = self.signECDSAsecp256k1(H_1, private_key)

        blockchain_data = hashlib.sha3_256(data).hexdigest()

        bc = Blockchain(smart_contract='proof_of_Authority')

        sender_address, sender_privatekey = Blockchain.Get_Acc_PKY_Details(1)

        bc.register_data_proof(
            data_hash=blockchain_data,
            ipfs_cid="",
            biometric_hash=H_1,
            sender_index=np.random.randint(0, 9),
            contract_address=sender_address
        )

        print(f"User {id} data registered + PoA blockchain validated ✅")

        return private_key

    def Registering_users(self):

        for m in range(self.no_of_users):
            self.biometric_key.append(self.hash_biometric(self.biometric[m], m))

    def setting_user_data(self):
        self.user_data = []

        for i in range(len(self.user_names)):
            self.user_data.append({
                "username": self.user_names[i],
                "password": self.passwords[i],
                "biometric": self.biometric[i],
                "address": self.address[i],
                "key": self.biometric_key
            })

    def send_request1(self, n_users):
        self.setting_user_data()
        accessed_data = []
        metrics = {
            "latency": [],
            "hash_ops": 0,
            "conflicts": 0,
            "sucess": 0
        }

        start_time = time.time()
        requests = []
        for i in range(n_users):
            data_owner_id = np.random.randint(0, 49)
            tag = "request"
            success = "1"
            username = self.user_names[i]
            password = self.passwords[i]
            biometric = self.biometric[i]
            address = self.address[i]

            request_tag = {
                "data_owner_id": data_owner_id,
                "tag": tag,
                "success": success,
                "username": username,
                "password": password,
                "biometric": biometric,
                "address": address
            }
            requests.append(request_tag)

        return self.user_data, requests

    def send_requests(self, n_users, data_owner_obj):

        assert n_users <= self.no_of_users

        access_data = []
        metrics = {
            "latency": [],
            "hash_ops": 0,
            "conflicts": 0,
            "success": 0
        }

        start_time = time.time()

        for i in range(n_users):
            user = self.user_data[i]

            # -------- SERVER VERIFICATION --------
            server_start = time.time()

            # username/password check
            if self.user_names[i] != user.username or self.passwords[i] != user.password:
                metrics["conflicts"] += 1
                continue

            # -------- ROUTING BASED ON DEVICE ID --------
            response, status = data_owner_obj.accept_user_request(user)

            if status != "AUTHORIZED":
                metrics["conflicts"] += 1
                continue

            # -------- IPFS FETCH --------
            ipfs = ipfshttpclient.connect()
            encrypted_data = ipfs.cat(response["cid"])

            # -------- DECRYPT --------
            enc = json.loads(encrypted_data.decode())
            cipher = AES.new(
                response["aes_key"],
                AES.MODE_GCM,
                nonce=base64.b64decode(enc["nonce"])
            )

            plaintext = cipher.decrypt_and_verify(
                base64.b64decode(enc["ciphertext"]),
                base64.b64decode(enc["tag"])
            )

            access_data.append(json.loads(plaintext.decode()))
            metrics["latency"].append(time.time() - server_start)
            metrics["hash_ops"] += 2
            metrics["success"] += 1

        total_time = time.time() - start_time

        return access_data, metrics, total_time

