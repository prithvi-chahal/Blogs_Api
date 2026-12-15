from sqlalchemy import String, Column, Text, Integer
from database import Base

class Blog(Base):
    __tablename__ = "blogs"

    id = Column(Integer, primary_key= True, index = True)
    title = Column(String)
    content = Column(Text)
