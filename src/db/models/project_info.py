from sqlalchemy import Column, Integer, String, BigInteger, DateTime, DECIMAL

from db.models.base import Base


class ProjectInfo(Base):
    __tablename__ = "project_info"

    id = Column("Id", Integer, primary_key=True, autoincrement=True)
    prj_name = Column("PrjName", String(45))
    prj_code = Column("PrjCode", String(100))
    prj_type = Column("PrjType", BigInteger)
    prj_status = Column("PrjStatus", String(45))
    prj_desc = Column("PrjDesc", String(245))
    start_date = Column("StartDate", DateTime)
    end_date = Column("EndDate", DateTime)
    manager = Column("Manager", String(45))
    money = Column("Money", DECIMAL(10, 0))
    remark = Column("Remark", String(245))
    create_by = Column("CreateBy", String(45))
    update_by = Column("UpdateBy", String(45))
    create_time = Column("CreateTime", DateTime)
    update_time = Column("UpdateTime", DateTime)
    delete_time = Column("DeleteTime", DateTime)

    def to_dict(self):
        return {
            "id": self.id,
            "prjName": self.prj_name,
            "prjCode": self.prj_code,
            "prjType": self.prj_type,
            "prjStatus": self.prj_status,
            "prjDesc": self.prj_desc,
            "startDate": self.start_date.strftime("%Y-%m-%d %H:%M:%S") if self.start_date else None,
            "endDate": self.end_date.strftime("%Y-%m-%d %H:%M:%S") if self.end_date else None,
            "manager": self.manager,
            "money": float(self.money) if self.money is not None else None,
            "remark": self.remark,
            "createBy": self.create_by,
            "updateBy": self.update_by,
            "createTime": self.create_time.strftime("%Y-%m-%d %H:%M:%S") if self.create_time else None,
            "updateTime": self.update_time.strftime("%Y-%m-%d %H:%M:%S") if self.update_time else None,
        }
