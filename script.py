import subprocess
import os
import requests

# Caminhos e URL preenchidos com base nas suas imagens
PHP_PROJECT_PATH = "Insira o seu caminho das suas API's em PHP"
JS_PROJECT_PATH = "Insira o caminho do seu site em Javascript"
ZAP_API = "http://localhost:8080"  # Confirme se o OWASP ZAP está rodando neste endereço
target_url = "http://192.168.0.19" # URL da sua aplicação

def run_phpstan():
    print("Executando análise estática com PHPStan...")
    # O ideal é analisar um diretório, então apontei para o caminho do projeto
    result = subprocess.run(["phpstan", "analyse", PHP_PROJECT_PATH], capture_output=True, text=True)
    if result.stderr:
        print("Erro ao executar PHPStan:")
        print(result.stderr):
    print(result.stdout)
    return result.stdout

def run_npm_audit():
    print("Executando npm audit...")
    try:
        # Garante que o comando será executado no diretório correto
        result = subprocess.run(
            ["npm", "audit", "--json"],
            cwd=JS_PROJECT_PATH,  # Executa o comando a partir deste diretório
            capture_output=True,
            text=True,
            check=True
        )
        print("npm audit executado com sucesso.")
        return result.stdout
    except FileNotFoundError:
        print(f"Erro: O diretório '{JS_PROJECT_PATH}' não foi encontrado.")
        return "{}"
    except subprocess.CalledProcessError as e:
        print("npm audit encontrou vulnerabilidades ou um erro ocorreu:")
        # npm audit retorna um código de erro se encontrar vulnerabilidades.
        # O output JSON estará em e.stdout, mesmo em caso de "erro".
        return e.stdout

def run_owasp_zap_scan(target_url):
    print(f"Iniciando varredura OWASP ZAP em {target_url}...")
    try:
        # Spider para descobrir URLs da aplicação
        print(f"Iniciando Spider em {target_url}...")
        spider_response = requests.get(f"{ZAP_API}/JSON/spider/action/scan/?url={target_url}")
        spider_id = spider_response.json().get("scan")
        print(f"Spider iniciado com ID: {spider_id}")
        
        # Esperar o spider terminar (simplificado: vamos checar o status por um tempo)
        while requests.get(f"{ZAP_API}/JSON/spider/view/status/?scanId={spider_id}").json().get("status") != "100":
            pass # Em um script real, adicionar um timeout aqui é uma boa prática
        print("Spider concluído.")

        # Iniciar o Active Scan
        print(f"Iniciando Active Scan em {target_url}...")
        scan_response = requests.get(f"{ZAP_API}/JSON/ascan/action/scan/?url={target_url}&recurse=true")
        scan_id = scan_response.json().get("scan")
        print(f"Active Scan iniciado com ID: {scan_id}")
        return scan_id
    except requests.exceptions.ConnectionError as e:
        print(f"\nERRO DE CONEXÃO: Não foi possível conectar ao OWASP ZAP em {ZAP_API}.")
        print("Por favor, verifique se o ZAP está em execução e a API está ativada no endereço e porta corretos.")
        return None

def main():
    print("Iniciando testes de segurança...\n")

    # Teste PHP
    phpstan_report = run_phpstan()

    # Teste JavaScript
    npm_report = run_npm_audit()

    # Teste OWASP ZAP
    zap_scan_id = run_owasp_zap_scan(target_url)

    # Salvar relatórios
    with open("relatorio_phpstan.txt", "w", encoding="utf-8") as f:
        f.write(phpstan_report)
    with open("relatorio_npm_audit.json", "w", encoding="utf-8") as f:
        f.write(npm_report)

    print("\nTestes concluídos.")
    print("Relatórios 'relatorio_phpstan.txt' e 'relatorio_npm_audit.json' foram salvos.")
    if zap_scan_id:
        print(f"A varredura do OWASP ZAP foi iniciada com o ID {zap_scan_id}. Monitore o progresso na interface do ZAP.")

if __name__ == "__main__":
    main()
