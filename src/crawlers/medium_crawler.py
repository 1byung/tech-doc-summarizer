"""
Medium 기술 블로그 크롤러
"""

from typing import Dict, List
from bs4 import BeautifulSoup
from .base_crawler import BaseCrawler


class MediumCrawler(BaseCrawler):
    """Medium 기술 블로그 크롤러"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.base_url = "https://medium.com"

    def extract_content(self, soup: BeautifulSoup) -> Dict:
        """
        Medium 글 추출

        Args:
            soup: BeautifulSoup 객체

        Returns:
            추출된 콘텐츠
        """
        content = {}

        # 제목
        title_elem = soup.find('h1')
        if title_elem:
            content['title'] = title_elem.get_text(strip=True)

        # 부제목
        subtitle_elem = soup.find('h2', {'class': 'pw-subtitle-paragraph'})
        if subtitle_elem:
            content['subtitle'] = subtitle_elem.get_text(strip=True)

        # 작성자
        author_elem = soup.find('a', {'data-testid': 'authorName'})
        if author_elem:
            content['author'] = author_elem.get_text(strip=True)

        # 본문
        article_elem = soup.find('article')
        if article_elem:
            # 모든 paragraph 추출
            paragraphs = article_elem.find_all('p')
            content['text'] = '\n\n'.join([p.get_text(strip=True) for p in paragraphs])

            # HTML 버전도 저장
            content['html'] = str(article_elem)

        # 태그
        tags = soup.find_all('a', {'rel': 'tag'})
        content['tags'] = [tag.get_text(strip=True) for tag in tags]

        # 읽는 시간
        reading_time_elem = soup.find('span', {'data-testid': 'storyReadTime'})
        if reading_time_elem:
            content['reading_time'] = reading_time_elem.get_text(strip=True)

        return content

    def get_article_urls(self, category: str) -> List[str]:
        """
        특정 태그의 글 URL 가져오기

        Args:
            category: 태그 (예: 'machine-learning', 'python')

        Returns:
            글 URL 리스트
        """
        tag_url = f"{self.base_url}/tag/{category}"
        html = self.fetch(tag_url)

        if not html:
            return []

        soup = self.parse_html(html)

        # Medium의 구조가 자주 바뀌므로 여러 방법 시도
        urls = []

        # 방법 1: article 링크 찾기
        article_links = soup.find_all('a', href=True)
        for link in article_links:
            href = link['href']
            if '/@' in href and '/p/' not in href:  # Medium 글 패턴
                full_url = href if href.startswith('http') else f"{self.base_url}{href}"
                if full_url not in urls:
                    urls.append(full_url)

        return urls[:20]  # 최대 20개

    def get_trending_articles(self, tag: str = 'artificial-intelligence') -> List[str]:
        """
        트렌딩 글 URL 가져오기

        Args:
            tag: 태그

        Returns:
            글 URL 리스트
        """
        trending_url = f"{self.base_url}/tag/{tag}/recommended"
        return self.get_article_urls(tag)
