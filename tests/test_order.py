import pytest
import requests
import allure
import time
from helpers import STATUS_CODES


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
        
        assert response.status_code == STATUS_CODES["CREATED"]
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
        
        assert response.status_code == STATUS_CODES["OK"]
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
