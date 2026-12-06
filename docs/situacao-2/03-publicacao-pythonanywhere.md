# Como publicar o sistema no PythonAnywhere (grátis)

O PythonAnywhere hospeda aplicações Flask gratuitamente e oferece um banco MySQL no plano gratuito. O endereço final fica assim: `https://SEU_USUARIO.pythonanywhere.com`.

Leva cerca de 20 minutos.

## 1. Criar a conta

1. Acesse https://www.pythonanywhere.com e clique em **Pricing & signup**.
2. Escolha **Create a Beginner account**, que é gratuita.
3. O nome de usuário escolhido vai aparecer no endereço do site.

## 2. Criar o banco MySQL

1. No painel do PythonAnywhere, abra a aba **Databases**.
2. Defina uma senha para o MySQL e anote. Clique em **Initialize MySQL**.
3. Em **Create a database**, digite `estoque` e clique em **Create**. O nome final será `SEU_USUARIO$estoque`.
4. Anote o **Database host**, que tem a forma `SEU_USUARIO.mysql.pythonanywhere-services.com`.

## 3. Baixar o código

1. Abra a aba **Consoles** e clique em **Bash**.
2. Rode os comandos abaixo, trocando o endereço pelo do seu repositório:

```bash
git clone https://github.com/SEU_USUARIO_GITHUB/estoque-facil.git
cd estoque-facil
python3.10 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Se a versão 3.10 não existir, use a mais nova disponível, como `python3.13`, e escolha a mesma versão no passo 4.

## 4. Criar o Web App

1. Abra a aba **Web** e clique em **Add a new web app**.
2. Escolha **Manual configuration**, não "Flask". Escolha a mesma versão do Python usada no venv.
3. Na página do web app, em **Virtualenv**, informe: `/home/SEU_USUARIO/estoque-facil/venv`
4. Em **Source code**, informe: `/home/SEU_USUARIO/estoque-facil`
5. Clique no link do **WSGI configuration file**. Apague todo o conteúdo e cole:

```python
import os
import sys

projeto = "/home/SEU_USUARIO/estoque-facil"
if projeto not in sys.path:
    sys.path.insert(0, projeto)

os.environ["APP_CONFIG"] = "producao"
os.environ["SECRET_KEY"] = "TROQUE-POR-UMA-FRASE-LONGA-E-ALEATORIA"
os.environ["DATABASE_URL"] = (
    "mysql+pymysql://SEU_USUARIO:SENHA_DO_MYSQL"
    "@SEU_USUARIO.mysql.pythonanywhere-services.com/SEU_USUARIO$estoque"
)

from wsgi import application  # noqa: E402,F401
```

6. Salve e volte para a aba **Web**. Clique no botão verde **Reload**.

## 5. Popular com dados de demonstração

No console Bash:

```bash
cd ~/estoque-facil
source venv/bin/activate
export APP_CONFIG=producao
export DATABASE_URL='mysql+pymysql://SEU_USUARIO:SENHA_DO_MYSQL@SEU_USUARIO.mysql.pythonanywhere-services.com/SEU_USUARIO$estoque'
flask --app run popular-banco
```

## 6. Testar

Abra `https://SEU_USUARIO.pythonanywhere.com` e entre com `demo@estoquefacil.com` e a senha `demo123`.

## Atualizar depois de corrigir algo

```bash
cd ~/estoque-facil && git pull
```
Depois clique em **Reload** na aba **Web**.

## Problemas comuns

| Sintoma | Solução |
|---|---|
| "Something went wrong" | Abra o **Error log** na aba Web. O erro mais comum é um caminho ou senha errados no arquivo WSGI. |
| `Access denied for user` | A senha do MySQL no `DATABASE_URL` está errada. |
| O site fica fora do ar depois de 3 meses | No plano grátis é preciso clicar em **Run until 3 months from today** na aba Web. |
