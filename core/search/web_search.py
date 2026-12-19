import html
import os
import re
from urllib.parse import quote_plus


class WebSearchService:
    """Web search wrapper with API providers and a lightweight HTML fallback."""

    @classmethod
    def search(cls, query, max_results=6):
        try:
            max_results = int(max_results)
        except (TypeError, ValueError):
            max_results = 6
        max_results = max(1, min(max_results, 20))
        provider = os.getenv("PEACOCK_SEARCH_PROVIDER", "duckduckgo").lower()
        if provider == "brave" and os.getenv("BRAVE_SEARCH_API_KEY"):
            return cls._brave(query, max_results)
        if provider == "serpapi" and os.getenv("SERPAPI_API_KEY"):
            return cls._serpapi(query, max_results)
        return cls._duckduckgo(query, max_results)

    @classmethod
    def detailed_search(cls, query, max_results=6):
        result = cls.search(query, max_results=max_results)
        if not result.get("success"):
            return result
        lines = [f"نتائج بحث تفصيلي عن: {query}"]
        for index, item in enumerate(result.get("results", []), start=1):
            lines.append(f"{index}. {item.get('title', 'بدون عنوان')}")
            lines.append(f"   {item.get('url', '')}")
            if item.get("snippet"):
                lines.append(f"   {item['snippet']}")
        result["summary"] = "\n".join(lines)
        return result

    @staticmethod
    def _brave(query, max_results):
        import requests

        try:
            response = requests.get(
                "https://api.search.brave.com/res/v1/web/search",
                params={"q": query, "count": max_results},
                headers={"X-Subscription-Token": os.getenv("BRAVE_SEARCH_API_KEY", "")},
                timeout=30,
            )
            response.raise_for_status()
        except Exception as exc:
            # ما نرجعش نص الاستثناء: ممكن يحتوي الرابط أو المفتاح
            return {"success": False, "provider": "brave",
                    "error": f"فشل البحث: {type(exc).__name__}"}
        data = response.json()
        results = [
            {
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "snippet": item.get("description", ""),
            }
            for item in data.get("web", {}).get("results", [])[:max_results]
        ]
        return {"success": True, "provider": "brave", "results": results}

    @staticmethod
    def _serpapi(query, max_results):
        import requests

        try:
            response = requests.get(
                "https://serpapi.com/search.json",
                params={"q": query, "api_key": os.getenv("SERPAPI_API_KEY", ""), "num": max_results},
                timeout=30,
            )
            response.raise_for_status()
        except Exception as exc:
            # رابط SerpAPI فيه api_key، فنص الاستثناء ممكن يسرّبه
            return {"success": False, "provider": "serpapi",
                    "error": f"فشل البحث: {type(exc).__name__}"}
        data = response.json()
        results = [
            {
                "title": item.get("title", ""),
                "url": item.get("link", ""),
                "snippet": item.get("snippet", ""),
            }
            for item in data.get("organic_results", [])[:max_results]
        ]
        return {"success": True, "provider": "serpapi", "results": results}

    @staticmethod
    def _duckduckgo(query, max_results):
        url = f"https://duckduckgo.com/html/?q={quote_plus(query)}"
        try:
            import requests

            response = requests.get(url, headers={"User-Agent": "Peacock Codex/2.0"}, timeout=30)
            response.raise_for_status()
        except Exception as exc:
            return {"success": False, "provider": "duckduckgo", "error": f"فشل البحث: {type(exc).__name__}"}

        body = response.text
        blocks = re.findall(r'<a rel="nofollow" class="result__a" href="(.*?)">(.*?)</a>', body, flags=re.S)
        snippets = re.findall(r'<a class="result__snippet".*?>(.*?)</a>', body, flags=re.S)
        results = []
        for index, (link, title) in enumerate(blocks[:max_results]):
            snippet = snippets[index] if index < len(snippets) else ""
            results.append(
                {
                    "title": html.unescape(re.sub("<.*?>", "", title)).strip(),
                    "url": html.unescape(link).strip(),
                    "snippet": html.unescape(re.sub("<.*?>", "", snippet)).strip(),
                }
            )
        return {"success": True, "provider": "duckduckgo", "results": results}
