import gdown

PREFIX: str = 'https://drive.google.com/uc?id='

DATA_TO_FETCH: 	dict[str, str] = {
    'translate.zip': '1Q8scc0tC1QbzxWkDRy9hfMn5eX5S76gf',
}

for output, id in DATA_TO_FETCH.items():
    gdown.download(PREFIX + id, output, quiet=False)
