import os
from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI
from langchain.callbacks.base import BaseCallbackHandler
from github import Github
from datetime import datetime

load_dotenv()

class TokenCounterCallback(BaseCallbackHandler):
    def __init__(self):
        self.total_tokens = 0
        self.prompt_tokens = 0
        self.completion_tokens = 0
    
    def on_llm_end(self, response, **kwargs):
        if hasattr(response, 'llm_output') and response.llm_output:
            token_usage = response.llm_output.get('token_usage', {})
            self.prompt_tokens += token_usage.get('prompt_tokens', 0)
            self.completion_tokens += token_usage.get('completion_tokens', 0)
            self.total_tokens += token_usage.get('total_tokens', 0)
    
    def print_usage(self):
        print(f"\n{'='*50}")
        print(f"TOKENS UTILIZADOS:")
        print(f"  Prompt tokens: {self.prompt_tokens}")
        print(f"  Completion tokens: {self.completion_tokens}")
        print(f"  Total tokens: {self.total_tokens}")
        print(f"{'='*50}\n")

def get_github_info(query: str, github_client, repository_name: str) -> str:
    try:
        repo = github_client.get_repo(repository_name)
        query_lower = query.lower()
        
        if "detalhes" in query_lower or "mudanças" in query_lower or "mudancas" in query_lower or "alterações" in query_lower or "diff" in query_lower:
            commits = repo.get_commits()
            for commit in commits:
                commit_msg = commit.commit.message.lower()
                query_words = query_lower.split()
                
                match_found = False
                for word in query_words:
                    if len(word) > 3 and word in commit_msg:
                        match_found = True
                        break
                
                if match_found:
                    result = f"Commit: {commit.commit.message}\n"
                    result += f"SHA: {commit.sha[:8]}\n"
                    result += f"Autor: {commit.commit.author.name}\n"
                    result += f"Data: {commit.commit.author.date.strftime('%d/%m/%Y %H:%M')}\n\n"
                    result += "Arquivos modificados:\n\n"
                    
                    for file in commit.files:
                        result += f"• {file.filename}\n"
                        result += f"  Status: {file.status}\n"
                        result += f"  Adições: +{file.additions} | Remoções: -{file.deletions}\n"
                        
                        if file.patch and len(file.patch) < 1000:
                            result += f"  Mudanças:\n{file.patch[:500]}\n"
                        elif file.patch:
                            result += f"  Mudanças: (muito extenso, mostrando primeiras linhas)\n{file.patch[:500]}...\n"
                        result += "\n"
                    
                    return result
            
            return "Não encontrei esse commit específico. Tente descrever melhor ou use palavras-chave do commit."
        
        elif "issue" in query_lower:
            issues = repo.get_issues(state='all', sort='updated', direction='desc')
            result = "Últimas issues:\n\n"
            count = 0
            for issue in issues:
                if count >= 5:
                    break
                if not issue.pull_request:
                    state = "Aberta" if issue.state == "open" else "Fechada"
                    result += f"#{issue.number} - {issue.title} ({state})\n"
                    result += f"   Criada em: {issue.created_at.strftime('%d/%m/%Y')}\n"
                    if issue.body:
                        result += f"   Descrição: {issue.body[:100]}...\n"
                    result += "\n"
                    count += 1
            return result if count > 0 else "Nenhuma issue encontrada."
        
        elif "commit" in query_lower:
            commits = repo.get_commits()
            result = "Últimos commits:\n\n"
            count = 0
            for commit in commits:
                if count >= 5:
                    break
                result += f"• {commit.commit.message.split(chr(10))[0]}\n"
                result += f"  Autor: {commit.commit.author.name}\n"
                result += f"  Data: {commit.commit.author.date.strftime('%d/%m/%Y %H:%M')}\n\n"
                count += 1
            return result
        
        elif "pull" in query_lower or "pr" in query_lower:
            pulls = repo.get_pulls(state='all', sort='updated', direction='desc')
            result = "Últimos Pull Requests:\n\n"
            count = 0
            for pr in pulls:
                if count >= 5:
                    break
                state = "Aberto" if pr.state == "open" else "Fechado"
                result += f"#{pr.number} - {pr.title} ({state})\n"
                result += f"   Criado em: {pr.created_at.strftime('%d/%m/%Y')}\n\n"
                count += 1
            return result if count > 0 else "Nenhum PR encontrado."
        
        else:
            info = f"Informações do Repositório: {repo.full_name}\n\n"
            info += f"Descrição: {repo.description or 'Sem descrição'}\n"
            info += f"Estrelas: {repo.stargazers_count}\n"
            info += f"Forks: {repo.forks_count}\n"
            info += f"Issues abertas: {repo.open_issues_count}\n"
            info += f"Linguagem principal: {repo.language or 'N/A'}\n"
            info += f"Criado em: {repo.created_at.strftime('%d/%m/%Y')}\n"
            info += f"Último update: {repo.updated_at.strftime('%d/%m/%Y')}\n"
            return info
            
    except Exception as e:
        return f"ERRO ao acessar repositório: {str(e)}"

def main():
    print("="*50)
    print("ASSISTENTE GITHUB")
    print("="*50)
    
    try:
        mistral_api_key = os.getenv("MISTRAL_API_KEY")
        github_token = os.getenv("GITHUB_TOKEN")
        repository = os.getenv("GITHUB_REPOSITORY")
        
        if not mistral_api_key:
            raise ValueError("ERRO: MISTRAL_API_KEY não encontrada no arquivo .env")
        if not github_token:
            raise ValueError("ERRO: GITHUB_TOKEN não encontrado no arquivo .env")
        if not repository:
            raise ValueError("ERRO: GITHUB_REPOSITORY não encontrado no arquivo .env")
        
        llm = ChatMistralAI(
            model="ministral-8b-latest",
            mistral_api_key=mistral_api_key,
            temperature=0.3
        )
        
        github_client = Github(github_token)
        token_counter = TokenCounterCallback()
        
        print(f"\nConectado ao repositório: {repository}")
        print("Agente inicializado com sucesso!")
        print("Digite 'sair' para encerrar\n")
        print("Exemplos de perguntas:")
        print("  - 'Liste as últimas issues'")
        print("  - 'Mostre os commits recentes'")
        print("  - 'Informações do repositório'\n")
        
        while True:
            user_input = input("Você: ").strip()
            
            if user_input.lower() in ['sair', 'exit', 'quit']:
                print("\nEncerrando assistente...")
                token_counter.print_usage()
                github_client.close()
                break
            
            if not user_input:
                print("Por favor, digite uma pergunta válida.")
                continue
            
            try:
                github_data = get_github_info(user_input, github_client, repository)
                
                prompt = f"""Com base nas seguintes informações do GitHub, responda à pergunta do usuário de forma clara e concisa:

Pergunta: {user_input}

Dados do GitHub:
{github_data}

Resposta:"""
                
                response = llm.invoke(prompt, config={"callbacks": [token_counter]})
                print(f"\nAssistente: {response.content}\n")
                
            except Exception as e:
                print(f"\nERRO ao processar pergunta: {str(e)}\n")
    
    except Exception as e:
        print(f"\nERRO ao inicializar o agente: {str(e)}\n")
        return

if __name__ == "__main__":
    main()
