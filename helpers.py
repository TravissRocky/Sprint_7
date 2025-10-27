"""
Вспомогательные функции и константы для тестов API самокатов
"""
import requests
import random
import string


# Константы для URL
BASE_URL = "https://qa-scooter.praktikum-services.ru/api/v1"
COURIER_URL = f"{BASE_URL}/courier"
COURIER_LOGIN_URL = f"{BASE_URL}/courier/login"
ORDERS_URL = f"{BASE_URL}/orders"

# Константы для сообщений об ошибках
ERROR_MESSAGES = {
    "COURIER_ALREADY_EXISTS": "уже используется",
    "INSUFFICIENT_DATA_FOR_CREATION": "Недостаточно данных для создания учетной записи",
    "INSUFFICIENT_DATA_FOR_LOGIN": "Недостаточно данных для входа",
    "ACCOUNT_NOT_FOUND": "Учетная запись не найдена"
}

# Константы для кодов ответов
STATUS_CODES = {
    "CREATED": 201,
    "OK": 200,
    "BAD_REQUEST": 400,
    "CONFLICT": 409,
    "NOT_FOUND": 404,
    "GATEWAY_TIMEOUT": 504
}


def generate_random_string(length):
    """Генерирует строку, состоящую только из букв нижнего регистра"""
    letters = string.ascii_lowercase
    random_string = ''.join(random.choice(letters) for i in range(length))
    return random_string


def register_new_courier_and_return_login_password():
    """Метод регистрации нового курьера возвращает список из логина и пароля"""
    login_pass = []
    
    # генерируем логин, пароль и имя курьера
    login = generate_random_string(10)
    password = generate_random_string(10)
    first_name = generate_random_string(10)
    
    # собираем тело запроса
    payload = {
        "login": login,
        "password": password,
        "firstName": first_name
    }
    
    # отправляем запрос на регистрацию курьера
    response = requests.post(COURIER_URL, data=payload)
    
    # если регистрация прошла успешно (код ответа 201), добавляем в список логин и пароль курьера
    if response.status_code == STATUS_CODES["CREATED"]:
        login_pass.append(login)
        login_pass.append(password)
        login_pass.append(first_name)
    
    return login_pass


def delete_courier(login, password):
    """Удаляет курьера по логину и паролю"""
    try:
        # Получаем ID курьера для удаления
        login_payload = {"login": login, "password": password}
        login_response = requests.post(COURIER_LOGIN_URL, data=login_payload)
        
        if login_response.status_code == STATUS_CODES["OK"]:
            courier_id = login_response.json().get("id")
            if courier_id:
                delete_response = requests.delete(f"{COURIER_URL}/{courier_id}")
                print(f"Курьер {login} удален: {delete_response.status_code}")
                return True
    except Exception as e:
        print(f"Ошибка при удалении курьера {login}: {e}")
    return False
