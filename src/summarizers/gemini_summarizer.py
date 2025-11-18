"""
Google Gemini API를 사용한 요약기
"""

import google.generativeai as genai
from typing import Dict, Optional
import os


class GeminiSummarizer:
    """Google Gemini를 사용한 문서 요약"""

    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-pro"):
        """
        Args:
            api_key: Google API 키
            model: 사용할 모델
        """
        self.api_key = api_key or os.getenv('GOOGLE_API_KEY')
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(model)

    def summarize(
        self,
        text: str,
        language: str = 'ko',
        max_length: int = 500
    ) -> Dict[str, str]:
        """
        텍스트 요약

        Args:
            text: 요약할 텍스트
            language: 출력 언어
            max_length: 최대 요약 길이

        Returns:
            요약 결과
        """
        language_map = {
            'ko': '한국어',
            'en': 'English',
            'ja': '日本語',
            'zh': '中文'
        }

        target_lang = language_map.get(language, '한국어')

        prompt = f"""다음 기술 문서를 {target_lang}로 요약해주세요.

요약 형식:
1. **핵심 내용** (2-3문장)
2. **주요 포인트** (3-5개 불릿 포인트)
3. **결론/시사점** (1-2문장)

최대 {max_length}단어 이내로 작성하세요.

텍스트:
{text[:30000]}  # Gemini는 긴 컨텍스트 지원
"""

        try:
            response = self.model.generate_content(prompt)
            summary = response.text

            return {
                'summary': summary,
                'language': language,
                'model': 'gemini-pro'
            }

        except Exception as e:
            return {
                'summary': f"요약 실패: {str(e)}",
                'error': str(e)
            }

    def summarize_with_keywords(
        self,
        text: str,
        language: str = 'ko'
    ) -> Dict[str, str]:
        """
        키워드 추출과 함께 요약

        Args:
            text: 요약할 텍스트
            language: 출력 언어

        Returns:
            요약 및 키워드
        """
        language_map = {
            'ko': '한국어',
            'en': 'English',
            'ja': '日本語',
            'zh': '中文'
        }

        target_lang = language_map.get(language, '한국어')

        prompt = f"""다음 기술 문서를 분석하여 {target_lang}로 제공하세요:

1. **핵심 요약** (200-300단어)
2. **주요 키워드** (5-10개)
3. **기술 스택/도구** (해당되는 경우)
4. **난이도** (초급/중급/고급)

마크다운 형식으로 작성하세요.

텍스트:
{text[:30000]}
"""

        try:
            response = self.model.generate_content(prompt)

            return {
                'content': response.text,
                'language': language,
                'model': 'gemini-pro'
            }

        except Exception as e:
            return {
                'content': f"분석 실패: {str(e)}",
                'error': str(e)
            }
