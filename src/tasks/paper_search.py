import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Union

import arxiv

from src.utils.log_utils import setup_logger

logger = setup_logger(__name__)


class PaperSearcher:
    """Search arXiv papers and normalize results for the agent workflow."""

    MAX_QUERY_TERMS = 2
    DEFAULT_MAX_RESULTS = 10
    MAX_RETRIES = 3
    REQUEST_DELAY_SECONDS = 3
    RETRY_BACKOFF_SECONDS = 5

    async def search_papers(
        self,
        querys: List[str],
        max_results: int = DEFAULT_MAX_RESULTS,
        sort_by: arxiv.SortCriterion = arxiv.SortCriterion.Relevance,
        sort_order: arxiv.SortOrder = arxiv.SortOrder.Descending,
        start_date: Optional[Union[str, datetime]] = None,
        end_date: Optional[Union[str, datetime]] = None,
    ) -> List[Dict]:
        try:
            normalized_querys = self._normalize_querys(querys)
            if not normalized_querys:
                logger.warning("No valid arXiv search terms were generated.")
                return []

            max_results = min(max_results, self.DEFAULT_MAX_RESULTS)

            query_terms = [self._build_query_term(query) for query in normalized_querys]
            search_query = " OR ".join(query_terms)

            if start_date or end_date:
                start_date_str = (
                    self._format_date(start_date) if start_date else "190001010000"
                )
                end_date_str = (
                    self._format_date(end_date, end_of_day=True)
                    if end_date
                    else datetime.now().strftime("%Y%m%d2359")
                )
                date_filter = f"submittedDate:[{start_date_str} TO {end_date_str}]"
                search_query = f"({search_query}) AND {date_filter}"

            logger.info(
                "Starting arXiv search: query='%s', max_results=%s, sort_by=%s",
                search_query,
                max_results,
                sort_by,
            )

            search = arxiv.Search(
                query=search_query,
                max_results=max_results,
                sort_by=sort_by,
                sort_order=sort_order,
            )
            papers = await self._execute_search_with_retry(search)
            logger.info("arXiv search completed, found %s papers.", len(papers))
            return papers
        except Exception as exc:
            logger.error("Paper search failed: %s", exc)
            raise

    async def _execute_search_with_retry(self, search: arxiv.Search) -> List[Dict]:
        last_error = None

        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                await asyncio.sleep(self.REQUEST_DELAY_SECONDS)
                return self.format_papers_list(search.results())
            except Exception as exc:
                last_error = exc
                error_message = str(exc)
                is_rate_limited = (
                    "HTTP 429" in error_message or "Too Many Requests" in error_message
                )

                if not is_rate_limited or attempt == self.MAX_RETRIES:
                    raise

                wait_seconds = self.RETRY_BACKOFF_SECONDS * attempt
                logger.warning(
                    "arXiv returned 429, retry %s/%s after %s seconds.",
                    attempt,
                    self.MAX_RETRIES,
                    wait_seconds,
                )
                await asyncio.sleep(wait_seconds)

        if last_error is not None:
            raise last_error

        return []

    def _normalize_querys(self, querys: List[str]) -> List[str]:
        normalized_querys = []
        seen = set()

        for query in querys or []:
            cleaned = str(query).strip() if query else ""
            if not cleaned:
                continue

            lowered = cleaned.lower()
            if lowered in seen:
                continue

            seen.add(lowered)
            normalized_querys.append(cleaned)

            if len(normalized_querys) >= self.MAX_QUERY_TERMS:
                break

        return normalized_querys

    def _build_query_term(self, query: str) -> str:
        if ":" in query:
            return query

        escaped = query.replace('"', '\\"')
        return f'all:"{escaped}"'

    async def search_by_topic(
        self, topic: str, limit: int = 10, recent_days: Optional[int] = None
    ) -> List[Dict]:
        logger.info(
            "Searching arXiv by topic: topic='%s', limit=%s, recent_days=%s",
            topic,
            limit,
            recent_days,
        )

        start_date = None
        if recent_days:
            start_date = datetime.now() - timedelta(days=recent_days)

        return await self.search_papers(
            querys=[topic],
            max_results=limit,
            sort_by=arxiv.SortCriterion.SubmittedDate,
            sort_order=arxiv.SortOrder.Descending,
            start_date=start_date,
        )

    def format_papers_list(self, search_results) -> List[Dict]:
        results_list = list(search_results)
        formatted_papers = [self._parse_paper_result(result) for result in results_list]
        logger.info("Formatting %s arXiv papers.", len(results_list))
        return formatted_papers

    async def search_by_author(self, author_name: str, limit: int = 10) -> List[Dict]:
        logger.info("Searching arXiv by author: author='%s', limit=%s", author_name, limit)
        return await self.search_papers(
            querys=[f"au:{author_name}"],
            max_results=limit,
            sort_by=arxiv.SortCriterion.SubmittedDate,
            sort_order=arxiv.SortOrder.Descending,
        )

    async def search_by_category(self, category: str, limit: int = 10) -> List[Dict]:
        logger.info(
            "Searching arXiv by category: category='%s', limit=%s", category, limit
        )
        return await self.search_papers(
            querys=[f"cat:{category}"],
            max_results=limit,
            sort_by=arxiv.SortCriterion.SubmittedDate,
            sort_order=arxiv.SortOrder.Descending,
        )

    async def search_recent_papers(
        self, query: str, days: int = 30, limit: int = 10
    ) -> List[Dict]:
        return await self.search_papers(
            querys=[query],
            max_results=limit,
            sort_by=arxiv.SortCriterion.SubmittedDate,
            sort_order=arxiv.SortOrder.Descending,
            start_date=datetime.now() - timedelta(days=days),
        )

    def _parse_paper_result(self, result: arxiv.Result) -> Dict:
        published_year = result.published.year if result.published else None
        return {
            "paper_id": result.get_short_id(),
            "title": result.title,
            "authors": [author.name for author in result.authors],
            "summary": result.summary,
            "published": published_year,
            "published_date": result.published.isoformat()
            if result.published
            else None,
            "url": result.entry_id,
            "pdf_url": result.pdf_url,
            "primary_category": result.primary_category,
            "categories": result.categories,
            "doi": result.doi if hasattr(result, "doi") else None,
        }

    def _format_date(self, date: Union[str, datetime], end_of_day: bool = False) -> str:
        suffix = "2359" if end_of_day else "0000"

        if isinstance(date, datetime):
            return date.strftime("%Y%m%d") + suffix

        if isinstance(date, str):
            date = date.strip()
            date_formats = [
                "%Y-%m-%d",
                "%Y/%m/%d",
                "%Y.%m.%d",
                "%Y-%m",
                "%Y/%m",
                "%Y",
            ]

            for fmt in date_formats:
                try:
                    if fmt == "%Y":
                        if len(date) == 4 and date.isdigit():
                            parsed_date = datetime(int(date), 1, 1)
                        else:
                            continue
                    else:
                        parsed_date = datetime.strptime(date, fmt)
                    return parsed_date.strftime("%Y%m%d") + suffix
                except ValueError:
                    continue

            try:
                from dateutil import parser

                parsed_date = parser.parse(date)
                return parsed_date.strftime("%Y%m%d") + suffix
            except Exception:
                return datetime.now().strftime("%Y%m%d") + suffix

        return datetime.now().strftime("%Y%m%d") + suffix


if __name__ == "__main__":
    data = PaperSearcher()._format_date("2023")
    print(data)
