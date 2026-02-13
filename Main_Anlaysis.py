from Sub_Functions.Analysis import Analysis

num_users = [50, 100, 150, 200, 250]
smart_contract = ["Proof_of_Authority", "Proof_of_Work", "Proof_of_Burn", "Proof_of_Time", "Proof_of_Capacity",
                  "Proof_of_Stake", "Federated_Privacy_PoA"]

for j in smart_contract:
    for i in range(len(num_users)):
        US_Analysis = Analysis()

        US_Analysis.User_Analysis(num_users[i],smart_contract=j)

