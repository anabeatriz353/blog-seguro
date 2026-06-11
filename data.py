from werkzeug.security import generate_password_hash

usuarios = {
    'admin': {
        'senha_hash': generate_password_hash('admin123'),
        'papel': 'admin'
    },
    'editor': {
        'senha_hash': generate_password_hash('editor123'),
        'papel': 'editor'
    }
}

posts = [
    {'id': 1, 'titulo': 'Primeiro Post', 'conteudo': 'Conteúdo do primeiro post.', 'autor': 'admin'},
    {'id': 2, 'titulo': 'Segundo Post',  'conteudo': 'Conteúdo do segundo post.',  'autor': 'editor'},
]