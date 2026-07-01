from datetime import datetime
from decimal import Decimal
from typing import Optional, Tuple, List, Any

from sqlalchemy import and_
from sqlalchemy.orm import Session

from db import engine
from db.models.project_info import ProjectInfo


class ProjectInfoService:
    @staticmethod
    def _parse_datetime(value: Any):
        if value in (None, "", "null"):
            return None
        if isinstance(value, datetime):
            return value

        text = str(value).strip()
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
            try:
                return datetime.strptime(text, fmt)
            except ValueError:
                continue
        return None

    @staticmethod
    def _parse_int(value: Any):
        if value in (None, "", "null"):
            return None
        try:
            return int(value)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _parse_decimal(value: Any):
        if value in (None, "", "null"):
            return None
        try:
            return Decimal(str(value))
        except Exception:
            return None

    @staticmethod
    def list_project_info(
        filters: Optional[dict] = None,
        page_num: int = 1,
        page_size: int = 10
    ) -> Tuple[int, List[ProjectInfo]]:
        with Session(engine) as session:
            query = session.query(ProjectInfo).filter(ProjectInfo.delete_time.is_(None))
            sql_filters = []

            if filters:
                if filters.get("prjName"):
                    sql_filters.append(ProjectInfo.prj_name.like(f"%{filters['prjName']}%"))
                if filters.get("prjCode"):
                    sql_filters.append(ProjectInfo.prj_code.like(f"%{filters['prjCode']}%"))
                if filters.get("prjStatus"):
                    sql_filters.append(ProjectInfo.prj_status.like(f"%{filters['prjStatus']}%"))

            if sql_filters:
                query = query.filter(and_(*sql_filters))

            total = query.count()
            rows = (
                query.order_by(ProjectInfo.id.desc())
                .offset((page_num - 1) * page_size)
                .limit(page_size)
                .all()
            )
            return total, rows

    @staticmethod
    def get_project_info_by_id(project_id: int) -> Optional[ProjectInfo]:
        with Session(engine) as session:
            return (
                session.query(ProjectInfo)
                .filter(
                    ProjectInfo.id == project_id,
                    ProjectInfo.delete_time.is_(None)
                )
                .first()
            )

    @staticmethod
    def add_project_info(data: dict) -> ProjectInfo:
        now = datetime.now()
        with Session(engine) as session:
            project = ProjectInfo(
                prj_name=data.get("prjName"),
                prj_code=data.get("prjCode"),
                prj_type=ProjectInfoService._parse_int(data.get("prjType")),
                prj_status=data.get("prjStatus"),
                prj_desc=data.get("prjDesc"),
                start_date=ProjectInfoService._parse_datetime(data.get("startDate")),
                end_date=ProjectInfoService._parse_datetime(data.get("endDate")),
                manager=data.get("manager"),
                money=ProjectInfoService._parse_decimal(data.get("money")),
                remark=data.get("remark"),
                create_by=data.get("createBy") or "system",
                update_by=data.get("updateBy") or "system",
                create_time=now,
                update_time=now,
                delete_time=None,
            )
            session.add(project)
            session.commit()
            session.refresh(project)
            return project

    @staticmethod
    def update_project_info(data: dict) -> Optional[ProjectInfo]:
        project_id = ProjectInfoService._parse_int(data.get("id") or data.get("Id"))
        if not project_id:
            return None

        with Session(engine) as session:
            project = (
                session.query(ProjectInfo)
                .filter(
                    ProjectInfo.id == project_id,
                    ProjectInfo.delete_time.is_(None)
                )
                .first()
            )
            if not project:
                return None

            project.prj_name = data.get("prjName")
            project.prj_code = data.get("prjCode")
            project.prj_type = ProjectInfoService._parse_int(data.get("prjType"))
            project.prj_status = data.get("prjStatus")
            project.prj_desc = data.get("prjDesc")
            project.start_date = ProjectInfoService._parse_datetime(data.get("startDate"))
            project.end_date = ProjectInfoService._parse_datetime(data.get("endDate"))
            project.manager = data.get("manager")
            project.money = ProjectInfoService._parse_decimal(data.get("money"))
            project.remark = data.get("remark")
            project.update_by = data.get("updateBy") or "system"
            project.update_time = datetime.now()

            session.commit()
            session.refresh(project)
            return project

    @staticmethod
    def delete_project_info(ids: List[int]) -> int:
        if not ids:
            return 0

        with Session(engine) as session:
            rows = (
                session.query(ProjectInfo)
                .filter(
                    ProjectInfo.id.in_(ids),
                    ProjectInfo.delete_time.is_(None)
                )
                .all()
            )

            now = datetime.now()
            for item in rows:
                item.delete_time = now
                item.update_time = now

            session.commit()
            return len(rows)
