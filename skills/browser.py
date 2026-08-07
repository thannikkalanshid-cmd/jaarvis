"""Skill for opening approved websites and search URLs."""

import logging
import webbrowser
from urllib.parse import quote_plus

from brain.router import Intent, IntentType
from skills.base import BaseSkill, SkillResult


logger = logging.getLogger(__name__)


class BrowserSkill(BaseSkill):
    """Open common sites or route explicit searches to a browser."""

    priority = 90
    _SITES = {
        "google": "https://www.google.com",
        "youtube": "https://www.youtube.com",
        "github": "https://github.com",
    }

    @property
    def name(self) -> str:
        return "browser"

    @property
    def description(self) -> str:
        return "Open approved websites and perform Google or YouTube searches."

    def can_handle(self, intent: Intent) -> bool:
        text = intent.text.lower()
        return intent.kind is IntentType.BROWSER_COMMAND or any(
            keyword in text for keyword in (*self._SITES, "search ")
        )

    def execute(self, intent: Intent) -> SkillResult:
        text = intent.text.strip()
        url, action = self._build_url(text)
        try:
            opened = webbrowser.open(url, new=2)
        except webbrowser.Error:
            logger.exception("Browser command failed")
            return SkillResult(False, "Unable to open the browser.")

        if not opened:
            return SkillResult(False, "Windows did not open a browser for the requested action.")
        logger.info("Browser action completed: %s", action)
        return SkillResult(True, action, {"url": url})

    def _build_url(self, text: str) -> tuple[str, str]:
        normalized_text = text.lower()
        if "search youtube" in normalized_text or "search youtube for" in normalized_text:
            query = self._query_after(text, "youtube")
            return (
                f"https://www.youtube.com/results?search_query={quote_plus(query)}",
                f"Searching YouTube for {query}.",
            )
        if normalized_text.startswith("search "):
            query = text[7:].strip()
            return (
                f"https://www.google.com/search?q={quote_plus(query)}",
                f"Searching Google for {query}.",
            )
        for site, url in self._SITES.items():
            if site in normalized_text:
                return url, f"Opened {site.title()}."
        return "https://www.google.com", "Opened Google."

    @staticmethod
    def _query_after(text: str, marker: str) -> str:
        remainder = text.lower().split(marker, maxsplit=1)[1].removeprefix(" for").strip()
        return remainder or ""
