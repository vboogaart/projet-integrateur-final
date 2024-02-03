// Intialized the mongo db with the users collection
db = db.getSiblingDB('auth');
db.createCollection('users');

db.users.insertMany([{"username": "brainInnov", "password": "test", "role": 2}, 
                     {"username": "health", "password": "test", "role": 1}])

print("[MONGO-auth] Db created successfully")