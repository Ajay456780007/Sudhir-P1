# with open(
#         "Bio_metric_verification_dataset/Fingerprint_dataset/IRIS and FINGERPRINT DATASET/1/Fingerprint/1__M_Left_index_finger.BMP",
#         "rb") as f:
#     img_bytes = f.read()
# print(type(img_bytes))

import time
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

from Sub_Functions.BlockChain import Blockchain
import numpy as np


def pack_encrypted_payload(enc):
    return json.dumps({
        "ciphertext": base64.b64encode(enc["ciphertext"]).decode(),
        "nonce": base64.b64encode(enc["nonce"]).decode(),
        "tag": base64.b64encode(enc["tag"]).decode()
    }).encode("utf-8")


print("=====================================")
cprint("[🎆] Data Owner Starts Submitting data...")
print("======================================")

user_data = RegistrationPhase(no_users=10, stations=5, data_path="Data/data.csv")()

private_key1 = [user_data[l].privatekey for l in range(len(user_data))]
sender_Address = [user_data[m].address for m in range(len(user_data))]

usernames = [user_data[us].username for us in range(len(user_data))]
password = [user_data[p].password for p in range(len(user_data))]

# This acts like "blockchain storage"
biometric_registry = {}

ganache_url = "HTTP://127.0.0.1:7545"
web3 = Web3(Web3.HTTPProvider(ganache_url))


def sha3_256Hash(msg):
    hashBytes = hashlib.sha3_256(msg.encode("utf8")).digest()
    return int.from_bytes(hashBytes, byteorder="big")


def signECDSAsecp256k1(msg, privKey):
    msgHash = sha3_256Hash(msg)
    signature = sign(generator_secp256k1, privKey, msgHash)
    return signature


data_stored = {}

private_keys = []


def hash_biometric(data):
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
    signature1 = signECDSAsecp256k1(xor_result, private_key)

    blockchain_data = hashlib.sha3_256(xor_result.encode()).hexdigest()

    bc = Blockchain(smart_contract='proof_of_Authority')

    sender_address, sender_privatekey = Blockchain.Get_Acc_PKY_Details(1)

    bc.register_data_proof(
        data_hash=blockchain_data,
        ipfs_cid="",
        biometric_hash=H_1,
        sender_index=np.random.randint(0, 9),
        # sender_privatekey=private_key,
        contract_address=sender_address
    )
    data_stored[data.deviceid] = {
        "msg": msg1,
        "key": private_key,
        "signature": signature1,
        "hash": blockchain_data,
        "user": f"user{data.deviceid}"
    }
    print("============================")
    print(f"User {data.deviceid} data registered + PoA blockchain validated ✅")
    return private_key


# Register all users (identity only)
for u in user_data:
    private_keys.append(hash_biometric(u))


def recompute_xor_biometric(data):
    x = str(data.bio)
    binary_rep = ''.join(format(ord(char), '08b') for char in x)

    device_bin = format(int(data.deviceid), '08b')

    xor_result = ''.join(
        str(int(b) ^ int(device_bin[i % len(device_bin)]))
        for i, b in enumerate(binary_rep)
    )
    return xor_result


def recompute_hashes(xor_result):
    biometric_hash = hashlib.sha256(xor_result.encode()).hexdigest()
    blockchain_hash = hashlib.sha3_256(xor_result.encode()).hexdigest()
    return biometric_hash, blockchain_hash


def verify_data_owner(data, record_id, contract, claimed_address):
    xor_result = recompute_xor_biometric(data)
    biometric_hash, blockchain_hash = recompute_hashes(xor_result)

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


def verify_signature(xor_result, signature, public_key):
    msg_hash = sha3_256Hash(xor_result)
    return verify(generator_secp256k1, public_key, msg_hash, signature)


# This acts like blockchain data storage
data_registry = []


def upload_data(user):
    record = {
        "record_id": len(data_registry),
        "owner": user.username,
        "data": user.data
    }
    data_registry.append(record)
    print(f"Data uploaded by {user.username}, record_id={record['record_id']}")


for u in user_data:
    upload_data(u)

verified_tag = []


def verify2(user_data, data2):
    for d in range(len(user_data)):
        bio1 = str(user_data[d].bio)

        binary_rep = ''.join(format(ord(char), '08b') for char in bio1)

        device_bin = format(int(user_data[d].deviceid), '08b')

        xor_result = ''.join(
            str(int(b) ^ int(device_bin[i % len(device_bin)]))
            for i, b in enumerate(binary_rep)
        )
        hash_object = hashlib.sha256(xor_result.encode())
        H_1 = hash_object.hexdigest()

        private_key = data2[d]["key"]
        signature1 = signECDSAsecp256k1(xor_result, private_key)

        blockchain_data = hashlib.sha3_256(xor_result.encode()).hexdigest()

        if blockchain_data == data2[d]["hash"]:
            verified_tag.append("True")
        else:
            verified_tag.append("False")


def verify_user(username, live_bio):
    live_hash = hash_biometric(live_bio)
    stored_hash = biometric_registry.get(username)

    print("Generated Hash", live_hash)
    print("Stored Hash", stored_hash)

    return live_hash == stored_hash


def access_data(requester, record_id):
    print("\nAccess request:")
    print("Requester:", requester.username)
    print("Requested record:", record_id)

    # 1️⃣ Verify biometric
    if not verify_user(requester.username, requester):
        print(" Biometric verification failed")
        return

    print("✅ Biometric verified")

    # 2️⃣ Get data record
    record = data_registry[record_id]

    # 3️⃣ Check ownership
    if record["owner"] != requester.username:
        print("Access denied (not owner)")
        return

    print("✅ Access granted")
    print("📄 Data:", record["data"])


# now i need to encrypt the data after the biometric is verified ,
payload_final = []
for i in range(len(user_data)):
    payload = {
        "data": data_registry[i]["data"]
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

ipfs_connect = ipfshttpclient.connect()

added = []
for enc in encrypted_payload_final:
    packed = pack_encrypted_payload(enc)
    cid = ipfs_connect.add_bytes(packed)
    added.append(cid)

print(user_data)
