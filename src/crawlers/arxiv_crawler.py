"""
Arxiv 논문 크롤러
"""

from typing import Dict, List
from bs4 import BeautifulSoup
from .base_crawler import BaseCrawler
import re


class ArxivCrawler(BaseCrawler):
    """Arxiv 논문 크롤러"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.base_url = "https://arxiv.org"
        self.api_url = "http://export.arxiv.org/api/query"

    def extract_content(self, soup: BeautifulSoup) -> Dict:
        """
        Arxiv 논문 정보 추출

        Args:
            soup: BeautifulSoup 객체

        Returns:
            추출된 콘텐츠
        """
        content = {}

        # 제목
        title_elem = soup.find('h1', {'class': 'title mathjax'})
        if title_elem:
            content['title'] = title_elem.get_text(strip=True).replace('Title:', '').strip()

        # 저자
        authors_elem = soup.find('div', {'class': 'authors'})
        if authors_elem:
            author_links = authors_elem.find_all('a')
            content['authors'] = [a.get_text(strip=True) for a in author_links]

        # 초록
        abstract_elem = soup.find('blockquote', {'class': 'abstract mathjax'})
        if abstract_elem:
            content['abstract'] = abstract_elem.get_text(strip=True).replace('Abstract:', '').strip()

        # 카테고리
        subjects_elem = soup.find('span', {'class': 'primary-subject'})
        if subjects_elem:
            content['primary_subject'] = subjects_elem.get_text(strip=True)

        # 제출일
        dateline = soup.find('div', {'class': 'dateline'})
        if dateline:
            content['submitted_date'] = dateline.get_text(strip=True)

        # PDF 링크
        pdf_link = soup.find('a', text=re.compile('Download PDF'))
        if pdf_link:
            href = pdf_link.get('href')
            content['pdf_url'] = f"{self.base_url}{href}" if href.startswith('/') else href

        return content

    def get_article_urls(self, category: str) -> List[str]:
        """
        특정 카테고리의 최신 논문 URL 가져오기

        Args:
            category: Arxiv 카테고리 (예: 'cs.AI', 'cs.LG')

        Returns:
            논문 URL 리스트
        """
        # Arxiv API 사용
        import urllib.parse

        query = f"cat:{category}"
        params = {
            'search_query': query,
            'start': 0,
            'max_results': 20,
            'sortBy': 'submittedDate',
            'sortOrder': 'descending'
        }

        api_url = f"{self.api_url}?{urllib.parse.urlencode(params)}"
        html = self.fetch(api_url)

        if not html:
            return []

        soup = self.parse_html(html)
        entries = soup.find_all('entry')

        urls = []
        for entry in entries:
            id_elem = entry.find('id')
            if id_elem:
                paper_url = id_elem.get_text(strip=True)
                # API URL을 웹 URL로 변환
                paper_url = paper_url.replace('http://arxiv.org/abs/', f'{self.base_url}/abs/')
                urls.append(paper_url)

        return urls

    def search_papers(self, query: str, max_results: int = 10) -> List[str]:
        """
        키워드로 논문 검색

        Args:
            query: 검색 쿼리
            max_results: 최대 결과 수

        Returns:
            논문 URL 리스트
        """
        import urllib.parse

        params = {
            'search_query': f'all:{query}',
            'start': 0,
            'max_results': max_results,
            'sortBy': 'relevance'
        }

        api_url = f"{self.api_url}?{urllib.parse.urlencode(params)}"
        html = self.fetch(api_url)

        if not html:
            return []

        soup = self.parse_html(html)
        entries = soup.find_all('entry')

        urls = []
        for entry in entries:
            id_elem = entry.find('id')
            if id_elem:
                paper_url = id_elem.get_text(strip=True)
                paper_url = paper_url.replace('http://arxiv.org/abs/', f'{self.base_url}/abs/')
                urls.append(paper_url)

        return urls
