# client.py
import requests

# Настройки
BASE_URL = "http://127.0.0.1:8000/api/products/"
SESSION = requests.Session()

# Логинимся (через сессию Django)
login_data = {
    'username': 'admin',  # твой логин
    'password': 'admin'   # твой пароль
}

# Сначала логинимся в админку (чтобы получить сессию)
response = SESSION.post("http://127.0.0.1:8000/admin/login/", data=login_data)

if response.status_code == 200:
    print("✅ Успешный вход в систему")

    # Теперь получаем товары
    response = SESSION.get(BASE_URL)
    if response.status_code == 200:
        products = response.json()
        for p in products:
            print(f"{p['id']}. {p['name']} — {p['price']} ₽ (остаток: {p['stock']})")
    else:
        print("❌ Ошибка получения товаров:", response.text)
else:
    print("❌ Не удалось войти:", response.status_code)