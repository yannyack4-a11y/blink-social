BLINK SOCIAL — versão inicial em Python

REQUISITOS
- Python 3.10 ou superior
- Internet apenas para instalar as bibliotecas na primeira vez

INSTALAÇÃO NO WINDOWS
1. Extrai o ZIP para uma pasta.
2. Abre o CMD dentro dessa pasta.
3. Executa:
   py -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   py app.py
4. Abre no navegador:
   http://127.0.0.1:5000

INSTALAÇÃO NO LINUX / macOS
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python app.py

O QUE JÁ FUNCIONA
- Registo e início de sessão
- Feed de publicações
- Upload de vídeos e imagens
- Gostos e comentários
- Perfil público de cada utilizador
- Interface adaptada a telemóveis

NOTAS IMPORTANTES
- Esta é uma versão MVP para testes locais, não uma rede social pronta para produção.
- Os ficheiros ficam na pasta uploads e a base de dados em blink_social.db.
- Antes de publicar na internet, configurar SECRET_KEY forte, HTTPS, proteção CSRF,
  moderação, limites de upload, armazenamento externo e cópias de segurança.
- O feed aceita vídeos e imagens; a plataforma é apresentada como comunidade de
  criatividade com IA, mas não verifica automaticamente se o conteúdo foi gerado por IA.

VERSÃO PWA PARA ANDROID
- A interface agora usa feed vertical com vídeos que reproduzem automaticamente ao aparecerem no ecrã.
- Inclui manifest e service worker para instalação como aplicação web.
- Para instalar no Android, o site precisa estar publicado num endereço HTTPS (ou ser servido em localhost).
- No Chrome Android, abre o site, toca no menu ⋮ e escolhe "Instalar aplicação" ou "Adicionar ao ecrã inicial".
- Isto cria uma aplicação web instalável (PWA), não um ficheiro APK nativo.

PUBLICAÇÃO NO RENDER (DEMO)
1. Envia o conteúdo desta pasta para um repositório GitHub.
2. Entra em https://render.com e cria conta.
3. Escolhe New + Blueprint e liga o repositório GitHub.
4. O Render lê render.yaml e cria o serviço.
5. Quando o estado for Live, abre o endereço onrender.com com HTTPS.

IMPORTANTE:
- Esta configuração é apenas para demonstração/testes.
- O plano gratuito tem sistema de ficheiros efémero; uploads e SQLite podem perder-se.
- Antes de abrir ao público, migrar para PostgreSQL persistente e armazenamento de mídia externo,
  configurar proteção CSRF, moderação, limites de tráfego, privacidade e segurança.
- Não publiques credenciais nem palavras-passe no repositório.
