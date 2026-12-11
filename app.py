import json
import streamlit as st
from flora.core import Projects, diagnose

st.set_page_config(page_title="FLORA VIDEO AI", page_icon="🎬", layout="wide")
st.title("FLORA VIDEO AI")
st.caption("Estúdio de vídeos • versão 0.1 — infraestrutura")
st.warning("Ambiente privado de usuário único. Não exponha a aplicação à internet sem autenticação.")
db = Projects()
page = st.sidebar.radio("Menu", ["Início", "Novo projeto", "Projetos", "Motores de IA", "Diagnóstico"])

if page == "Início":
    st.subheader("Seu estúdio de edição")
    st.metric("Projetos salvos", len(db.list()))
    st.info("A importação e inspeção de vídeos estão disponíveis. A substituição de personagens por IA ainda não está implementada.")
elif page == "Novo projeto":
    st.subheader("Importar vídeo")
    with st.form("new_project", clear_on_submit=True):
        title = st.text_input("Nome do projeto", max_chars=120)
        upload = st.file_uploader("Vídeo original", type=["mp4","mov","avi","mkv","webm"])
        consent = st.checkbox("Tenho autorização para utilizar este vídeo e as pessoas nele retratadas.")
        submitted = st.form_submit_button("Salvar projeto")
    if submitted:
        if upload is None or not consent:
            st.error("Selecione o vídeo e confirme a autorização.")
        else:
            try:
                db.create(title, upload.name, upload.getvalue())
                st.success("Projeto salvo. Abra Projetos para visualizar o vídeo.")
            except (ValueError, RuntimeError, OSError) as exc:
                st.error(str(exc))
            except Exception:
                st.error("Não foi possível validar ou salvar o vídeo.")
elif page == "Projetos":
    rows = db.list()
    if not rows:
        st.info("Nenhum projeto salvo.")
    else:
        titles = {row["id"]: row["title"] for row in rows}
        selected = st.selectbox("Projeto", list(titles), format_func=titles.get)
        row = db.get(selected)
        original, output = st.columns(2)
        with original:
            st.subheader("Vídeo original")
            st.video(str(db.media(selected)))
            st.json(json.loads(row["metadata"]))
        with output:
            st.subheader("Resultado")
            st.info("Aguardando integração do motor de IA.")
        confirm = st.checkbox("Confirmo a exclusão do projeto e vídeo armazenado.", key=f"del-{selected}")
        if st.button("Excluir projeto", disabled=not confirm):
            try:
                db.delete(selected)
                st.rerun()
            except OSError:
                st.error("Não foi possível excluir os arquivos.")
elif page == "Motores de IA":
    st.subheader("Motores planejados")
    st.table([
        {"Motor":"FaceFusion","Finalidade":"Substituição facial autorizada","Status":"Não integrado"},
        {"Motor":"Wan Animate / ComfyUI","Finalidade":"Substituição corporal e movimento","Status":"Não integrado"}
    ])
    st.caption("A integração dependerá de documentação oficial, licença, hardware e testes reais.")
else:
    st.subheader("Diagnóstico do servidor")
    st.json(diagnose())
    st.caption("O diagnóstico se refere ao ambiente onde o Python está executando, não ao dispositivo que acessa o navegador.")
