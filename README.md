# Blog Seguro com Flask Blueprints

Aplicação de blog desenvolvida com Flask, organizada em Blueprints e
implementando boas práticas de segurança web.

## Autor
Ana Beatriz Paulino da Silva

## Como executar

1. Clone o repositório e entre na pasta:
```bash
git clone https://github.com/anabeatriz353/blog-seguro.git
cd blog-seguro
```

2. Crie e ative o ambiente virtual:
```bash
python3 -m venv venv
source venv/Scripts/activate    # Windows (Git Bash)
# source venv/bin/activate       # Linux/Mac
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

4. Crie o arquivo `.env` baseado no `.env.example` e gere uma chave secreta:
```bash
cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```
Cole a chave gerada no campo `SECRET_KEY` do `.env`.

5. Execute a aplicação:
```bash
python main.py
```

6. Acesse no navegador:
- Blog público: http://127.0.0.1:5000/
- Login admin: http://127.0.0.1:5000/admin/login

### Usuários de teste
| Usuário | Senha      | Papel  |
|---------|-----------|--------|
| admin   | admin123  | admin  |
| editor  | editor123 | editor |

## Medidas de segurança implementadas

| Ameaça / Risco                  | Mitigação aplicada                                              |
|----------------------------------|------------------------------------------------------------------|
| Vazamento de senhas              | Hash com `werkzeug.security` (PBKDF2) — senhas nunca em texto puro |
| CSRF                              | Token próprio gerado por sessão, validado em todo POST via `before_request` |
| XSS                               | Auto-escape do Jinja2 + cookies `HttpOnly`                       |
| Roubo de cookie de sessão         | `HttpOnly`, `SameSite=Lax`, `SECRET_KEY` lida do `.env`          |
| Session fixation                  | `session.clear()` executado no login                             |
| Acesso indevido                   | `@login_required` (autenticação) e `@role_required` (autorização) |
| Segredos no código                | `SECRET_KEY` em variável de ambiente, `.env` no `.gitignore`     |
| Força bruta no login              | Bloqueio temporário após 5 tentativas falhas (30 segundos)       |

## Estrutura do projeto
blog-seguro/
├── main.py
├── config.py
├── data.py
├── app/
│   ├── init.py        # create_app() — fábrica da aplicação
│   ├── security.py         # decorators e CSRF
│   ├── blog/                # área pública
│   └── admin/                # área administrativa protegida
├── templates/
└── static/

## Mapeamento de rotas

| Rota                  | Método      | Proteção                          |
|-----------------------|-------------|-------------------------------------|
| `/`                    | GET         | Pública                              |
| `/post/<id>`           | GET         | Pública                              |
| `/admin/login`         | GET, POST   | Pública (+ CSRF, rate limit)        |
| `/admin/logout`        | GET         | —                                     |
| `/admin/dashboard`     | GET         | Login obrigatório                    |
| `/admin/novo`          | GET, POST   | Login obrigatório + CSRF             |
| `/admin/editar/<id>`   | GET, POST   | Login obrigatório + CSRF             |
| `/admin/deletar/<id>`  | POST        | Apenas admin + CSRF                  |

## Funcionalidades extras (Parte B e C)

- Autorização por papel (`admin` x `editor`): apenas admins podem deletar postagens
- `before_request` no blueprint admin centralizando a verificação de login
- Páginas customizadas para erros 403 (acesso negado) e 404 (não encontrado)
- Proteção contra força bruta: bloqueio de 30 segundos após 5 tentativas de login inválidas