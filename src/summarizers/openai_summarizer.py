"""
OpenAI API를 사용한 요약기
"""

from openai import OpenAI
from typing import Dict, Optional
import os


class OpenAISummarizer:
    """OpenAI GPT를 사용한 문서 요약"""

    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4-turbo-preview"):
        """
        Args:
            api_key: OpenAI API 키
            model: 사용할 모델
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.model = model
        self.client = OpenAI(api_key=self.api_key)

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
            language: 출력 언어 ('ko', 'en', 'ja', 'zh')
            max_length: 최대 요약 길이 (단어 수)

        Returns:
            요약 결과 딕셔너리
        """
        language_map = {
            'ko': '한국어',
            'en': 'English',
            'ja': '日本語',
            'zh': '中文'
        }

        target_lang = language_map.get(language, '한국어')

        system_prompt = f"""당신은 기술 문서를 요약하는 전문가입니다.
주어진 텍스트를 {target_lang}로 명확하고 간결하게 요약해주세요.

요약 형식:
1. **핵심 내용** (2-3문장)
2. **주요 포인트** (3-5개 불릿 포인트)
3. **결론/시사점** (1-2문장)

요약은 최대 {max_length}단어 이내로 작성하세요."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"다음 텍스트를 요약해주세요:\n\n{text[:8000]}"}  # 토큰 제한
                ],
                temperature=0.7,
                max_tokens=1500
            )

            summary = response.choices[0].message.content

            return {
                'summary': summary,
                'language': language,
                'model': self.model,
                'tokens_used': response.usage.total_tokens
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
    ) -> Dict[str, any]:
        """
        키워드 추출과 함께 요약

        Args:
            text: 요약할 텍스트
            language: 출력 언어

        Returns:
            요약 및 키워드 결과
        """
        language_map = {
            'ko': '한국어',
            'en': 'English',
            'ja': '日本語',
            'zh': '中文'
        }

        target_lang = language_map.get(language, '한국어')

        system_prompt = f"""기술 문서를 분석하여 다음을 {target_lang}로 제공하세요:

1. **핵심 요약** (200-300단어)
2. **주요 키워드** (5-10개, 쉼표로 구분)
3. **기술 스택/도구** (해당되는 경우)
4. **난이도** (초급/중급/고급)

JSON 형식으로 출력하지 말고, 마크다운 형식으로 작성하세요."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": text[:8000]}
                ],
                temperature=0.7,
                max_tokens=2000
            )

            result = response.choices[0].message.content

            return {
                'content': result,
                'language': language,
                'model': self.model
            }

        except Exception as e:
            return {
                'content': f"분석 실패: {str(e)}",
                'error': str(e)
            }

    def translate_and_summarize(
        self,
        text: str,
        source_lang: str = 'en',
        target_lang: str = 'ko'
    ) -> Dict[str, str]:
        """
        번역 및 요약 동시 수행

        Args:
            text: 원문 텍스트
            source_lang: 원문 언어
            target_lang: 대상 언어

        Returns:
            번역 및 요약 결과
        """
        lang_map = {
            'ko': '한국어',
            'en': 'English',
            'ja': '日本語',
            'zh': '中文'
        }

        source = lang_map.get(source_lang, source_lang)
        target = lang_map.get(target_lang, target_lang)

        prompt = f"""다음 {source} 텍스트를 {target}로 번역하고 요약해주세요:

원문:
{text[:8000]}

다음 형식으로 작성하세요:
## 요약
[200-300단어 요약]

## 주요 포인트
- [포인트 1]
- [포인트 2]
- [포인트 3]
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )

            return {
                'result': response.choices[0].message.content,
                'source_lang': source_lang,
                'target_lang': target_lang
            }

        except Exception as e:
            return {
                'result': f"번역/요약 실패: {str(e)}",
                'error': str(e)
            }
