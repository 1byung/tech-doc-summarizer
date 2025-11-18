"""
SQLite 데이터베이스
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path


class Database:
    """기술문서 저장용 데이터베이스"""

    def __init__(self, db_path: str = 'data/tech_docs.db'):
        """
        Args:
            db_path: 데이터베이스 파일 경로
        """
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.create_tables()

    def create_tables(self):
        """테이블 생성"""
        cursor = self.conn.cursor()

        # 문서 테이블
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                title TEXT,
                source TEXT,
                category TEXT,
                original_text TEXT,
                language TEXT,
                crawled_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 요약 테이블
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS summaries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id INTEGER,
                summary_text TEXT,
                target_language TEXT,
                model TEXT,
                keywords TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (document_id) REFERENCES documents(id)
            )
        ''')

        # 번역 테이블
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS translations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id INTEGER,
                translated_text TEXT,
                target_language TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (document_id) REFERENCES documents(id)
            )
        ''')

        self.conn.commit()

    def save_document(self, doc_data: Dict) -> int:
        """
        문서 저장

        Args:
            doc_data: 문서 데이터

        Returns:
            문서 ID
        """
        cursor = self.conn.cursor()

        cursor.execute('''
            INSERT OR REPLACE INTO documents
            (url, title, source, category, original_text, language, crawled_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            doc_data.get('url'),
            doc_data.get('title'),
            doc_data.get('source'),
            doc_data.get('category'),
            doc_data.get('text'),
            doc_data.get('language', 'unknown'),
            doc_data.get('crawled_at', datetime.now())
        ))

        self.conn.commit()
        return cursor.lastrowid

    def save_summary(self, document_id: int, summary_data: Dict) -> int:
        """
        요약 저장

        Args:
            document_id: 문서 ID
            summary_data: 요약 데이터

        Returns:
            요약 ID
        """
        cursor = self.conn.cursor()

        cursor.execute('''
            INSERT INTO summaries
            (document_id, summary_text, target_language, model, keywords)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            document_id,
            summary_data.get('summary'),
            summary_data.get('language'),
            summary_data.get('model'),
            json.dumps(summary_data.get('keywords', []))
        ))

        self.conn.commit()
        return cursor.lastrowid

    def get_document(self, document_id: int) -> Optional[Dict]:
        """
        문서 조회

        Args:
            document_id: 문서 ID

        Returns:
            문서 데이터
        """
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM documents WHERE id = ?', (document_id,))
        row = cursor.fetchone()

        if row:
            return dict(row)
        return None

    def get_documents_by_category(self, category: str) -> List[Dict]:
        """
        카테고리별 문서 조회

        Args:
            category: 카테고리

        Returns:
            문서 리스트
        """
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM documents WHERE category = ?', (category,))
        rows = cursor.fetchall()

        return [dict(row) for row in rows]

    def get_summaries(self, document_id: int) -> List[Dict]:
        """
        문서의 요약 조회

        Args:
            document_id: 문서 ID

        Returns:
            요약 리스트
        """
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM summaries WHERE document_id = ?', (document_id,))
        rows = cursor.fetchall()

        return [dict(row) for row in rows]

    def search_documents(self, keyword: str) -> List[Dict]:
        """
        키워드로 문서 검색

        Args:
            keyword: 검색 키워드

        Returns:
            문서 리스트
        """
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM documents
            WHERE title LIKE ? OR original_text LIKE ?
        ''', (f'%{keyword}%', f'%{keyword}%'))

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def close(self):
        """데이터베이스 연결 종료"""
        self.conn.close()
