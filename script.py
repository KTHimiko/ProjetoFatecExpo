import subprocess
import os
import requests


PHP_PROJECT_PATH = "/caminho/para/seu/projeto/php"
JS_PROJECT_PATH = "/caminho/para/seu/projeto/js"
ZAP_API = "http://localhost:8080"  # verificar se OWASP ZAP está rodando

def run_phpstan():
    print("Executando análise estática com PHPStan...")
    result = subprocess.run(["phpstan", "analyse", PHP_PROJECT_PATH], capture_output=True, text=True)
    print(result.stdout)
    return result.stdout

def run_npm_audit():
    print("Executando npm audit...")
    os.chdir(JS_PROJECT_PATH)
    result = subprocess.run(["npm", "audit", "--json"], capture_output=True, text=True)
    print(result.stdout)
    return result.stdout

def run_owasp_zap_scan(target_url):
    print(f"Iniciando varredura OWASP ZAP em {target_url}...")
    scan_response = requests.get(f"{ZAP_API}/JSON/ascan/action/scan/?url={target_url}")
    scan_id = scan_response.json().get("scan")
    print(f"Scan iniciado com ID: {scan_id}")
    return scan_id

def main():
    print("Iniciando testes de segurança...\n")

    # Teste PHP
    phpstan_report = run_phpstan()

    # Teste JavaScript
    npm_report = run_npm_audit()

    # Teste OWASP ZAP (colocar a url do app)
    target_url = "http://localhost:8000"
    zap_scan_id = run_owasp_zap_scan(target_url)

    # Salvar relatórios
    with open("relatorio_phpstan.txt", "w") as f:
        f.write(phpstan_report)
    with open("relatorio_npm_audit.json", "w") as f:
        f.write(npm_report)

    print("\nTestes concluídos. Relatórios salvos.")

if __name__ == "__main__":
    main()
