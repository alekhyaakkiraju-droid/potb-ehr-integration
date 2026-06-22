"""WO-036 — EHR FHIR R4 client for Epic/Cerner integration."""
import os
from typing import Optional
import httpx


class FhirClient:
    """FHIR R4 client with OAuth2 client credentials flow."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
    ):
        self.base_url = (base_url or os.getenv("FHIR_BASE_URL", "https://fhir.example.com/r4")).rstrip("/")
        self.client_id = client_id or os.getenv("FHIR_CLIENT_ID", "")
        self.client_secret = client_secret or os.getenv("FHIR_CLIENT_SECRET", "")
        self._token: Optional[str] = None

    async def _authenticate(self) -> str:
        token_url = f"{self.base_url}/oauth2/token"
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                token_url,
                data={"grant_type": "client_credentials", "scope": "system/Patient.read system/DiagnosticReport.read"},
                auth=(self.client_id, self.client_secret),
            )
            resp.raise_for_status()
            self._token = resp.json()["access_token"]
            return self._token

    async def _headers(self) -> dict:
        if not self._token:
            await self._authenticate()
        return {
            "Authorization": f"Bearer {self._token}",
            "Accept": "application/fhir+json",
            "Content-Type": "application/fhir+json",
        }

    async def get_patient(self, patient_id: str) -> dict:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{self.base_url}/Patient/{patient_id}",
                headers=await self._headers(),
            )
            if resp.status_code == 401:
                await self._authenticate()
                resp = await client.get(
                    f"{self.base_url}/Patient/{patient_id}",
                    headers=await self._headers(),
                )
            resp.raise_for_status()
            return resp.json()

    async def search_diagnostic_reports(self, patient_id: str) -> dict:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{self.base_url}/DiagnosticReport",
                params={"patient": patient_id, "_count": "50"},
                headers=await self._headers(),
            )
            resp.raise_for_status()
            return resp.json()

    async def create_service_request(self, payload: dict) -> dict:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.base_url}/ServiceRequest",
                json=payload,
                headers=await self._headers(),
            )
            resp.raise_for_status()
            return resp.json()
