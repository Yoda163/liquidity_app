import os
import sys

from sqlalchemy import Column, Float, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()

CHART_TYPES = ['Коэффициенты', 'Активы vs обязательства']
DEFAULT_COLOR = '#4a90d9'


class Record(Base):
    __tablename__ = 'records'

    id = Column(Integer, primary_key=True)
    year = Column(Integer, nullable=False, index=True)
    current_assets = Column(Float, nullable=False)
    cash = Column(Float, nullable=False)
    short_fin_investments = Column(Float, nullable=False)
    other_current_assets = Column(Float, nullable=False)
    short_term_liabilities = Column(Float, nullable=False)
    deferred_income = Column(Float, nullable=False)
    estimated_liabilities = Column(Float, nullable=False)
    absolute_ratio = Column(Float, nullable=False)
    quick_ratio = Column(Float, nullable=False)
    current_ratio = Column(Float, nullable=False)
    chart_color = Column(String, nullable=False)


def db_path():
    if getattr(sys, 'frozen', False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, 'harvest.db')


engine = create_engine(f'sqlite:///{db_path()}')
Base.metadata.create_all(engine)
session = sessionmaker(bind=engine)()
