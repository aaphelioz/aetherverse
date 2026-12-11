# ✧ Aether — v0.1
Protótipo funcional de plataforma de RPG. Sistema inicial: O Abismo Estelar.

## Executar
Crie um banco MySQL vazio. Configure `DATABASE_URL=mysql+pymysql://usuario:senha@host:3306/banco` (use TLS conforme o provedor). Para desenvolvimento HTTP local, configure `COOKIE_SECURE=0`.

1. `pip install -r backend/requirements.txt`
2. `cd frontend` e `npm install` e `npm run build`
3. Volte à raiz e execute `uvicorn backend.main:app --reload`.
4. Abra http://localhost:8000.

No Windows CMD use `set DATABASE_URL=...` e `set COOKIE_SECURE=0`.

## Render
Suba o repositório ao GitHub e use o Blueprint render.yaml. Configure a URL do MySQL externo. A disponibilidade do nome aetherverse não foi verificada. O banco e a hospedagem não estão provisionados.

## Escopo
Cadastro/login, fichas individuais, atributos e PV/PS iniciais sorteados no servidor, cor por ficha, anotações, inventário com catálogo e itens personalizados imutáveis (remoção permitida), rolagem individual, campanhas e convite. Interface responsiva.

## Próximas etapas
Fotos/capas e Cloudinary, perícias, rituais, afiliação, campos completos da ficha original, quantidade editável, vínculo ficha-campanha, permissões do mestre, solicitações de alteração, histórico e WebSocket, rolagens secretas, WhatsApp, registro de auditoria, expiração de sessões, rate limiting, testes e revisão de segurança/concor­rência. Não usar com dados importantes antes dessa revisão. A estrutura inicial ainda não oferece suporte completo a múltiplos sistemas. Regras provisórias devem ser confirmadas.

## Windows — v0.2
Feche os servidores antigos do Aether. Instale Python, Node.js e MySQL Server antes de executar `instalar.bat`. O configurador pede a senha do administrador MySQL localmente e cria um usuario exclusivo. Se voce nao souber essa senha, recupere-a pelo procedimento oficial do MySQL antes de continuar; o script nao redefine senhas nem apaga bancos. Depois execute `iniciar.bat` e acesse http://127.0.0.1:8000 (atualize a pagina se o navegador abrir antes do servidor). Apenas um terminal e necessario para executar a versao compilada. Para desenvolvimento com Vite, inicie o backend na porta 8000 e o frontend na 5173. O proxy ja esta configurado. Nao compartilhe o arquivo .env.

## Atualização v0.3
Pare o servidor. Extraia sobre a pasta aether da v0.2, preservando .env e .venv. Execute atualizar.bat e depois iniciar.bat. Não execute configurar.py novamente se o banco já funciona. As perícias fixas são inicializadas nas fichas antigas quando listadas. Faça backup antes de atualizar. A ficha usa as regras discutidas; combate, habilidades e rituais são campos de texto provisórios.
