from pydantic_settings import BaseSettings
from functools import lru_cache
import os

"""
BaseSettings
1. 클래스에 선언된 필드 이름을 확인
2. OS 환경변수에서 같은 이름의 값 탐색
3. 없으면 .env 파일에서 탐색
4. OS 환경변수와 .env 파일에서도 해당 필드 이름의 키를 확인할 수 없다면 기본 값 사용
5. 기본값이 없으면 오류 발생

Config 클래스
1. BaseSettings에서 선언된 생성자에서 내부 클래스를 탐색하도록 설정
2. 다른 모듈로 분리하거나 같은 모듈 내부에서 분리해서 선언을 해도 클래스로 존재하지 않기때문에 접근 불가
3. 또한 Config 클래스 내부 필드를 Settings에 선언해도 사용불가

테스트 방법
- 커맨드 라인에 `python -c "from core.config import settings; print(f'LLM: {settings.LLM_MODEL}')"` 를 입력하고 출력을 확인
"""
class Settings(BaseSettings):
    """환경 설정"""
    # API 키 
    # 해당 값은 값이 없을경우 오류 발생하기 위해 기본값 제거
    GROQ_API_KEY: str
    
    # ChromaDB 설정
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    
    # 모델 설정
    EMBEDDING_MODEL: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    LLM_MODEL: str = "llama-3.3-70b-versatile"
    
    # LLM 파라미터
    LLM_TEMPERATURE: float = 0.3
    LLM_MAX_TOKENS: int = 1024
    
    class Config:
        # 환경변수 파일 경로
        env_file = ".env"
        case_sensitive = True

"""
@lru_cache()
- Least Recently Usec Cache의 약자
- 함수를 처음 호출할 때만 실제 실행하고, 이후 호출은 저장해둔 결과를 그대로 반환
- Settings() 객체를 만들때마다 .env 파일을 읽고 환경변수를 파싱하는 비용을 절약하기 위해 사용
"""
@lru_cache()
def get_settings() -> Settings:
    """싱글톤 설정 객체"""
    return Settings()

# 전역 설정 객체
# 외부 모듈(파일)에서 settings만 import 하면 Settings 객체 접근 가능 
settings = get_settings()
