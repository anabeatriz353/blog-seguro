import time
from flask import render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash
from . import admin_bp
from app.security import login_required, role_required
from data import posts, usuarios

@admin_bp.before_request
def admin_requer_login():
    rotas_publicas = ['admin.login']
    if request.endpoint not in rotas_publicas and 'usuario' not in session:
        flash('Você precisa estar logado para acessar esta página.', 'error')
        return redirect(url_for('admin.login'))

@admin_bp.route('/login', methods=['GET', 'POST'])
def login():

    if session.get('login_bloqueado_ate', 0) > time.time():
        restante = int(session['login_bloqueado_ate'] - time.time())
        flash(f'Muitas tentativas. Aguarde {restante} segundos.', 'error')
        return render_template('admin/login.html')

    if request.method == 'POST':
        nome = request.form.get('usuario', '')
        senha = request.form.get('senha', '')
        user = usuarios.get(nome)

        if user and check_password_hash(user['senha_hash'], senha):
            session.clear()
            session['usuario'] = nome
            session['papel'] = user['papel']
            flash('Login realizado com sucesso!', 'success')
            return redirect(url_for('admin.dashboard'))

        tentativas = session.get('tentativas_login', 0) + 1
        session['tentativas_login'] = tentativas

        if tentativas >= 5:
            session['login_bloqueado_ate'] = time.time() + 30  
            session['tentativas_login'] = 0
            flash('Muitas tentativas falhas. Aguarde 30 segundos.', 'error')
        else:
            flash('Usuário ou senha inválidos.', 'error')

    return render_template('admin/login.html')

@admin_bp.route('/logout')
def logout():
    session.clear()
    flash('Sessão encerrada.', 'success')
    return redirect(url_for('blog.index'))

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    return render_template('admin/dashboard.html', posts=posts)

@admin_bp.route('/novo', methods=['GET', 'POST'])
@login_required
def novo_post():
    if request.method == 'POST':
        titulo = request.form.get('titulo', '').strip()
        conteudo = request.form.get('conteudo', '').strip()

        if not titulo or not conteudo:
            flash('Título e conteúdo são obrigatórios.', 'error')
            return render_template('admin/new_post.html')

        novo_id = max([p['id'] for p in posts], default=0) + 1
        posts.append({
            'id': novo_id,
            'titulo': titulo,
            'conteudo': conteudo,
            'autor': session['usuario']
        })
        flash('Postagem criada com sucesso!', 'success')
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/new_post.html')

@admin_bp.route('/editar/<int:post_id>', methods=['GET', 'POST'])
@login_required
def editar_post(post_id):
    post = next((p for p in posts if p['id'] == post_id), None)
    if post is None:
        flash('Postagem não encontrada.', 'error')
        return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        post['titulo'] = request.form.get('titulo', '').strip()
        post['conteudo'] = request.form.get('conteudo', '').strip()
        flash('Postagem atualizada!', 'success')
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/edit_post.html', post=post)

@admin_bp.route('/deletar/<int:post_id>', methods=['POST'])
@role_required('admin')      
def deletar_post(post_id):
    global posts
    posts = [p for p in posts if p['id'] != post_id]
    flash('Postagem deletada.', 'success')
    return redirect(url_for('admin.dashboard'))