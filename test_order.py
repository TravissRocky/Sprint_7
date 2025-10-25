import pytest
import requests
import allure
import time


class TestOrder:
    """Тесты для API заказов"""
    
    @allure.title("Тест создания заказа с разными цветами")
    @allure.description("Проверяем создание заказа с различными комбинациями цветов")
    @pytest.mark.parametrize("color", [
        ["BLACK"],
        ["GREY"], 
        ["BLACK", "GREY"],
        []
    ])
    def test_create_order_with_colors(self, base_url, color, order_cleanup):
        """Тест создания заказа с параметризацией цветов"""
        payload = {
            "firstName": "Иван",
            "lastName": "Петров",
            "address": "Москва, ул. Тверская, д. 1",
            "metroStation": 4,
            "phone": "+7 800 355 35 35",
            "rentTime": 5,
            "deliveryDate": "2024-12-31",
            "comment": "Позвонить за час до доставки"
        }
        
        # Добавляем цвет, если он указан
        if color:
            payload["color"] = color
        
        response = requests.post(f"{base_url}/orders", json=payload)
        
        assert response.status_code == 201
        assert "track" in response.json()
        assert response.json()["track"] is not None
        
        # Добавляем заказ для очистки
        order_cleanup(response.json()["track"])
    
    @allure.title("Тест создания заказа без цвета")
    @allure.description("Проверяем, что можно создать заказ без указания цвета")
    def test_create_order_without_color(self, base_url, order_cleanup):
        """Тест создания заказа без указания цвета"""
        payload = {
            "firstName": "Анна",
            "lastName": "Смирнова",
            "address": "Санкт-Петербург, Невский проспект, д. 10",
            "metroStation": 2,
            "phone": "+7 900 123 45 67",
            "rentTime": 3,
            "deliveryDate": "2024-12-25",
            "comment": "Доставить до 18:00"
        }
        
        response = requests.post(f"{base_url}/orders", json=payload)
        
        assert response.status_code == 201
        assert "track" in response.json()
        assert response.json()["track"] is not None
        
        # Добавляем заказ для очистки
        order_cleanup(response.json()["track"])
    
    @allure.title("Тест создания заказа с одним цветом BLACK")
    @allure.description("Проверяем создание заказа с цветом BLACK")
    def test_create_order_black_color(self, base_url, order_cleanup):
        """Тест создания заказа с цветом BLACK"""
        payload = {
            "firstName": "Петр",
            "lastName": "Иванов",
            "address": "Казань, ул. Баумана, д. 5",
            "metroStation": 1,
            "phone": "+7 800 555 35 35",
            "rentTime": 7,
            "deliveryDate": "2024-12-28",
            "comment": "Курьер должен быть в форме",
            "color": ["BLACK"]
        }
        
        response = requests.post(f"{base_url}/orders", json=payload)
        
        assert response.status_code == 201
        assert "track" in response.json()
        assert response.json()["track"] is not None
        
        # Добавляем заказ для очистки
        order_cleanup(response.json()["track"])
    
    @allure.title("Тест создания заказа с одним цветом GREY")
    @allure.description("Проверяем создание заказа с цветом GREY")
    def test_create_order_grey_color(self, base_url, order_cleanup):
        """Тест создания заказа с цветом GREY"""
        payload = {
            "firstName": "Мария",
            "lastName": "Козлова",
            "address": "Екатеринбург, ул. Ленина, д. 15",
            "metroStation": 3,
            "phone": "+7 900 777 88 99",
            "rentTime": 4,
            "deliveryDate": "2024-12-30",
            "comment": "Звонить на домофон",
            "color": ["GREY"]
        }
        
        response = requests.post(f"{base_url}/orders", json=payload)
        
        assert response.status_code == 201
        assert "track" in response.json()
        assert response.json()["track"] is not None
        
        # Добавляем заказ для очистки
        order_cleanup(response.json()["track"])
    
    @allure.title("Тест создания заказа с двумя цветами")
    @allure.description("Проверяем создание заказа с обоими цветами BLACK и GREY")
    def test_create_order_both_colors(self, base_url, order_cleanup):
        """Тест создания заказа с обоими цветами"""
        payload = {
            "firstName": "Алексей",
            "lastName": "Соколов",
            "address": "Новосибирск, ул. Красный проспект, д. 20",
            "metroStation": 5,
            "phone": "+7 800 123 45 67",
            "rentTime": 6,
            "deliveryDate": "2024-12-29",
            "comment": "Доставить в офис",
            "color": ["BLACK", "GREY"]
        }
        
        response = requests.post(f"{base_url}/orders", json=payload)
        
        assert response.status_code == 201
        assert "track" in response.json()
        assert response.json()["track"] is not None
        
        # Добавляем заказ для очистки
        order_cleanup(response.json()["track"])


class TestOrderList:
    """Тесты для получения списка заказов"""
    
    @allure.title("Тест получения списка заказов")
    @allure.description("Проверяем, что в тело ответа возвращается список заказов")
    def test_get_orders_list(self, base_url):
        """Тест получения списка заказов"""
        response = requests.get(f"{base_url}/orders")
        
        assert response.status_code == 200
        response_data = response.json()
        
        # Проверяем, что ответ содержит список
        assert isinstance(response_data, dict)
        assert "orders" in response_data
        assert isinstance(response_data["orders"], list)
        
        # Если есть заказы, проверяем их структуру
        if response_data["orders"]:
            order = response_data["orders"][0]
            # Проверяем наличие основных полей заказа
            expected_fields = ["id", "track", "status", "createdAt", "updatedAt"]
            for field in expected_fields:
                assert field in order
