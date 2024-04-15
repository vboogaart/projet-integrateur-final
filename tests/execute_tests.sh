#to run this shell make sure your root directory is the tests folder
#Also make sure .env are populated with the same values as the docker-compose 
#!/bin/bash
[ ! -f .env ] || export $(grep -v '^#' .env | xargs)
pip install -r requirements.txt

# Tests for integration
cd ../app
(sh ../tests/launch_backend.sh) &
sleep 60
cd ../tests
pytest  ./integration_tests
pkill -P $$
cd ../app
docker-compose down -v

# Tests for data integrity
cd ../app
(sh ../tests/launch_backend.sh) &
sleep 60
cd ../tests
pytest  ./data_integrity_tests
pkill -P $$
cd ../app
docker-compose down -v