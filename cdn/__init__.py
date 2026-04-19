from typing import BinaryIO
from random import randint

def save(photo: BinaryIO) -> str:
    path = f'cdn/{randint(100000, 999999)}.jpg'
    with open(path, 'wb') as fl:
        fl.write(photo.read())
    return path