import io, zipfile, pathlib, urllib.request
URL='https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797832535136-tomato_ads_v1.zip'
pathlib.Path('data').mkdir(exist_ok=True)
z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(URL).read()))
for n in z.namelist():
    p=pathlib.PurePosixPath(n)
    if p.suffix=='.csv' and not p.name.startswith('.'): pathlib.Path('data',p.name).write_bytes(z.read(n))
