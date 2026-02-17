import os
import requests


class GleanClient:
    """Searches Glean for account context, meeting notes, and deal intelligence."""

    def __init__(self):
        self.base_url = os.environ["GLEAN_BASE_URL"].rstrip("/")
        self.token = os.environ["GLEAN_API_TOKEN"]
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    def search(self, query: str, max_results: int = 10) -> list[dict]:
        """Run a Glean search and return formatted results."""
        response = requests.post(
            f"{self.base_url}/search",
            headers=self.headers,
            json={
                "query": query,
                "pageSize": max_results,
                "requestOptions": {
                    "facetFilters": [],
                },
            },
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()

        results = []
        for result in data.get("results", []):
            doc = result.get("document", {})
            results.append({
                "title": doc.get("title", ""),
                "url": doc.get("url", ""),
                "snippet": result.get("snippets", [{}])[0].get("snippet", "") if result.get("snippets") else "",
                "source": doc.get("datasource", ""),
                "author": doc.get("author", {}).get("name", ""),
                "updated": doc.get("updatedAt", ""),
            })
        return results

    def search_account_context(self, account_name: str) -> list[dict]:
        """Search for all Glean content related to an account."""
        return self.search(f"{account_name} account notes deal")

    def search_meeting_notes(self, account_name: str) -> list[dict]:
        """Search for recent meeting notes related to an account."""
        return self.search(f"{account_name} meeting notes recap")

    def search_deal_intel(self, deal_name: str) -> list[dict]:
        """Search for deal-specific intelligence (proposals, pricing, competitive info)."""
        return self.search(f"{deal_name} proposal pricing competitive")
