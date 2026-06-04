"""
HTTP-клиент для работы с QIWI API.
Обёртка над requests с логированием запросов и ответов.
"""
import requests
import json
import logging
from typing import Dict, Any, Optional

# Настройка логгера
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ApiClient:

    def __init__(self, base_url: str, token: str):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": token,
            "Accept": "application/json",
            "Content-Type": "application/json"
        })

    def _log_request(self, method: str, url: str, **kwargs):

        logger.info(f"\n{'=' * 60}")
        logger.info(f"[REQUEST] {method} {url}")
        if "params" in kwargs and kwargs["params"]:
            logger.info(f"[PARAMS] {json.dumps(kwargs['params'], indent=2, ensure_ascii=False)}")
        if "json" in kwargs and kwargs["json"]:
            logger.info(f"[BODY] {json.dumps(kwargs['json'], indent=2, ensure_ascii=False)}")

    def _log_response(self, response: requests.Response):

        logger.info(f"[RESPONSE] Status: {response.status_code}")
        logger.info(f"[RESPONSE] Headers: {dict(response.headers)}")
        if response.text:
            try:
                body = response.json()
                logger.info(f"[RESPONSE BODY] {json.dumps(body, indent=2, ensure_ascii=False)}")
            except json.JSONDecodeError:
                logger.info(f"[RESPONSE BODY] (не JSON): {response.text[:200]}")
        logger.info(f"{'=' * 60}\n")

    def get(self, endpoint: str, params: Optional[Dict] = None) -> requests.Response:

        url = f"{self.base_url}{endpoint}"
        self._log_request("GET", url, params=params)
        response = self.session.get(url, params=params)
        self._log_response(response)
        return response

    def post(self, endpoint: str, data: Dict[str, Any]) -> requests.Response:

        url = f"{self.base_url}{endpoint}"
        self._log_request("POST", url, json=data)
        response = self.session.post(url, json=data)
        self._log_response(response)
        return response

    def close(self):
        self.session.close()