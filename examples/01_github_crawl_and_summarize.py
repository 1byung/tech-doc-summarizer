"""
GitHub README 크롤링 및 요약 예제
"""

import sys
import os

# 프로젝트 루트를 Python 경로에 추가
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.crawlers import GitHubCrawler
from src.summarizers import OpenAISummarizer
from src.storage import Database


def main():
    print("=" * 60)
    print("GitHub README 크롤링 및 요약 예제")
    print("=" * 60)

    # 1. 크롤러 초기화
    print("\n1. GitHub 크롤러 초기화...")
    crawler = GitHubCrawler()

    # 2. 트렌딩 저장소 URL 가져오기
    print("2. Python 트렌딩 저장소 URL 수집...")
    urls = crawler.get_trending_repos(language='python')
    print(f"   - 수집된 URL 수: {len(urls)}")

    # 3. 상위 5개 크롤링
    print("\n3. 상위 5개 저장소 크롤링...")
    docs = crawler.crawl_multiple(urls[:5])
    print(f"   - 크롤링 완료: {len(docs)}개")

    # 4. 요약기 초기화
    print("\n4. OpenAI 요약기 초기화...")
    summarizer = OpenAISummarizer()

    # 5. 데이터베이스 초기화
    print("5. 데이터베이스 초기화...")
    db = Database()

    # 6. 각 문서 요약 및 저장
    print("\n6. 문서 요약 중...\n")

    for i, doc in enumerate(docs, 1):
        if 'readme' in doc and doc['readme']:
            print(f"[{i}/{len(docs)}] {doc.get('title', 'Unknown')}")

            # 데이터베이스에 문서 저장
            doc_id = db.save_document({
                'url': doc.get('url'),
                'title': doc.get('title'),
                'source': 'github',
                'category': doc.get('language', 'unknown'),
                'text': doc.get('readme'),
                'language': 'en'
            })

            # 한국어로 요약
            summary_result = summarizer.summarize(
                text=doc['readme'],
                language='ko',
                max_length=300
            )

            if 'error' not in summary_result:
                # 요약 저장
                db.save_summary(doc_id, {
                    'summary': summary_result['summary'],
                    'language': 'ko',
                    'model': summary_result['model']
                })

                print(f"   요약 완료 (토큰: {summary_result.get('tokens_used', 'N/A')})")
                print(f"   {summary_result['summary'][:200]}...")
            else:
                print(f"   오류: {summary_result['error']}")

            print("-" * 60)

    # 7. 크롤러 종료
    crawler.close()
    db.close()

    print("\n" + "=" * 60)
    print("완료!")
    print("=" * 60)


if __name__ == "__main__":
    main()
