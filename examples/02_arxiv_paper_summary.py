"""
Arxiv 논문 크롤링 및 요약 예제
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.crawlers import ArxivCrawler
from src.summarizers import GeminiSummarizer


def main():
    print("=" * 60)
    print("Arxiv 논문 크롤링 및 요약 예제")
    print("=" * 60)

    # 1. Arxiv 크롤러 초기화
    print("\n1. Arxiv 크롤러 초기화...")
    crawler = ArxivCrawler()

    # 2. AI 카테고리 최신 논문 검색
    print("2. AI (cs.AI) 카테고리 최신 논문 검색...")
    urls = crawler.get_article_urls(category='cs.AI')
    print(f"   - 수집된 논문 수: {len(urls)}")

    # 3. 상위 3개 논문 크롤링
    print("\n3. 상위 3개 논문 크롤링...")
    papers = crawler.crawl_multiple(urls[:3])
    print(f"   - 크롤링 완료: {len(papers)}개")

    # 4. Gemini 요약기 초기화
    print("\n4. Google Gemini 요약기 초기화...")
    summarizer = GeminiSummarizer()

    # 5. 각 논문 요약
    print("\n5. 논문 요약 중...\n")

    for i, paper in enumerate(papers, 1):
        if 'abstract' in paper:
            print(f"[{i}/{len(papers)}] {paper.get('title', 'Unknown')}")
            print(f"   저자: {', '.join(paper.get('authors', ['Unknown'])[:3])}")
            print(f"   카테고리: {paper.get('primary_subject', 'Unknown')}")

            # 초록 요약 (한국어)
            summary_result = summarizer.summarize(
                text=paper['abstract'],
                language='ko',
                max_length=300
            )

            if 'error' not in summary_result:
                print(f"\n   [한국어 요약]")
                print(f"   {summary_result['summary']}")
            else:
                print(f"   오류: {summary_result['error']}")

            if 'pdf_url' in paper:
                print(f"\n   PDF: {paper['pdf_url']}")

            print("-" * 60)

    print("\n" + "=" * 60)
    print("완료!")
    print("=" * 60)


if __name__ == "__main__":
    main()
