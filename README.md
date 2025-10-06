# ProjetoFatecExpo

# Pipeline de Automação de Testes de Segurança

Este projeto consiste em um script Python que automatiza a execução de três ferramentas de segurança para analisar uma aplicação web com backend em PHP e frontend em JavaScript. O objetivo é criar um pipeline simples de SAST, SCA e DAST para identificar vulnerabilidades de forma contínua.

Como Funciona

O script orquestra a execução das seguintes ferramentas:

  PHPStan (Análise Estática - SAST): Analisa o código-fonte PHP em busca de erros e potenciais falhas de segurança sem executar a aplicação.

  NPM Audit (Análise de Composição - SCA): Verifica as dependências do projeto JavaScript (pacotes npm) contra um banco de dados de vulnerabilidades conhecidas.

   OWASP ZAP (Análise Dinâmica - DAST): Executa um scan ativo na aplicação em execução para encontrar vulnerabilidades exploráveis em tempo real.

Ao final, o script gera relatórios de texto para o PHPStan e NPM Audit, e inicia um scan no ZAP que pode ser analisado posteriormente.

# Pré-requisitos

Para que o script funcione, o ambiente precisa ter todas as ferramentas necessárias instaladas.

    Atenção: Este script foi testado exclusivamente no Debian 13. Os comandos para outras distribuições são fornecidos como uma conveniência com base nos nomes de pacotes padrão, mas podem exigir ajustes.

# 1 - PHP e Composer

# Debian / Ubuntu (apt):
    #1. Atualize os pacotes e instale o PHP com as extensões necessárias
      sudo apt update
      sudo apt install php-cli php-curl php-json php-mbstring php-zip unzip -y
    
    #2. Instale o Composer globalmente
      cd ~
      curl -sS https://getcomposer.org/installer -o composer-setup.php
      sudo php composer-setup.php --install-dir=/usr/local/bin --filename=composer
      rm composer-setup.php



# Fedora / RHEL (dnf):
    # Instala o PHP, extensões e o Composer diretamente
    sudo dnf install php-cli php-curl php-json php-mbstring php-zip unzip composer -y

# Arch Linux (pacman):
    # Instala o PHP e o Composer diretamente
    sudo pacman -Syu php php-intl composer unzip --noconfirm

# Verificação (para todas as distros):
    composer --version

# 2 - PHPStan

A instalação do PHPStan é feita via Composer e é a mesma para todas as distribuições.
Bash

# 1. Instale o PHPStan globalmente
    composer global require phpstan/phpstan

# 2. Adicione o diretório do Composer ao PATH do seu sistema
    echo 'export PATH="$PATH:$HOME/.config/composer/vendor/bin"' >> ~/.bashrc
    source ~/.bashrc

# 3. Verifique a instalação
    phpstan --version

# 3 - Node.js e NPM

# Debian / Ubuntu (apt):
    sudo apt update
    sudo apt install nodejs npm -y

# Fedora / RHEL (dnf):
    sudo dnf install nodejs npm -y

# Arch Linux (pacman):
    sudo pacman -Syu nodejs npm --noconfirm

# Verificação (para todas as distros):
    node --version
    npm --version

# 4 - OWASP ZAP (Zed Attack Proxy)

A instalação envolve duas etapas: instalar o Java e depois o ZAP.

Etapa A: Instalar o Java

    Debian / Ubuntu (apt): sudo apt install default-jdk -y

    Fedora / RHEL (dnf): sudo dnf install java-latest-openjdk -y
    
    Arch Linux (pacman): sudo pacman -Syu jdk-openjdk --noconfirm

Etapa B: Instalar o ZAP (Universal para todos os Linux)

O método oficial com o script .sh funciona em qualquer distribuição.
Bash

# Baixe o instalador do ZAP para Linux
    wget https://github.com/zaproxy/zaproxy/releases/download/v2.16.1/ZAP_2_16_1_unix.sh

# Dê permissão de execução e instale
    chmod +x ZAP_2_16_1_unix.sh
    sudo ./ZAP_2_16_1_unix.sh

# 5 - Firefox (Navegador Headless)
(Se já tiver a versão gráfica intalada poderá pular esta etapa)

O ZAP precisa de um navegador para realizar testes de DOM XSS.

    Debian / Ubuntu (apt): sudo apt install -y firefox-esr libgtk-3-0 libdbus-glib-1-2 xvfb

    Fedora / RHEL (dnf): sudo dnf install -y firefox dbus-glib gtk3 xorg-x11-server-Xvfb

    Arch Linux (pacman): sudo pacman -Syu --noconfirm firefox libdbus-glib gtk3 xvfb

# 6 - Python3 e Biblioteca requests

Etapa A: Instalar o PIP

    Debian / Ubuntu (apt): sudo apt install python3-pip -y

    Fedora / RHEL (dnf): sudo dnf install python3-pip -y

    Arch Linux (pacman): sudo pacman -Syu --noconfirm python-pip

Etapa B: Instalar a biblioteca requests (Universal)

    pip3 install requests

# 7 - Configuração do Script

Antes de executar, você precisa editar o arquivo script.py e ajustar as seguintes variáveis no topo do arquivo para que correspondam ao seu ambiente:
Python

Caminho para o diretório do seu projeto PHP
    PHP_PROJECT_PATH = "Caminho dos arquivos PHP"

Caminho para o diretório do seu projeto JS (onde está o package.json)
    JS_PROJECT_PATH = "Caminho da pasta javascript"

Endereço da API do ZAP (normalmente não precisa mudar)
    ZAP_API = "http://localhost:8080"

URL da sua aplicação que será escaneada pelo ZAP
    target_url = "Ip da máquina ou localhost"

# 8 - Executando os Testes

A execução é um processo de duas etapas:

Passo 1: Iniciar o OWASP ZAP em modo Daemon

Abra um terminal e inicie o ZAP em segundo plano. Ele ficará ativo, esperando por comandos da API.
Bash

# Este comando permite que o ZAP aceite conexões de qualquer IP na rede
    zap.sh -daemon -host 0.0.0.0 -port 8080 -config api.disablekey=true -config api.addrs.addr.name=.* -config api.addrs.addr.regex=true

Deixe este terminal aberto enquanto os testes são executados.

Passo 2: Executar o Script Python

Abra um novo terminal, navegue até a pasta onde está o script.py e execute-o:

    python3 script.py

O script começará a executar as três ferramentas em sequência.

Analisando os Resultados

Após a execução do script, você terá os seguintes artefatos:

relatorio_phpstan.txt: Contém a saída da análise do PHPStan. Se houver erros no código, eles estarão listados aqui.

relatorio_npm_audit.json: Um arquivo JSON detalhado com as vulnerabilidades encontradas nas dependências do seu projeto JavaScript.

Para corrigir: Navegue até a pasta do projeto JS e execute "npm audit fix" para tentar uma correção automática.

Relatório do OWASP ZAP: O scan do ZAP continuará rodando em segundo plano. Para obter um relatório completo em HTML com as vulnerabilidades encontradas, execute o seguinte comando no terminal do seu servidor:

    curl http://localhost:8080/OTHER/core/other/htmlreport/ > zap_report.html
Isso criará o arquivo zap_report.html. Baixe-o para sua máquina local e abra-o no navegador para uma análise detalhada dos alertas de segurança.
