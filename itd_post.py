from itd import ITDClient
from itd.post import Post
from itd.file import File

def init_client(token: str):
    ITDClient(token)

def post(name: str, age: int, bio: str, town: str | None, photo: str) -> str:
    post = Post.new(f'''
Новая анкета:

Имя: {name}
Возраст: {age}
Город: {town or 'Не указан'}
О себе: {bio}

''', attachments=File.from_path(photo))
    return post.url