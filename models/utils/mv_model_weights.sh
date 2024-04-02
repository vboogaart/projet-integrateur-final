python export_model_checkpoint.py
mkdir -p ../../app/services/translation/model
cp -R ../data/weights/translate ../../app/services/translation/model/translate
cp ../data/weights/lid.176.bin ../../app/services/translation/model
