# Visão computacional experimental

Instale `python -m pip install -r requirements-vision.txt`.

`python -m flora.detection data/input.mp4 data/preview.mp4 --seconds 8`

A prévia amostra cerca de seis quadros por segundo, sem áudio, e numera caixas por posição horizontal em cada quadro. Não são IDs persistentes. O detector usa classificadores frontal e lateral do OpenCV e suprime caixas sobrepostas. Pode falhar ou gerar falsos positivos. Não substitui rostos. Para o YuNet opcional, forneça um modelo compatível obtido de https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet via `--model caminho.onnx`; a execução deste motor ainda não foi validada. Não faça upload de mídias pessoais para GitHub.

Para o teste de vídeo com áudio, recodifique a prévia com FFmpeg e adicione a faixa original, usando `-shortest`.

## Próximas etapas

- IDs persistentes por rastreamento espacial, com revisão manual em cruzamentos e oclusões.
- Interface de seleção e ajuste de máscaras.
- FaceFusion em ambiente separado; licença OpenRAIL-AS e licenças próprias dos pesos: https://docs.facefusion.io/introduction/licenses
- InsightFace: código MIT, pesos oficiais restritos à pesquisa não comercial ou licenciamento próprio: https://github.com/deepinsight/insightface
- SAM 2 para segmentação: https://github.com/facebookresearch/sam2
- GFPGAN para restauração opcional: https://github.com/TencentARC/GFPGAN
- Wan 2.2 Animate para substituição corporal: https://github.com/Wan-Video/Wan2.2

Software gratuito não implica hospedagem GPU gratuita. Esta etapa não integra motores generativos, não identifica pessoas e não envia dados externamente. Use somente mídias autorizadas.
