from sqlalchemy import create_engine, Column, Integer, String, Date, Time
from sqlalchemy.orm import declarative_base, sessionmaker
import datetime

Base = declarative_base()

class Student(Base):
    __tablename__ = 'students'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    student_id = Column(String, nullable=False, unique=True)
    embedding_path = Column(String, nullable=False)

class Attendance(Base):
    __tablename__ = 'attendance'
    id = Column(Integer, primary_key=True)
    student_id = Column(String, nullable=False)
    date = Column(Date, default=datetime.date.today)
    time = Column(Time, default=datetime.datetime.now().time)
    status = Column(String, default='Present')

engine = create_engine('sqlite:///attendance.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()
