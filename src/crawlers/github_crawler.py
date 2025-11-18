"""
GitHub README 크롤러
"""

from typing import Dict, List
from bs4 import BeautifulSoup
from .base_crawler import BaseCrawler
import re


class GitHubCrawler(BaseCrawler):
    """GitHub 저장소 README 크롤러"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.base_url = "https://github.com"

    def extract_content(self, soup: BeautifulSoup) -> Dict:
        """
        GitHub README 추출

        Args:
            soup: BeautifulSoup 객체

        Returns:
            추출된 콘텐츠
        """
        content = {}

        # 저장소 제목
        title_elem = soup.find('strong', {'itemprop': 'name'})
        if title_elem:
            content['title'] = title_elem.get_text(strip=True)

        # 저장소 설명
        desc_elem = soup.find('p', {'class': 'f4 my-3'})
        if desc_elem:
            content['description'] = desc_elem.get_text(strip=True)

        # README 콘텐츠
        readme_elem = soup.find('article', {'class': 'markdown-body'})
        if readme_elem:
            content['readme'] = readme_elem.get_text(separator='\n', strip=True)
            content['readme_html'] = str(readme_elem)

        # 주요 언어
        lang_elem = soup.find('span', {'itemprop': 'programmingLanguage'})
        if lang_elem:
            content['language'] = lang_elem.get_text(strip=True)

        # 스타, 포크 수
        stars_elem = soup.find('span', {'id': 'repo-stars-counter-star'})
        if stars_elem:
            content['stars'] = stars_elem.get('title', '0').replace(',', '')

        forks_elem = soup.find('span', {'id': 'repo-network-counter'})
        if forks_elem:
            content['forks'] = forks_elem.get('title', '0').replace(',', '')

        # 태그
        topics = soup.find_all('a', {'class': 'topic-tag'})
        content['topics'] = [tag.get_text(strip=True) for tag in topics]

        return content

    def get_article_urls(self, category: str) -> List[str]:
        """
        특정 토픽의 인기 저장소 URL 가져오기

        Args:
            category: 토픽 (예: 'python', 'machine-learning')

        Returns:
            저장소 URL 리스트
        """
        search_url = f"{self.base_url}/search?q=topic:{category}&type=repositories&s=stars&o=desc"
        html = self.fetch(search_url)

        if not html:
            return []

        soup = self.parse_html(html)
        repo_links = soup.find_all('a', {'class': 'v-align-middle'}, limit=20)

        urls = []
        for link in repo_links:
            href = link.get('href')
            if href and href.startswith('/') and '/search' not in href:
                urls.append(f"{self.base_url}{href}")

        return urls

    def get_trending_repos(self, language: str = 'python') -> List[str]:
        """
        트렌딩 저장소 URL 가져오기

        Args:
            language: 프로그래밍 언어

        Returns:
            저장소 URL 리스트
        """
        trending_url = f"{self.base_url}/trending/{language}?since=daily"
        html = self.fetch(trending_url)

        if not html:
            return []

        soup = self.parse_html(html)
        repo_links = soup.find_all('h2', {'class': 'h3 lh-condensed'})

        urls = []
        for h2 in repo_links[:20]:
            link = h2.find('a')
            if link:
                href = link.get('href')
                if href:
                    urls.append(f"{self.base_url}{href}")

        return urls
