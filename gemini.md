# Documentação do Projeto: Agente de Mídia Social

## Visão Geral

Este projeto é um agente de automação de mídia social projetado para criar e postar conteúdo no Instagram. O agente é acionado por mensagens recebidas em um grupo de WhatsApp, processa imagens, gera legendas criativas e as publica no Instagram.

## Funcionalidades Principais

1.  **Recepção de Webhook do WhatsApp:**
    *   O `app.py` usa o Flask para criar um servidor web que escuta webhooks de uma plataforma de API do WhatsApp (Evolution API).
    *   Ele processa as mensagens recebidas, extraindo texto e imagens.

2.  **Processamento de Imagens:**
    *   **Decodificação e Salvamento:** A classe `ImageDecodeSaver` decodifica imagens recebidas em base64 e as salva em um diretório temporário.
    *   **Filtros:** A classe `FilterImage` aplica um filtro "Mayfair" à imagem usando a biblioteca `pilgram`.
    *   **Bordas:** A classe `ImageWithBorder` adiciona uma moldura personalizada à imagem.

3.  **Geração de Conteúdo com IA:**
    *   **Descrição da Imagem:** A classe `ImageDescriber` usa o `gpt-4o-mini` da OpenAI para gerar uma descrição detalhada do conteúdo da imagem.
    *   **Criação de Legendas:** A classe `InstagramPostCrew` utiliza o `CrewAI` para orquestrar um agente de IA. Este agente tem a persona de um criador de conteúdo sarcástico que tira sarro de uma pessoa chamada "Sandeco". Ele gera legendas divertidas e hashtags relevantes com base na imagem e em outros parâmetros.

4.  **Interação com APIs Externas:**
    *   **Imgur:** A classe `ImageUploader` faz o upload da imagem processada para o Imgur para obter uma URL pública, necessária para a API do Instagram. A imagem é posteriormente deletada do Imgur.
    *   **Instagram Graph API:** A classe `InstagramPostService` interage com a API do Instagram para publicar a imagem com a legenda gerada.

5.  **Orquestração do Fluxo:**
    *   A classe `InstagramSend` orquestra todo o fluxo:
        1.  Aplica filtro na imagem.
        2.  Faz upload para o Imgur.
        3.  Gera a descrição da imagem.
        4.  Deleta a imagem do Imgur.
        5.  Aplica a borda na imagem.
        6.  Faz upload da imagem com borda para o Imgur.
        7.  Cria a legenda com o CrewAI.
        8.  Adiciona informações adicionais à legenda.
        9.  Posta no Instagram.
        10. Deleta a imagem final do Imgur e do diretório temporário.

## Estrutura do Projeto

*   `app.py`: Ponto de entrada da aplicação Flask que recebe os webhooks.
*   `message_sandeco.py`: Classe para analisar e extrair dados das mensagens do WhatsApp.
*   `image_decode_save.py`: Salva imagens de base64.
*   `filter.py`: Aplica filtros de imagem.
*   `border.py`: Adiciona bordas a imagens.
*   `image_uploader.py`: Gerencia o upload e a exclusão de imagens no Imgur.
*   `describe_image_tool.py`: Gera descrições de imagens com IA.
*   `crew_post_instagram.py`: Define o agente e as tarefas do CrewAI para a criação de legendas.
*   `instagram_post_service.py`: Serviço para postar no Instagram via API.
*   `instagram_send.py`: Orquestra todo o processo de postagem.
*   `send_sandeco.py`: Classe para enviar mensagens de volta para o WhatsApp (atualmente usada para testes).
*   `test_post.py`: Script de teste para postar uma imagem local no Instagram.
*   `paths.py`: Define os caminhos de diretório do projeto.
*   `hello.py`: Arquivo de exemplo.
*   `agentes.png`, `moldura.png`, `sandeco.png`: Arquivos de imagem usados no projeto.
*   `temp/`: Diretório para arquivos temporários.

## Sugestões de Melhorias

1.  **Tratamento de Erros e Resiliência:**
    *   Implementar um tratamento de erros mais robusto em todo o fluxo. Por exemplo, o que acontece se o upload para o Imgur falhar? Ou se a API do Instagram retornar um erro?
    *   Adicionar novas tentativas (retries) com backoff exponencial para chamadas de API que possam falhar devido a problemas de rede.

2.  **Configuração e Gerenciamento de Segredos:**
    *   Atualmente, as credenciais são carregadas de um arquivo `.env`. Para um ambiente de produção, considere usar um serviço de gerenciamento de segredos como o AWS Secrets Manager ou o HashiCorp Vault.

3.  **Flexibilidade e Customização:**
    *   Permitir que os parâmetros para a geração de legendas (estilo, pessoa, sentimento, etc.) sejam passados dinamicamente através da mensagem do WhatsApp, em vez de serem fixos no código.
    *   Adicionar mais filtros e molduras, permitindo que o usuário escolha qual aplicar.

4.  **Logging e Monitoramento:**
    *   Implementar um sistema de logging estruturado para registrar as etapas do processo e facilitar a depuração.
    *   Adicionar monitoramento para acompanhar a saúde da aplicação e o número de postagens bem-sucedidas e com falha.

5.  **Testes:**
    *   Expandir os testes unitários e de integração para cobrir mais cenários, especialmente para as classes que interagem com APIs externas (usando mocks).

6.  **Segurança:**
    *   Validar os dados recebidos no webhook para garantir que eles sejam provenientes da fonte esperada e estejam no formato correto.

7.  **Refatoração:**
    *   A classe `InstagramSend` tem muitas responsabilidades. Considere dividi-la em classes menores e mais focadas para melhorar a manutenibilidade.
    *   O fluxo de upload/delete/upload no `InstagramSend` pode ser otimizado. Talvez seja possível postar a imagem final diretamente, sem múltiplos uploads.
