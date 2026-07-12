import requests

BASE_URL = "http://127.0.0.1:8000"


class APIClient:

    def __init__(self):
        self.base_url = BASE_URL

    def _headers(self, token=None):
        headers = {
            "Content-Type": "application/json"
        }

        if token:
            headers["Authorization"] = f"Bearer {token}"

        return headers

    # -----------------------------
    # GET
    # -----------------------------
    def get(self, endpoint, token=None):
        return requests.get(
            f"{self.base_url}{endpoint}",
            headers=self._headers(token)
        )

    # -----------------------------
    # POST
    # -----------------------------
    def post(self, endpoint, data=None, params=None, token=None, files=None, form_data=None):
        headers = self._headers(token)
        # If files are provided, do not force Content-Type: application/json
        # requests will set it to multipart/form-data with boundary
        if files:
            headers.pop("Content-Type", None)
            return requests.post(
                f"{self.base_url}{endpoint}",
                data=data, # use data instead of json for multipart
                params=params,
                headers=headers,
                files=files
            )
        elif form_data is not None:
            headers.pop("Content-Type", None)
            headers["Content-Type"] = "application/x-www-form-urlencoded"
            return requests.post(
                f"{self.base_url}{endpoint}",
                data=form_data,
                params=params,
                headers=headers
            )
        else:
            return requests.post(
                f"{self.base_url}{endpoint}",
                json=data,
                params=params,
                headers=headers
            )

    # -----------------------------
    # PUT
    # -----------------------------
    def put(self, endpoint, data, token=None):
        return requests.put(
            f"{self.base_url}{endpoint}",
            json=data,
            headers=self._headers(token)
        )

    # -----------------------------
    # DELETE
    # -----------------------------
    def delete(self, endpoint, token=None):
        return requests.delete(
            f"{self.base_url}{endpoint}",
            headers=self._headers(token)
        )


api = APIClient()