import gdown

PREFIX: 		str = 'https://drive.google.com/uc?id='
DATA_TO_FETCH: 	dict[str, str] = {
    'thyroid-colon-lung.csv': '1PavvKaZst12An7FiwscPgks6PFhUpjvq',
}

for output, id in DATA_TO_FETCH.items():
    gdown.download(PREFIX + id, output, quiet=False)
