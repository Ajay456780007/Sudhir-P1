import time

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import json
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Sub_Functions.uploading_phase import RegistrationPhase
from datetime import datetime
import ipfshttpclient
from termcolor import cprint
import base64
import hashlib
from web3 import Web3
from sklearn.preprocessing import StandardScaler
from pycoin.ecdsa import generator_secp256k1, sign, verify
import secrets
from glob import glob
from Sub_Functions.BlockChain import Blockchain
import numpy as np

ganache_url = "HTTP://127.0.0.1:7545"
web3 = Web3(Web3.HTTPProvider(ganache_url))


class Data_owner_verify:
    def __init__(self, user_data):
        self.user_data = user_data
        self.biometric_registry = {}
        self.data_stored = {}
        self.private_keys = []
        self.verified_tag = []
        self.data_registry = []
        self.updated_cid = []
        self.private_key1 = [self.user_data[l].privatekey for l in range(len(self.user_data))]
        self.sender_Address = [self.user_data[m].address for m in range(len(self.user_data))]

        self.usernames = [self.user_data[us].username for us in range(len(self.user_data))]
        self.password = [self.user_data[p].password for p in range(len(self.user_data))]

    def sha3_256Hash(self, msg):
        hashBytes = hashlib.sha3_256(msg.encode("utf8")).digest()
        return int.from_bytes(hashBytes, byteorder="big")

    def signECDSAsecp256k1(self, msg, privKey):
        msgHash = self.sha3_256Hash(msg)
        signature = sign(generator_secp256k1, privKey, msgHash)
        return signature

    def hash_biometric(self, data,smart_contract):
        # x = data.username
        x = str(data.bio)
        binary_rep = ''.join(format(ord(char), '08b') for char in x)

        device_bin = format(int(data.deviceid), '08b')

        xor_result = ''.join(
            str(int(b) ^ int(device_bin[i % len(device_bin)]))
            for i, b in enumerate(binary_rep)
        )
        hash_object = hashlib.sha256(xor_result.encode())
        H_1 = hash_object.hexdigest()

        msg1 = str(data)

        private_key = secrets.randbelow(generator_secp256k1.order())
        signature1 = self.signECDSAsecp256k1(xor_result, private_key)

        blockchain_data = hashlib.sha3_256(xor_result.encode()).hexdigest()

        bc = Blockchain(smart_contract=smart_contract)

        sender_address, sender_privatekey = Blockchain.Get_Acc_PKY_Details(1)

        bc.register_data_proof(
            data_hash=blockchain_data,
            ipfs_cid="",
            biometric_hash=H_1,
            sender_index=np.random.randint(0, 9),
            # sender_privatekey=private_key,
            contract_address=sender_address
        )
        self.data_stored[data.deviceid] = {
            "msg": msg1,
            "key": private_key,
            "signature": signature1,
            "hash": blockchain_data,
            "user": f"user{data.deviceid}"
        }
        print("============================")
        print(f"User {data.deviceid} data registered + PoA blockchain validated ✅")
        return private_key

    def getting_owners(self,smart_contract):
        for u in self.user_data:
            self.private_keys.append(self.hash_biometric(u,smart_contract))
        return self.data_stored

    def recompute_xor_biometric(self, data):
        try:
            x = str(data.bio)
            binary_rep = ''.join(format(ord(char), '08b') for char in x)

            device_bin = format(int(data.deviceid), '08b')

            xor_result = ''.join(
                str(int(b) ^ int(device_bin[i % len(device_bin)]))
                for i, b in enumerate(binary_rep)
            )
        except:
            return None
        return xor_result

    def recompute_hashes(self, xor_result):
        try:
            biometric_hash = hashlib.sha256(xor_result.encode()).hexdigest()
            blockchain_hash = hashlib.sha3_256(xor_result.encode()).hexdigest()
        except:
            return None
        return biometric_hash, blockchain_hash

    def verify_data_owner(self, data, record_id, contract, claimed_address):
        xor_result = self.recompute_xor_biometric(data)
        biometric_hash, blockchain_hash = self.recompute_hashes(xor_result)

        # Fetch on-chain record
        record = contract.functions.records(record_id).call()

        stored_owner = record[0]
        stored_data_hash = record[1]
        stored_biometric_hash = record[2]

        if stored_owner.lower() != claimed_address.lower():
            return False, "❌ Owner address mismatch"

        if stored_data_hash.hex() != blockchain_hash:
            return False, "❌ Data hash mismatch (data tampered)"

        if stored_biometric_hash.hex() != biometric_hash:
            return False, "❌ Biometric mismatch"

        return True, "✅ User verified successfully"

    def verify_signature(self, xor_result, signature, public_key):
        msg_hash = self.sha3_256Hash(xor_result)
        return verify(generator_secp256k1, public_key, msg_hash, signature)

    def data_collect(self, user):
        record = {
            "record_id": len(self.data_registry),
            "owner": user.username,
            "data": user.data
        }
        self.data_registry.append(record)
        print(f"Making the data to upload for user : {user.username}, record_id={record['record_id']}")

    def upload_data(self):

        for u in self.user_data:
            self.data_collect(u)

    def get_biometric(self, id):
        path = "SOCOFing/Real"
        bio = glob(path + '/*.BMP')
        file = bio[id]
        with open(file, "rb") as f:
            bio = f.read()
        return bio

    def verify2(self, user_data1, data2):
        for d in range(len(user_data1)):
            bio1 = str(user_data1[d].bio)

            binary_rep = ''.join(format(ord(char), '08b') for char in bio1)

            device_bin = format(int(user_data1[d].deviceid), '08b')

            xor_result = ''.join(
                str(int(b) ^ int(device_bin[i % len(device_bin)]))
                for i, b in enumerate(binary_rep)
            )
            hash_object = hashlib.sha256(xor_result.encode())
            H_1 = hash_object.hexdigest()

            private_key = data2[d]["key"]
            signature1 = self.signECDSAsecp256k1(xor_result, private_key)

            blockchain_data = hashlib.sha3_256(xor_result.encode()).hexdigest()

            if blockchain_data == data2[d]["hash"]:
                self.verified_tag.append("True")
            else:
                self.verified_tag.append("False")
        for index, m in enumerate(self.verified_tag):

            if m == "True":
                cprint(
                    f"[🎁]The Data Owner {user_data1[index].username} is verified Sucessfully and Ready to update the data to the IPFS",
                    color="green")

            else:
                cprint(" [☠]Data Owner Verification Failed .. ", color="red")

    def make_data_ready(self):
        payload_final = []
        for i in range(len(self.user_data)):
            payload = {
                "data": self.data_registry[i]["data"]
            }

            payload_final.append(payload)

        serialized_payload = [json.dumps(p, default=str).encode("utf-8") for p in payload_final]

        data_key = [get_random_bytes(32) for d in range(len(serialized_payload))]

        encrypted_payload_final = []
        for m in range(len(data_key)):
            cipher = AES.new(data_key[m], AES.MODE_GCM)
            ciphertext, tag = cipher.encrypt_and_digest(serialized_payload[m])

            encrypted_payload = {
                "ciphertext": ciphertext,
                "nonce": cipher.nonce,
                "tag": tag
            }
            encrypted_payload_final.append(encrypted_payload)

        return encrypted_payload_final, data_key

    def pack_encrypted_payload(self, enc):
        return json.dumps({
            "ciphertext": base64.b64encode(enc["ciphertext"]).decode(),
            "nonce": base64.b64encode(enc["nonce"]).decode(),
            "tag": base64.b64encode(enc["tag"]).decode()
        }).encode("utf-8")

    def UPLOAD_DATA_IPFS(self):

        data1, keys = self.make_data_ready()
        ipfs_connect = ipfshttpclient.connect()

        for enc in data1:
            packed = self.pack_encrypted_payload(enc)
            cid = ipfs_connect.add_bytes(packed)
            self.updated_cid.append(cid)

        cprint("==================================================", color="blue")
        cprint("[🔐] ALL Data Owners's Data Uploaded Sucessfully to the IPFS and the CID hash updated..",
               color="magenta")
        cprint("====================================================", color="blue")
        return data1,keys

    def accept_user_request(self, user_obj):
        """
        user_obj → contains username, deviceid, bio
        """

        start = time.time()

        # Step 1: recompute biometric hash
        xor_result = self.recompute_xor_biometric(user_obj)
        biometric_hash, blockchain_hash = self.recompute_hashes(xor_result)

        # Step 2: locate record by device id
        record = self.data_stored.get(user_obj.deviceid, None)
        if record is None:
            return None, "NO_RECORD"

        # Step 3: blockchain-level verification
        if record["hash"] != blockchain_hash:
            return None, "HASH_MISMATCH"

        # Step 4: authorized → return access bundle
        response = {
            "cid": self.updated_cid[user_obj.deviceid],
            "aes_key": record["key"],
            "owner": record["user"],
            "latency": time.time() - start
        }

        return response
