import pytest
import requests
import time
from helpers import register_new_courier_and_return_login_password, BASE_URL, ORDERS_URL


@pytest.fixture
def courier_data():
    """Фикстура для создания курьера"""
    courier_info = register_new_courier_and_return_login_password()
    yield courier_info
    
    # Очистка данных после теста
    if courier_info:
        login, password = courier_info[0], courier_info[1]
        # Используем функцию из helpers для удаления курьера
        from helpers import delete_courier
        delete_courier(login, password)


@pytest.fixture
def base_url():
    """Базовый URL API"""
    return BASE_URL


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
            cancel_response = requests.put(f'{ORDERS_URL}/track/{track}/cancel')
            print(f"Заказ {track} отменен: {cancel_response.status_code}")
        except Exception as e:
            print(f"Не удалось отменить заказ {track}: {e}")
