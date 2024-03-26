#to run this shell make sure your root directory is the tests folder

pip install -r requirements.txt
sh ./launch_backend.sh
sleep 30
pytest integration_tests/test_words.py
pkill -P $$
sh ./launch_backend.sh
sleep 30
pytest integration_tests/test_pdf.py
pkill -P $$
sh ./launch_backend.sh
sleep 30
pytest integration_tests/test_json.py