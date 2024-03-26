#to run this shell make sure your root directory is the tests folder

pip install -r requirements.txt
docker-compose down -v
docker-compose up --build
pytest test_words.py