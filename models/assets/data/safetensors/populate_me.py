import gdown

PREFIX: 		str = 'https://drive.google.com/uc?id='
DATA_TO_FETCH: 	dict[str, str] = {
    'lid.176.bin': '1Xwc8NpgOoDoSt7KQor9OuiznqYRpeZd-',
}

for output, id in DATA_TO_FETCH.items():
    gdown.download(PREFIX + id, output, quiet=False)
