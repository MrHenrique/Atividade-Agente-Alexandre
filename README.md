# Assistente Github

Agente de IA que acessa repositórios Github e responde perguntas sobre issues, commits e informações do repositório.

## Requisitos

- Python 3.8+
- API Key do Mistral
- Personal Access Token do Github

## Instalação

1. Instale as dependências:
```bash
pip install -r requirements.txt
```

2. Configure as variáveis de ambiente:
```bash
cp .env.example .env
```

3. Edite o arquivo `.env` e adicione suas credenciais:
- `MISTRAL_API_KEY`: Sua chave da API Mistral
- `GITHUB_TOKEN`: Seu Personal Access Token do Github (com permissões de leitura no repositório)
- `GITHUB_REPOSITORY`: Nome do repositório no formato `owner/repository`

## Como obter o Github Token

1. Acesse: https://github.com/settings/tokens
2. Clique em "Generate new token" → "Generate new token (classic)"
3. Selecione os escopos: `repo` (acesso completo a repositórios privados) ou `public_repo` (apenas repositórios públicos)
4. Copie o token gerado

## Uso

Execute o assistente:
```bash
python main.py
```

## Exemplos de Perguntas

- "Liste as últimas issues abertas"
- "Mostre os commits mais recentes"
- "Quantas issues estão abertas?"
- "Quem são os principais colaboradores?"

## Monitoramento de Tokens

O assistente exibe automaticamente a quantidade de tokens utilizados ao encerrar a sessão.
