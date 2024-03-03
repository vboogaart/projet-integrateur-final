// Intialized the mongo db with the users collection
db = db.getSiblingDB('auth');
db.createCollection('users');

db.users.insertMany([{"username": "brainInnov", "password": "test", "role": 2}, 
                     {"username": "healthAgent", "password": "test", "role": 1},
                     {"username": "Alice_BrainInnov", "password": "test", "role": 2},
                     {"username": "Bob_BrainInnov", "password": "test", "role": 2},
                     {"username": "Charles_Agent_Santé", "password": "test", "role": 1},
                     {"username": "Derek_Agent_Santé", "password": "test", "role": 1},
                    ])

print("[MONGO-auth] Db created successfully")