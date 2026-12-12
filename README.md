# FLORA VIDEO AI — 0.2

Estúdio web em React + TypeScript (Vite) com API Python FastAPI. O núcleo SQLite e FFprobe da primeira fase foi mantido. A interface antiga Streamlit permanece em app.py, com dependências separadas; não é necessária para a nova aplicação.

## Executar no GitHub Codespaces

Crie um Codespace na branch main pelo botão Code > Codespaces. O devcontainer instala Python, Node 22, FFmpeg, dependências e compila o frontend. No terminal:

```bash
read -rsp 'Defina uma senha forte (12+ caracteres): ' FLORA_PASSWORD; echo
export FLORA_PASSWORD
python -m uvicorn flora.api:app --host 0.0.0.0 --port 8000
```

Na aba Ports, mantenha 8000 como Private e abra a URL HTTPS. O navegador solicitará usuário `flora` e a senha definida. Opcionalmente defina FLORA_USER. Não use uma porta pública. O serviço falha fechado sem senha de pelo menos 12 caracteres. Basic Auth é destinado a ambiente privado HTTPS, de usuário único, não a uma implantação pública/multiusuário.

## Executar localmente

Instale Python 3.11+, Node 22.12+ e FFmpeg/FFprobe. Em um terminal Bash:

```bash
python -m pip install -r requirements-dev.txt
(cd frontend && npm install && npm run build)
read -rsp 'Senha: ' FLORA_PASSWORD; echo
export FLORA_PASSWORD
python -m uvicorn flora.api:app --host 127.0.0.1 --port 8000
```

Acesse http://127.0.0.1:8000. O frontend compilado é servido pela própria API (mesma origem). Após alterar o React, compile novamente.

## Testes

```bash
python -m unittest discover -s tests -v
(cd frontend && npm install && npm run build)
```

## Escopo e limitações

- Importação de até 100 MiB, validação FFprobe, catálogo SQLite, visualização e exclusão.
- O navegador precisa suportar o codec do vídeo; ainda não há transcodificação automática.
- Dados em data/ (ou FLORA_DATA), ignorados pelo Git. O disco do Codespace não é armazenamento definitivo; não envie mídias ao repositório.
- Autenticação de usuário único; sem contas, autorização granular ou recuperação de senha.
- Sem processamento de IA, seleção de pessoas, fila de GPU, exportação ou integração FaceFusion/Wan. A interface sinaliza isso explicitamente.
- PostgreSQL e armazenamento persistente externo serão avaliados quando houver implantação multiusuário. Nenhum serviço pago foi contratado.
- Use somente mídia autorizada e mantenha o ambiente privado.

Documentação: https://fastapi.tiangolo.com/ e https://vite.dev/guide/.
