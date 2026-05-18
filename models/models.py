from sqlalchemy import Column, Integer, String
from database import Base
from sqlalchemy import DateTime
from datetime import datetime

class chatlogs(Base):
    __tablename__ = 'chatlogs'
    id = Column(Integer, primary_key = True)
    prompt = Column(String)
    response = Column(String)
    model_name = Column(String)
    time_stamp = Column(DateTime, default = datetime.utcnow)
    