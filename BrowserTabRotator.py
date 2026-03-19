import time
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.common.exceptions import WebDriverException
from screeninfo import get_monitors

"""
BrowserTabRotator

Descrição:
Script desenvolvido para abrir automaticamente um conjunto de páginas web
em abas no navegador Microsoft Edge e alternar entre elas em intervalos
de tempo definidos.

O objetivo é manter um painel de monitoramento exibindo diferentes sistemas
ou páginas importantes da empresa de forma automática.

Funcionalidades principais:
- Abre múltiplos sites automaticamente em abas do navegador.
- Alterna entre as abas em um intervalo configurável.
- Atualiza automaticamente as páginas após um determinado tempo.
- Detecta se alguma aba foi fechada e reabre automaticamente.
- Posiciona o navegador no último monitor conectado ao computador.
- Reinicia o navegador automaticamente caso ele seja fechado ou apresente falha.

Configurações disponíveis:
- Lista de sites que devem permanecer abertos.
- Tempo de exibição de cada aba.
- Tempo de atualização automática das páginas.

Dependências:
Este script utiliza as seguintes bibliotecas Python:

    selenium
    screeninfo
    pyinstaller (apenas para gerar o executável)

Instalação das bibliotecas:

    pip install selenium
    pip install screeninfo
    pip install pyinstaller

Gerar executável (.exe):

    pyinstaller --onefile --noconsole --collect-all selenium --collect-all screeninfo BrowserTabRotator.py

Após a compilação, o executável será gerado na pasta:

    dist/

Autor: Cesar Araujo Vieira
"""

# --------------------------------------------------
# CONFIGURAÇÕES DO SCRIPT
# --------------------------------------------------

# Lista de sites que devem permanecer abertos
sites = [
    "https://app.powerbi.com/reportEmbed?reportId=b673867c-0ab1-46d5-ab7b-6370448f1a7a&autoAuth=true&ctid=c6b576cd-f101-4217-8530-5317671beb72",
    "https://app.powerbi.com/reportEmbed?reportId=29e2f5a3-384a-4b81-9006-8f7b18f6b4bd&autoAuth=true&ctid=c6b576cd-f101-4217-8530-5317671beb72",
    "https://portal.inmet.gov.br/noticias/noticias?noticias=INFORMATIVO+METEOROL%C3%93GICO",
    "https://web.cbbasfaltos.com.br/pedidos"
]

# Tempo que cada aba ficará visível
TEMPO_ENTRE_ABAS = 60

# Tempo para atualizar as páginas automaticamente
TEMPO_REFRESH = 300

# --------------------------------------------------
# DETECTAR O ÚLTIMO MONITOR
# --------------------------------------------------

def obter_ultimo_monitor():
    """
    Detecta todos os monitores conectados e retorna o último.
    Normalmente o último é o monitor mais à direita.
    """

    monitores = get_monitors()

    ultimo_monitor = monitores[-1]

    return ultimo_monitor


# --------------------------------------------------
# ABRIR NAVEGADOR
# --------------------------------------------------

def abrir_navegador():

    # Configurações do navegador Edge
    options = webdriver.EdgeOptions()

    options.add_argument(r"user-data-dir=C:\EdgeProfilePainel")
    # options.add_argument("profile-directory=Default")

    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    # Abre maximizado
    options.add_argument("--start-maximized")

    # Desativa notificações
    options.add_argument("--disable-notifications")

    # Modo kiosk (opcional)
    # options.add_argument("--kiosk")

    service = Service()

    # Inicia o Edge
    driver = webdriver.Edge(service=service, options=options)

    time.sleep(1.5)

    # Detecta o monitor onde o painel será aberto
    monitor = obter_ultimo_monitor()

    # Dicionário que guarda quais abas devem existir
    abas_controladas = {}

    # Abre o primeiro site
    driver.get(sites[0])

    # Guarda o identificador da aba
    abas_controladas[sites[0]] = driver.current_window_handle

    # Abre os outros sites em novas abas
    for site in sites:

        if site != sites[0]:
            
            driver.switch_to.new_window('tab')

            driver.get(site)

            abas_controladas[site] = driver.current_window_handle

    return driver, abas_controladas


# --------------------------------------------------
# VERIFICAR SE ALGUMA ABA FOI FECHADA
# --------------------------------------------------

def verificar_abas(driver, abas_controladas):
    """
    Verifica se alguma aba que deveria existir foi fechada.
    Se foi fechada, reabre automaticamente.
    """

    for site, handle in list(abas_controladas.items()):

        # Se o handle não existe mais, significa que a aba foi fechada
        if handle not in driver.window_handles:

            print(f"Aba fechada detectada: {site}")

            driver.switch_to.new_window('tab')

            driver.get(site)

            # Atualiza o novo handle da aba recriada
            abas_controladas[site] = driver.current_window_handle


# --------------------------------------------------
# LOOP PRINCIPAL DO SCRIPT
# --------------------------------------------------

while True:

    try:

        # Abre navegador e abas
        driver, abas_controladas = abrir_navegador()

        # Marca o momento da última atualização
        ultimo_refresh = time.time()

        while True:

            # Verifica se alguma aba foi fechada
            verificar_abas(driver, abas_controladas)

            # Alterna entre os sites definidos
            for site in sites:

                handle = abas_controladas[site]

                # Confere se a aba ainda existe
                if handle in driver.window_handles:

                    driver.switch_to.window(handle)

                    # Aguarda antes de ir para próxima aba
                    time.sleep(TEMPO_ENTRE_ABAS)

            # Verifica se precisa atualizar as páginas
            if time.time() - ultimo_refresh > TEMPO_REFRESH:

                print("Atualizando páginas...")

                for site, handle in abas_controladas.items():

                    if handle in driver.window_handles:

                        driver.switch_to.window(handle)

                        driver.refresh()

                ultimo_refresh = time.time()

    except WebDriverException:

        # Caso o navegador seja fechado ou trave
        print("Navegador foi fechado ou travou. Reiniciando em 5 segundos...")

        time.sleep(5)