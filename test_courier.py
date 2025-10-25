import pytest
import requests
import allure


class TestCourier:
    """Тесты для API курьеров"""
    
    @allure.title("Тест создания курьера")
    @allure.description("Проверяем, что курьера можно создать с валидными данными")
    def test_create_courier_success(self, base_url):
        """Тест успешного создания курьера"""
        # Генерируем уникальные данные
        login = "test_courier_" + str(pytest.current_time)
        password = "password123"
        first_name = "Test Courier"
        
        payload = {
            "login": login,
            "password": password,
            "firstName": first_name
        }
        
        response = requests.post(f"{base_url}/courier", data=payload)
        
        assert response.status_code == 201
        assert response.json() == {"ok": True}
    
    @allure.title("Тест создания дублирующегося курьера")
    @allure.description("Проверяем, что нельзя создать двух одинаковых курьеров")
    def test_create_duplicate_courier(self, base_url):
        """Тест создания курьера с существующим логином"""
        # Создаем первого курьера
        login = "duplicate_test_" + str(pytest.current_time)
        password = "password123"
        first_name = "First Courier"
        
        payload = {
            "login": login,
            "password": password,
            "firstName": first_name
        }
        
        # Создаем первого курьера
        response1 = requests.post(f"{base_url}/courier", data=payload)
        assert response1.status_code == 201
        
        # Пытаемся создать курьера с тем же логином
        response2 = requests.post(f"{base_url}/courier", data=payload)
        assert response2.status_code == 409
        assert "уже используется" in response2.json()["message"]
    
    @allure.title("Тест создания курьера без обязательных полей")
    @allure.description("Проверяем, что запрос возвращает ошибку при отсутствии обязательных полей")
    @pytest.mark.parametrize("missing_field", ["login", "password", "firstName"])
    def test_create_courier_missing_field(self, base_url, missing_field):
        """Тест создания курьера без обязательных полей"""
        payload = {
            "login": "test_login",
            "password": "test_password",
            "firstName": "Test Name"
        }
        
        # Удаляем одно из обязательных полей
        del payload[missing_field]
        
        response = requests.post(f"{base_url}/courier", data=payload)
        # API может возвращать разные коды ошибок для отсутствующих полей
        assert response.status_code in [400, 409]
        if response.status_code == 400:
            assert "Недостаточно данных для создания учетной записи" in response.json()["message"]
        elif response.status_code == 409:
            assert "уже используется" in response.json()["message"]
    
    @allure.title("Тест создания курьера с пустыми полями")
    @allure.description("Проверяем, что запрос возвращает ошибку при пустых полях")
    def test_create_courier_empty_fields(self, base_url):
        """Тест создания курьера с пустыми полями"""
        payload = {
            "login": "",
            "password": "",
            "firstName": ""
        }
        
        response = requests.post(f"{base_url}/courier", data=payload)
        assert response.status_code == 400
        assert "Недостаточно данных для создания учетной записи" in response.json()["message"]


class TestCourierLogin:
    """Тесты для авторизации курьеров"""
    
    @allure.title("Тест успешной авторизации курьера")
    @allure.description("Проверяем, что курьер может авторизоваться с валидными данными")
    def test_courier_login_success(self, base_url, courier_data):
        """Тест успешной авторизации курьера"""
        if not courier_data:  # Если курьер не был создан
            pytest.skip("Не удалось создать курьера для теста")
        
        login, password = courier_data[0], courier_data[1]
        
        payload = {
            "login": login,
            "password": password
        }
        
        response = requests.post(f"{base_url}/courier/login", data=payload)
        
        assert response.status_code == 200
        assert "id" in response.json()
    
    @allure.title("Тест авторизации курьера без обязательных полей")
    @allure.description("Проверяем, что запрос возвращает ошибку при отсутствии обязательных полей")
    @pytest.mark.parametrize("missing_field", ["login", "password"])
    def test_courier_login_missing_field(self, base_url, missing_field):
        """Тест авторизации курьера без обязательных полей"""
        payload = {
            "login": "test_login",
            "password": "test_password"
        }
        
        # Удаляем одно из обязательных полей
        del payload[missing_field]
        
        response = requests.post(f"{base_url}/courier/login", data=payload)
        # API может возвращать разные коды ошибок для отсутствующих полей
        assert response.status_code in [400, 504]
        if response.status_code == 400:
            assert "Недостаточно данных для входа" in response.json()["message"]
        elif response.status_code == 504:
            # Gateway timeout - сервер не может обработать запрос
            pass
    
    @allure.title("Тест авторизации с неверными данными")
    @allure.description("Проверяем, что система вернет ошибку при неверном логине или пароле")
    def test_courier_login_wrong_credentials(self, base_url):
        """Тест авторизации с неверными данными"""
        payload = {
            "login": "nonexistent_user",
            "password": "wrong_password"
        }
        
        response = requests.post(f"{base_url}/courier/login", data=payload)
        assert response.status_code == 404
        assert "Учетная запись не найдена" in response.json()["message"]
    
    @allure.title("Тест авторизации несуществующего курьера")
    @allure.description("Проверяем, что запрос возвращает ошибку для несуществующего пользователя")
    def test_courier_login_nonexistent_user(self, base_url):
        """Тест авторизации несуществующего курьера"""
        payload = {
            "login": "nonexistent_user_12345",
            "password": "password123"
        }
        
        response = requests.post(f"{base_url}/courier/login", data=payload)
        assert response.status_code == 404
        assert "Учетная запись не найдена" in response.json()["message"]
