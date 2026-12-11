# FLORA VIDEO AI

Aplicação Python para edição de vídeos com IA, com desenvolvimento em etapas.

## Fase 1 — base web

Interface em português para importação e inspeção de vídeos, projetos locais e diagnóstico do ambiente. A inferência de IA não está implementada nesta fase.

## Executar

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Instale também FFmpeg e FFprobe no sistema. Em GitHub Codespaces, use `sudo apt-get update && sudo apt-get install -y ffmpeg` se necessário. Abra a porta 8501 com visibilidade privada.

```bash
python -m unittest discover -s tests -v
```

Mantenha o ambiente e os arquivos privados. Use somente imagens e vídeos autorizados. Não envie mídias pessoais para o GitHub: a pasta `data/` é ignorada. Os dados no ambiente remoto não são necessariamente permanentes.

## Próximas fases

Integração real com FaceFusion e Wan Animate, seleção e rastreamento de pessoas, processamento remoto em GPU, identificação de conteúdo sintético e exportação. Nenhum resultado de IA é simulado. Verificar licenças e requisitos dos modelos antes da integração.
