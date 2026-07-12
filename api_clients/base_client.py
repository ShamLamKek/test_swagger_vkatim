from requests import Response, Session
import json
import allure

class BaseApiClient:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.session = Session()

    def _request(self, method: str, path: str, **kwargs) -> Response:

        response = self.session.request(method, f"{self.base_url}{path}", **kwargs)
        allure.attach(
            json.dumps(kwargs.get("json", {}), ensure_ascii=False, indent=2),
            name=f"Request: {method} {path}",
            attachment_type=allure.attachment_type.JSON,
        )
        allure.attach(
            response.text,
            name=f"Response [{response.status_code}]",
            attachment_type=allure.attachment_type.JSON,
        )
        return response

    def get(self, endpoint: str, **kwargs) -> Response:
        return self._request("GET", endpoint, **kwargs)

    def post(self, endpoint: str, **kwargs) -> Response:
        return self._request("POST", endpoint, **kwargs)

    def put(self, endpoint: str, **kwargs) -> Response:
        return self._request("PUT", endpoint, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> Response:
        return self._request("DELETE", endpoint, **kwargs)