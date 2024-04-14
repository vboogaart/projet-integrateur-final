MODEL_NAME=biobert-pub-v6-combined-syn
mkdir -p ../../app/services/inference/model
cp -R ../data/weights/$MODEL_NAME/ ../../app/services/inference/model

mkdir -p ../../app/services/translation/model
cp -R ../data/weights/translate ../../app/services/translation/model/translate
cp ../data/weights/lid.176.bin ../../app/services/translation/model