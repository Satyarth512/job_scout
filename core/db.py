from sqlalchemy import create_engine, Column, Integer, String, Float, Text, Boolean, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

# DB Config
DB_URL = "postgresql+psycopg://jobscout:securepassword@localhost:5433/jobscout"

Base = declarative_base()

class JobMatch(Base):
    __tablename__ = 'job_matches'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    role = Column(String(255))
    company = Column(String(255))
    score = Column(Float)
    suitable = Column(Boolean)
    is_remote = Column(Boolean)
    is_ai_company = Column(Boolean)
    link = Column(Text)
    reason = Column(Text)
    cold_message = Column(Text)
    # Status for Kanban: 'NEW', 'APPLIED', 'INTERVIEW', 'OFFER', 'REJECTED'
    status = Column(String(50), default='NEW')
    # Company Research Summary
    research_info = Column(Text)

class SkillsGap(Base):
    __tablename__ = 'skills_gaps'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    role = Column(String(255))
    company = Column(String(255))
    score = Column(Float)
    missing_skills = Column(Text)
    link = Column(Text)

class DatabaseManager:
    def __init__(self):
        self.engine = create_engine(DB_URL)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
        
    def get_session(self):
        return self.Session()
    
    def save_match(self, data):
        session = self.get_session()
        try:
            # Convert timestamp string to datetime if needed, or rely on default
            # Data usually comes as dict from scraper
            match = JobMatch(
                timestamp=datetime.now(), # Simplified, or parse data['timestamp']
                role=data.get('role'),
                company=data.get('company'),
                score=float(data.get('score', 0)),
                suitable=str(data.get('suitable')).lower() == 'true',
                is_remote=str(data.get('is_remote')).lower() == 'true',
                is_ai_company=str(data.get('is_ai_company')).lower() == 'true',
                link=data.get('link'),
                reason=data.get('reason'),
                cold_message=data.get('cold_message')
            )
            session.add(match)
            session.commit()
        except Exception as e:
            print(f"DB Error (Save Match): {e}")
            session.rollback()
        finally:
            session.close()

    def save_skills_gap(self, data):
        session = self.get_session()
        try:
            gap = SkillsGap(
                timestamp=datetime.now(),
                role=data.get('role'),
                company=data.get('company'),
                score=float(data.get('score', 0)),
                missing_skills=str(data.get('missing_skills')),
                link=data.get('link')
            )
            session.add(gap)
            session.commit()
        except Exception as e:
            print(f"DB Error (Save Gap): {e}")
            session.rollback()
        finally:
            session.close()

# Singleton instance
db_manager = DatabaseManager()
