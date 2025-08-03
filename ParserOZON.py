from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import json

def open_ozon_page():
    url = "https://www.ozon.ru/product/shapka-1691312119/"
    
    chrome_options = Options()
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--log-level=3")
    chrome_options.add_argument("--silent")
    chrome_options.add_argument("--disable-logging")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        driver.get(url)
        wait = WebDriverWait(driver, 10)
        
        try:
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "title")))
        except Exception as e:
            print(f"Ошибка при ожидании загрузки страницы: {e}")
        
        try:
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div[data-state]")))
        except Exception as e:
            print(f"Ожидание контента завершено: {e}")
        
        return driver
        
    except Exception as e:
        print(f"Ошибка при открытии браузера: {e}")
        return None

def get_page_html(driver):
    try:
        html_content = driver.page_source
        return html_content
    except Exception as e:
        print(f"Ошибка при получении HTML: {e}")
        return None

def parse_prices_from_data_state(html_content):
    try:
        soup = BeautifulSoup(html_content, 'html5lib')
        data_state_elements = soup.find_all('div', attrs={'data-state': True})
        
        for element in data_state_elements:
            data_state = element.get('data-state')
            if data_state:
                try:
                    state_data = json.loads(data_state)
                    
                    if 'cardPrice' in state_data and 'price' in state_data:
                        card_price = state_data['cardPrice']
                        price_without_card = state_data['price']
                        original_price = state_data.get('originalPrice', 'Не указана')
                        
                        return {
                            'card_price': card_price,
                            'price_without_card': price_without_card,
                            'original_price': original_price
                        }
                        
                except json.JSONDecodeError as e:
                    print(f"Ошибка парсинга JSON в data-state: {e}")
                    continue
        
        print("Элемент с ценами в data-state не найден")
        return None
            
    except Exception as e:
        print(f"Ошибка при парсинге цен из data-state: {e}")
        return None

def close_browser(driver):
    if driver:
        driver.quit()

def main():
    driver = open_ozon_page()
    
    if driver:
        html_content = get_page_html(driver)
        close_browser(driver)
        prices_data = parse_prices_from_data_state(html_content)
        
        print("\n" + "="*50)
        print("РЕЗУЛЬТАТЫ ПАРСИНГА:")
        print("="*50)
        
        if prices_data:
            print(f"Цена с OZON картой: {prices_data['card_price']}")
            print(f"Цена без OZON карты: {prices_data['price_without_card']}")
            print(f"Оригинальная цена: {prices_data['original_price']}")
        else:
            print("Цены не найдены")
        
        print("="*50)

if __name__ == "__main__":
    main()