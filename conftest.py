import pytest
import requests
import random
import string
import time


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
    response = requests.post('https://qa-scooter.praktikum-services.ru/api/v1/courier', data=payload)
    
    # если регистрация прошла успешно (код ответа 201), добавляем в список логин и пароль курьера
    if response.status_code == 201:
        login_pass.append(login)
        login_pass.append(password)
        login_pass.append(first_name)
    
    return login_pass


@pytest.fixture
def courier_data():
    """Фикстура для создания курьера"""
    courier_info = register_new_courier_and_return_login_password()
    yield courier_info
    
    # Очистка данных после теста
    if courier_info:
        login, password = courier_info[0], courier_info[1]
        # Получаем ID курьера для удаления
        login_payload = {"login": login, "password": password}
        login_response = requests.post('https://qa-scooter.praktikum-services.ru/api/v1/courier/login', data=login_payload)
        
        if login_response.status_code == 200:
            courier_id = login_response.json().get("id")
            if courier_id:
                # Удаляем курьера
                delete_response = requests.delete(f'https://qa-scooter.praktikum-services.ru/api/v1/courier/{courier_id}')
                print(f"Курьер {login} удален: {delete_response.status_code}")


@pytest.fixture
def base_url():
    """Базовый URL API"""
    return "https://qa-scooter.praktikum-services.ru/api/v1"


@pytest.fixture(autouse=True)
def setup_time():
    """Фикстура для установки текущего времени"""
    pytest.current_time = int(time.time())


@pytest.fixture
def order_cleanup():
    """Фикстура для очистки заказов после тестов"""
    created_orders = []
    
    def add_order(track_number):
        """Добавляет заказ в список для очистки"""
        created_orders.append(track_number)
    
    yield add_order
    
    # Очистка заказов после теста
    for track in created_orders:
        try:
            cancel_response = requests.put(f'https://qa-scooter.praktikum-services.ru/api/v1/orders/track/{track}/cancel')
            print(f"Заказ {track} отменен: {cancel_response.status_code}")
        except Exception as e:
            print(f"Не удалось отменить заказ {track}: {e}")
