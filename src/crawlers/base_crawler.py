"""
베이스 크롤러 클래스
"""

import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
import time
from abc import ABC, abstractmethod
import logging


class BaseCrawler(ABC):
    """모든 크롤러의 베이스 클래스"""

    def __init__(
        self,
        headers: Optional[Dict[str, str]] = None,
        delay: float = 1.0
    ):
        """
        Args:
            headers: HTTP 헤더
            delay: 요청 간 대기 시간 (초)
        """
        self.headers = headers or {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.logger = logging.getLogger(self.__class__.__name__)

    def fetch(self, url: str) -> Optional[str]:
        """
        URL에서 HTML 가져오기

        Args:
            url: 크롤링할 URL

        Returns:
            HTML 문자열 또는 None
        """
        try:
            self.logger.info(f"Fetching: {url}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            time.sleep(self.delay)
            return response.text

        except requests.exceptions.RequestException as e:
            self.logger.error(f"Failed to fetch {url}: {str(e)}")
            return None

    def parse_html(self, html: str) -> BeautifulSoup:
        """
        HTML 파싱

        Args:
            html: HTML 문자열

        Returns:
            BeautifulSoup 객체
        """
        return BeautifulSoup(html, 'lxml')

    @abstractmethod
    def extract_content(self, soup: BeautifulSoup) -> Dict:
        """
        페이지에서 콘텐츠 추출 (각 크롤러가 구현)

        Args:
            soup: BeautifulSoup 객체

        Returns:
            추출된 콘텐츠 딕셔너리
        """
        pass

    @abstractmethod
    def get_article_urls(self, category: str) -> List[str]:
        """
        카테고리별 문서 URL 목록 가져오기

        Args:
            category: 카테고리 (예: 'python', 'machine-learning')

        Returns:
            URL 리스트
        """
        pass

    def crawl(self, url: str) -> Optional[Dict]:
        """
        전체 크롤링 프로세스

        Args:
            url: 크롤링할 URL

        Returns:
            추출된 데이터 또는 None
        """
        html = self.fetch(url)
        if not html:
            return None

        soup = self.parse_html(html)
        content = self.extract_content(soup)

        if content:
            content['url'] = url
            content['crawled_at'] = time.strftime('%Y-%m-%d %H:%M:%S')

        return content

    def crawl_multiple(self, urls: List[str]) -> List[Dict]:
        """
        여러 URL 크롤링

        Args:
            urls: URL 리스트

        Returns:
            추출된 데이터 리스트
        """
        results = []
        for url in urls:
            result = self.crawl(url)
            if result:
                results.append(result)
                self.logger.info(f"Successfully crawled: {url}")
            else:
                self.logger.warning(f"Failed to crawl: {url}")

        return results

    def close(self):
        """세션 종료"""
        self.session.close()
