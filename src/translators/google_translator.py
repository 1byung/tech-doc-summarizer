"""
Google Translate를 사용한 번역기
"""

from deep_translator import GoogleTranslator as GT
from typing import Dict, List


class GoogleTranslator:
    """Google Translate 번역기"""

    def __init__(self):
        """초기화"""
        self.supported_languages = {
            'ko': '한국어',
            'en': 'English',
            'ja': '日本語',
            'zh-cn': '中文 (简体)',
            'zh-tw': '中文 (繁體)',
            'es': 'Español',
            'fr': 'Français',
            'de': 'Deutsch',
            'ru': 'Русский'
        }

    def translate(
        self,
        text: str,
        source_lang: str = 'auto',
        target_lang: str = 'ko'
    ) -> Dict[str, str]:
        """
        텍스트 번역

        Args:
            text: 번역할 텍스트
            source_lang: 원문 언어 ('auto'면 자동 감지)
            target_lang: 대상 언어

        Returns:
            번역 결과
        """
        try:
            translator = GT(source=source_lang, target=target_lang)

            # 텍스트가 너무 길면 분할
            max_length = 5000
            if len(text) <= max_length:
                translated = translator.translate(text)
            else:
                # 문단 단위로 분할
                paragraphs = text.split('\n\n')
                translated_paragraphs = []

                for para in paragraphs:
                    if para.strip():
                        trans_para = translator.translate(para)
                        translated_paragraphs.append(trans_para)

                translated = '\n\n'.join(translated_paragraphs)

            return {
                'original': text[:500] + '...' if len(text) > 500 else text,
                'translated': translated,
                'source_lang': source_lang,
                'target_lang': target_lang
            }

        except Exception as e:
            return {
                'original': text[:500],
                'translated': f"번역 실패: {str(e)}",
                'error': str(e)
            }

    def translate_batch(
        self,
        texts: List[str],
        source_lang: str = 'auto',
        target_lang: str = 'ko'
    ) -> List[Dict[str, str]]:
        """
        여러 텍스트 일괄 번역

        Args:
            texts: 번역할 텍스트 리스트
            source_lang: 원문 언어
            target_lang: 대상 언어

        Returns:
            번역 결과 리스트
        """
        results = []
        for text in texts:
            result = self.translate(text, source_lang, target_lang)
            results.append(result)

        return results

    def detect_language(self, text: str) -> str:
        """
        텍스트 언어 감지

        Args:
            text: 감지할 텍스트

        Returns:
            언어 코드
        """
        try:
            from langdetect import detect
            return detect(text)
        except:
            return 'unknown'
