import json
from termcolor import cprint
from web3 import Web3
from web3.middleware import geth_poa_middleware

ganache_url = "HTTP://127.0.0.1:7545"
web3 = Web3(Web3.HTTPProvider(ganache_url))


class Blockchain:
    def __init__(self, smart_contract=None):
        self.smart_contract = smart_contract

    @staticmethod
    def Get_Acc_PKY_Details(index):

        if index == 1:
            address = '0xBc7632E3EE6002a0fce39dDEf31451037EDa1aEb'
            prikey = '0xe76ca6d66488766819d8b8c67f7295a219ee6f340afebec9ce2d4ccec61c2ad0'

        elif index == 2:
            address = '0x00F406103003CBBcee8ae24925370Ea4Fb16bc7C'
            prikey = '0x6a936ed4c7032ed298c465275f2bb76521736a03ca92a89b3cfc2fd07b7428a9'

        elif index == 3:
            address = '0x57cCE74Fdc1C9DC8352332e8a222486b993bEF16'
            prikey = '0x544bf2a397e881c1845affc9aad44300068dd48263152df207f95218a0fd59f2'

        elif index == 4:
            address = '0xD20B16C3Ee9Daf9ff70Eb19c8546b70Cf835f3E2'
            prikey = '0x66d7b7bb8c0bfa1b1e48260adaad4b5b84501deeb5599ab5c45121646d401c50'

        elif index == 5:
            address = '0x88E7Ee76A4af86A994f2c52CAC1017908c1E0c3F'
            prikey = '0xcff9d202e6926a9c7616096749012d76b84b9aa10a794145c07e5b407a3e8b6f'

        elif index == 6:
            address = '0xFa236Db14BE209bEd88C90a7dD3c25618E1D60bC'
            prikey = '0x7150f233d6f2850a6134589aacabebfed5987b6efda17d497d533152768484ac'

        elif index == 7:
            address = '0x38c56449973f063f757e9EF3b851E6b1A8788488'
            prikey = '0x3d13652abde6e2dbaf5438a8ad8ae64ee41b87554909ffc55e78c2b05aa35833'

        elif index == 8:
            address = '0xC3255d23aaAC28C5b574f82fB92584b5D26459b3'
            prikey = '0xf78767dcdd86733af04a36f390d3ba77e8e8a177ecf2df17ba44ec5307cba239'

        elif index == 9:
            address = '0xE5fbC4F439877c2c746d0Da289BCCf61be3AAF17'
            prikey = '0xf865b6823f12dae7035260ec25b50f073667de14e6bab3806b593daa729fb839'

        else:
            address = '0xb5d85aF798F0a6A6D0993bAFD93f376a8aC1f2D6'
            prikey = '0xf413654fde728c83f9a11a46f7fcae1213e4b409ce8eb53ec447e57adfd775da'

        return [address, prikey]

    def print_details(self, transaction_hash):
        tx_receipt = web3.eth.waitForTransactionReceipt(transaction_hash)
        transaction_time = self.get_transaction_time(transaction_hash)
        cprint(f" [✅] Transaction successful. Transaction hash: {tx_receipt.transactionHash.hex()} ", color="grey",
               on_color="on_green")
        cprint(f" [⚠️] Transaction Details: ", color="grey", on_color="on_magenta")
        cprint(f" [❗] Transaction Time: {transaction_time} milliseconds ", color='blue')
        cprint(f" [❗] Hash: {tx_receipt.transactionHash.hex()} ", color='blue')
        cprint(f" [❗] Block Number: {tx_receipt.blockNumber} ", color='blue')
        cprint(f" [❗] Block Hash: {tx_receipt.blockHash.hex()} ", color='blue')
        cprint(f" [❗] From: {tx_receipt['from']} ", color='blue')
        cprint(f" [❗] To: {tx_receipt.to} ", color='blue')
        cprint(f" [❗] Gas Used: {tx_receipt.gasUsed} ", color='blue')
        cprint(f" [❗] Cumulative Gas Used: {tx_receipt.cumulativeGasUsed} ", color='blue')
        if tx_receipt.status == 1:
            cprint(f" [❗] Status: Success ", color='blue')

        else:
            cprint(f" [❗] Status: Failure ", color='blue')

    @staticmethod
    def get_transaction_details(transaction_hash):
        transaction = web3.eth.getTransaction(transaction_hash)
        receipt = web3.eth.getTransactionReceipt(transaction_hash)

        gas_used = receipt['gasUsed']
        block_number = receipt['blockNumber']
        block_timestamp = web3.eth.getBlock(block_number).timestamp

        return {
            'gas_used': gas_used,
            'block_number': block_number,
            'block_timestamp': block_timestamp
        }

    @staticmethod
    def get_transaction_time(transaction_hash):
        transaction = web3.eth.getTransaction(transaction_hash)
        receipt = web3.eth.getTransactionReceipt(transaction_hash)

        block_number = receipt['blockNumber']
        block_timestamp = web3.eth.getBlock(block_number).timestamp
        print(block_timestamp)

        previous_block_number = block_number - 1
        previous_block_timestamp = web3.eth.getBlock(previous_block_number).timestamp
        print(previous_block_timestamp)
        transaction_time = block_timestamp - previous_block_timestamp
        return transaction_time


    def approve_data(
            self,
            record_id,
            authority_address,
            authority_privatekey,
            contract_address
    ):

        if self.smart_contract == "Federated_Privacy_PoA":
            with open('SmartContract/build/contracts/FederatedPrivacyPoA.json', 'r') as f:
                contract_abi = json.load(f)['abi']

            web3 = Web3(Web3.HTTPProvider(ganache_url))
            web3.middleware_onion.inject(geth_poa_middleware, layer=0)

            contract = web3.eth.contract(
                address=contract_address,
                abi=contract_abi
            )

            print("Functions in ABI:")
            for f in contract.abi:
                if f["type"] == "function":
                    print(" -", f["name"])

            nonce = web3.eth.getTransactionCount(authority_address)

            tx = contract.functions.approveData(record_id).buildTransaction({
                'from': authority_address,
                'nonce': nonce,
                'gas': 2000000,
                'gasPrice': web3.toWei('20', 'gwei')
            })

            signed_tx = web3.eth.account.sign_transaction(tx, authority_privatekey)
            tx_hash = web3.eth.sendRawTransaction(signed_tx.rawTransaction)

            web3.eth.waitForTransactionReceipt(tx_hash)

            return tx_hash.hex()


        elif self.smart_contract == "Proof_of_Work":
            with open('SmartContract/build/contracts/ProofOfWork.json', 'r') as f:
                contract_abi = json.load(f)['abi']

            web3 = Web3(Web3.HTTPProvider(ganache_url))
            web3.middleware_onion.inject(geth_poa_middleware, layer=0)

            contract = web3.eth.contract(
                address=contract_address,
                abi=contract_abi
            )

            print("Functions in ABI:")
            for f in contract.abi:
                if f["type"] == "function":
                    print(" -", f["name"])

            nonce = web3.eth.getTransactionCount(authority_address)

            tx = contract.functions.approveData(record_id).buildTransaction({
                'from': authority_address,
                'nonce': nonce,
                'gas': 2000000,
                'gasPrice': web3.toWei('20', 'gwei')
            })

            signed_tx = web3.eth.account.sign_transaction(tx, authority_privatekey)
            tx_hash = web3.eth.sendRawTransaction(signed_tx.rawTransaction)

            web3.eth.waitForTransactionReceipt(tx_hash)

            return tx_hash.hex()

        elif self.smart_contract == "Proof_of_Burn":

            with open('SmartContract/build/contracts/ProofOfWork.json', 'r') as f:
                contract_abi = json.load(f)['abi']

            web3 = Web3(Web3.HTTPProvider(ganache_url))
            web3.middleware_onion.inject(geth_poa_middleware, layer=0)

            contract = web3.eth.contract(
                address=contract_address,
                abi=contract_abi
            )

            print("Functions in ABI:")
            for f in contract.abi:
                if f["type"] == "function":
                    print(" -", f["name"])

            nonce = web3.eth.getTransactionCount(authority_address)

            tx = contract.functions.approveData(record_id).buildTransaction({
                'from': authority_address,
                'nonce': nonce,
                'gas': 2000000,
                'gasPrice': web3.toWei('20', 'gwei')
            })

            signed_tx = web3.eth.account.sign_transaction(tx, authority_privatekey)
            tx_hash = web3.eth.sendRawTransaction(signed_tx.rawTransaction)

            web3.eth.waitForTransactionReceipt(tx_hash)

            return tx_hash.hex()

        elif self.smart_contract == "Proof_of_Stake":

            with open('SmartContract/build/contracts/ProofOfWork.json', 'r') as f:
                contract_abi = json.load(f)['abi']

            web3 = Web3(Web3.HTTPProvider(ganache_url))
            web3.middleware_onion.inject(geth_poa_middleware, layer=0)

            contract = web3.eth.contract(
                address=contract_address,
                abi=contract_abi
            )

            print("Functions in ABI:")
            for f in contract.abi:
                if f["type"] == "function":
                    print(" -", f["name"])

            nonce = web3.eth.getTransactionCount(authority_address)

            tx = contract.functions.approveData(record_id).buildTransaction({
                'from': authority_address,
                'nonce': nonce,
                'gas': 2000000,
                'gasPrice': web3.toWei('20', 'gwei')
            })

            signed_tx = web3.eth.account.sign_transaction(tx, authority_privatekey)
            tx_hash = web3.eth.sendRawTransaction(signed_tx.rawTransaction)

            web3.eth.waitForTransactionReceipt(tx_hash)

            return tx_hash.hex()

        elif self.smart_contract == "Proof_of_Time":

            with open('SmartContract/build/contracts/ProofOfWork.json', 'r') as f:
                contract_abi = json.load(f)['abi']

            web3 = Web3(Web3.HTTPProvider(ganache_url))
            web3.middleware_onion.inject(geth_poa_middleware, layer=0)

            contract = web3.eth.contract(
                address=contract_address,
                abi=contract_abi
            )

            print("Functions in ABI:")
            for f in contract.abi:
                if f["type"] == "function":
                    print(" -", f["name"])

            nonce = web3.eth.getTransactionCount(authority_address)

            tx = contract.functions.approveData(record_id).buildTransaction({
                'from': authority_address,
                'nonce': nonce,
                'gas': 2000000,
                'gasPrice': web3.toWei('20', 'gwei')
            })

            signed_tx = web3.eth.account.sign_transaction(tx, authority_privatekey)
            tx_hash = web3.eth.sendRawTransaction(signed_tx.rawTransaction)

            web3.eth.waitForTransactionReceipt(tx_hash)

            return tx_hash.hex()

        elif self.smart_contract == "Proof_of_Capacity":

            with open('SmartContract/build/contracts/ProofOfWork.json', 'r') as f:
                contract_abi = json.load(f)['abi']

            web3 = Web3(Web3.HTTPProvider(ganache_url))
            web3.middleware_onion.inject(geth_poa_middleware, layer=0)

            contract = web3.eth.contract(
                address=contract_address,
                abi=contract_abi
            )

            print("Functions in ABI:")
            for f in contract.abi:
                if f["type"] == "function":
                    print(" -", f["name"])

            nonce = web3.eth.getTransactionCount(authority_address)

            tx = contract.functions.approveData(record_id).buildTransaction({
                'from': authority_address,
                'nonce': nonce,
                'gas': 2000000,
                'gasPrice': web3.toWei('20', 'gwei')
            })

            signed_tx = web3.eth.account.sign_transaction(tx, authority_privatekey)
            tx_hash = web3.eth.sendRawTransaction(signed_tx.rawTransaction)

            web3.eth.waitForTransactionReceipt(tx_hash)

            return tx_hash.hex()

        elif self.smart_contract == "Proof_of_Authority":

            with open('SmartContract/build/contracts/ProofOfWork.json', 'r') as f:
                contract_abi = json.load(f)['abi']

            web3 = Web3(Web3.HTTPProvider(ganache_url))
            web3.middleware_onion.inject(geth_poa_middleware, layer=0)

            contract = web3.eth.contract(
                address=contract_address,
                abi=contract_abi
            )

            print("Functions in ABI:")
            for f in contract.abi:
                if f["type"] == "function":
                    print(" -", f["name"])

            nonce = web3.eth.getTransactionCount(authority_address)

            tx = contract.functions.approveData(record_id).buildTransaction({
                'from': authority_address,
                'nonce': nonce,
                'gas': 2000000,
                'gasPrice': web3.toWei('20', 'gwei')
            })

            signed_tx = web3.eth.account.sign_transaction(tx, authority_privatekey)
            tx_hash = web3.eth.sendRawTransaction(signed_tx.rawTransaction)

            web3.eth.waitForTransactionReceipt(tx_hash)

            return tx_hash.hex()

    def register_data_proof(
            self,
            data_hash,
            ipfs_cid,
            biometric_hash,
            sender_index,
            contract_address
    ):
        if self.smart_contract == "Proof_of_Authority":
            with open('SmartContract/build/contracts/FederatedPrivacyPoA.json', 'r') as f:
                contract_abi = json.load(f)['abi']

            web3 = Web3(Web3.HTTPProvider(ganache_url))
            web3.middleware_onion.inject(geth_poa_middleware, layer=0)

            contract = web3.eth.contract(
                address=contract_address,
                abi=contract_abi
            )

            # ✅ Get sender from Ganache
            sender_address, sender_privatekey = self.Get_Acc_PKY_Details(sender_index)

            nonce = web3.eth.getTransactionCount(sender_address)

            tx = contract.functions.registerData(
                Web3.toBytes(hexstr=data_hash),
                ipfs_cid,
                Web3.toBytes(hexstr=biometric_hash)
            ).buildTransaction({
                'from': sender_address,
                'nonce': nonce,
                'gas': 3000000,
                'gasPrice': web3.toWei('20', 'gwei'),
                'chainId': 1337
            })

            signed_tx = web3.eth.account.sign_transaction(tx, sender_privatekey)
            tx_hash = web3.eth.sendRawTransaction(signed_tx.rawTransaction)

            receipt = web3.eth.waitForTransactionReceipt(tx_hash)

            self.print_details(tx_hash)

            return receipt
        elif self.smart_contract == "Proof_of_Work":
            with open('SmartContract/build/contracts/ProofOfWork.json', 'r') as f:
                contract_abi = json.load(f)['abi']

            web3 = Web3(Web3.HTTPProvider(ganache_url))
            web3.middleware_onion.inject(geth_poa_middleware, layer=0)

            contract = web3.eth.contract(
                address=contract_address,
                abi=contract_abi
            )

            # ✅ Get sender from Ganache
            sender_address, sender_privatekey = self.Get_Acc_PKY_Details(sender_index)

            nonce = web3.eth.getTransactionCount(sender_address)

            tx = contract.functions.registerData(
                Web3.toBytes(hexstr=data_hash),
                ipfs_cid,
                Web3.toBytes(hexstr=biometric_hash)
            ).buildTransaction({
                'from': sender_address,
                'nonce': nonce,
                'gas': 3000000,
                'gasPrice': web3.toWei('20', 'gwei'),
                'chainId': 1337
            })

            signed_tx = web3.eth.account.sign_transaction(tx, sender_privatekey)
            tx_hash = web3.eth.sendRawTransaction(signed_tx.rawTransaction)

            receipt = web3.eth.waitForTransactionReceipt(tx_hash)

            self.print_details(tx_hash)

            return receipt

        elif self.smart_contract == "Proof_of_Stake":

            with open('SmartContract/build/contracts/ProofOfWork.json', 'r') as f:
                contract_abi = json.load(f)['abi']

            web3 = Web3(Web3.HTTPProvider(ganache_url))
            web3.middleware_onion.inject(geth_poa_middleware, layer=0)

            contract = web3.eth.contract(
                address=contract_address,
                abi=contract_abi
            )

            # ✅ Get sender from Ganache
            sender_address, sender_privatekey = self.Get_Acc_PKY_Details(sender_index)

            nonce = web3.eth.getTransactionCount(sender_address)

            tx = contract.functions.registerData(
                Web3.toBytes(hexstr=data_hash),
                ipfs_cid,
                Web3.toBytes(hexstr=biometric_hash)
            ).buildTransaction({
                'from': sender_address,
                'nonce': nonce,
                'gas': 3000000,
                'gasPrice': web3.toWei('20', 'gwei'),
                'chainId': 1337
            })

            signed_tx = web3.eth.account.sign_transaction(tx, sender_privatekey)
            tx_hash = web3.eth.sendRawTransaction(signed_tx.rawTransaction)

            receipt = web3.eth.waitForTransactionReceipt(tx_hash)

            self.print_details(tx_hash)

            return receipt


        elif self.smart_contract == "Proof_of_Time":

            with open('SmartContract/build/contracts/ProofOfWork.json', 'r') as f:
                contract_abi = json.load(f)['abi']

            web3 = Web3(Web3.HTTPProvider(ganache_url))
            web3.middleware_onion.inject(geth_poa_middleware, layer=0)

            contract = web3.eth.contract(
                address=contract_address,
                abi=contract_abi
            )

            # ✅ Get sender from Ganache
            sender_address, sender_privatekey = self.Get_Acc_PKY_Details(sender_index)

            nonce = web3.eth.getTransactionCount(sender_address)

            tx = contract.functions.registerData(
                Web3.toBytes(hexstr=data_hash),
                ipfs_cid,
                Web3.toBytes(hexstr=biometric_hash)
            ).buildTransaction({
                'from': sender_address,
                'nonce': nonce,
                'gas': 3000000,
                'gasPrice': web3.toWei('20', 'gwei'),
                'chainId': 1337
            })

            signed_tx = web3.eth.account.sign_transaction(tx, sender_privatekey)
            tx_hash = web3.eth.sendRawTransaction(signed_tx.rawTransaction)

            receipt = web3.eth.waitForTransactionReceipt(tx_hash)

            self.print_details(tx_hash)

            return receipt



        elif self.smart_contract == "Proof_of_Capacity":

            with open('SmartContract/build/contracts/ProofOfWork.json', 'r') as f:
                contract_abi = json.load(f)['abi']

            web3 = Web3(Web3.HTTPProvider(ganache_url))
            web3.middleware_onion.inject(geth_poa_middleware, layer=0)

            contract = web3.eth.contract(
                address=contract_address,
                abi=contract_abi
            )

            # ✅ Get sender from Ganache
            sender_address, sender_privatekey = self.Get_Acc_PKY_Details(sender_index)

            nonce = web3.eth.getTransactionCount(sender_address)

            tx = contract.functions.registerData(
                Web3.toBytes(hexstr=data_hash),
                ipfs_cid,
                Web3.toBytes(hexstr=biometric_hash)
            ).buildTransaction({
                'from': sender_address,
                'nonce': nonce,
                'gas': 3000000,
                'gasPrice': web3.toWei('20', 'gwei'),
                'chainId': 1337
            })

            signed_tx = web3.eth.account.sign_transaction(tx, sender_privatekey)
            tx_hash = web3.eth.sendRawTransaction(signed_tx.rawTransaction)

            receipt = web3.eth.waitForTransactionReceipt(tx_hash)

            self.print_details(tx_hash)

            return receipt



        elif self.smart_contract == "Proof_of_Authority":

            with open('SmartContract/build/contracts/ProofOfWork.json', 'r') as f:
                contract_abi = json.load(f)['abi']

            web3 = Web3(Web3.HTTPProvider(ganache_url))
            web3.middleware_onion.inject(geth_poa_middleware, layer=0)

            contract = web3.eth.contract(
                address=contract_address,
                abi=contract_abi
            )

            # ✅ Get sender from Ganache
            sender_address, sender_privatekey = self.Get_Acc_PKY_Details(sender_index)

            nonce = web3.eth.getTransactionCount(sender_address)

            tx = contract.functions.registerData(
                Web3.toBytes(hexstr=data_hash),
                ipfs_cid,
                Web3.toBytes(hexstr=biometric_hash)
            ).buildTransaction({
                'from': sender_address,
                'nonce': nonce,
                'gas': 3000000,
                'gasPrice': web3.toWei('20', 'gwei'),
                'chainId': 1337
            })

            signed_tx = web3.eth.account.sign_transaction(tx, sender_privatekey)
            tx_hash = web3.eth.sendRawTransaction(signed_tx.rawTransaction)

            receipt = web3.eth.waitForTransactionReceipt(tx_hash)

            self.print_details(tx_hash)

            return receipt
