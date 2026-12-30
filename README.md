# ScenePack Studios
MVP local de extração de cenas por similaridade de imagem. Envie MP4 e uma foto de referência. O sistema detecta cortes, compara três quadros por cena com OpenCLIP e exporta clipes correspondentes em ZIP. Não é reconhecimento facial nem garante identidade; confira os resultados manualmente. Use apenas vídeos que você tem direito de processar.

## Windows
Instale Python 3.11/3.12 e FFmpeg no PATH. Baixe o ZIP do repositório, extraia e abra INICIAR.bat. Na primeira execução, as dependências e pesos do modelo serão baixados. GPU é opcional; CPU pode demorar bastante. Arquivos temporários ficam em dados/.

## Limitações
Protótipo não testado neste ambiente. Sem reconhecimento automático de elenco, fila em segundo plano, barra de progresso real ou edição incremental. Similaridade com foto pode selecionar cenas erradas. Reduza a sensibilidade se não encontrar cenas.
